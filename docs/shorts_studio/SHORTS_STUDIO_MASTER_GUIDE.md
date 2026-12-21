# 듀공북스 미니미니 — 3D 치비 키네틱 쇼츠 스튜디오 완벽 재현 마스터 가이드

> 이 문서는 **코믹 300 팟캐스트 롱폼 → 0~3초 즉각 폭소 후킹 쇼츠** 제작 스튜디오의 모든 아키텍처, 에셋, 스크립트, OBS 녹화 세팅을 어느 환경에서나 **100% 동일하게 재현**할 수 있도록 정리한 마스터 매뉴얼입니다.

---

## 1. 공개 웹페이지 & 핵심 진입점
- **통합 키네틱 쇼츠 스튜디오 (13편 탑재)**: `https://kingspledu.github.io/suneung-reading-web/shorts_kinetic_studio.html`
- **재현 허브 & 리소스 아카이브 페이지**: `https://kingspledu.github.io/suneung-reading-web/shorts_studio_docs.html`
- **단독 립싱크 테스트 페이지 (2 / 4 / 6단계)**:
  - `chibi_lipsync_2step.html` (PNGTuber `닫힘 ↔ 벌림`)
  - `chibi_lipsync_4step.html` (키네틱 4단계)
  - `chibi_lipsync_6step.html` (한글 모음 분해 6단계 정밀 바이심)

---

## 2. 화면 3단 아키텍처 (`1080 × 1920`, 9:16)
1. **최상단 후킹 배너 (`media/branding/chibi3d/banner_torn_paper_top.png`)**: Torn Paper 콜라주 스타일 `"예비 고3 주목! 국어·문해력 올리려면 꼭 봐야 할 영상"` 투명 RGBA 배너.
2. **ZONE 1 · 상단 NotebookLM 스타일 키네틱 그래픽 (`shorts_kinetic_studio.js`)**:
   - 6대 재사용 모듈: `hook_title` (0.25s 즉각 스탬프) · `metric_bar` · `compare_split` · `myth_truth` (SVG 빨간 취소선 드로잉) · `step_flow` · `cta_bridge`
   - **최상단 독립 CTA 레이어 (`#ctaFloatOverlay`, `z-index: 90`)**: `Nanum Brush Script` 대형 손글씨 + 노란 형광펜 띠 + 대사 종료 후 **3.0초 하강 → 2.4초 키네틱 바운스 + Web Audio 차임 효과음**.
3. **ZONE 2 · 중앙 WhisperX 단어 단위 노래방 자막**: 화자 컬러 배지 + 발화 단어 하이라이트.
4. **ZONE 3 · 하단 3D 치비 36표정 모듈 리깅 & Match & Move 도크**:
   - **하단 0px 고정 스케일업 (`transform-origin: center bottom`)**: `speakerBlocks[]`로 같은 화자의 연속 문장을 병합해 **화자가 바뀔 때만** 확대(`1.26x`)·축소(`0.86x`) 전환.
   - **대사 없는 인물 자동 OFF**: 로드된 JSON에 대사가 없는 캐릭터는 자동 숨김.
   - **36표정 모듈 리깅**: 하안면 6입모양(`0_closed`, `1_a`, `2_eo`, `3_i`, `4_u`, `5_reaction`) × 상안면 6눈·눈썹 알파 레이어(`eyes_blink`, `eyes_frustrated`, `eyes_surprised`, `eyes_curious`, `eyes_happy`, `eyes_smug`) + 독립 자동 눈 깜빡임 + 중앙 안쪽 방향 감정 FX 배지.

---

## 3. 새 에피소드 추가 및 100% 재현 절차

### Step 1. 3D 치비 스프라이트 재추출 (필요 시)
- 원본 3×2 시트 위치: `media/branding/chibi3d/raw_sheets/`
- 추출 스크립트: `work/shorts_pipeline/extract_chibi_sprites.py`
  ```powershell
  python work/shorts_pipeline/extract_chibi_sprites.py
  ```
- 출력: `media/branding/chibi3d/sprites/{dugongbooks,minimini,sofa_friend}/` (`512×512` 바닥 밀착 RGBA PNG 36장)

### Step 2. WhisperX 단어 단위 자막 추출 (신규 오디오일 때)
```powershell
python work/whisperx_to_lipsync.py media/audio/새오디오.m4a -o data/subtitles/새오디오.json --speaker dugongbooks
```

### Step 3. 0~3초 훅 + 자연스러운 점프컷 일괄 빌드 & 5ms 싱크 검증
- 스크립트: `work/shorts_pipeline/build_smooth_jumpcut_shorts.py`
- 핵심 규칙:
  - `0.45초` 이하 자연스러운 호흡은 자르지 않고 원음 그대로 유지
  - `0.45초` 초과 긴 묵음만 `0.22초`(같은 화자) / `0.30초`(화자 전환)로 압축 + `25ms acrossfade`
  - 구간별 독립 `-ss/-to/-i` 입력으로 콜드오픈 역방향 시크 오류 원천 차단
  - 빌드 후 모든 `.m4a` 길이 vs JSON `duration` 오차 `≤ 0.01s` 자동 검증
  ```powershell
  python work/shorts_pipeline/build_smooth_jumpcut_shorts.py
  ```

### Step 4. OBS Browser Source 원클릭 녹화
1. 스튜디오에서 에피소드 선택 → **`📋 OBS Browser Source URL 복사`** 클릭
2. OBS에서 **브라우저 소스** 추가:
   - URL: `https://kingspledu.github.io/suneung-reading-web/shorts_kinetic_studio.html?script=data/shorts_hooks/<에피소드>.json&obs=1&autoplay=1`
   - 너비 `1080` × 높이 `1920`, FPS `60`
   - **OBS를 통해 오디오 제어(`reroute_audio=true`)** 체크 → 데스크톱/마이크 잡음 0%로 팟캐스트 음성 + 효과음까지 100% 녹음

---

## 4. 관련 문서
- [33편 코믹 300 웃음포인트 마스터 카탈로그](COMIC300_COMEDY_HOOKS_MASTER.md)
- [통합 키네틱 쇼츠 스튜디오 설계서](PLAN_SHORTS_KINETIC_STUDIO.md)
- [0~3초 즉각 폭소 후킹 리엔지니어링 계획서](PLAN_3SEC_HOOK.md)
