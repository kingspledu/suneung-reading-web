const CHOSEONG = [
  'ㄱ', 'ㄲ', 'ㄴ', 'ㄷ', 'ㄸ', 'ㄹ', 'ㅁ', 'ㅂ', 'ㅃ',
  'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅉ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ',
];

function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function toChoseongHint(rawText) {
  // Remove parenthetical Hanja like (防止) so hint does not spoil the answer
  const cleaned = String(rawText || '').replace(/\([^)]*[\u4E00-\u9FFF][^)]*\)/g, '').trim();
  let out = '';
  for (const ch of cleaned) {
    const code = ch.charCodeAt(0);
    if (code >= 0xac00 && code <= 0xd7a3) {
      out += CHOSEONG[Math.floor((code - 0xac00) / 588)];
    } else if (/[A-Za-z0-9]/.test(ch)) {
      out += '□';
    } else {
      out += ch;
    }
  }
  return out.replace(/\s+/g, ' ').trim();
}

function maskWordInContext(context, word) {
  if (!context || !word) return context || '';
  const base = word.replace(/하다$/, '');
  if (!base) return context;
  return context.replaceAll(base, '____');
}

function buildAnkiDeck(passage) {
  const cards = [];
  passage.paragraphs.forEach((p) => {
    p.sentences.forEach((s) => {
      (s.vocab || []).forEach((v) => {
        cards.push({
          id: `${passage.id}_v_${v.word}`,
          tag: '본문 필수 어휘',
          word: v.word,
          front: `${v.word} (${v.hanja})`,
          context: s.text,
          back: v.meaning,
          extra: v.hanjaOrigin ? `한자 어원: ${v.hanjaOrigin}` : '',
        });
      });
      (s.qa || [])
        .filter((q) => q.type === 'core_concept' || q.type === 'topic')
        .forEach((q, idx) => {
          cards.push({
            id: `${passage.id}_c_${s.id}_${idx}`,
            tag: q.type === 'topic' ? '지문 주제' : '핵심 개념',
            word: '',
            front: q.q,
            context: q.source,
            back: q.a,
            extra: '',
          });
        });
    });
  });

  const bg = passage.backgroundWorksheet;
  if (bg && bg.extraVocab) {
    bg.extraVocab.forEach((v) => {
      cards.push({
        id: `${passage.id}_bgv_${v.word}`,
        tag: '배경지식 추가 어휘',
        word: v.word,
        front: `${v.word} (${v.hanja})`,
        context: `배경지식: ${bg.title}`,
        back: v.meaning,
        extra: v.hanjaOrigin ? `한자 어원: ${v.hanjaOrigin}` : '',
      });
    });
  }
  return cards;
}

