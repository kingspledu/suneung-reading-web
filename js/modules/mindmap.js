function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function maskFirstCharOnly(word) {
  // Keep first char of each space-separated token, mask rest with □
  return word
    .split(' ')
    .map((tok) => {
      if (tok.length <= 1) return tok;
      return tok[0] + '□'.repeat(tok.length - 1);
    })
    .join(' ');
}

function renderLabelWithHints(label, keywords, hintMode, revealedSet, nodeId) {
  if (!hintMode || !keywords || !keywords.length) return escapeHtml(label);
  let working = String(label);
  const tokens = [];
  keywords.forEach((kw, idx) => {
    const pos = working.indexOf(kw);
    if (pos !== -1) {
      const kid = `${nodeId}_kw_${idx}`;
      const isRev = revealedSet.has(kid);
      const key = `\uE000${tokens.length}\uE001`;
      const chip = `<button class="mm-kw-chip ${isRev ? 'revealed' : ''}" data-mm-kw="${kid}" title="클릭해서 정답 공개">${escapeHtml(isRev ? kw : maskFirstCharOnly(kw))}</button>`;
      tokens.push(chip);
      working = working.slice(0, pos) + key + working.slice(pos + kw.length);
    }
  });
  let escaped = escapeHtml(working);
  tokens.forEach((chunk, i) => {
    escaped = escaped.replace(`\uE000${i}\uE001`, chunk);
  });
  return escaped;
}

