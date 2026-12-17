import { createKaraokeController } from './karaoke.js';

function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function extractYoutubeId(input) {
  const s = (input || '').trim();
  if (!s) return '';
  if (/^[a-zA-Z0-9_-]{11}$/.test(s)) return s;
  const m = s.match(/(?:v=|youtu\.be\/|embed\/|shorts\/)([a-zA-Z0-9_-]{11})/);
  return m ? m[1] : '';
}

export function openVideoModal(passage, allPassagesMeta, mountEl, onClose, onSelectPassageFile) {
  const storageKey = `yt_override_${passage.id}`;
  const overrides = JSON.parse(localStorage.getItem(storageKey) || '{}');

  const m = passage.media || {};
  let conceptId = overrides.conceptId || m.youtubeConceptId || '';
  let qaId = overrides.qaId || m.youtubeQaId || '';
  let activeTrack = 'concept'; // concept | qa
  let autoContinue = true;

  function render() {
    const activeId = activeTrack === 'concept' ? conceptId : qaId;
    const playlistIds = [conceptId, qaId].filter(Boolean);
    const embedSrc = activeId
      ? `https://www.youtube.com/embed/${activeId}?rel=0&autoplay=1${autoContinue && playlistIds.length > 1 ? `&playlist=${playlistIds.join(',')}` : ''}`
      : '';

    mountEl.innerHTML = `
      <div class="studio-modal">
        <div class="studio-modal-bar">
          <div class="studio-bar-left">
            <span class="studio-badge">🎬 유튜브 [독서탐험대] 영상 학습</span>
            <strong>${escapeHtml(passage.title)}</strong>
          </div>
          <div class="studio-bar-controls">
            <label class="inline-check"><input type="checkbox" id="ytAutoCheck" ${autoContinue ? 'checked' : ''} /> 연속 시청</label>
            <button class="sm-close-btn" id="ytCloseBtn">✕ 닫기</button>
          </div>
        </div>
        <div class="studio-center-body media-body">
          <div class="media-track-tabs">
            <button class="sm-btn ${activeTrack === 'concept' ? 'primary' : ''}" id="ytTrackConcept">① 개념 설명 영상 ${conceptId ? '✅' : '(링크 대기)'}</button>
            <button class="sm-btn ${activeTrack === 'qa' ? 'primary' : ''}" id="ytTrackQa">② 전체 개념 Q&amp;A 문답 영상 ${qaId ? '✅' : '(링크 대기)'}</button>
          </div>

          ${
            embedSrc
              ? `<div class="yt-frame-wrap">
                  <iframe src="${embedSrc}" title="독서탐험대 유튜브 영상" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
                </div>`
              : `<div class="media-placeholder">
                  <div style="font-size:36px;margin-bottom:8px;">📺</div>
                  <h3>유튜브 [독서탐험대] 일부공개 영상 링크를 연결해 주세요</h3>
                  <p>노트북LM에서 생성한 <strong>${activeTrack === 'concept' ? '① 개념 설명 영상' : '② 전체 개념 Q&A 문답 영상'}</strong>을 유튜브에 일부공개로 올린 뒤, 아래에 링크를 붙여넣으면 즉시 임베딩되어 연속 시청할 수 있습니다.</p>
                </div>`
          }

          <div class="media-link-form">
            <input type="text" id="ytConceptInput" placeholder="① 개념 설명 영상 유튜브 URL 또는 ID" value="${escapeHtml(conceptId)}" />
            <input type="text" id="ytQaInput" placeholder="② 전체 개념 Q&A 영상 유튜브 URL 또는 ID" value="${escapeHtml(qaId)}" />
            <button class="sm-btn primary" id="ytSaveLinksBtn">링크 저장 &amp; 재생</button>
          </div>

          <div class="playlist-strip">
            <div class="playlist-title">📋 전체 지문 연속 시청 목록</div>
            <div class="playlist-items">
              ${allPassagesMeta
                .map(
                  (item) => `
                <button class="pl-item ${item.id === passage.id ? 'active' : ''}" data-pl-file="${item.file}">
                  [${escapeHtml(item.code)}] ${escapeHtml(item.title)}
                </button>`
                )
                .join('')}
            </div>
          </div>
        </div>
      </div>
    `;

    document.getElementById('ytCloseBtn')?.addEventListener('click', onClose);
    document.getElementById('ytAutoCheck')?.addEventListener('change', (e) => { autoContinue = e.target.checked; });
    document.getElementById('ytTrackConcept')?.addEventListener('click', () => { activeTrack = 'concept'; render(); });
    document.getElementById('ytTrackQa')?.addEventListener('click', () => { activeTrack = 'qa'; render(); });
    document.getElementById('ytSaveLinksBtn')?.addEventListener('click', () => {
      conceptId = extractYoutubeId(document.getElementById('ytConceptInput').value);
      qaId = extractYoutubeId(document.getElementById('ytQaInput').value);
      localStorage.setItem(storageKey, JSON.stringify({ conceptId, qaId }));
      render();
    });
    mountEl.querySelectorAll('[data-pl-file]').forEach((btn) => {
      btn.addEventListener('click', () => {
        onClose();
        onSelectPassageFile(btn.dataset.plFile, 'video');
      });
    });
  }

  render();
}

