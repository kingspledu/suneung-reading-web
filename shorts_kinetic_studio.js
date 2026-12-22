/**
 * Unified Shorts Kinetic Studio Engine (v2 — Match & Move + 36-Expression Modular Rig + Emotion FX)
 * - Top: NotebookLM-style Minimalist Kinetic Infographics & Charts (6 reusable modules)
 * - Middle: WhisperX Word-Level Karaoke Subtitles
 * - Bottom: 3D Chibi Cast with:
 *     1) Bottom-anchored Canva "Match & Move" scale-up (floor 0px locked)
 *     2) Auto-hide non-speaking characters (0 lines in script -> auto OFF)
 *     3) Option B: 6 Upper-Face Eye/Brow Overlays x 6 Lower-Face Mouth Visemes = 36 expressions + Auto-Blink
 *     4) Option C: Minimalist Emotion FX badges + subtle head tilt
 */
(function () {
  const SPRITE_BASE = 'media/branding/chibi3d/sprites';
  const SPRITE_VER = 'v4';
  const VISEMES = ['0_closed', '1_a', '2_eo', '3_i', '4_u', '5_reaction'];
  const EYE_EMOTIONS = ['blink', 'frustrated', 'surprised', 'curious', 'happy', 'smug'];

  const CHAR_META = {
    dugongbooks: { name: '듀공북스', color: '#2563EB' },
    minimini:    { name: '미니미니', color: '#EAB308' },
    sofa_friend: { name: '소파 친구', color: '#EC4899' }
  };

  const EMO_TILTS = {
    neutral: '0deg',
    frustrated: '-1.8deg',
    surprised: '1.2deg',
    curious: '-2.6deg',
    happy: '2.0deg',
    smug: '2.4deg'
  };

  const JUNG_TO_VISEME = [
    '1_a', '1_a', '1_a', '1_a',
    '2_eo', '2_eo', '2_eo', '2_eo', '2_eo',
    '1_a', '1_a', '2_eo', '2_eo',
    '4_u', '2_eo', '2_eo', '3_i', '4_u', '4_u', '3_i', '3_i'
  ];

  function preloadSprites() {
    Object.keys(CHAR_META).forEach(cid => {
      VISEMES.forEach(v => {
        const img = new Image();
        img.src = `${SPRITE_BASE}/${cid}/${v}.png?${SPRITE_VER}`;
      });
      EYE_EMOTIONS.forEach(e => {
        const img = new Image();
        img.src = `${SPRITE_BASE}/${cid}/eyes_${e}.png?${SPRITE_VER}`;
      });
    });
  }

  function charToViseme6(ch) {
    const code = ch.charCodeAt(0);
    if (code >= 0xAC00 && code <= 0xD7A3) {
      const jung = Math.floor(((code - 0xAC00) / 28) % 21);
      return JUNG_TO_VISEME[jung] || '2_eo';
    }
    const lo = ch.toLowerCase();
    if (lo === 'a') return '1_a';
    if (lo === 'e' || lo === 'o') return '2_eo';
    if (lo === 'i' || lo === 'y') return '3_i';
    if (lo === 'u' || lo === 'w') return '4_u';
    return '2_eo';
  }

  function inferEmotionFromText(text) {
    const t = String(text || '');
    if (/짜증|파업|지우개|증발|장난 아니|배고프|하나밖에/.test(t)) return 'frustrated';
    if (/진짜\?|멍청|신기한|깜짝|뭐야/.test(t)) return 'surprised';
    if (/일상|새삼|호들갑|그럼/.test(t)) return 'smug';
    if (/당연|필요|자책|방어 기제|전략/.test(t)) return 'happy';
    if (/\?/.test(t)) return 'curious';
    return 'neutral';
  }

  function computeViseme(mode, wordObj, nowSec) {
    if (!wordObj) return '0_closed';
    const dur = Math.max(0.05, wordObj.end - wordObj.start);
    const prog = Math.min(0.999, Math.max(0, (nowSec - wordObj.start) / dur));
    const clean = wordObj.word.replace(/[^\uAC00-\uD7A3a-zA-Z0-9!?ㅋㅎ]/g, '');

    if (mode === '2step') {
      const tick = Math.floor((nowSec - wordObj.start) * 11);
      return (tick % 2 === 0) ? '1_a' : '0_closed';
    }
    if (mode === '4step') {
      const seq = ['2_eo', '1_a', '2_eo', '1_a'];
      const idx = Math.floor(prog * Math.max(2, Math.min(4, clean.length || 2))) % seq.length;
      return seq[idx];
    }
    const letters = [...clean].filter(c => /[\uAC00-\uD7A3a-zA-Z]/.test(c));
    if (letters.length === 0) return '2_eo';
    return charToViseme6(letters[Math.min(letters.length - 1, Math.floor(prog * letters.length))]);
  }

  function normalizeSpeaker(raw) {
    const s = String(raw || '').toLowerCase();
    if (s.includes('mini') || s.includes('daughter') || s.includes('딸') || s === 'speaker_01') return 'minimini';
    if (s.includes('sofa') || s.includes('friend') || s.includes('친구') || s === 'speaker_02') return 'sofa_friend';
    return 'dugongbooks';
  }

  // ==================== KINETIC GRAPHIC RENDERER (6 NOTEBOOKLM MODULES) ====================
  function buildGraphicHTML(g) {
    if (g.type === 'hook_title') {
      return `
        <div class="kg-scene">
          <div class="kg-eyebrow">${g.eyebrow || ''}</div>
          <div class="kg-hook-headline">${g.headline || ''}</div>
          <div class="kg-hook-stamp" id="kgHookStamp">${g.highlight || ''}</div>
          <div class="kg-hook-sub">${g.sub || ''}</div>
        </div>`;
    }
    if (g.type === 'metric_bar') {
      const barsHtml = (g.bars || []).map((b, i) => `
        <div class="kg-bar-row">
          <div class="kg-bar-head">
            <span>${b.label}</span>
            <span class="kg-bar-val" style="color:${b.tone === 'coral' ? 'var(--st-accent)' : 'var(--st-ink)'}">${b.value}${b.unit || ''}</span>
          </div>
          <div class="kg-bar-track">
            <div class="kg-bar-fill tone-${b.tone || 'ink'}" data-target-w="${b.value}%" id="kgBar${i}"></div>
          </div>
          ${b.note ? `<div class="kg-bar-note">${b.note}</div>` : ''}
        </div>`).join('');
      return `
        <div class="kg-scene">
          <div class="kg-eyebrow">${g.eyebrow || ''}</div>
          <div class="kg-title">${g.title || ''}</div>
          <div class="kg-card kg-bars">${barsHtml}</div>
          ${g.caption ? `<div class="kg-hook-sub">${g.caption}</div>` : ''}
        </div>`;
    }
    if (g.type === 'compare_split') {
      const L = g.left || {}, R = g.right || {};
      return `
        <div class="kg-scene">
          <div class="kg-eyebrow">${g.eyebrow || ''}</div>
          <div class="kg-title">${g.title || ''}</div>
          <div class="kg-split-grid">
            <div class="kg-split-col">
              <div class="kg-split-tag">${L.tag || ''}</div>
              <div class="kg-split-head">${L.heading || ''}</div>
              <ul class="kg-split-list">${(L.points || []).map(p => `<li>• ${p}</li>`).join('')}</ul>
            </div>
            <div class="kg-split-col right-col">
              <div class="kg-split-tag">${R.tag || ''}</div>
              <div class="kg-split-head">${R.heading || ''}</div>
              <ul class="kg-split-list">${(R.points || []).map(p => `<li>• ${p}</li>`).join('')}</ul>
            </div>
          </div>
        </div>`;
    }
    if (g.type === 'myth_truth') {
      return `
        <div class="kg-scene">
          <div class="kg-eyebrow">${g.eyebrow || ''}</div>
          <div class="kg-myth-box" id="kgMythBox">
            <div class="kg-mini-label" style="color:var(--st-accent)">✕ ${g.mythLabel || '흔한 오해'}</div>
            <div class="kg-myth-text">${g.myth || ''}</div>
            <svg class="kg-strike-svg" viewBox="0 0 360 90" preserveAspectRatio="none">
              <path class="kg-strike-path" d="M 16 58 L 344 34" fill="none" />
            </svg>
          </div>
          <div class="kg-truth-box" id="kgTruthBox">
            <div class="kg-mini-label" style="color:var(--st-green)">✔ ${g.truthLabel || '실제 진실'}</div>
            <div class="kg-truth-text">${g.truth || ''}</div>
          </div>
        </div>`;
    }
    if (g.type === 'step_flow') {
      const stepsHtml = (g.steps || []).map((st, idx) => `
        <div class="kg-step-node" data-step-idx="${idx}">
          <div class="kg-step-num">${st.num || ('0' + (idx + 1))}</div>
          <div>
            <div class="kg-step-label">${st.label || ''}</div>
            <div class="kg-step-desc">${st.desc || ''}</div>
          </div>
        </div>`).join('');
      return `
        <div class="kg-scene">
          <div class="kg-eyebrow">${g.eyebrow || ''}</div>
          <div class="kg-title">${g.title || ''}</div>
          <div class="kg-steps">${stepsHtml}</div>
        </div>`;
    }
    if (g.type === 'cta_bridge') {
      return `
        <div class="kg-scene">
          <div class="kg-eyebrow">${g.eyebrow || ''}</div>
          <div class="kg-cta-card">
            <div class="kg-title" style="text-align:center">${g.title || ''}</div>
            <div class="kg-cta-pill">${g.pill || ''}</div>
          </div>
        </div>`;
    }
    return '';
  }

  function updateGraphicProgress(g, t, container) {
    if (!g) return;
    if (g.type === 'hook_title') {
      const stamp = container.querySelector('#kgHookStamp');
      if (stamp && t >= (g.highlightAt ?? (g.start + 1.5))) stamp.classList.add('revealed');
    } else if (g.type === 'metric_bar') {
      container.querySelectorAll('.kg-bar-fill').forEach(bar => {
        if (!bar.dataset.animated) {
          bar.dataset.animated = '1';
          requestAnimationFrame(() => { bar.style.width = bar.dataset.targetW; });
        }
      });
    } else if (g.type === 'myth_truth') {
      const revealAt = g.truthAt ?? (g.start + (g.end - g.start) * 0.42);
      if (t >= revealAt - 0.35) {
        const mb = container.querySelector('#kgMythBox');
        if (mb) mb.classList.add('crossed');
      }
      if (t >= revealAt) {
        const tb = container.querySelector('#kgTruthBox');
        if (tb) tb.classList.add('revealed');
      }
    } else if (g.type === 'step_flow') {
      const nodes = container.querySelectorAll('.kg-step-node');
      const dur = Math.max(0.5, g.end - g.start);
      const rel = Math.max(0, t - g.start);
      const perStep = dur / Math.max(1, nodes.length);
      nodes.forEach((n, i) => { if (rel >= i * perStep * 0.72) n.classList.add('lit'); });
    }
  }

  // ==================== MAIN STUDIO CONTROLLER ====================
  window.initShortsKineticStudio = async function (defaultJsonUrl) {
    preloadSprites();

    let project = null;
    let allWords = [];
    let speakerBlocks = []; // Consecutive same-speaker segments merged into continuous turns!
    let lipsyncMode = '6step';
    let fxEnabled = true;
    let sfxEnabled = true;
    let blinkEnabled = true;
    let audioEl = new Audio();
    let hasAudio = false;
    let isPlaying = false;
    let virtualTime = 0;
    let lastRaf = 0;
    let currentGraphicIdx = -1;
    let sfxCtx = null;

    // Clean Web Audio API SFX synthesizer (works inside OBS Browser Source with zero extra audio files!)
    function getSfxCtx() {
      if (!sfxCtx) {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (AC) sfxCtx = new AC();
      }
      if (sfxCtx && sfxCtx.state === 'suspended') sfxCtx.resume().catch(() => {});
      return sfxCtx;
    }

    function playSfx(kind) {
      if (!sfxEnabled) return;
      const ctx = getSfxCtx();
      if (!ctx) return;
      const now = ctx.currentTime;

      if (kind === 'cta') {
        // Punchy Stamp Pop + Bright Sparkle Ding Chord!
        const popOsc = ctx.createOscillator();
        const popGain = ctx.createGain();
        popOsc.type = 'triangle';
        popOsc.frequency.setValueAtTime(220, now);
        popOsc.frequency.exponentialRampToValueAtTime(640, now + 0.09);
        popGain.gain.setValueAtTime(0.28, now);
        popGain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
        popOsc.connect(popGain).connect(ctx.destination);
        popOsc.start(now);
        popOsc.stop(now + 0.15);

        // Two-note bright chime (C6 -> G6)
        [1046.5, 1567.98].forEach((freq, idx) => {
          const t0 = now + 0.06 + idx * 0.07;
          const osc = ctx.createOscillator();
          const g = ctx.createGain();
          osc.type = 'sine';
          osc.frequency.setValueAtTime(freq, t0);
          g.gain.setValueAtTime(0.001, t0);
          g.gain.linearRampToValueAtTime(0.22, t0 + 0.015);
          g.gain.exponentialRampToValueAtTime(0.001, t0 + 0.42);
          osc.connect(g).connect(ctx.destination);
          osc.start(t0);
          osc.stop(t0 + 0.44);
        });
      } else if (kind === 'pop') {
        // Quick crisp pop for hook stamp
        const osc = ctx.createOscillator();
        const g = ctx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(360, now);
        osc.frequency.exponentialRampToValueAtTime(780, now + 0.07);
        g.gain.setValueAtTime(0.18, now);
        g.gain.exponentialRampToValueAtTime(0.001, now + 0.10);
        osc.connect(g).connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.11);
      }
    }

    // Independent Auto-Blink timers per character
    const blinkState = {};
    Object.keys(CHAR_META).forEach((cid, i) => {
      blinkState[cid] = { nextAt: performance.now() + 2000 + i * 1100, until: 0 };
    });

    const stage = document.getElementById('shortsStage');
    const kineticStage = document.getElementById('kineticStage');
    const ctaFloatOverlay = document.getElementById('ctaFloatOverlay');
    let ctaTextRendered = '';
    let ctaGlideSfxPlayed = false;
    const OUTRO_GLIDE_SEC = 3.0;
    const OUTRO_HOLD_SEC = 2.4;
    let ctaLandSfxPlayed = false;
    const epChip = document.getElementById('epChip');
    const beatCounter = document.getElementById('beatCounter');
    const topProgressFill = document.getElementById('topProgressFill');
    const karaokeWrap = document.getElementById('karaokeWrap');
    const karaokeLine = document.getElementById('karaokeLine');
    const speakerPill = document.getElementById('speakerPill');
    const dock = document.getElementById('chibiDock');
    const playBtn = document.getElementById('playBtn');
    const resetBtn = document.getElementById('resetBtn');
    const seekSlider = document.getElementById('seekSlider');
    const timeLabel = document.getElementById('timeLabel');
    const beatList = document.getElementById('beatList');
    const statusLine = document.getElementById('statusLine');
    const obsToast = document.getElementById('obsToast');

    const slots = {};
    Object.keys(CHAR_META).forEach(cid => {
      const el = document.querySelector(`.chibi-slot[data-char="${cid}"]`);
      const mouthImg = el ? el.querySelector('img.chibi-mouth') : null;
      const eyesImg = el ? el.querySelector('img.chibi-eyes') : null;
      const fxBadge = el ? el.querySelector('.emo-fx-badge') : null;
      if (mouthImg) mouthImg.src = `${SPRITE_BASE}/${cid}/0_closed.png?${SPRITE_VER}`;
      slots[cid] = {
        el, mouthImg, eyesImg, fxBadge,
        currentViseme: '0_closed',
        currentEyes: 'neutral',
        currentFxKey: ''
      };
    });

    function setCharState(cid, viseme, eyeEmotion, isInTurn, fxText, nowMs) {
      const slot = slots[cid];
      if (!slot || !slot.el) return;

      // 1. Mouth sprite (lower face)
      if (slot.currentViseme !== viseme) {
        slot.currentViseme = viseme;
        slot.mouthImg.src = `${SPRITE_BASE}/${cid}/${viseme}.png?${SPRITE_VER}`;
      }

      // 2. Eye/brow overlay (upper face) + organic Auto-Blink
      let effectiveEye = eyeEmotion || 'neutral';
      if (blinkEnabled && effectiveEye !== 'happy') {
        const bs = blinkState[cid];
        if (nowMs >= bs.nextAt) {
          bs.until = nowMs + 135;
          bs.nextAt = nowMs + 2800 + Math.random() * 2200;
        }
        if (nowMs < bs.until) {
          effectiveEye = 'blink';
        }
      }

      if (slot.currentEyes !== effectiveEye) {
        slot.currentEyes = effectiveEye;
        if (effectiveEye === 'neutral') {
          slot.eyesImg.classList.remove('visible');
        } else {
          slot.eyesImg.src = `${SPRITE_BASE}/${cid}/eyes_${effectiveEye}.png?${SPRITE_VER}`;
          slot.eyesImg.classList.add('visible');
        }
      }

      // 3. Match & Move bottom-anchored scale-up + subtle emotional head tilt
      slot.el.classList.toggle('speaking', isInTurn);
      slot.el.classList.toggle('idle', !isInTurn);
      slot.el.style.setProperty('--emo-tilt', isInTurn ? (EMO_TILTS[eyeEmotion] || '0deg') : '0deg');

      // 4. Option C: Emotion FX badge
      if (slot.fxBadge) {
        const showFx = fxEnabled && isInTurn && !!fxText;
        const fxKey = showFx ? `${eyeEmotion}|${fxText}` : '';
        if (slot.currentFxKey !== fxKey) {
          slot.currentFxKey = fxKey;
          slot.fxBadge.className = 'emo-fx-badge' + (showFx ? ` show fx-${eyeEmotion}` : '');
          if (showFx) slot.fxBadge.textContent = fxText;
        }
      }
    }

    function applyAutoCastVisibility() {
      // Automatically hide any character with 0 lines in the current hook script!
      const activeSpeakers = new Set(allWords.map(w => w.speaker));
      Object.keys(CHAR_META).forEach(cid => {
        const hasLines = activeSpeakers.has(cid);
        slots[cid].el.classList.toggle('hidden-char', !hasLines);
        const toggleBtn = document.querySelector(`[data-toggle-char="${cid}"]`);
        if (toggleBtn) toggleBtn.classList.toggle('active', hasLines);
      });
    }

    function loadProjectData(data) {
      project = data;
      allWords = [];
      (project.segments || []).forEach((seg, segIdx) => {
        const sp = normalizeSpeaker(seg.speaker);
        seg.speaker = sp;
        if (!seg.emotion) seg.emotion = inferEmotionFromText(seg.text || '');
        (seg.words || []).forEach(w => {
          w.speaker = normalizeSpeaker(w.speaker || sp);
          w.segIdx = segIdx;
          allWords.push(w);
        });
      });

      // Merge consecutive segments by the SAME speaker into continuous speakerBlocks
      // so a character NEVER shrinks/re-enters until the speaker actually changes!
      speakerBlocks = [];
      (project.segments || []).forEach(seg => {
        const prev = speakerBlocks[speakerBlocks.length - 1];
        if (prev && prev.speaker === seg.speaker) {
          prev.end = Math.max(prev.end, seg.end);
        } else {
          speakerBlocks.push({ speaker: seg.speaker, start: seg.start, end: seg.end });
        }
      });

      applyAutoCastVisibility();

      if (epChip) epChip.textContent = project.episodeTitle || '듀공북스 미니미니 쇼츠';
      if (project.audioSrc) {
        audioEl.src = project.audioSrc + '?t=' + Date.now();
        audioEl.preload = 'auto';
        hasAudio = true;
      }

      if (beatList) {
        beatList.innerHTML = (project.graphics || []).map((g, idx) => `
          <button class="beat-item" data-beat-idx="${idx}">
            <span>${idx + 1}. ${g.eyebrow || g.type}</span>
            <span>${g.start.toFixed(1)}s</span>
          </button>`).join('');
        beatList.querySelectorAll('.beat-item').forEach(btn => {
          btn.addEventListener('click', () => {
            const idx = parseInt(btn.dataset.beatIdx, 10);
            const g = project.graphics[idx];
            if (!g) return;
            virtualTime = g.start + 0.05;
            if (hasAudio) audioEl.currentTime = virtualTime;
            currentGraphicIdx = -1;
            renderFrame(virtualTime, performance.now());
          });
        });
      }

      virtualTime = 0;
      currentGraphicIdx = -1;
      const castNames = [...new Set(allWords.map(w => CHAR_META[w.speaker]?.name))].join('·');
      if (statusLine) {
        statusLine.textContent = `✔ 로드: ${project.id} (출연: ${castNames} · ${allWords.length}단어 · ${(project.graphics || []).length}비트)`;
      }
      renderFrame(0, performance.now());
    }

    function renderFrame(t, nowMs) {
      if (!project) return;
      const baseAudioDur = (hasAudio && audioEl.duration && isFinite(audioEl.duration)) ? audioEl.duration : (project.duration || 40);
      const dialogueEnd = allWords.length > 0 ? allWords[allWords.length - 1].end : baseAudioDur;
      const totalDur = Math.max(baseAudioDur, dialogueEnd) + OUTRO_GLIDE_SEC + OUTRO_HOLD_SEC;

      if (seekSlider) {
        seekSlider.max = totalDur.toFixed(2);
        seekSlider.value = Math.min(totalDur, t).toFixed(2);
      }
      if (timeLabel) timeLabel.textContent = `${t.toFixed(2)}s / ${totalDur.toFixed(2)}s`;
      if (topProgressFill) topProgressFill.style.width = `${Math.min(100, (t / totalDur) * 100).toFixed(2)}%`;

      // 1. Top Kinetic Graphic Beat
      const graphics = project.graphics || [];
      let gIdx = graphics.findIndex(g => t >= g.start && t < g.end);
      if (gIdx === -1 && graphics.length > 0) gIdx = t >= graphics[graphics.length - 1].end ? graphics.length - 1 : 0;

      if (gIdx !== currentGraphicIdx && gIdx >= 0) {
        currentGraphicIdx = gIdx;
        kineticStage.innerHTML = buildGraphicHTML(graphics[gIdx]);
        if (isPlaying) {
          if (graphics[gIdx].type === 'cta_bridge') playSfx('cta');
          else if (graphics[gIdx].type === 'hook_title') playSfx('pop');
        }
        if (beatCounter) beatCounter.textContent = `${String(gIdx + 1).padStart(2, '0')} / ${String(graphics.length).padStart(2, '0')}`;
        if (beatList) {
          beatList.querySelectorAll('.beat-item').forEach((el, i) => el.classList.toggle('active', i === gIdx));
        }
      }
      if (gIdx >= 0) updateGraphicProgress(graphics[gIdx], t, kineticStage);

      // 1.5 Top-most Floating Handwritten CTA Overlay (z-index: 90, glides down over 3.0s right above characters after dialogue ends!)
      if (ctaFloatOverlay) {
        const curG = gIdx >= 0 ? graphics[gIdx] : null;
        if (curG && curG.type === 'cta_bridge' && curG.cta) {
          if (ctaTextRendered !== curG.cta) {
            ctaTextRendered = curG.cta;
            ctaFloatOverlay.innerHTML = `<div class="kg-cta-arrow">${curG.cta}</div>`;
          }
          ctaFloatOverlay.classList.add('visible');

          // Before dialogue ends: sit cleanly overlapping the bottom edge of the CTA card (54%)
          // After dialogue ends: smoothly glide over 3.0s down to right above the 3D chibi characters' heads (74%)!
          if (t >= dialogueEnd) {
            const p = Math.min(1, Math.max(0, (t - dialogueEnd) / OUTRO_GLIDE_SEC));
            const eased = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
            const topPct = 54 + (74.5 - 54) * eased;
            ctaFloatOverlay.style.setProperty('--cta-top', `${topPct.toFixed(2)}%`);
            if (p >= 1) {
              // Landed right above characters -> unleash lively kinetic squash-and-stretch bounce!
              ctaFloatOverlay.classList.remove('gliding');
              ctaFloatOverlay.classList.add('landed');
              if (isPlaying && !ctaLandSfxPlayed) {
                ctaLandSfxPlayed = true;
                playSfx('cta');
              }
            } else {
              ctaFloatOverlay.classList.add('gliding');
              ctaFloatOverlay.classList.remove('landed');
              ctaLandSfxPlayed = false;
              if (isPlaying && !ctaGlideSfxPlayed && p > 0.02) {
                ctaGlideSfxPlayed = true;
                playSfx('pop');
              }
            }
          } else {
            ctaFloatOverlay.style.setProperty('--cta-top', '54%');
            ctaFloatOverlay.classList.remove('gliding', 'landed');
            ctaGlideSfxPlayed = false;
            ctaLandSfxPlayed = false;
          }
        } else {
          ctaFloatOverlay.classList.remove('visible', 'gliding', 'landed');
          ctaGlideSfxPlayed = false;
          ctaLandSfxPlayed = false;
        }
      }

      // 2. Active Word & Sentence Turn
      let activeWord = null;
      let activeSeg = null;
      for (let i = 0; i < allWords.length; i++) {
        const w = allWords[i];
        if (t >= w.start && t <= w.end) {
          activeWord = w;
          activeSeg = project.segments[w.segIdx] || null;
          break;
        }
      }
      if (!activeSeg) {
        activeSeg = (project.segments || []).find(s => t >= s.start && t <= s.end) || null;
      }

      // Active Turn Block: speaker stays steadily scaled up across ALL consecutive sentences
      // and ONLY transitions when the speaker actually changes (or after all dialogue finishes)!
      let activeBlock = null;
      for (let i = 0; i < speakerBlocks.length; i++) {
        const b = speakerBlocks[i];
        if (t >= b.start && t <= b.end) {
          activeBlock = b;
          break;
        }
      }
      // If t is in the tiny switch gap between two blocks, keep the previous speaker smoothly until next starts
      const turnSpeaker = activeBlock ? activeBlock.speaker : (activeWord ? activeWord.speaker : null);
      const turnEmotion = activeSeg ? (activeSeg.emotion || 'neutral') : 'neutral';
      const turnFx = activeSeg ? (activeSeg.fx || '') : '';

      // 3. Bottom 3D Chibi Match & Move + 36-Expression Rig
      if (activeWord) {
        const viseme = computeViseme(lipsyncMode, activeWord, t);
        Object.keys(CHAR_META).forEach(cid => {
          const inTurn = cid === turnSpeaker;
          setCharState(cid, inTurn ? viseme : '0_closed', inTurn ? turnEmotion : 'neutral', inTurn, inTurn ? turnFx : '', nowMs);
        });
      } else if (turnSpeaker) {
        Object.keys(CHAR_META).forEach(cid => {
          const inTurn = cid === turnSpeaker;
          setCharState(cid, '0_closed', inTurn ? turnEmotion : 'neutral', inTurn, inTurn ? turnFx : '', nowMs);
        });
      } else {
        Object.keys(CHAR_META).forEach(cid => setCharState(cid, '0_closed', 'neutral', false, '', nowMs));
      }

      // 4. Middle Karaoke Subtitles
      if (karaokeLine && speakerPill) {
        if (activeSeg) {
          const meta = CHAR_META[activeSeg.speaker] || CHAR_META.dugongbooks;
          speakerPill.textContent = meta.name;
          speakerPill.style.borderColor = meta.color;
          speakerPill.classList.add('visible');
          karaokeLine.innerHTML = (activeSeg.words || []).map(w => {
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
      if (!lastRaf) lastRaf = ts;
      const dt = Math.min(0.1, (ts - lastRaf) / 1000);
      lastRaf = ts;

      if (isPlaying) {
        const baseAudioDur = (hasAudio && audioEl.duration && isFinite(audioEl.duration)) ? audioEl.duration : (project?.duration || 40);
        const dialogueEnd = allWords.length > 0 ? allWords[allWords.length - 1].end : baseAudioDur;
        const totalDur = Math.max(baseAudioDur, dialogueEnd) + OUTRO_GLIDE_SEC + OUTRO_HOLD_SEC;

        if (hasAudio && !audioEl.paused && !audioEl.ended && virtualTime < baseAudioDur) {
          virtualTime = audioEl.currentTime;
        } else {
          // Continue smoothly through the 3-second post-dialogue CTA glide!
          virtualTime += dt;
          if (virtualTime >= totalDur) {
            virtualTime = totalDur;
            isPlaying = false;
            updatePlayBtn();
          }
        }
      }
      renderFrame(virtualTime, ts);
      requestAnimationFrame(loop);
    }

    function updatePlayBtn() {
      if (playBtn) playBtn.textContent = isPlaying ? '⏸ 일시정지' : '▶ 파일럿 쇼츠 재생';
    }

    function togglePlay() {
      isPlaying = !isPlaying;
      if (hasAudio) {
        if (isPlaying) {
          if (virtualTime >= (project?.duration || 53) - 0.1) virtualTime = 0;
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
        virtualTime = 0;
        currentGraphicIdx = -1;
        if (hasAudio) audioEl.currentTime = 0;
        renderFrame(0, performance.now());
      });
    }
    if (seekSlider) {
      seekSlider.addEventListener('input', () => {
        virtualTime = parseFloat(seekSlider.value) || 0;
        if (hasAudio) audioEl.currentTime = virtualTime;
        currentGraphicIdx = -1;
        renderFrame(virtualTime, performance.now());
      });
    }

    document.querySelectorAll('[data-mode]').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('[data-mode]').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        lipsyncMode = btn.dataset.mode;
      });
    });

    document.querySelectorAll('[data-theme]').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('[data-theme]').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        stage.classList.remove('theme-light', 'theme-dark');
        stage.classList.add(btn.dataset.theme);
      });
    });

    document.querySelectorAll('[data-toggle-char]').forEach(btn => {
      btn.addEventListener('click', () => {
        btn.classList.toggle('active');
        const cid = btn.dataset.toggleChar;
        slots[cid].el.classList.toggle('hidden-char', !btn.classList.contains('active'));
      });
    });

    const sizeSlider = document.getElementById('sizeSlider');
    const sizeVal = document.getElementById('sizeVal');
    if (sizeSlider) {
      sizeSlider.addEventListener('input', () => {
        dock.style.setProperty('--char-size', `${sizeSlider.value}px`);
        if (sizeVal) sizeVal.textContent = `${sizeSlider.value}px`;
      });
    }

    const liftSlider = document.getElementById('liftSlider');
    const liftVal = document.getElementById('liftVal');
    if (liftSlider) {
      liftSlider.addEventListener('input', () => {
        dock.style.setProperty('--active-scale', liftSlider.value);
        if (liftVal) liftVal.textContent = `${parseFloat(liftSlider.value).toFixed(2)}x`;
      });
    }

    const bannerToggle = document.getElementById('bannerToggle');
    const tornBannerWrap = document.getElementById('tornBannerWrap');
    if (bannerToggle && tornBannerWrap) {
      bannerToggle.addEventListener('click', () => {
        bannerToggle.classList.toggle('active');
        tornBannerWrap.classList.toggle('hidden', !bannerToggle.classList.contains('active'));
      });
    }

    const karaokeToggle = document.getElementById('karaokeToggle');
    if (karaokeToggle) {
      karaokeToggle.addEventListener('click', () => {
        karaokeToggle.classList.toggle('active');
        karaokeWrap.classList.toggle('hidden', !karaokeToggle.classList.contains('active'));
      });
    }

    const fxToggle = document.getElementById('fxToggle');
    if (fxToggle) {
      fxToggle.addEventListener('click', () => {
        fxToggle.classList.toggle('active');
        fxEnabled = fxToggle.classList.contains('active');
      });
    }

    const sfxToggle = document.getElementById('sfxToggle');
    if (sfxToggle) {
      sfxToggle.addEventListener('click', () => {
        sfxToggle.classList.toggle('active');
        sfxEnabled = sfxToggle.classList.contains('active');
        if (sfxEnabled) playSfx('cta');
      });
    }

    const blinkToggle = document.getElementById('blinkToggle');
    if (blinkToggle) {
      blinkToggle.addEventListener('click', () => {
        blinkToggle.classList.toggle('active');
        blinkEnabled = blinkToggle.classList.contains('active');
      });
    }

    const jsonInput = document.getElementById('jsonFileInput');
    if (jsonInput) {
      jsonInput.addEventListener('change', async (e) => {
        const f = e.target.files[0];
        if (!f) return;
        loadProjectData(JSON.parse(await f.text()));
      });
    }
    const audioInput = document.getElementById('audioFileInput');
    if (audioInput) {
      audioInput.addEventListener('change', (e) => {
        const f = e.target.files[0];
        if (!f) return;
        audioEl.src = URL.createObjectURL(f);
        hasAudio = true;
      });
    }

    function updateObsScale() {
      if (!document.body.classList.contains('obs-mode')) {
        stage.style.removeProperty('--obs-scale');
        return;
      }
      const scale = Math.min(window.innerWidth / 480, window.innerHeight / 853.3333);
      stage.style.setProperty('--obs-scale', scale.toFixed(6));
    }

    function enterObsMode() {
      document.body.classList.add('obs-mode');
      updateObsScale();
      if (obsToast && params.get('obs') !== '1') {
        obsToast.classList.add('show');
        setTimeout(() => obsToast.classList.remove('show'), 2500);
      }
    }
    window.addEventListener('resize', updateObsScale);
    const obsBtn = document.getElementById('obsModeBtn');
    if (obsBtn) obsBtn.addEventListener('click', enterObsMode);

    const copyObsUrlBtn = document.getElementById('copyObsUrlBtn');
    const episodeSelect = document.getElementById('episodeSelect');
    let activeScriptPath = defaultJsonUrl;

    async function loadScriptByUrl(urlPath) {
      activeScriptPath = urlPath;
      isPlaying = false;
      if (hasAudio) audioEl.pause();
      updatePlayBtn();
      try {
        const res = await fetch(urlPath + '?t=' + Date.now());
        loadProjectData(await res.json());
      } catch (err) {
        if (statusLine) statusLine.textContent = `✖ JSON 로드 실패: ${err.message}`;
      }
    }

    // Load manifest for instant 1-click switching across all 13 Shorts!
    if (episodeSelect) {
      try {
        const mRes = await fetch('data/shorts_hooks/manifest.json?t=' + Date.now());
        if (mRes.ok) {
          const list = await mRes.json();
          episodeSelect.innerHTML = list.map(it => `<option value="${it.json}">${it.label}</option>`).join('');
          episodeSelect.addEventListener('change', () => {
            loadScriptByUrl(episodeSelect.value);
          });
        }
      } catch (_) {}
    }

    if (copyObsUrlBtn) {
      copyObsUrlBtn.addEventListener('click', () => {
        const u = new URL(window.location.href);
        u.searchParams.set('script', activeScriptPath);
        u.searchParams.set('obs', '1');
        u.searchParams.set('autoplay', '1');
        navigator.clipboard.writeText(u.toString()).then(() => {
          if (statusLine) statusLine.textContent = `✔ OBS URL 복사됨: ${u.toString()}`;
        });
      });
    }

    window.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && document.body.classList.contains('obs-mode')) {
        document.body.classList.remove('obs-mode');
      } else if (e.code === 'Space' && e.target.tagName !== 'INPUT' && e.target.tagName !== 'BUTTON' && e.target.tagName !== 'SELECT') {
        e.preventDefault();
        togglePlay();
      }
    });

    const params = new URLSearchParams(window.location.search);
    const jsonUrl = params.get('script') || defaultJsonUrl;
    if (episodeSelect && [...episodeSelect.options].some(o => o.value === jsonUrl)) {
      episodeSelect.value = jsonUrl;
    }
    await loadScriptByUrl(jsonUrl);

    if (params.get('theme') === 'dark') {
      stage.classList.remove('theme-light');
      stage.classList.add('theme-dark');
    }
    if (params.get('mode')) lipsyncMode = params.get('mode');
    if (params.get('obs') === '1') enterObsMode();
    if (params.get('autoplay') === '1') {
      const delayMs = parseInt(params.get('delay') || '0', 10);
      const startNow = () => {
        virtualTime = 0;
        isPlaying = true;
        if (hasAudio) {
          audioEl.currentTime = 0;
          audioEl.play().catch(() => {});
        }
        updatePlayBtn();
      };
      if (delayMs > 0) setTimeout(startNow, delayMs);
      else startNow();
    }

    requestAnimationFrame(loop);
  };
})();