export function openMindmapModal(passage, mountEl, onClose) {
  const tree = passage.mindmap;
  if (!tree) return;

  // Flatten branches in sequential presentation order
  const orderedIds = [];
  (tree.children || []).forEach((b) => {
    orderedIds.push(b.id);
    (b.children || []).forEach((c) => orderedIds.push(c.id));
  });

  const mmState = {
    step: orderedIds.length, // default: all open, or can step from 0
    hintMode: false,
    revealedKws: new Set(),
    scale: 1,
    tx: 0,
    ty: 0,
    dragging: false,
    startX: 0,
    startY: 0,
  };

  function getVisibleSet() {
    return new Set(['root', ...orderedIds.slice(0, mmState.step)]);
  }

  function render() {
    const visible = getVisibleSet();
    mountEl.innerHTML = `
      <div class="studio-modal">
        <div class="studio-modal-bar">
          <div class="studio-bar-left">
            <span class="studio-badge">🗺️ 프레지(Prezi) 마인드맵</span>
            <strong>${escapeHtml(passage.title)}</strong>
          </div>
          <div class="studio-bar-controls">
            <button class="sm-btn" id="mmResetStepBtn">처음으로(닫기)</button>
            <button class="sm-btn" id="mmPrevStepBtn" ${mmState.step <= 0 ? 'disabled' : ''}>◀ 순차 접기</button>
            <button class="sm-btn primary" id="mmNextStepBtn" ${mmState.step >= orderedIds.length ? 'disabled' : ''}>순차 펼치기 ▶ (${mmState.step}/${orderedIds.length})</button>
            <button class="sm-btn" id="mmShowAllStepBtn">전체 펼치기</button>
            <button class="sm-btn ${mmState.hintMode ? 'active-warn' : ''}" id="mmHintBtn">
              ${mmState.hintMode ? '🔤 앞글자 힌트 ON' : '🔤 앞글자 힌트 OFF'}
            </button>
            <button class="sm-btn" id="mmZoomOut">－</button>
            <button class="sm-btn" id="mmZoomReset">${Math.round(mmState.scale * 100)}%</button>
            <button class="sm-btn" id="mmZoomIn">＋</button>
            <button class="sm-close-btn" id="mmCloseBtn">✕ 닫기</button>
          </div>
        </div>
        <div class="mm-viewport" id="mmViewport">
          <div class="mm-canvas" id="mmCanvas" style="transform: translate(${mmState.tx}px, ${mmState.ty}px) scale(${mmState.scale});">
            <div class="mm-tree-root">
              <div class="mm-node mm-root-node" data-zoom-node="root">
                ${renderLabelWithHints(tree.label, tree.keywords, mmState.hintMode, mmState.revealedKws, 'root')}
              </div>
              <div class="mm-branches">
                ${(tree.children || [])
                  .filter((b) => visible.has(b.id))
                  .map(
                    (branch, bIdx) => `
                  <div class="mm-branch-col color-${bIdx % 4}">
                    <div class="mm-node mm-branch-node" data-zoom-node="${branch.id}">
                      <span class="mm-branch-idx">${bIdx + 1}</span>
                      ${renderLabelWithHints(branch.label, branch.keywords, mmState.hintMode, mmState.revealedKws, branch.id)}
                    </div>
                    <div class="mm-leaves">
                      ${(branch.children || [])
                        .filter((c) => visible.has(c.id))
                        .map(
                          (leaf) => `
                        <div class="mm-node mm-leaf-node" data-zoom-node="${leaf.id}">
                          ${renderLabelWithHints(leaf.label, leaf.keywords, mmState.hintMode, mmState.revealedKws, leaf.id)}
                        </div>`
                        )
                        .join('')}
                    </div>
                  </div>`
                  )
                  .join('')}
              </div>
            </div>
          </div>
          <div class="mm-help-pill">드래그: 이동 · 마우스 휠: 확대/축소 · 노드 더블클릭: 프레지 줌-인</div>
        </div>
      </div>
    `;

    bindEvents();
  }

  function applyTransform() {
    const canvas = document.getElementById('mmCanvas');
    const zoomReset = document.getElementById('mmZoomReset');
    if (canvas) {
      canvas.style.transform = `translate(${mmState.tx}px, ${mmState.ty}px) scale(${mmState.scale})`;
    }
    if (zoomReset) zoomReset.textContent = `${Math.round(mmState.scale * 100)}%`;
  }

  function bindEvents() {
    document.getElementById('mmCloseBtn')?.addEventListener('click', onClose);
    document.getElementById('mmResetStepBtn')?.addEventListener('click', () => { mmState.step = 0; render(); });
    document.getElementById('mmPrevStepBtn')?.addEventListener('click', () => { if (mmState.step > 0) { mmState.step--; render(); } });
    document.getElementById('mmNextStepBtn')?.addEventListener('click', () => { if (mmState.step < orderedIds.length) { mmState.step++; render(); } });
    document.getElementById('mmShowAllStepBtn')?.addEventListener('click', () => { mmState.step = orderedIds.length; render(); });
    document.getElementById('mmHintBtn')?.addEventListener('click', () => {
      mmState.hintMode = !mmState.hintMode;
      mmState.revealedKws.clear();
      render();
    });
    document.getElementById('mmZoomIn')?.addEventListener('click', () => { mmState.scale = Math.min(2.2, +(mmState.scale + 0.15).toFixed(2)); applyTransform(); });
    document.getElementById('mmZoomOut')?.addEventListener('click', () => { mmState.scale = Math.max(0.5, +(mmState.scale - 0.15).toFixed(2)); applyTransform(); });
    document.getElementById('mmZoomReset')?.addEventListener('click', () => { mmState.scale = 1; mmState.tx = 0; mmState.ty = 0; applyTransform(); });

    mountEl.querySelectorAll('[data-mm-kw]').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const kid = btn.dataset.mmKw;
        if (mmState.revealedKws.has(kid)) mmState.revealedKws.delete(kid);
        else mmState.revealedKws.add(kid);
        render();
      });
    });

    // Prezi-style double-click zoom into a node
    mountEl.querySelectorAll('[data-zoom-node]').forEach((nodeEl) => {
      nodeEl.addEventListener('dblclick', (e) => {
        e.stopPropagation();
        const vp = document.getElementById('mmViewport');
        if (!vp) return;
        const vpRect = vp.getBoundingClientRect();
        const nRect = nodeEl.getBoundingClientRect();
        const dx = (vpRect.left + vpRect.width / 2) - (nRect.left + nRect.width / 2);
        const dy = (vpRect.top + vpRect.height / 2) - (nRect.top + nRect.height / 2);
        mmState.tx += dx;
        mmState.ty += dy;
        mmState.scale = Math.min(1.65, mmState.scale < 1.35 ? 1.45 : 1);
        applyTransform();
      });
    });

    // Pan & wheel zoom
    const vp = document.getElementById('mmViewport');
    if (vp) {
      vp.addEventListener('wheel', (e) => {
        e.preventDefault();
        const delta = e.deltaY < 0 ? 0.1 : -0.1;
        mmState.scale = Math.max(0.5, Math.min(2.2, +(mmState.scale + delta).toFixed(2)));
        applyTransform();
      }, { passive: false });

      vp.addEventListener('mousedown', (e) => {
        if (e.target.closest('button')) return;
        mmState.dragging = true;
        mmState.startX = e.clientX - mmState.tx;
        mmState.startY = e.clientY - mmState.ty;
        vp.style.cursor = 'grabbing';
      });
      const onMove = (e) => {
        if (!mmState.dragging) return;
        mmState.tx = e.clientX - mmState.startX;
        mmState.ty = e.clientY - mmState.startY;
        applyTransform();
      };
      const onUp = () => {
        mmState.dragging = false;
        if (vp) vp.style.cursor = 'grab';
      };
      window.addEventListener('mousemove', onMove);
      window.addEventListener('mouseup', onUp);
    }
  }

  render();
}
