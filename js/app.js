import { openMindmapModal } from './modules/mindmap.js';
import { openAnkiModal } from './modules/anki.js';
import { openKahootModal } from './modules/kahoot.js';
import { openVideoModal, openPodcastModal } from './modules/media.js';
import { openSlidesBlogModal } from './modules/slides.js';

const TYPE_LABELS = {
  text: '원문',
  guide: '사용설명서',
  vocab: '어휘',
  reading_point: '독해포인트',
  topic: '주제',
  core_concept: '핵심개념',
  question_basis: '문항근거',
  bg: '배경지식',
};

const state = {
  indexData: null,
  allPassagesMeta: [],
  passage: null,
  globalMasked: false,
  toggledItems: new Set(),
};

const els = {
  passageSelect: document.getElementById('passageSelect'),
  toggleAllAnswersBtn: document.getElementById('toggleAllAnswersBtn'),
  docContainer: document.getElementById('docContainer'),
  studioOverlay: document.getElementById('studioOverlay'),
};

function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function highlightVocabOnly(text, vocabList) {
  if (!vocabList || !vocabList.length) return escapeHtml(text);
  const tokens = [];
  let working = String(text);

  for (const v of vocabList) {
    const target = v.surface || v.word;
    if (!target) continue;
    const idx = working.indexOf(target);
    if (idx !== -1) {
      const key = `\uE000${tokens.length}\uE001`;
      const span = `<span class="vocab-underline" title="${escapeHtml(v.word)}(${escapeHtml(v.hanja)}): ${escapeHtml(v.meaning)}">${escapeHtml(target)}</span>`;
      tokens.push(span);
      working = working.slice(0, idx) + key + working.slice(idx + target.length);
    }
  }

  let escaped = escapeHtml(working);
  tokens.forEach((chunk, i) => {
    escaped = escaped.replace(`\uE000${i}\uE001`, chunk);
  });
  return escaped;
}

function isMasked(itemId) {
  return state.toggledItems.has(itemId) ? !state.globalMasked : state.globalMasked;
}

function openStudio(renderFn) {
  els.studioOverlay.classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  renderFn();
}

function closeStudio() {
  els.studioOverlay.classList.add('hidden');
  els.studioOverlay.innerHTML = '';
  document.body.style.overflow = '';
}

async function init() {
  const res = await fetch('data/index.json', { cache: 'no-store' });
  state.indexData = await res.json();
  state.allPassagesMeta = state.indexData.units.flatMap((u) => u.items);
  populateSelect();
  bindTopbarEvents();

  const firstFile = state.allPassagesMeta[0]?.file;
  if (firstFile) {
    await loadPassage(firstFile);
  }
}

function populateSelect() {
  const html = state.indexData.units
    .map(
      (unit) => `
      <optgroup label="${escapeHtml(unit.part)} · ${escapeHtml(unit.chapter)}">
        ${unit.items
          .map(
            (item) =>
              `<option value="${item.file}">[${escapeHtml(item.code)}] ${escapeHtml(item.title)} (독서 ${escapeHtml(item.textbookPages)})</option>`
          )
          .join('')}
      </optgroup>`
    )
    .join('');
  els.passageSelect.innerHTML = html;
}

async function loadPassage(filePath, autoOpenTool = null) {
  const res = await fetch(filePath, { cache: 'no-store' });
  state.passage = await res.json();
  state.toggledItems.clear();
  els.passageSelect.value = filePath;
  renderPage();
  window.scrollTo({ top: 0, behavior: 'instant' });

  if (autoOpenTool === 'video') {
    openStudio(() =>
      openVideoModal(state.passage, state.allPassagesMeta, els.studioOverlay, closeStudio, loadPassage)
    );
  } else if (autoOpenTool === 'podcast') {
    openStudio(() =>
      openPodcastModal(state.passage, state.allPassagesMeta, els.studioOverlay, closeStudio, loadPassage)
    );
  }
}

