# 듀공북스 미니미니 — 프로젝트 & 채팅 완벽 인수인계 마스터 문서 (`HANDOFF_MASTER.md`)

> **새 PC에서 Antigravity 새 채팅창을 열었을 때 이 파일 하나만 읽히면 기존 작업 맥락·규칙·계정·파이프라인이 100% 복원됩니다.**

---

## 1. 프로젝트 개요 & 핵심 경로
- **로컬 프로젝트 폴더:** `%USERPROFILE%\.gemini\antigravity\scratch\suneung-reading-web`
- **GitHub 저장소:** `https://github.com/kingspledu/suneung-reading-web` (branch `main`)
- **GitHub Pages 공개 서비스:**
  - 메인 학습실: https://kingspledu.github.io/suneung-reading-web/
  - 코믹 300 전용: https://kingspledu.github.io/suneung-reading-web/comic300.html
  - 컷·자막 검수/편집창: https://kingspledu.github.io/suneung-reading-web/stage_preview.html
  - 무료 A4 한자 워크시트 자료실: https://kingspledu.github.io/suneung-reading-web/hanja_worksheets.html
  - 공식 캐릭터 시트: https://kingspledu.github.io/suneung-reading-web/characters.html
  - 전체 작업물 & 재현 리소스 공개 아카이브: https://kingspledu.github.io/suneung-reading-web/archive.html

---

## 2. 절대 불변 캐릭터 설정 & 제작 원칙
1. **듀공북스 (아빠):** 40대 한국인 아빠, 영어강사/프로그래머, **177cm +10kg 건강하게 벌크업된 듬직한 체격**, 옆머리 3mm 투블럭 맨번, **검정 뿔테 안경**, **수염 0%(깔끔한 턱선)·미소 옆 옅은 팔자주름**, 검정 라운드티/후드티 + 청바지 + 갈색 로퍼. *(공식 바이블 기준: `https://kingspledu.github.io/suneung-reading-web/characters.html`, 구버전 머리 위 선글라스·수염 설정 영구 폐기)*
2. **미니미니 (딸):** 스타일리시한 고1 딸, 긴 생머리, 초미녀, 왈가닥 성격.
3. **소파 친구 (미스터리 캐릭터):** 소파에 앉아 있는 초미녀 친구 — **이름과 정체는 모든 SNS/유튜브/웹에서 100% 비밀 유지 (바이럴 떡밥)**.
4. **금지 표현 (절대 사용 금지):** `걸그룹 센터 친구`, `시트콤 독서 특강`, 유튜브 설명란 내 웹 학습실 주소.
5. **화풍:** 화려한 한국 웹툰 애니메이션 스타일.
6. **음성 원칙:** Veo 영상 생성 시 자동 음성은 100% 제거하고 반드시 검증된 원본 팟캐스트 오디오(`media/audio/*_c300.ogg` / `.m4a`)만 사용.
7. **OBS 녹화 원칙:** 사용자가 명시적으로 지시할 때만 OBS 실행 (QSV 15Mbps 60fps, Browser Source `reroute_audio=true`로 데스크톱/마이크 유입 0%).
8. **시각 검수 원칙:** 모든 영상·PDF·이미지는 결과물 프레임/페이지 그리드를 추출해 직접 `read_file`로 눈으로 검수한 뒤 보고.
9. **6~33화 제로드리프트 원칙:** `DIR[]`과 `segs[]`를 절대 분리하지 말고 `{ segStart, segEnd, subtitleText, kind, prompt }` 단위로 원자 바인딩 후 `work/verify_episode_sync.py` 통과 필수.

---

