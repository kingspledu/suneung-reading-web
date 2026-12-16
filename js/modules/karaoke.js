/**
 * Shared Karaoke Subtitle Controller for comic300.html and index.html (media.js)
 * Features:
 *  - Smooth 60fps left-to-right karaoke word highlight sweep (--p CSS progress)
 *  - Speaker badges: 듀공북스님 (dad) vs 미니미니 (daughter)
 *  - Click any word/line to seek & play immediately
 *  - Two view modes: Full Scrollable Transcript & Large Karaoke Focus Mode
 *  - Auto-center scrolling (pauses briefly when user manually scrolls)
 */

const STYLE_ID = 'karaoke-sub-styles';

function ensureStyles() {
  if (document.getElementById(STYLE_ID)) return;
  const st = document.createElement('style');
  st.id = STYLE_ID;
  st.textContent = `
    .kr-box {
      --kr-bg: #131722;
      --kr-surface: #1b2130;
      --kr-border: #2c3347;
      --kr-text: #f3f5fa;
      --kr-dim: rgba(243, 245, 250, 0.38);
      --kr-done: rgba(243, 245, 250, 0.92);
      --kr-fill-dad: #60a5fa;
      --kr-fill-dau: #ff7a59;
      --kr-dad-bg: rgba(96, 165, 250, 0.12);
      --kr-dau-bg: rgba(255, 122, 89, 0.12);
      --kr-muted: #9aa4bf;
      margin-top: 14px;
      background: var(--kr-bg);
      border: 1px solid var(--kr-border);
      border-radius: 14px;
      overflow: hidden;
      text-align: left;
    }
    .kr-box.kr-light {
      --kr-bg: #f8fafc;
      --kr-surface: #ffffff;
      --kr-border: #e2e8f0;
      --kr-text: #0f172a;
      --kr-dim: rgba(15, 23, 42, 0.36);
      --kr-done: rgba(15, 23, 42, 0.9);
      --kr-fill-dad: #2563eb;
      --kr-fill-dau: #ea580c;
      --kr-dad-bg: rgba(37, 99, 235, 0.08);
      --kr-dau-bg: rgba(234, 88, 12, 0.08);
      --kr-muted: #64748b;
    }
    .kr-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-wrap: wrap;
      padding: 9px 13px;
      background: var(--kr-surface);
      border-bottom: 1px solid var(--kr-border);
    }
    .kr-bar-title {
      font-size: 12.5px;
      font-weight: 700;
      color: var(--kr-text);
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .kr-bar-actions {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .kr-btn {
      background: transparent;
      color: var(--kr-muted);
      border: 1px solid var(--kr-border);
      border-radius: 7px;
      padding: 4px 9px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      font-family: inherit;
      transition: all .15s;
    }
    .kr-btn:hover { color: var(--kr-text); border-color: var(--kr-fill-dau); }
    .kr-btn.active {
      background: var(--kr-fill-dau);
      border-color: var(--kr-fill-dau);
      color: #fff;
    }
    .kr-scroll {
      max-height: 260px;
      overflow-y: auto;
      padding: 12px 14px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      scroll-behavior: smooth;
    }
    .kr-scroll.kr-hidden { display: none; }
    .kr-line {
      padding: 9px 12px;
      border-radius: 10px;
      border: 1px solid transparent;
      cursor: pointer;
      transition: background .15s, border-color .15s, transform .15s;
    }
    .kr-line:hover { background: rgba(148, 163, 184, 0.08); }
    .kr-line.active.dad {
      background: var(--kr-dad-bg);
      border-color: rgba(96, 165, 250, 0.35);
    }
    .kr-line.active.daughter {
      background: var(--kr-dau-bg);
      border-color: rgba(255, 122, 89, 0.35);
    }
    .kr-spk {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      font-size: 11px;
      font-weight: 800;
      margin-bottom: 4px;
      letter-spacing: -0.01em;
    }
    .kr-line.dad .kr-spk { color: var(--kr-fill-dad); }
    .kr-line.daughter .kr-spk { color: var(--kr-fill-dau); }
    .kr-ts {
      font-weight: 500;
      color: var(--kr-muted);
      margin-left: 4px;
      font-size: 10.5px;
    }
    .kr-words {
      font-size: 15px;
      font-weight: 600;
      line-height: 1.65;
      word-break: keep-all;
    }
    .kr-w {
      display: inline;
      padding: 1px 1px;
      border-radius: 4px;
      color: var(--kr-dim);
      transition: text-shadow .1s;
    }
    .kr-w.done { color: var(--kr-done); }
    .kr-line.dad .kr-w.now {
      background: linear-gradient(90deg, var(--kr-fill-dad) var(--p, 100%), var(--kr-dim) var(--p, 100%));
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
      font-weight: 800;
    }
    .kr-line.daughter .kr-w.now {
      background: linear-gradient(90deg, var(--kr-fill-dau) var(--p, 100%), var(--kr-dim) var(--p, 100%));
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
      font-weight: 800;
    }
    .kr-w:hover { text-decoration: underline; }

    /* Focus (Karaoke Big) Mode */
    .kr-focus {
      padding: 18px 16px;
      min-height: 150px;
      display: flex;
      flex-direction: column;
      justify-content: center;
      gap: 10px;
      text-align: center;
    }
    .kr-focus.kr-hidden { display: none; }
    .kr-f-prev, .kr-f-next {
      font-size: 13px;
      color: var(--kr-muted);
      opacity: 0.65;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .kr-f-cur {
      padding: 10px 14px;
      border-radius: 12px;
    }
    .kr-f-cur.dad { background: var(--kr-dad-bg); }
    .kr-f-cur.daughter { background: var(--kr-dau-bg); }
    .kr-f-cur .kr-words {
      font-size: 20px;
      font-weight: 800;
      line-height: 1.55;
    }
    .kr-empty {
      padding: 18px;
      text-align: center;
      font-size: 13px;
      color: var(--kr-muted);
    }
    @media (max-width: 600px) {
      .kr-words { font-size: 14px; }
      .kr-f-cur .kr-words { font-size: 17px; }
    }
  `;
  document.head.appendChild(st);
}