function renderQARow(item, qid) {
  const masked = isMasked(qid);
  return `
    <div class="qa-row">
      <div class="qa-q-line">
        <div class="qa-q-left">
          <span class="type-tag type-${item.type}">${TYPE_LABELS[item.type] || item.type}</span>
          <span class="qa-q-text">Q. ${escapeHtml(item.q)}</span>
        </div>
        <span class="qa-source">${escapeHtml(item.source)}</span>
      </div>
      <button class="qa-a-line ${masked ? 'masked' : ''}" data-item-id="${qid}">
        ${
          masked
            ? '정답 보기 (클릭)'
            : `<span class="qa-a-prefix">A.</span>${escapeHtml(item.a)}`
        }
      </button>
    </div>
  `;
}

function renderPage() {
  const p = state.passage;
  if (!p) return;

  // 1. Header + Compact 1-Row Studio Launcher Bar + Overview
  const headerHtml = `
    <section class="doc-header-card">
      <div class="doc-part">${escapeHtml(p.part)} · ${escapeHtml(p.code)}</div>
      <h1 class="doc-title">${escapeHtml(p.title)}</h1>
      <div class="ref-row">
        <span class="ref-chip">📘 ${escapeHtml(p.textbookRef)}</span>
        <span class="ref-chip">📙 ${escapeHtml(p.guideRef)}</span>
        <span class="ref-chip">📗 ${escapeHtml(p.answerRef)}</span>
      </div>

      <div class="studio-launcher no-print">
        <button class="launcher-btn pod" id="launchPodcastBtn">🎧 팟캐스트 (듀공북스님×미니미니)</button>
        <button class="launcher-btn vid" id="launchVideoBtn">🎬 유튜브 영상 (개념·QnA)</button>
        <button class="launcher-btn mm" id="launchMindmapBtn">🗺️ 프레지 마인드맵</button>
        <button class="launcher-btn sl" id="launchSlidesBtn">📑 슬라이드 · 웹툰 (블로그)</button>
        <button class="launcher-btn anki" id="launchAnkiBtn">🃏 Anki 플래시카드</button>
        <button class="launcher-btn kh" id="launchKahootBtn">🎮 카훗 퀴즈</button>
      </div>

      <div class="overview-grid">
        <div class="overview-box">
          <h3>📌 주제 및 지문 해제</h3>
          <p><strong>주제:</strong> ${escapeHtml(p.overview.topic)}</p>
          <p style="margin-top:6px;">${escapeHtml(p.overview.summary)}</p>
        </div>
        <div class="overview-box">
          <h3>🧩 문단 구성</h3>
          <ul class="struct-list">
            ${p.overview.structure.map((s) => `<li>• ${escapeHtml(s)}</li>`).join('')}
          </ul>
        </div>
      </div>
    </section>
  `;

  // 2. Interleaved Paragraph -> Sentence -> Vocab + Q&A
  const sentencesHtml = `
    <section class="doc-section" id="sec-sentences">
      <div class="section-heading">
        <h2>📖 본문 문장별 정독 Q&amp;A</h2>
        <span class="section-sub">원문 문장 바로 아래에서 어휘(한자 어원)·사용설명서·독해포인트·핵심개념·문항근거를 한눈에 확인</span>
      </div>
      ${p.paragraphs
        .map(
          (para) => `
        <div class="para-section">
          <div class="para-header">
            <span class="para-badge">${para.pIndex}문단</span>
            <span class="para-summary-text">▶ ${escapeHtml(para.summary)} <span style="font-weight:500;color:#64748b;">(${escapeHtml(para.summarySource)})</span></span>
          </div>
          ${para.sentences
            .map(
              (s, sIdx) => `
              <article class="sent-block">
                <div class="sent-original">
                  <span class="sent-no">${para.pIndex}-${sIdx + 1}</span>
                  <div class="sent-text">${highlightVocabOnly(s.text, s.vocab)}</div>
                </div>
                ${
                  s.vocab && s.vocab.length
                    ? `<div class="vocab-strip">
                        ${s.vocab
                          .map(
                            (v) =>
                              `<div><span class="vocab-row-word">🏷️ ${escapeHtml(v.word)}</span><span class="vocab-row-hanja">(${escapeHtml(v.hanja)})</span>${v.hanjaOrigin ? `<span class="hanja-origin-badge">${escapeHtml(v.hanjaOrigin)}</span>` : ''} ${escapeHtml(v.meaning)}</div>`
                          )
                          .join('')}
                      </div>`
                    : ''
                }
                <div class="qa-rows">
                  ${s.qa.map((qa, qIdx) => renderQARow(qa, `s_${s.id}_${qIdx}`)).join('')}
                </div>
              </article>`
            )
            .join('')}
        </div>`
        )
        .join('')}

      ${
        p.reportDeepQA && p.reportDeepQA.length
          ? `<div class="para-section">
              <div class="para-header">
                <span class="para-badge" style="background:#6d28d9;">보고서 심화 Q&amp;A</span>
                <span class="para-summary-text">노트북LM 보고서 기반 심화 논리 · 오답 함정 점검</span>
              </div>
              <div class="sent-block">
                <div class="qa-rows">
                  ${p.reportDeepQA.map((qa, idx) => renderQARow(qa, `rep_${idx}`)).join('')}
                </div>
              </div>
            </div>`
          : ''
      }
    </section>
  `;

  // 3. Worksheet 1: Background Knowledge
  const bg = p.backgroundWorksheet;
  const bgHtml = bg
    ? `
    <section class="doc-section" id="sec-background">
      <div class="section-heading">
        <div>
          <h2>🧠 [별도 워크시트 ①] 배경지식 더 알아보기</h2>
          <span class="section-sub">${escapeHtml(bg.sourceRef)}</span>
        </div>
        <button class="print-ws-btn no-print" id="printBgBtn">이 워크시트만 인쇄</button>
      </div>
      <div class="worksheet-card">
        <div class="ws-title">${escapeHtml(bg.title)}</div>
        <div class="ws-passage">
          ${bg.sentences.map((s) => highlightVocabOnly(s.text, bg.extraVocab)).join(' ')}
        </div>
        <div class="ws-subhead">🏷️ 배경지식 추가 어휘 정리 (한자 어원 포함)</div>
        <div class="vocab-strip">
          ${bg.extraVocab
            .map(
              (v) =>
                `<div><span class="vocab-row-word">${escapeHtml(v.word)}</span><span class="vocab-row-hanja">(${escapeHtml(v.hanja)})</span>${v.hanjaOrigin ? `<span class="hanja-origin-badge">${escapeHtml(v.hanjaOrigin)}</span>` : ''} ${escapeHtml(v.meaning)}</div>`
            )
            .join('')}
        </div>
        <div class="ws-subhead">💬 배경지식 최소 단위 Q&amp;A (${bg.qa.length}문항)</div>
        <div class="qa-rows">
          ${bg.qa.map((qa, idx) => renderQARow(qa, `bg_${idx}`)).join('')}
        </div>
      </div>
    </section>`
    : '';

  // 4. Worksheet 2: Structure Map
  const sw = p.structureWorksheet;
  const swHtml = sw
    ? `
    <section class="doc-section" id="sec-structure">
      <div class="section-heading">
        <div>
          <h2>🗂️ [별도 워크시트 ②] 선생님의 만점 구조도</h2>
          <span class="section-sub">${escapeHtml(sw.sourceRef)}</span>
        </div>
        <button class="print-ws-btn no-print" id="printStructBtn">이 워크시트만 인쇄</button>
      </div>
      <div class="worksheet-card">
        ${sw.points
          .map(
            (pt) => `
          <div class="struct-point-wrap">
            <div class="struct-point-bar">
              <div class="struct-point-name">포인트 ${pt.pointNo}. ${escapeHtml(pt.title)}</div>
              <span class="qref-pill">${escapeHtml(pt.questionRef)}</span>
            </div>
            <table class="struct-table">
              <tbody>
                ${pt.rows
                  .map((row) => {
                    const bid = `blank_${row.blankId}`;
                    const masked = isMasked(bid);
                    const chip = `<button class="blank-chip ${masked ? 'masked' : ''}" data-item-id="${bid}">${masked ? '빈칸 확인' : escapeHtml(row.answer)}</button>`;
                    const hasInline = /\[[①②③④⑤⑥⑦⑧⑨⑩]\]/.test(row.description);
                    const desc = escapeHtml(row.description).replace(/\[[①②③④⑤⑥⑦⑧⑨⑩]\]/, chip);
                    return `
                      <tr>
                        <th>${escapeHtml(row.label)} ${!hasInline ? chip : ''}</th>
                        <td>${desc}</td>
                      </tr>`;
                  })
                  .join('')}
              </tbody>
            </table>
          </div>`
          )
          .join('')}
        <div class="ws-subhead">💬 만점 구조도 최소 단위 Q&amp;A (${sw.qa.length}문항)</div>
        <div class="qa-rows">
          ${sw.qa
            .map((qa, idx) => renderQARow({ ...qa, type: 'core_concept' }, `sw_${idx}`))
            .join('')}
        </div>
      </div>
    </section>`
    : '';

  // 5. Questions & Explanations
  const qs = p.questionsSection || [];
  const qHtml = qs.length
    ? `
    <section class="doc-section" id="sec-questions">
      <div class="section-heading">
        <h2>✅ 문항 및 선지 해설</h2>
        <span class="section-sub">${escapeHtml(p.answerRef)}</span>
      </div>
      ${qs
        .map(
          (q) => `
        <div class="q-item">
          <div class="q-item-head">문항 ${escapeHtml(q.no)} <span class="qa-source">[${escapeHtml(q.code)}]</span> — ${escapeHtml(q.prompt)}</div>
          <div class="q-ans-badge">정답: ${escapeHtml(q.answer)}</div>
          <p class="q-exp-text">${escapeHtml(q.explanation)}</p>
          ${
            q.choices
              ? `<ul class="q-choice-list">${q.choices.map((c) => `<li>${escapeHtml(c)}</li>`).join('')}</ul>`
              : ''
          }
        </div>`
        )
        .join('')}
    </section>`
    : '';

  els.docContainer.innerHTML = headerHtml + sentencesHtml + bgHtml + swHtml + qHtml;

  // Bind studio launcher buttons
  document.getElementById('launchPodcastBtn')?.addEventListener('click', () =>
    openStudio(() =>
      openPodcastModal(state.passage, state.allPassagesMeta, els.studioOverlay, closeStudio, loadPassage)
    )
  );
  document.getElementById('launchVideoBtn')?.addEventListener('click', () =>
    openStudio(() =>
      openVideoModal(state.passage, state.allPassagesMeta, els.studioOverlay, closeStudio, loadPassage)
    )
  );
  document.getElementById('launchMindmapBtn')?.addEventListener('click', () =>
    openStudio(() => openMindmapModal(state.passage, els.studioOverlay, closeStudio))
  );
  document.getElementById('launchSlidesBtn')?.addEventListener('click', () =>
    openStudio(() => openSlidesBlogModal(state.passage, els.studioOverlay, closeStudio))
  );
  document.getElementById('launchAnkiBtn')?.addEventListener('click', () =>
    openStudio(() => openAnkiModal(state.passage, els.studioOverlay, closeStudio))
  );
  document.getElementById('launchKahootBtn')?.addEventListener('click', () =>
    openStudio(() => openKahootModal(state.passage, els.studioOverlay, closeStudio))
  );

  // Bind individual answer / blank toggles
  els.docContainer.querySelectorAll('[data-item-id]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.itemId;
      if (state.toggledItems.has(id)) state.toggledItems.delete(id);
      else state.toggledItems.add(id);
      const scrollY = window.scrollY;
      renderPage();
      window.scrollTo({ top: scrollY, behavior: 'instant' });
    });
  });

  document.getElementById('printBgBtn')?.addEventListener('click', () => printOnly('print-only-bg'));
  document.getElementById('printStructBtn')?.addEventListener('click', () => printOnly('print-only-struct'));
}

function printOnly(className) {
  document.body.classList.add(className);
  window.print();
  setTimeout(() => document.body.classList.remove(className), 300);
}

function bindTopbarEvents() {
  els.passageSelect.addEventListener('change', (e) => {
    loadPassage(e.target.value);
  });

  document.querySelectorAll('.seg-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      document.body.className = btn.dataset.font;
    });
  });

  els.toggleAllAnswersBtn.addEventListener('click', () => {
    state.globalMasked = !state.globalMasked;
    state.toggledItems.clear();
    els.toggleAllAnswersBtn.textContent = state.globalMasked ? '정답 모두 보이기' : '정답 모두 가리기';
    els.toggleAllAnswersBtn.classList.toggle('hidden-mode', state.globalMasked);
    const scrollY = window.scrollY;
    renderPage();
    window.scrollTo({ top: scrollY, behavior: 'instant' });
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !els.studioOverlay.classList.contains('hidden')) {
      closeStudio();
    }
  });
}

init();
