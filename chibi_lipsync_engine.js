/**
 * Chibi 3D Kinetic Lip-Sync Engine (WhisperX Word-Level Karaoke Sync)
 * Supports 3 modes:
 *   - '2step' : Classic PNGTuber (0_closed <-> 1_a)
 *   - '4step' : Kinetic 4-Stage (0_closed, 2_eo, 1_a, 5_reaction) + elastic bounce
 *   - '6step' : Precision Korean Hangul Vowel Viseme (0_closed, 1_a, 2_eo, 3_i, 4_u, 5_reaction)
 */

(function () {
  const SPRITE_BASE = 'media/branding/chibi3d/sprites';
  const SPRITE_VER = 'v3';
  const VISEMES = ['0_closed', '1_a', '2_eo', '3_i', '4_u', '5_reaction'];
  const VISEME_LABELS = {
    '0_closed': '묵음(닫힘)',
    '1_a': '아(크게)',
    '2_eo': '어·오·에',
    '3_i': '이(가로)',
    '4_u': '우(오므림)',
    '5_reaction': '웃음·강조'
  };

  const CHAR_META = {
    dugongbooks: { name: '듀공북스', color: '#38bdf8' },
    minimini:    { name: '미니미니', color: '#facc15' },
    sofa_friend: { name: '소파 친구', color: '#f472b6' }
  };

  // Korean Hangul medial vowel (중성) index 0..20 -> 6-step viseme
  // ['ㅏ','ㅐ','ㅑ','ㅒ','ㅓ','ㅔ','ㅕ','ㅖ','ㅗ','ㅘ','ㅙ','ㅚ','ㅛ','ㅜ','ㅝ','ㅞ','ㅟ','ㅠ','ㅡ','ㅢ','ㅣ']
  const JUNG_TO_VISEME = [
    '1_a',  // ㅏ
    '1_a',  // ㅐ
    '1_a',  // ㅑ
    '1_a',  // ㅒ
    '2_eo', // ㅓ
    '2_eo', // ㅔ
    '2_eo', // ㅕ
    '2_eo', // ㅖ
    '2_eo', // ㅗ
    '1_a',  // ㅘ
    '1_a',  // ㅙ
    '2_eo', // ㅚ
    '2_eo', // ㅛ
    '4_u',  // ㅜ
    '2_eo', // ㅝ
    '2_eo', // ㅞ
    '3_i',  // ㅟ
    '4_u',  // ㅠ
    '4_u',  // ㅡ
    '3_i',  // ㅢ
    '3_i'   // ㅣ
  ];

  // Built-in WhisperX-format Demo (includes clear silence gaps between lines!)
  const DEMO_WHISPERX = {
    language: 'ko',
    segments: [
      {
        speaker: 'dugongbooks',
        start: 0.4,
        end: 3.1,
        words: [
          { word: '자,', start: 0.40, end: 0.68, speaker: 'dugongbooks' },
          { word: '오늘', start: 0.72, end: 1.05, speaker: 'dugongbooks' },
          { word: '수능특강', start: 1.08, end: 1.65, speaker: 'dugongbooks' },
          { word: '핵심', start: 1.72, end: 2.08, speaker: 'dugongbooks' },
          { word: '한자어', start: 2.10, end: 2.58, speaker: 'dugongbooks' },
          { word: '들어간다!', start: 2.60, end: 3.10, speaker: 'dugongbooks' }
        ]
      },
      // 0.7s silence gap (all mouths snap closed!)
      {
        speaker: 'minimini',
        start: 3.8,
        end: 6.7,
        words: [
          { word: '아빠,', start: 3.80, end: 4.15, speaker: 'minimini' },
          { word: '지향이', start: 4.22, end: 4.68, speaker: 'minimini' },
          { word: '내', start: 4.72, end: 4.92, speaker: 'minimini' },
          { word: '친구', start: 4.95, end: 5.32, speaker: 'minimini' },
          { word: '김지향', start: 5.35, end: 5.90, speaker: 'minimini' },
          { word: '아니야?!', start: 5.95, end: 6.65, speaker: 'minimini' }
        ]
      },
      // 0.65s silence gap
      {
        speaker: 'sofa_friend',
        start: 7.3,
        end: 9.8,
        words: [
          { word: '어머,', start: 7.30, end: 7.72, speaker: 'sofa_friend' },
          { word: '미니미니야', start: 7.80, end: 8.48, speaker: 'sofa_friend' },
          { word: '그건', start: 8.56, end: 8.88, speaker: 'sofa_friend' },
          { word: '아니지', start: 8.92, end: 9.35, speaker: 'sofa_friend' },
          { word: '하하!', start: 9.38, end: 9.82, speaker: 'sofa_friend' }
        ]
      },
      // 0.68s silence gap
      {
        speaker: 'dugongbooks',
        start: 10.5,
        end: 13.4,
        words: [
          { word: '우와,', start: 10.50, end: 10.95, speaker: 'dugongbooks' },
          { word: '역시', start: 11.02, end: 11.38, speaker: 'dugongbooks' },
          { word: '소파', start: 11.42, end: 11.78, speaker: 'dugongbooks' },
          { word: '친구가', start: 11.82, end: 12.28, speaker: 'dugongbooks' },
          { word: '제일', start: 12.34, end: 12.68, speaker: 'dugongbooks' },
          { word: '정확하네!', start: 12.72, end: 13.40, speaker: 'dugongbooks' }
        ]
      }
    ]
  };

  function normalizeSpeaker(raw) {
    if (!raw) return 'dugongbooks';
    const s = String(raw).toLowerCase().trim();
    if (s.includes('mini') || s.includes('미니') || s.includes('딸') || s === 'speaker_01' || s === 'b') {
      return 'minimini';
    }
    if (s.includes('sofa') || s.includes('friend') || s.includes('친구') || s.includes('소파') || s === 'speaker_02' || s === 'c') {
      return 'sofa_friend';
    }
    return 'dugongbooks';
  }

  function parseWhisperX(json) {
    const segments = [];
    const allWords = [];

    if (Array.isArray(json.segments)) {
      json.segments.forEach((seg, idx) => {
        const segSpeaker = normalizeSpeaker(seg.speaker || (seg.words && seg.words[0] && seg.words[0].speaker));
        const words = (seg.words || []).filter(w => typeof w.start === 'number' && typeof w.end === 'number').map(w => ({
          word: String(w.word || w.text || '').trim(),
          start: w.start,
          end: w.end,
          speaker: normalizeSpeaker(w.speaker || segSpeaker),
          segIdx: idx
        }));
        if (words.length > 0) {
          segments.push({
            speaker: segSpeaker,
            start: words[0].start,
            end: words[words.length - 1].end,
            words
          });
          allWords.push(...words);
        }
      });
    } else if (Array.isArray(json.words)) {
      const words = json.words.filter(w => typeof w.start === 'number' && typeof w.end === 'number').map(w => ({
        word: String(w.word || w.text || '').trim(),
        start: w.start,
        end: w.end,
        speaker: normalizeSpeaker(w.speaker),
        segIdx: 0
      }));
      if (words.length > 0) {
        segments.push({ speaker: words[0].speaker, start: words[0].start, end: words[words.length - 1].end, words });
        allWords.push(...words);
      }
    }

    const duration = allWords.length > 0 ? allWords[allWords.length - 1].end + 0.8 : 10;
    return { segments, words: allWords, duration };
  }

  function charToViseme6(ch) {
    const code = ch.charCodeAt(0);
    // Hangul syllables
    if (code >= 0xAC00 && code <= 0xD7A3) {
      const jung = Math.floor(((code - 0xAC00) / 28) % 21);
      return JUNG_TO_VISEME[jung] || '2_eo';
    }
    const lower = ch.toLowerCase();
    if ('a'.includes(lower)) return '1_a';
    if ('eo'.includes(lower)) return '2_eo';
    if ('iy'.includes(lower)) return '3_i';
    if ('uw'.includes(lower)) return '4_u';
    return '2_eo';
  }

  function isReactionWord(word) {
    return /[!]|ㅋㅋ|ㅎㅎ|하하|호호|우와|대박|어머|아니야/.test(word);
  }

  function computeViseme(mode, wordObj, nowSec) {
    if (!wordObj) return '0_closed';
    const dur = Math.max(0.05, wordObj.end - wordObj.start);
    const prog = Math.min(0.999, Math.max(0, (nowSec - wordObj.start) / dur));
    const clean = wordObj.word.replace(/[^\uAC00-\uD7A3a-zA-Z0-9!?ㅋㅎ]/g, '');

    if (mode === '2step') {
      // Classic snappy PNGTuber: rapid open/closed toggle during word
      const tick = Math.floor((nowSec - wordObj.start) * 11);
      return (tick % 2 === 0) ? '1_a' : '0_closed';
    }

    if (mode === '4step') {
      // Kinetic 4-step: closed, mid(2_eo), open(1_a), reaction(5_reaction)
      if (isReactionWord(wordObj.word) && prog > 0.45) {
        return '5_reaction';
      }
      const seq = ['2_eo', '1_a', '2_eo', '1_a'];
      const idx = Math.floor(prog * Math.max(2, Math.min(4, clean.length || 2))) % seq.length;
      return seq[idx];
    }

    // 6-step Precision Korean Viseme
    if (isReactionWord(wordObj.word) && prog > 0.65) {
      return '5_reaction';
    }
    const letters = [...clean].filter(c => /[\uAC00-\uD7A3a-zA-Z]/.test(c));
    if (letters.length === 0) return '2_eo';
    const charIdx = Math.min(letters.length - 1, Math.floor(prog * letters.length));
    return charToViseme6(letters[charIdx]);
  }

  // Preload all 18 sprites so frame swaps are instant (0ms flicker)
  function preloadSprites() {
    Object.keys(CHAR_META).forEach(charId => {
      VISEMES.forEach(v => {
        const img = new Image();
        img.src = `${SPRITE_BASE}/${charId}/${v}.png?${SPRITE_VER}`;
      });
    });
  }

  window.initChibiStage = function initChibiStage(config) {
    const mode = config.mode || '6step'; // '2step' | '4step' | '6step'
    preloadSprites();

    // State
    let parsed = parseWhisperX(DEMO_WHISPERX);
    let audioEl = new Audio();
    let hasAudio = false;
    let isPlaying = false;
    let virtualTime = 0;
    let lastRafTs = 0;
    let manualOverride = null; // { charId, viseme }
    let manualTargetChar = 'dugongbooks';
    let bounceMult = 1.0;

    // DOM refs
    const stage = document.getElementById('shortsStage');
    const dock = document.getElementById('chibiDock');
    const karaokeWrap = document.getElementById('karaokeWrap');
    const karaokeLine = document.getElementById('karaokeLine');
    const speakerPill = document.getElementById('speakerPill');
    const hudViseme = document.getElementById('hudViseme');
    const timeLabel = document.getElementById('timeLabel');
    const statusLine = document.getElementById('statusLine');
    const seekSlider = document.getElementById('seekSlider');
    const playBtn = document.getElementById('playBtn');
    const resetBtn = document.getElementById('resetBtn');
    const obsToast = document.getElementById('obsToast');

    const slots = {};
    Object.keys(CHAR_META).forEach(charId => {
      const imgEl = document.querySelector(`.chibi-slot[data-char="${charId}"] img`);
      if (imgEl) imgEl.src = `${SPRITE_BASE}/${charId}/0_closed.png?${SPRITE_VER}`;
      slots[charId] = {
        el: document.querySelector(`.chibi-slot[data-char="${charId}"]`),
        img: imgEl,
        currentViseme: '0_closed'
      };
    });

    function setCharViseme(charId, viseme, isInTurn) {
      const slot = slots[charId];
      if (!slot || !slot.el) return;
      if (slot.currentViseme !== viseme) {
        slot.currentViseme = viseme;
        slot.img.src = `${SPRITE_BASE}/${charId}/${viseme}.png?${SPRITE_VER}`;
      }
      // Stay steadily elevated for the entire sentence turn, then drop down when turn ends
      slot.el.classList.toggle('speaking', isInTurn);
      slot.el.classList.toggle('idle', !isInTurn);
    }

    function renderFrame(t) {
      // Update timeline UI
      const dur = hasAudio && audioEl.duration ? audioEl.duration : parsed.duration;
      if (seekSlider) {
        seekSlider.max = dur.toFixed(2);
        seekSlider.value = Math.min(dur, t).toFixed(2);
      }
      if (timeLabel) {
        timeLabel.textContent = `${t.toFixed(2)}s / ${dur.toFixed(2)}s`;
      }

      // Manual override pad takes priority if active
      if (manualOverride) {
        Object.keys(CHAR_META).forEach(cid => {
          const active = cid === manualOverride.charId && manualOverride.viseme !== '0_closed';
          setCharViseme(cid, cid === manualOverride.charId ? manualOverride.viseme : '0_closed', active);
        });
        if (hudViseme) {
          hudViseme.textContent = `수동: ${CHAR_META[manualOverride.charId].name} · ${VISEME_LABELS[manualOverride.viseme]}`;
        }
        return;
      }

      // Find active word & active sentence turn at time t
      let activeWord = null;
      let activeSeg = null;
      for (let i = 0; i < parsed.words.length; i++) {
        const w = parsed.words[i];
        if (t >= w.start && t <= w.end) {
          activeWord = w;
          activeSeg = parsed.segments[w.segIdx] || null;
          break;
        }
      }
      if (!activeSeg) {
        activeSeg = parsed.segments.find(s => t >= s.start && t <= s.end) || null;
      }

      const turnSpeaker = activeWord ? activeWord.speaker : (activeSeg ? activeSeg.speaker : null);

      // Turn speaker stays steadily elevated until sentence ends; mouth only changes on words (closed in silence)
      if (activeWord) {
        const viseme = computeViseme(mode, activeWord, t);
        Object.keys(CHAR_META).forEach(cid => {
          const inTurn = cid === turnSpeaker;
          setCharViseme(cid, inTurn ? viseme : '0_closed', inTurn);
        });
        if (hudViseme) {
          hudViseme.textContent = `발화: ${CHAR_META[activeWord.speaker].name} · "${activeWord.word}" → ${VISEME_LABELS[viseme]}`;
        }
      } else if (turnSpeaker) {
        // Brief pause between words inside the speaker's sentence: stay up, mouth closed
        Object.keys(CHAR_META).forEach(cid => {
          setCharViseme(cid, '0_closed', cid === turnSpeaker);
        });
        if (hudViseme) {
          hudViseme.textContent = `턴 유지(${CHAR_META[turnSpeaker].name}) · 짧은 묵음(입 닫힘)`;
        }
      } else {
        // Turn ended / silence gap between sentences: everyone drops down & closes mouth
        Object.keys(CHAR_META).forEach(cid => {
          setCharViseme(cid, '0_closed', false);
        });
        if (hudViseme) {
          hudViseme.textContent = '턴 종료 · 전체 대기(입 닫힘)';
        }
      }

      // Render karaoke subtitle line
      if (karaokeLine && speakerPill) {
        if (activeSeg) {
          const meta = CHAR_META[activeSeg.speaker] || CHAR_META.dugongbooks;
          speakerPill.textContent = meta.name;
          speakerPill.style.borderColor = meta.color;
          speakerPill.classList.add('visible');

          karaokeLine.innerHTML = activeSeg.words.map(w => {
            let cls = 'k-word';
            if (activeWord && w === activeWord) cls += ' active';
            else if (t > w.end) cls += ' spoken';
            return `<span class="${cls}">${w.word}</span>`;
          }).join('');
        } else {
          speakerPill.classList.remove('visible');
          karaokeLine.innerHTML = '';
        }
      }
    }

    function loop(ts) {
      if (!lastRafTs) lastRafTs = ts;
      const dt = Math.min(0.1, (ts - lastRafTs) / 1000);
      lastRafTs = ts;

      if (isPlaying) {
        if (hasAudio) {
          virtualTime = audioEl.currentTime;
          if (audioEl.ended) {
            isPlaying = false;
            updatePlayBtn();
          }
        } else {
          virtualTime += dt;
          if (virtualTime >= parsed.duration) {
            virtualTime = 0; // loop demo smoothly
          }
        }
      }

      renderFrame(virtualTime);
      requestAnimationFrame(loop);
    }

    function updatePlayBtn() {
      if (playBtn) {
        playBtn.textContent = isPlaying ? '⏸ 일시정지' : '▶ 재생 / 데모';
      }
    }

    function togglePlay() {
      manualOverride = null;
      clearManualActive();
      isPlaying = !isPlaying;
      if (hasAudio) {
        if (isPlaying) {
          audioEl.currentTime = virtualTime;
          audioEl.play().catch(() => {});
        } else {
          audioEl.pause();
        }
      }
      updatePlayBtn();
    }

    if (playBtn) playBtn.addEventListener('click', togglePlay);
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        manualOverride = null;
        clearManualActive();
        virtualTime = 0;
        if (hasAudio) audioEl.currentTime = 0;
        renderFrame(0);
      });
    }

    if (seekSlider) {
      seekSlider.addEventListener('input', () => {
        manualOverride = null;
        clearManualActive();
        virtualTime = parseFloat(seekSlider.value) || 0;
        if (hasAudio) audioEl.currentTime = virtualTime;
        renderFrame(virtualTime);
      });
    }

    // WhisperX JSON Upload
    const jsonInput = document.getElementById('jsonFileInput');
    if (jsonInput) {
      jsonInput.addEventListener('change', async (e) => {
        const file = e.target.files[0];
        if (!file) return;
        try {
          const text = await file.text();
          const data = JSON.parse(text);
          parsed = parseWhisperX(data);
          virtualTime = 0;
          if (statusLine) {
            statusLine.textContent = `✔ WhisperX 로드 완료: ${file.name} (${parsed.words.length}단어, ${parsed.duration.toFixed(1)}초)`;
          }
          renderFrame(0);
        } catch (err) {
          if (statusLine) statusLine.textContent = `✖ JSON 파싱 오류: ${err.message}`;
        }
      });
    }

    // Audio Upload
    const audioInput = document.getElementById('audioFileInput');
    if (audioInput) {
      audioInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (!file) return;
        const url = URL.createObjectURL(file);
        audioEl.src = url;
        hasAudio = true;
        virtualTime = 0;
        if (statusLine) {
          statusLine.textContent = `✔ 오디오 로드 완료: ${file.name} (재생 버튼으로 동기화 시작)`;
        }
      });
    }

    // Background Switcher
    document.querySelectorAll('[data-bg]').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('[data-bg]').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        stage.classList.remove('bg-preview', 'bg-checker', 'bg-chroma', 'bg-transparent');
        stage.classList.add(btn.dataset.bg);
      });
    });

    // Character Visibility Toggles
    document.querySelectorAll('[data-toggle-char]').forEach(btn => {
      btn.addEventListener('click', () => {
        btn.classList.toggle('active');
        const cid = btn.dataset.toggleChar;
        slots[cid].el.classList.toggle('hidden-char', !btn.classList.contains('active'));
      });
    });

    // Sliders
    const sizeSlider = document.getElementById('sizeSlider');
    const sizeVal = document.getElementById('sizeVal');
    if (sizeSlider) {
      sizeSlider.addEventListener('input', () => {
        dock.style.setProperty('--char-size', `${sizeSlider.value}px`);
        if (sizeVal) sizeVal.textContent = `${sizeSlider.value}px`;
      });
    }

    const bottomSlider = document.getElementById('bottomSlider');
    const bottomVal = document.getElementById('bottomVal');
    if (bottomSlider) {
      bottomSlider.addEventListener('input', () => {
        dock.style.setProperty('--dock-bottom', `${bottomSlider.value}px`);
        if (bottomVal) bottomVal.textContent = `${bottomSlider.value}px`;
      });
    }

    const bounceSlider = document.getElementById('bounceSlider');
    const bounceVal = document.getElementById('bounceVal');
    if (bounceSlider) {
      bounceSlider.addEventListener('input', () => {
        bounceMult = parseFloat(bounceSlider.value);
        dock.style.setProperty('--bounce-mult', bounceMult.toFixed(2));
        if (bounceVal) bounceVal.textContent = `${Math.round(bounceMult * 100)}%`;
      });
    }

    // Karaoke Toggle
    const karaokeToggle = document.getElementById('karaokeToggle');
    if (karaokeToggle) {
      karaokeToggle.addEventListener('click', () => {
        karaokeToggle.classList.toggle('active');
        karaokeWrap.classList.toggle('hidden', !karaokeToggle.classList.contains('active'));
      });
    }

    // Manual Viseme Test Pad
    function clearManualActive() {
      document.querySelectorAll('.viseme-btn').forEach(b => b.classList.remove('active-viseme'));
    }

    document.querySelectorAll('[data-test-char]').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('[data-test-char]').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        manualTargetChar = btn.dataset.testChar;
      });
    });

    document.querySelectorAll('.viseme-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const v = btn.dataset.viseme;
        if (manualOverride && manualOverride.viseme === v && manualOverride.charId === manualTargetChar) {
          manualOverride = null;
          clearManualActive();
        } else {
          isPlaying = false;
          if (hasAudio) audioEl.pause();
          updatePlayBtn();
          manualOverride = { charId: manualTargetChar, viseme: v };
          clearManualActive();
          btn.classList.add('active-viseme');
        }
        renderFrame(virtualTime);
      });
    });

    // OBS Fullscreen Capture Mode
    function enterObsMode(transparent) {
      document.body.classList.add('obs-mode');
      if (transparent) {
        stage.classList.remove('bg-preview', 'bg-checker', 'bg-chroma');
        stage.classList.add('bg-transparent');
      }
      if (obsToast) {
        obsToast.classList.add('show');
        setTimeout(() => obsToast.classList.remove('show'), 2600);
      }
    }

    const obsBtn = document.getElementById('obsModeBtn');
    if (obsBtn) {
      obsBtn.addEventListener('click', () => enterObsMode(true));
    }

    const copyObsUrlBtn = document.getElementById('copyObsUrlBtn');
    if (copyObsUrlBtn) {
      copyObsUrlBtn.addEventListener('click', () => {
        const u = new URL(window.location.href);
        u.searchParams.set('obs', '1');
        u.searchParams.set('autoplay', '1');
        navigator.clipboard.writeText(u.toString()).then(() => {
          if (statusLine) statusLine.textContent = `✔ OBS Browser Source URL 복사됨: ${u.toString()}`;
        });
      });
    }

    window.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && document.body.classList.contains('obs-mode')) {
        document.body.classList.remove('obs-mode');
        stage.classList.remove('bg-transparent');
        stage.classList.add('bg-preview');
      } else if (e.code === 'Space' && e.target.tagName !== 'INPUT' && e.target.tagName !== 'BUTTON') {
        e.preventDefault();
        togglePlay();
      }
    });

    // URL Params (?obs=1&autoplay=1&chroma=1)
    const params = new URLSearchParams(window.location.search);
    if (params.get('obs') === '1') {
      const useChroma = params.get('chroma') === '1';
      enterObsMode(!useChroma);
      if (useChroma) {
        stage.classList.remove('bg-preview', 'bg-checker', 'bg-transparent');
        stage.classList.add('bg-chroma');
      }
    }
    if (params.get('autoplay') === '1') {
      isPlaying = true;
      updatePlayBtn();
    }

    renderFrame(0);
    requestAnimationFrame(loop);
  };
})();