export function openAnkiModal(passage, mountEl, onClose) {
  const storageKey = `anki_progress_${passage.id}`;
  const saved = JSON.parse(localStorage.getItem(storageKey) || '{}');
  const allCards = buildAnkiDeck(passage);

  // directionMode: 'normal' (앞->뒤) | 'reverse' (뒤->앞) | 'mixed' (혼합)
  let directionMode = 'normal';
  let autoHint = false;
  let cardHintShown = false;
  let queue = buildQueue();
  let currentIdx = 0;
  let flipped = false;
  let doneCount = 0;

  function buildQueue() {
    return allCards.map((c, idx) => ({
      ...c,
      isReversed: directionMode === 'reverse' ? true : directionMode === 'mixed' ? idx % 2 === 1 : false,
    }));
  }

  function resetSession() {
    queue = buildQueue();
    currentIdx = 0;
    doneCount = 0;
    flipped = false;
    cardHintShown = false;
    render();
  }

  function saveStatus(cardId, rating) {
    saved[cardId] = { rating, ts: Date.now() };
    localStorage.setItem(storageKey, JSON.stringify(saved));
  }

  function render() {
    const card = queue[currentIdx];
    const masteredCount = Object.values(saved).filter((x) => x.rating === 'good' || x.rating === 'easy').length;

    const modeControls = `
      <div class="anki-mode-group">
        <button class="sm-btn ${directionMode === 'normal' ? 'primary' : ''}" data-anki-dir="normal">앞→뒤</button>
        <button class="sm-btn ${directionMode === 'reverse' ? 'primary' : ''}" data-anki-dir="reverse">뒤→앞</button>
        <button class="sm-btn ${directionMode === 'mixed' ? 'primary' : ''}" data-anki-dir="mixed">🔀 혼합</button>
      </div>
      <button class="sm-btn ${autoHint ? 'active-warn' : ''}" id="ankiAutoHintBtn">
        ${autoHint ? '💡 초성 힌트 ON' : '💡 초성 힌트 OFF'}
      </button>
    `;

    if (!card) {
      mountEl.innerHTML = `
        <div class="studio-modal">
          <div class="studio-modal-bar">
            <div class="studio-bar-left">
              <span class="studio-badge">🃏 Anki 플래시카드</span>
              <strong>${escapeHtml(passage.title)}</strong>
            </div>
            <div class="studio-bar-controls">
              ${modeControls}
              <button class="sm-close-btn" id="ankiCloseBtn">✕ 닫기</button>
            </div>
          </div>
          <div class="studio-center-body">
            <div class="anki-done-box">
              <div style="font-size:44px;margin-bottom:10px;">🎉</div>
              <h3>이번 세션의 모든 카드를 학습했습니다!</h3>
              <p>총 ${allCards.length}장 중 ${masteredCount}장 숙달 완료</p>
              <button class="sm-btn primary" id="ankiRestartBtn" style="margin-top:16px;padding:10px 20px;">처음부터 다시 복습</button>
            </div>
          </div>
        </div>
      `;
      bindCommonBarEvents();
      document.getElementById('ankiRestartBtn')?.addEventListener('click', resetSession);
      return;
    }

    const promptText = card.isReversed ? card.back : card.front;
    const answerText = card.isReversed ? card.front : card.back;
    const contextText = card.isReversed ? maskWordInContext(card.context, card.word) : card.context;
    const hintText = toChoseongHint(answerText);
    const showHintNow = !flipped && (autoHint || cardHintShown);

    mountEl.innerHTML = `
      <div class="studio-modal">
        <div class="studio-modal-bar">
          <div class="studio-bar-left">
            <span class="studio-badge">🃏 Anki 간격 반복 학습</span>
            <strong>${escapeHtml(passage.title)}</strong>
          </div>
          <div class="studio-bar-controls">
            ${modeControls}
            <span class="studio-stat">진행 ${doneCount + 1}/${queue.length} · 숙달 ${masteredCount}/${allCards.length}</span>
            <button class="sm-close-btn" id="ankiCloseBtn">✕ 닫기</button>
          </div>
        </div>
        <div class="studio-center-body">
          <div class="anki-card ${flipped ? 'flipped' : ''}" id="ankiCardBox">
            <div class="anki-tag-row">
              <span class="anki-tag">${escapeHtml(card.tag)}</span>
              <span class="anki-dir-pill ${card.isReversed ? 'rev' : ''}">
                ${card.isReversed ? '🔄 반대 출제 (답 → 문제)' : '▶ 기본 출제 (문제 → 답)'}
              </span>
            </div>
            <div class="anki-front">${escapeHtml(promptText)}</div>
            <div class="anki-context">${escapeHtml(contextText)}</div>

            ${
              showHintNow
                ? `<div class="anki-hint-box">💡 초성 힌트: <strong>${escapeHtml(hintText)}</strong></div>`
                : ''
            }

            ${
              flipped
                ? `<div class="anki-divider"></div>
                   <div class="anki-back">${escapeHtml(answerText)}</div>
                   ${card.extra ? `<div class="anki-extra">${escapeHtml(card.extra)}</div>` : ''}`
                : `<div class="anki-action-row">
                     ${
                       !showHintNow
                         ? `<button class="anki-hint-btn" id="ankiPeekHintBtn">💡 초성 힌트 보기</button>`
                         : ''
                     }
                     <button class="anki-flip-btn" id="ankiFlipBtn">정답 뒤집기 (클릭)</button>
                   </div>`
            }
          </div>
          ${
            flipped
              ? `<div class="anki-rating-bar">
                  <button class="anki-rate again" data-rate="again">다시<br/><span>즉시 재출제</span></button>
                  <button class="anki-rate hard" data-rate="hard">어려움<br/><span>뒤에 다시</span></button>
                  <button class="anki-rate good" data-rate="good">보통<br/><span>숙달 완료</span></button>
                  <button class="anki-rate easy" data-rate="easy">쉬움<br/><span>완벽 암기</span></button>
                </div>`
              : ''
          }
        </div>
      </div>
    `;

    bindCommonBarEvents();

    document.getElementById('ankiPeekHintBtn')?.addEventListener('click', () => {
      cardHintShown = true;
      render();
    });

    document.getElementById('ankiFlipBtn')?.addEventListener('click', () => {
      flipped = true;
      render();
    });

    mountEl.querySelectorAll('.anki-rate').forEach((btn) => {
      btn.addEventListener('click', () => {
        const rate = btn.dataset.rate;
        saveStatus(card.id, rate);
        if (rate === 'again') {
          queue.splice(Math.min(currentIdx + 2, queue.length), 0, card);
        } else if (rate === 'hard') {
          queue.push(card);
        }
        currentIdx++;
        doneCount++;
        flipped = false;
        cardHintShown = false;
        render();
      });
    });
  }

  function bindCommonBarEvents() {
    document.getElementById('ankiCloseBtn')?.addEventListener('click', onClose);
    mountEl.querySelectorAll('[data-anki-dir]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const nextDir = btn.dataset.ankiDir;
        if (nextDir !== directionMode) {
          directionMode = nextDir;
          resetSession();
        }
      });
    });
    document.getElementById('ankiAutoHintBtn')?.addEventListener('click', () => {
      autoHint = !autoHint;
      render();
    });
  }

  render();
}