## 3. 공식 SNS 채널 & 브랜딩 에셋 현황
- **전용 웹툰 브랜딩 이미지 5종:** `media/branding/sns/` (`avatar_sns_1080x1080.jpg`, `banner_x_1500x500.jpg`, `banner_fb_1640x624.jpg`, `banner_linkedin_1584x396.jpg`, `banner_naver_1920x480.jpg`)
- **유튜브 채널:** https://www.youtube.com/@dugongminimini (Channel ID: `UCSkJ3VIoskAvUl7ZYMyXKSQ`, 재생목록: `수능특강 뽀개기`)
- **틱톡:** https://www.tiktok.com/@dugongminimini
- **인스타그램:** https://www.instagram.com/dugongminimini/ (기존 `page2edu.official` 전환 완료)
- **쓰레드:** https://www.threads.com/@page2edu.official (1화 한자 워크시트 4장 카드뉴스 게시 완료)
- **X (트위터):** `@dugongminimini` (SEO 프로필·배너·1화 한자 워크시트 4장 카드뉴스 게시 완료)
- **페이스북 페이지:** https://www.facebook.com/profile.php?id=61597459032445 (`듀공북스 미니미니`)
- **링크드인:** https://www.linkedin.com/in/soojung-oh-b63304457/
- **리틀리 (미로그인 상태):** `https://app.litt.ly/login` (기존 `litt.ly/sj1089.official` → 로그인 후 전면 교체 및 인스타 댓글 자동 DM 연동 예정)

---

## 4. 완료된 콘텐츠 자산 목록
### A. 유튜브 본편 (OBS 1080p60) & Veo 60fps 애니메이션 쇼츠 (`9:16` 내부 `1:1` 창)
- **본편 1~5화:** `media/youtube/*_youtube_1080p60.mp4`
  - 2화 (`p011`): https://youtu.be/9IoqIhODX1Y (12/18 19:00)
  - 5화 (`p017`): https://youtu.be/m75ul04XtKg (12/19 11:00)
  - 3화 (`p013`): https://youtu.be/C0Nw63ajGD4 (12/20 11:00)
  - 4화 (`l001`): https://youtu.be/pGg4rYd_qvU (12/21 19:00)
- **Veo 60fps 애니메이션 쇼츠 `S01~S08` (유튜브 업로드 & 예약 완료):**
  - `S01`: https://youtube.com/shorts/hy5uo4OXhJw (12/18 17:00)
  - `S03`: https://youtube.com/shorts/dKJVfxnL1Nk (12/19 09:30)
  - `S02`: https://youtube.com/shorts/XWDVfHqCMFg (12/19 16:30)
  - `S05`: https://youtube.com/shorts/b3LQLVFKgTM (12/20 09:30)
  - `S04`: https://youtube.com/shorts/72H-pCo_eEs (12/20 16:30)
  - `S06`: https://youtube.com/shorts/UATB59_zuIA (12/21 16:30)
  - `S07`: https://youtube.com/shorts/evavXt18wAA (12/21 17:00)
  - `S08`: https://youtube.com/shorts/qdZ9K0s1ZA8 (12/22 16:30)
- **한자 워크시트 홍보 쇼츠 (`S00`):** `media/youtube/shorts/S00_ep01_hanja_worksheet_promo_9x16.mp4` & `_1x1.mp4` (유튜브 일일 한도 해소 후 업로드 필요)

### B. A4 한자 워크시트 PDF (구몬식 100% 충실형)
- **1화 (`SQ3R과 CSQ3R` · 24어 · 26쪽 300 DPI PDF):** `media/worksheets/ep01_p009_sq3r_hanja_worksheet.pdf`
- **자동 출판 엔진:** `work/build_hanja_worksheet.py` + `work/hanja_strokes/` (표준 SVG 획순 캐시)
- **홍보 패키지:** `work/worksheet_promo/card_01~04.jpg` + `work/worksheet_promo/sns_promo_kit.md`

---

## 5. 다음 이어서 진행할 로드맵 (우선순위)
1. **자료별 개별 전용 자료실 분리 (`worksheets/ep01_sq3r.html` ~ `ep05_current_density.html`) + 2화~5화 A4 한자 워크시트 PDF 연속 제작**
2. **한자 쓰기노트 홍보 쇼츠 (`S00` + 2~5화 홍보 쇼츠) 유튜브 업로드 & 향후 전 쇼츠 하단에 무료 PDF 제공 배지 기본 탑재**
3. **리틀리 로그인 후 프로필/버튼 전면 교체 + 인스타그램 댓글 자동 DM(키워드별 전용 PDF 링크 발송) 연동 + 남은 SNS(인스타·틱톡·페북·링크드인·네이버 블로그) 홍보 게시물 배포**
4. **본편 2~5화 한국어 `.srt` 자막 유튜브 등록 & 공개된 쇼츠에 `[관련 동영상]` 본편 연결**
5. **6화~33화 녹화 준비 재개** (`p021`, `l002` Flow 컷 캐시 `work/flow_cache/`에 이미 보관됨)