const COMIC_VERSIONS = [
  { key: 'c100', label: '🤣 코믹 100 (기본)' },
  { key: 'c200', label: '🤣🤣 코믹 200 (하이텐션)' },
  { key: 'c300', label: '🤣🤣🤣 코믹 300 (초폭주)' },
];

let readyStagesCache = null;
async function loadReadyStagesSet() {
  if (readyStagesCache) return readyStagesCache;
  try {
    const res = await fetch('data/webtoon/ready_stages.json', { cache: 'no-cache' });
    if (res.ok) {
      const json = await res.json();
      readyStagesCache = new Map((json.episodes || []).map((e) => [e.id, e]));
      return readyStagesCache;
    }
  } catch {}
  readyStagesCache = new Map([
    ['p009_sq3r', { ep: 1, id: 'p009_sq3r' }],
    ['p011_logic_husserl', { ep: 2, id: 'p011_logic_husserl' }],
    ['p013_fiction_walton', { ep: 3, id: 'p013_fiction_walton' }],
    ['l001_theater', { ep: 4, id: 'l001_theater' }],
    ['p017_current_density', { ep: 5, id: 'p017_current_density' }],
  ]);
  return readyStagesCache;
}

export function openPodcastModal(passage, allPassagesMeta, mountEl, onClose, onSelectPassageFile) {
  const m = passage.media || {};
  const versions = {
    c100: (m.audioVersions && m.audioVersions.c100) || (m.audioSrc ? { src: m.audioSrc, title: m.audioTitle || `${passage.title} (코믹 100)` } : null),
    c200: (m.audioVersions && m.audioVersions.c200) || null,
    c300: (m.audioVersions && m.audioVersions.c300) || null,
  };

  let activeVer = versions.c300 ? 'c300' : versions.c100 ? 'c100' : versions.c200 ? 'c200' : 'c300';
  let localOverrideSrc = '';
  let speed = 1.0;
  let autoContinue = true;
  let karaokeCtrl = null;
  let readyMap = readyStagesCache || new Map();

  function onKeySkip(e) {
    const audioEl = document.getElementById('podAudioEl');
    if (!audioEl || e.target.tagName === 'INPUT') return;
    if (e.key === 'ArrowLeft') {
      e.preventDefault();
      audioEl.currentTime = Math.max(0, audioEl.currentTime - 5);
    } else if (e.key === 'ArrowRight') {
      e.preventDefault();
      audioEl.currentTime = Math.min(audioEl.duration || audioEl.currentTime + 5, audioEl.currentTime + 5);
    }
  }
  window.addEventListener('keydown', onKeySkip);

  function closeClean() {
    window.removeEventListener('keydown', onKeySkip);
    if (karaokeCtrl) { karaokeCtrl.destroy(); karaokeCtrl = null; }
    onClose();
  }

  function render() {
    const curIdx = allPassagesMeta.findIndex((x) => x.id === passage.id);
    const nextItem = curIdx >= 0 && curIdx + 1 < allPassagesMeta.length ? allPassagesMeta[curIdx + 1] : null;
    const activeData = versions[activeVer];
    const currentSrc = localOverrideSrc || (activeData && activeData.src) || '';
    const currentTitle = (activeData && activeData.title) || `듀공북스님 × 미니미니 | ${passage.title}`;

    const curReady = readyMap.get(passage.id);
    const readyCount = readyMap.size;
    const previewHref = curReady
      ? `stage_preview.html?id=${encodeURIComponent(passage.id)}`
      : `stage_preview.html`;

    mountEl.innerHTML = `
      <div class="studio-modal">
        <div class="studio-modal-bar">
          <div class="studio-bar-left">
            <span class="studio-badge">🎧 AI 오디오 팟캐스트</span>
            <strong>${escapeHtml(passage.title)}</strong>
          </div>
          <div class="studio-bar-controls">
            <a href="${previewHref}" target="_blank" rel="noopener" class="sm-btn primary" style="text-decoration:none;background:linear-gradient(135deg,#f97316,#ea580c);border-color:#fb923c;color:#fff;font-weight:800;">
              ${curReady ? `🎬 녹화 레이아웃 미리보기·편집 (${curReady.ep}화)` : `🎬 준비된 녹화 미리보기·편집 (${readyCount}편)`}
            </a>
            <label class="inline-check"><input type="checkbox" id="podAutoCheck" ${autoContinue ? 'checked' : ''} /> 다음 지문 연속 청취</label>
            <button class="sm-close-btn" id="podCloseBtn">✕ 닫기</button>
          </div>
        </div>
        <div class="studio-center-body media-body">
          <div class="media-track-tabs">
            ${COMIC_VERSIONS.map(
              (v) => `
              <button class="sm-btn ${activeVer === v.key ? 'primary' : ''}" data-pod-ver="${v.key}">
                ${v.label} ${versions[v.key]?.src ? '✅' : '(제작 대기)'}
              </button>`
            ).join('')}
            ${
              curReady
                ? `<a href="${previewHref}" target="_blank" rel="noopener" class="sm-btn" style="text-decoration:none;background:#0f172a;color:#fde047;border:1.5px solid #f97316;font-weight:800;">
                    🎬 녹화 레이아웃 미리보기 · 편집창 열기 ↗
                  </a>`
                : ''
            }
          </div>

          <div class="podcast-hero">
            <div class="pod-avatars">🎙️ 듀공북스님(아빠) × 미니미니(딸) 순수 1:1 반말 대담</div>
            <h3>${escapeHtml(currentTitle)}</h3>
            <p class="pod-sub">${escapeHtml(passage.part)} · ${escapeHtml(passage.textbookRef)}</p>
            ${
              currentSrc
                ? `<audio id="podAudioEl" controls autoplay preload="metadata" src="${escapeHtml(currentSrc)}" style="width:100%;margin-top:16px;"></audio>
                   <div class="pod-seek-row">
                     <button class="sm-btn" data-skip="-15">⏪ -15초</button>
                     <button class="sm-btn primary" data-skip="-5">⏪ -5초</button>
                     <button class="sm-btn" id="podPlayPauseBtn">⏯ 재생/일시정지</button>
                     <button class="sm-btn primary" data-skip="5">+5초 ⏩</button>
                     <button class="sm-btn" data-skip="15">+15초 ⏩</button>
                   </div>
                   <div class="pod-speed-row">
                     ${[0.75, 1.0, 1.25, 1.5, 1.75, 2.0]
                       .map((sp) => `<button class="sm-btn ${speed === sp ? 'primary' : ''}" data-speed="${sp}">${sp}x</button>`)
                       .join('')}
                   </div>
                   <div style="font-size:12px;color:#64748b;margin-top:8px;">키보드 단축키: ← (-5초) / → (+5초)</div>
                   <div id="podKaraokeMount"></div>`
                : `<div class="media-placeholder" style="margin-top:16px;">
                    <p><strong>${escapeHtml(COMIC_VERSIONS.find((x) => x.key === activeVer)?.label || '')}</strong> 오디오가 아직 생성 중이거나 대기 중입니다.</p>
                    <label class="sm-btn primary" style="display:inline-block;margin-top:12px;cursor:pointer;">
                      📂 로컬 오디오 파일 바로 불러와 재생
                      <input type="file" id="podLocalFile" accept="audio/*" style="display:none;" />
                    </label>
                  </div>`
            }
          </div>

          <div class="playlist-strip">
            <div class="playlist-title" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
              <span>🎧 팟캐스트 연속 청취 플레이리스트 <small style="color:#f97316;font-weight:700;">(🎬 표시 = 녹화 레이아웃 준비 완료)</small></span>
              <a href="${previewHref}" target="_blank" rel="noopener" style="font-size:12.5px;font-weight:800;color:#ea580c;text-decoration:none;">🎬 녹화 레이아웃 미리보기·편집 스튜디오 열기 ↗</a>
            </div>
            <div class="playlist-items">
              ${allPassagesMeta
                .map(
                  (item) => {
                    const st = readyMap.get(item.id);
                    return `
                <button class="pl-item ${item.id === passage.id ? 'active' : ''}" data-pl-file="${item.file}">
                  ${st ? '🎬 ' : ''}[${escapeHtml(item.code)}] ${escapeHtml(item.title)}
                </button>`;
                  }
                )
                .join('')}
            </div>
          </div>
        </div>
      </div>
    `;

    document.getElementById('podCloseBtn')?.addEventListener('click', closeClean);
    document.getElementById('podAutoCheck')?.addEventListener('change', (e) => { autoContinue = e.target.checked; });

    mountEl.querySelectorAll('[data-pod-ver]').forEach((btn) => {
      btn.addEventListener('click', () => {
        activeVer = btn.dataset.podVer;
        localOverrideSrc = '';
        render();
      });
    });

    document.getElementById('podLocalFile')?.addEventListener('change', (e) => {
      const f = e.target.files?.[0];
      if (f) {
        localOverrideSrc = URL.createObjectURL(f);
        render();
      }
    });

    if (karaokeCtrl) { karaokeCtrl.destroy(); karaokeCtrl = null; }
    const audioEl = document.getElementById('podAudioEl');
    if (audioEl) {
      const kMount = document.getElementById('podKaraokeMount');
      if (kMount && !localOverrideSrc) {
        karaokeCtrl = createKaraokeController(kMount, audioEl, { theme: 'light' });
        karaokeCtrl.load(passage.id, activeVer);
      }
      audioEl.playbackRate = speed;
      audioEl.addEventListener('ended', () => {
        if (autoContinue && nextItem) {
          closeClean();
          onSelectPassageFile(nextItem.file, 'podcast');
        }
      });

      mountEl.querySelectorAll('[data-skip]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const delta = Number(btn.dataset.skip);
          const target = Math.max(0, Math.min(audioEl.duration || audioEl.currentTime + delta, audioEl.currentTime + delta));
          audioEl.currentTime = target;
        });
      });

      document.getElementById('podPlayPauseBtn')?.addEventListener('click', () => {
        if (audioEl.paused) audioEl.play();
        else audioEl.pause();
      });
    }

    mountEl.querySelectorAll('[data-speed]').forEach((btn) => {
      btn.addEventListener('click', () => {
        speed = Number(btn.dataset.speed);
        const el = document.getElementById('podAudioEl');
        if (el) el.playbackRate = speed;
        mountEl.querySelectorAll('[data-speed]').forEach((b) => b.classList.remove('primary'));
        btn.classList.add('primary');
      });
    });

    mountEl.querySelectorAll('[data-pl-file]').forEach((btn) => {
      btn.addEventListener('click', () => {
        closeClean();
        onSelectPassageFile(btn.dataset.plFile, 'podcast');
      });
    });
  }

  render();
  if (!readyStagesCache) {
    loadReadyStagesSet().then((map) => {
      readyMap = map;
      if (document.getElementById('podCloseBtn')) render();
    });
  }
}