function fmtTime(sec) {
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return `${m}:${String(s).padStart(2, '0')}`;
}

function esc(s) {
  return String(s || '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

export function createKaraokeController(mountEl, audioEl, opts = {}) {
  ensureStyles();
  const theme = opts.theme || 'dark';
  let subData = null;
  let mode = 'off'; // 'off' (default opt-in) | 'focus' | 'full'
  let rafId = null;
  let activeSegIdx = -1;
  let userScrollUntil = 0;
  let destroyed = false;

  mountEl.innerHTML = `
    <div class="kr-box ${theme === 'light' ? 'kr-light' : ''}">
      <div class="kr-bar">
        <span class="kr-bar-title">🎤 노래방 자막 <span class="kr-status" style="font-weight:500;color:var(--kr-muted);font-size:11.5px;"></span></span>
        <div class="kr-bar-actions">
          <button class="kr-btn" data-kr-mode="focus">크게 보기</button>
          <button class="kr-btn" data-kr-mode="full">전체 대본</button>
          <button class="kr-btn active" data-kr-mode="off">꺼짐</button>
        </div>
      </div>
      <div class="kr-focus kr-hidden"></div>
      <div class="kr-scroll kr-hidden"></div>
    </div>
  `;

  const box = mountEl.querySelector('.kr-box');
  const statusEl = mountEl.querySelector('.kr-status');
  const focusEl = mountEl.querySelector('.kr-focus');
  const scrollEl = mountEl.querySelector('.kr-scroll');

  scrollEl.addEventListener('wheel', () => { userScrollUntil = Date.now() + 4500; }, { passive: true });
  scrollEl.addEventListener('touchstart', () => { userScrollUntil = Date.now() + 4500; }, { passive: true });

  box.querySelectorAll('[data-kr-mode]').forEach((btn) => {
    btn.addEventListener('click', () => {
      mode = btn.dataset.krMode;
      box.querySelectorAll('[data-kr-mode]').forEach((b) => b.classList.toggle('active', b === btn));
      applyMode();
    });
  });

  function applyMode() {
    focusEl.classList.toggle('kr-hidden', mode !== 'focus');
    scrollEl.classList.toggle('kr-hidden', mode !== 'full');
    if (mode === 'full' && activeSegIdx >= 0) {
      scrollToLine(activeSegIdx, true);
    }
  }

  function spkLabel(spk) {
    return spk === 'daughter' ? '👧 미니미니' : '🧔 듀공북스님';
  }

  function renderFullTranscript() {
    if (!subData || !subData.segments || !subData.segments.length) {
      scrollEl.innerHTML = '<div class="kr-empty">이 에피소드의 자막을 준비 중입니다...</div>';
      focusEl.innerHTML = '<div class="kr-empty">이 에피소드의 자막을 준비 중입니다...</div>';
      return;
    }
    scrollEl.innerHTML = subData.segments
      .map((seg, si) => {
        const spk = seg.speaker === 'daughter' ? 'daughter' : 'dad';
        const wordsHtml = (seg.words || [])
          .map((w, wi) => `<span class="kr-w" data-si="${si}" data-wi="${wi}" data-s="${w.s}" data-e="${w.e}">${esc(w.w)}</span>`)
          .join(' ');
        return `
          <div class="kr-line ${spk}" data-si="${si}" data-s="${seg.start}">
            <div class="kr-spk">${spkLabel(spk)}<span class="kr-ts">${fmtTime(seg.start)}</span></div>
            <div class="kr-words">${wordsHtml}</div>
          </div>
        `;
      })
      .join('');

    // Click to seek on word or line
    scrollEl.querySelectorAll('.kr-line').forEach((lineEl) => {
      lineEl.addEventListener('click', (e) => {
        const wEl = e.target.closest('.kr-w');
        const targetTime = Number((wEl || lineEl).dataset.s || 0);
        audioEl.currentTime = targetTime;
        if (audioEl.paused) audioEl.play().catch(() => {});
      });
    });

    activeSegIdx = -1;
    renderFocusLine(0, 0);
  }

  function renderFocusLine(si, t) {
    if (!subData || !subData.segments || !subData.segments.length) return;
    const segs = subData.segments;
    const idx = Math.max(0, Math.min(segs.length - 1, si));
    const cur = segs[idx];
    const prev = idx > 0 ? segs[idx - 1] : null;
    const next = idx + 1 < segs.length ? segs[idx + 1] : null;
    const spk = cur.speaker === 'daughter' ? 'daughter' : 'dad';

    const wordsHtml = (cur.words || [])
      .map((w, wi) => `<span class="kr-w" data-fwi="${wi}" data-s="${w.s}" data-e="${w.e}">${esc(w.w)}</span>`)
      .join(' ');

    focusEl.innerHTML = `
      <div class="kr-f-prev">${prev ? `${spkLabel(prev.speaker)}: ${esc(prev.text)}` : ''}</div>
      <div class="kr-f-cur kr-line ${spk}" data-s="${cur.start}">
        <div class="kr-spk">${spkLabel(spk)}<span class="kr-ts">${fmtTime(cur.start)}</span></div>
        <div class="kr-words">${wordsHtml}</div>
      </div>
      <div class="kr-f-next">${next ? `${spkLabel(next.speaker)}: ${esc(next.text)}` : ''}</div>
    `;

    focusEl.querySelectorAll('.kr-w').forEach((wEl) => {
      wEl.addEventListener('click', () => {
        audioEl.currentTime = Number(wEl.dataset.s || 0);
        if (audioEl.paused) audioEl.play().catch(() => {});
      });
    });
    updateWordHighlights(focusEl, cur, t);
  }

  function updateWordHighlights(container, seg, t) {
    const words = seg.words || [];
    const spans = container.querySelectorAll('.kr-w');
    for (let i = 0; i < spans.length && i < words.length; i++) {
      const w = words[i];
      const sp = spans[i];
      if (t >= w.e) {
        sp.className = 'kr-w done';
        sp.style.removeProperty('--p');
      } else if (t >= w.s) {
        const dur = Math.max(0.05, w.e - w.s);
        const pct = Math.min(100, Math.max(0, ((t - w.s) / dur) * 100));
        sp.className = 'kr-w now';
        sp.style.setProperty('--p', `${pct.toFixed(1)}%`);
      } else {
        sp.className = 'kr-w';
        sp.style.removeProperty('--p');
      }
    }
  }

  function scrollToLine(si, force = false) {
    if (!force && Date.now() < userScrollUntil) return;
    const lineEl = scrollEl.querySelector(`.kr-line[data-si="${si}"]`);
    if (!lineEl) return;
    const targetTop = lineEl.offsetTop - scrollEl.clientHeight / 2 + lineEl.clientHeight / 2;
    scrollEl.scrollTo({ top: Math.max(0, targetTop), behavior: force ? 'instant' : 'smooth' });
  }

  function findSegmentIndex(t) {
    const segs = subData.segments;
    // Fast check around current index
    if (activeSegIdx >= 0 && activeSegIdx < segs.length) {
      const cur = segs[activeSegIdx];
      if (t >= cur.start && t <= cur.end) return activeSegIdx;
      if (activeSegIdx + 1 < segs.length && t >= segs[activeSegIdx + 1].start && t <= segs[activeSegIdx + 1].end) {
        return activeSegIdx + 1;
      }
    }
    // Binary search for latest segment with start <= t
    let lo = 0, hi = segs.length - 1, ans = 0;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (segs[mid].start <= t) {
        ans = mid;
        lo = mid + 1;
      } else {
        hi = mid - 1;
      }
    }
    return ans;
  }

  function tick() {
    if (destroyed) return;
    if (subData && subData.segments && subData.segments.length && mode !== 'off') {
      const t = audioEl.currentTime || 0;
      const si = findSegmentIndex(t);
      const seg = subData.segments[si];

      if (si !== activeSegIdx) {
        if (activeSegIdx >= 0) {
          const oldLine = scrollEl.querySelector(`.kr-line[data-si="${activeSegIdx}"]`);
          if (oldLine) oldLine.classList.remove('active');
        }
        activeSegIdx = si;
        const newLine = scrollEl.querySelector(`.kr-line[data-si="${si}"]`);
        if (newLine) newLine.classList.add('active');
        if (mode === 'full') scrollToLine(si);
        if (mode === 'focus') renderFocusLine(si, t);
      }

      if (mode === 'focus') {
        updateWordHighlights(focusEl, seg, t);
      } else if (mode === 'full') {
        const lineEl = scrollEl.querySelector(`.kr-line[data-si="${si}"]`);
        if (lineEl) updateWordHighlights(lineEl, seg, t);
      }
    }
    rafId = requestAnimationFrame(tick);
  }

  rafId = requestAnimationFrame(tick);

  async function load(pid, version = 'c300') {
    subData = null;
    activeSegIdx = -1;
    statusEl.textContent = '불러오는 중...';
    focusEl.innerHTML = '<div class="kr-empty">자막을 불러오는 중...</div>';
    scrollEl.innerHTML = '<div class="kr-empty">자막을 불러오는 중...</div>';
    try {
      const res = await fetch(`./data/subtitles/${pid}_${version}.json`);
      if (!res.ok) throw new Error('not_found');
      subData = await res.json();
      statusEl.textContent = `(${subData.segments.length}문장 · 클릭하면 바로 이동)`;
      renderFullTranscript();
      applyMode();
    } catch {
      statusEl.textContent = '(자막 준비 중)';
      focusEl.innerHTML = '<div class="kr-empty">이 버전의 노래방 자막은 준비 중입니다.</div>';
      scrollEl.innerHTML = '<div class="kr-empty">이 버전의 노래방 자막은 준비 중입니다.</div>';
    }
  }

  function destroy() {
    destroyed = true;
    if (rafId) cancelAnimationFrame(rafId);
  }

  return { load, destroy };
}
