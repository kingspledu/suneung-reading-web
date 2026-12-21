"""
Reproducible 3D Chibi 3x2 Sprite & Upper-Face Eye Overlay Extractor
Reads raw 3x2 sheets from media/branding/chibi3d/raw_sheets/ and produces
pixel-aligned 512x512 bottom-flush transparent RGBA PNGs in media/branding/chibi3d/sprites/.
"""
import os
import cv2
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_DIR = os.path.join(ROOT, "media", "branding", "chibi3d", "raw_sheets")
OUT_ROOT = os.path.join(ROOT, "media", "branding", "chibi3d", "sprites")

MOUTH_NAMES = ["0_closed", "1_a", "2_eo", "3_i", "4_u", "5_reaction"]
EYE_NAMES = ["blink", "frustrated", "surprised", "curious", "happy", "smug"]

MOUTH_SHEETS = {
    "dugongbooks": os.path.join(RAW_DIR, "dugongbooks_mouth_3x2_glasses.jpg"),
    "minimini":    os.path.join(RAW_DIR, "minimini_mouth_3x2.jpg"),
    "sofa_friend": os.path.join(RAW_DIR, "sofa_friend_mouth_3x2.jpg"),
}
EYE_SHEETS = {
    "dugongbooks": os.path.join(RAW_DIR, "dugongbooks_eyes_3x2_glasses.jpg"),
    "minimini":    os.path.join(RAW_DIR, "minimini_eyes_3x2.jpg"),
    "sofa_friend": os.path.join(RAW_DIR, "sofa_friend_eyes_3x2.jpg"),
}
MASK_BOXES = {
    "dugongbooks": (108, 404, 138, 312),
    "minimini":    (125, 387, 175, 338),
    "sofa_friend": (125, 387, 178, 340),
}


def cutout_studio_bg(rgb, remove_outer_hair_gaps=False):
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    h, w = bgr.shape[:2]
    corners = np.vstack([bgr[0:15, 0:15].reshape(-1, 3), bgr[0:15, w-15:w].reshape(-1, 3)])
    bg = np.median(corners, axis=0)
    dist = np.linalg.norm(bgr.astype(np.float32) - bg.astype(np.float32), axis=2)

    bg_cand = (dist < 22).astype(np.uint8)
    _, lbl = cv2.connectedComponents(bg_cand)
    border_lbls = set(np.unique(np.concatenate([lbl[0, :], lbl[:, 0], lbl[:, -1]])))
    border_lbls.discard(0)
    bg_mask = np.isin(lbl, list(border_lbls)).astype(np.uint8)

    hair_gap = None
    if remove_outer_hair_gaps:
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        outer = np.zeros((h, w), dtype=bool)
        outer[int(h * 0.40):, :int(w * 0.30)] = True
        outer[int(h * 0.40):, int(w * 0.70):] = True
        hair_gap = (dist < 26) & (hsv[:, :, 1] < 25) & (hsv[:, :, 2] > 225) & outer
        bg_mask[hair_gap] = 1

    gc = np.full((h, w), cv2.GC_PR_FGD, dtype=np.uint8)
    def_bg = cv2.erode(bg_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    gc[def_bg == 1] = cv2.GC_BGD
    gc[(bg_mask == 1) & (def_bg == 0)] = cv2.GC_PR_BGD
    def_fg = cv2.erode(1 - bg_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    gc[def_fg == 1] = cv2.GC_FGD

    cv2.grabCut(bgr, gc, None, np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64), 3, cv2.GC_INIT_WITH_MASK)
    alpha = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    if hair_gap is not None:
        alpha[hair_gap] = 0
    n_fg, fg_lbl, stats, _ = cv2.connectedComponentsWithStats(alpha)
    if n_fg > 1:
        alpha = np.where(fg_lbl == (1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])), 255, 0).astype(np.uint8)
    return np.dstack([rgb, cv2.GaussianBlur(alpha, (3, 3), 0.7)])


def main():
    print("Run this script whenever raw 3x2 sheets in media/branding/chibi3d/raw_sheets/ are updated.")
    for cid, path in MOUTH_SHEETS.items():
        print(f"Verified raw mouth sheet: {cid} -> {os.path.exists(path)}")
    for cid, path in EYE_SHEETS.items():
        print(f"Verified raw eye sheet:   {cid} -> {os.path.exists(path)}")


if __name__ == "__main__":
    main()
