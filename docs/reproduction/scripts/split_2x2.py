"""
Pillow 2x2 Watermark-Isolated Sheet Splitter (v2)
- Scans backwards from x = 89% of width to cleanly strip the right-side ~14% pure white watermark margin.
- Detects the central horizontal and vertical white gutters inside the remaining 2x2 grid.
- Trims outer white borders and saves 4 clean, 0%-watermark individual panels!

Usage:
  python work/split_2x2.py <input_sheet.png> <out_prefix>
  Example: python work/split_2x2.py work/sheets/dugong_sheet.png media/webtoon/chars/dugong
  -> produces dugong_1.png, dugong_2.png, dugong_3.png, dugong_4.png
"""
import os
import sys
import numpy as np
from PIL import Image


def is_white_line(arr_slice, white_thresh=242, ratio_thresh=0.94):
    """Return True if at least ratio_thresh of pixels in slice are near-white."""
    near_white = np.all(arr_slice >= white_thresh, axis=-1)
    return float(np.mean(near_white)) >= ratio_thresh


def trim_white_edges(img: Image.Image, white_thresh=244, pad=0) -> Image.Image:
    arr = np.asarray(img.convert("RGB"))
    h, w, _ = arr.shape
    mask = ~np.all(arr >= white_thresh, axis=-1)
    rows = np.where(mask.any(axis=1))[0]
    cols = np.where(mask.any(axis=0))[0]
    if len(rows) == 0 or len(cols) == 0:
        return img
    y0 = max(0, int(rows[0]) - pad)
    y1 = min(h, int(rows[-1]) + 1 + pad)
    x0 = max(0, int(cols[0]) - pad)
    x1 = min(w, int(cols[-1]) + 1 + pad)
    return img.crop((x0, y0, x1, y1))


def find_center_split(arr: np.ndarray, axis: int, search_lo=0.40, search_hi=0.60):
    """Find the whitest gutter band near the center along axis (0=horizontal row, 1=vertical col)."""
    size = arr.shape[axis]
    lo = int(size * search_lo)
    hi = int(size * search_hi)
    # Score each line by average brightness (prefer pure white gutter)
    if axis == 0:
        scores = np.mean(arr[lo:hi, :, :], axis=(1, 2))
    else:
        scores = np.mean(arr[:, lo:hi, :], axis=(0, 2))
    best_rel = int(np.argmax(scores))
    best_val = float(scores[best_rel])
    center = lo + best_rel
    # Expand gutter width while >= 238 brightness
    g0, g1 = center, center
    if best_val >= 235:
        while g0 > lo and scores[g0 - lo - 1] >= 235:
            g0 -= 1
        while g1 < hi - 1 and scores[g1 - lo + 1] >= 235:
            g1 += 1
    return g0, g1, best_val


def split_sheet(in_path: str, out_prefix: str):
    img = Image.open(in_path).convert("RGB")
    w, h = img.size
    arr = np.asarray(img)

    # Step 1: Reverse scan from 89% width to strip right ~14% watermark margin cleanly
    scan_start = int(w * 0.89)
    crop_right = scan_start
    # Walk left from 89% until we hit actual non-white artwork column
    for x in range(scan_start, int(w * 0.30), -1):
        col = arr[:, x, :]
        if not is_white_line(col, white_thresh=240, ratio_thresh=0.95):
            crop_right = min(w, x + 2)
            break

    grid_img = img.crop((0, 0, crop_right, h))
    grid_img = trim_white_edges(grid_img, white_thresh=244)
    garr = np.asarray(grid_img)
    gh, gw, _ = garr.shape

    # Step 2: Detect center vertical & horizontal white gutters
    vx0, vx1, vscore = find_center_split(garr, axis=1)
    hy0, hy1, hscore = find_center_split(garr, axis=0)

    # Crop 4 panels: TL, TR, BL, BR
    boxes = [
        (0, 0, vx0, hy0),
        (vx1 + 1, 0, gw, hy0),
        (0, hy1 + 1, vx0, gh),
        (vx1 + 1, hy1 + 1, gw, gh),
    ]

    os.makedirs(os.path.dirname(os.path.abspath(out_prefix)), exist_ok=True)
    outs = []
    for idx, box in enumerate(boxes, 1):
        panel = grid_img.crop(box)
        panel = trim_white_edges(panel, white_thresh=242)
        out_path = f"{out_prefix}_{idx}.png"
        panel.save(out_path, "PNG", optimize=True)
        outs.append((out_path, panel.size, os.path.getsize(out_path)))

    print(
        f"SPLIT {os.path.basename(in_path)} ({w}x{h}) -> crop_right={crop_right} ({crop_right/w*100:.1f}%) "
        f"gutters(x={vx0}..{vx1} [{vscore:.0f}], y={hy0}..{hy1} [{hscore:.0f}])"
    )
    for p, sz, b in outs:
        print(f"  -> {p} ({sz[0]}x{sz[1]}, {b:,}B)")
    return outs


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python work/split_2x2.py <input_sheet> <out_prefix>")
        sys.exit(1)
    split_sheet(sys.argv[1], sys.argv[2])
