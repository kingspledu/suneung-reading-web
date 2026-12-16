function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

const SHAPES = ['▲', '◆', '●', '■'];

export function openKahootModal(passage, mountEl, onClose) {
  const quiz = passage.kahootQuiz || [];
  if (!quiz.length) return;

  let qIdx = 0;
  let score = 0;
  let streak = 0;
  let selected = null;
  let timerOn = true;
  let timeLeft = 20;
  let timerId = null;

  function stopTimer() {
    if (timerId) {
      clearInterval(timerId);
      timerId = null;
    }
  }

  function startTimer() {
    stopTimer();
    if (!timerOn || selected !== null) return;
    timeLeft = 20;
    timerId = setInterval(() => {
      timeLeft--;
      const el = document.getElementById('khTimerVal');
      if (el) el.textContent = `${timeLeft}s`;
      if (timeLeft <= 0) {
        stopTimer();
        selected = -1; // timed out
        streak = 0;
        render();
      }
    }, 1000);
  }

  function closeAll() {
    stopTimer();
    onClose();
  }

  function render() {
    const item = quiz[qIdx];
    if (!item) {
      stopTimer();
      mountEl.innerHTML = `
        <div class="studio-modal kahoot-theme">
          <div class="studio-modal-bar">
            <div class="studio-bar-left">
              <span class="studio-badge">🎮 카훗(Kahoot!) 퀴즈</span>
              <strong>${escapeHtml(passage.title)}</strong>
            </div>
            <button class="sm-close-btn" id="khCloseBtn">✕ 닫기</button>
          </div>
          <div class="studio-center-body">
            <div class="kh-summary-card">
              <div style="font-size:48px;margin-bottom:10px;">🏆</div>
              <h2>퀴즈 완료!</h2>
              <div class="kh-final-score">${score.toLocaleString()} 점</div>
              <p>${quiz.length}문항을 모두 마쳤습니다.</p>
              <button class="sm-btn primary" id="khRetryBtn" style="margin-top:18px;padding:10px 22px;">다시 도전하기</button>
            </div>
          </div>
        </div>
      `;
      document.getElementById('khCloseBtn')?.addEventListener('click', closeAll);
      document.getElementById('khRetryBtn')?.addEventListener('click', () => {
        qIdx = 0;
        score = 0;
        streak = 0;
        selected = null;
        render();
      });
      return;
    }

    const answered = selected !== null;
    const isCorrect = selected === item.answerIndex;

    mountEl.innerHTML = `
      <div class="studio-modal kahoot-theme">
        <div class="studio-modal-bar">
          <div class="studio-bar-left">
            <span class="studio-badge">🎮 카훗(Kahoot!) 수업 퀴즈</span>
            <strong>${escapeHtml(passage.title)}</strong>
          </div>
          <div class="studio-bar-controls">
            <span class="studio-stat">문항 ${qIdx + 1}/${quiz.length} · 🔥 연속 ${streak} · 점수 ${score.toLocaleString()}</span>
            <button class="sm-btn" id="khTimerToggle">${timerOn ? '⏱️ 타이머 ON' : '⏱️ 타이머 OFF'}</button>
            <button class="sm-close-btn" id="khCloseBtn">✕ 닫기</button>
          </div>
        </div>
        <div class="studio-center-body kh-stage">
          <div class="kh-question-box">
            ${timerOn && !answered ? `<div class="kh-timer-pill" id="khTimerVal">${timeLeft}s</div>` : ''}
            <div class="kh-q-text">Q${qIdx + 1}. ${escapeHtml(item.q)}</div>
          </div>

          <div class="kh-grid">
            ${item.choices
              .map((choice, idx) => {
                let stateClass = '';
                if (answered) {
                  if (idx === item.answerIndex) stateClass = 'is-correct';
                  else if (idx === selected) stateClass = 'is-wrong';
                  else stateClass = 'is-dim';
                }
                return `
                  <button class="kh-choice kh-color-${idx} ${stateClass}" data-kh-idx="${idx}" ${answered ? 'disabled' : ''}>
                    <span class="kh-shape">${SHAPES[idx]}</span>
                    <span class="kh-choice-text">${escapeHtml(choice)}</span>
                  </button>`;
              })
              .join('')}
          </div>

          ${
            answered
              ? `<div class="kh-feedback ${isCorrect ? 'ok' : 'no'}">
                  <div>
                    <strong>${isCorrect ? '✅ 정답입니다!' : selected === -1 ? '⏰ 시간 초과!' : '❌ 아쉽습니다!'}</strong>
                    <p style="margin-top:4px;">${escapeHtml(item.explanation)}</p>
                  </div>
                  <button class="sm-btn primary" id="khNextBtn" style="padding:10px 20px;white-space:nowrap;">
                    ${qIdx + 1 < quiz.length ? '다음 문항 ▶' : '결과 보기 🏆'}
                  </button>
                </div>`
              : ''
          }
        </div>
      </div>
    `;

    document.getElementById('khCloseBtn')?.addEventListener('click', closeAll);
    document.getElementById('khTimerToggle')?.addEventListener('click', () => {
      timerOn = !timerOn;
      if (!timerOn) stopTimer();
      render();
    });
    mountEl.querySelectorAll('[data-kh-idx]').forEach((btn) => {
      btn.addEventListener('click', () => {
        stopTimer();
        selected = Number(btn.dataset.khIdx);
        if (selected === item.answerIndex) {
          streak++;
          score += 500 + (timerOn ? timeLeft * 25 : 250) + streak * 50;
        } else {
          streak = 0;
        }
        render();
      });
    });
    document.getElementById('khNextBtn')?.addEventListener('click', () => {
      qIdx++;
      selected = null;
      render();
    });

    if (!answered) startTimer();
  }

  render();
}
