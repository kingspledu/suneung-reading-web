function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

export function openSlidesBlogModal(passage, mountEl, onClose) {
  const slides = passage.slides || [];
  const m = passage.media || {};
  const comics = m.comicImages || [];
  const infos = m.infographicImages || [];

  mountEl.innerHTML = `
    <div class="studio-modal">
      <div class="studio-modal-bar">
        <div class="studio-bar-left">
          <span class="studio-badge">📑 블로그형 슬라이드 · 웹툰 · 인포그래픽</span>
          <strong>${escapeHtml(passage.title)}</strong>
        </div>
        <div class="studio-bar-controls">
          <button class="sm-btn" id="slidesPrintBtn">🖨️ 인쇄 / PDF</button>
          <button class="sm-close-btn" id="slidesCloseBtn">✕ 본문으로 돌아가기</button>
        </div>
      </div>
      <div class="studio-scroll-body">
        <article class="blog-article">
          <header class="blog-head">
            <div class="doc-part">${escapeHtml(passage.part)} · ${escapeHtml(passage.code)}</div>
            <h1>${escapeHtml(passage.title)} — 핵심 강의 슬라이드</h1>
            <p class="blog-meta">${escapeHtml(passage.textbookRef)} · ${escapeHtml(passage.guideRef)}</p>
          </header>

          ${slides
            .map(
              (sl) => `
            <section class="blog-slide-card">
              <div class="blog-slide-num">SLIDE 0${sl.no}</div>
              <h2>${escapeHtml(sl.title)}</h2>
              ${
                sl.image
                  ? `<img class="blog-slide-img" src="${escapeHtml(sl.image)}" alt="${escapeHtml(sl.title)}" />`
                  : ''
              }
              <ul class="blog-bullets">
                ${(sl.bullets || []).map((b) => `<li>${escapeHtml(b)}</li>`).join('')}
              </ul>
              ${sl.note ? `<div class="blog-note">💡 ${escapeHtml(sl.note)}</div>` : ''}
            </section>`
            )
            .join('')}

          <section class="blog-slide-card">
            <div class="blog-slide-num">WEBTOON &amp; INFOGRAPHIC</div>
            <h2>🎨 한국 웹툰 스타일 만화 · 인포그래픽 갤러리</h2>
            ${
              comics.length || infos.length
                ? [...comics, ...infos]
                    .map((src) => `<img class="blog-slide-img" src="${escapeHtml(src)}" alt="웹툰/인포그래픽" />`)
                    .join('')
                : `<p style="color:#64748b;font-size:14.5px;line-height:1.6;">
                    노트북LM에서 생성한 <strong>한국 웹툰 스타일 만화·인포그래픽·슬라이드 이미지</strong>를 <code>media/slides/${escapeHtml(passage.id)}/</code> 폴더에 넣고 지문 JSON의 <code>slides[].image</code> 또는 <code>media.comicImages</code>에 경로를 등록하면 이 블로그 페이지에 자동으로 고화질로 수록됩니다.
                  </p>`
            }
          </section>
        </article>
      </div>
    </div>
  `;

  document.getElementById('slidesCloseBtn')?.addEventListener('click', onClose);
  document.getElementById('slidesPrintBtn')?.addEventListener('click', () => window.print());
}
