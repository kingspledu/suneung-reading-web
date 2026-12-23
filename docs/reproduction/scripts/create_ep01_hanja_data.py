"""
Build the verified 24-word Episode 1 (p009_sq3r: SQ3R과 CSQ3R) Hanja Worksheet Curriculum JSON.
Follows the exact Kumon spiral reinforcement structure:
  - Writing & SVG stroke order for the 2 target Hanja characters
  - Section 1: Target 2 chars + 4 related Suneung Hanja chars (1 blank for active recall)
  - Section 2: 3 compound Hanja words built from those exact chars (reading blanks + definitions)
  - Section 3: 3 contextual sentences (1st = real EBS Suneung passage sentence!) writing Hanja in blanks
  - Bottom upside-down answer key
"""
import json
import pathlib

ROOT = pathlib.Path(r"C:\Users\고보민\.gemini\antigravity\scratch\suneung-reading-web")
OUT_DIR = ROOT / "data" / "worksheets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

EP01_DATA = {
    "episodeId": "ep01_p009_sq3r",
    "episodeLabel": "1화",
    "title": "SQ3R과 CSQ3R",
    "subtitle": "하버드 학습센터가 공개한 '뇌에 강제로 기억시키는' 5단계 독서법",
    "textbookRef": "2027 EBS 수능특강 독서 009~010쪽 (지문으로 이해하기 1)",
    "youtubeUrl": "https://www.youtube.com/@dugongminimini",
    "channelHandle": "@dugongminimini",
    "words": [
        {
            "no": 1, "word": "발생", "hanja": "發生", "star": False, "paragraph": "1문단",
            "chars": [{"ch": "發", "hun": "필", "eum": "발"}, {"ch": "生", "hun": "날", "eum": "생"}],
            "meme": "미니미니: \"발생이 발 냄새 생긴다는 뜻 아냐?\" / 듀공북스: \"필 발(發)에 날 생(生)! 어떤 일이 새로 일어난다는 뜻이야!\"",
            "related": [
                {"ch": "出", "hun": "날", "eum": "출", "blank": False},
                {"ch": "見", "hun": "볼", "eum": "견", "blank": True},
                {"ch": "活", "hun": "살", "eum": "활", "blank": False},
                {"ch": "表", "hun": "겉", "eum": "표", "blank": False},
            ],
            "sec2": [
                {"hanja": "出發", "reading": "출발", "given": "출", "def": "목적지를 향하여 떠남."},
                {"hanja": "發生", "reading": "발생", "given": "", "def": "어떤 일이나 사물이 새로 생겨남."},
                {"hanja": "發見", "reading": "발견", "given": "", "def": "미처 찾아내지 못했거나 알려지지 않은 것을 찾아냄."},
            ],
            "sec3": [
                {"before": "복잡한 글을 읽을 때는 중요한 내용을 놓치는 일이 ", "after": "하기 쉽다.", "reading": "발생", "answer": "發生"},
                {"before": "수능 독서에서 핵심 근거를 빠르게 ", "after": "하는 훈련이 중요하다.", "reading": "발견", "answer": "發見"},
                {"before": "우리 가족은 아침 일찍 도서관을 향해 ", "after": "하였다.", "reading": "출발", "answer": "出發"},
            ],
        },
        {
            "no": 2, "word": "방지", "hanja": "防止", "star": True, "paragraph": "1문단 · 필수",
            "chars": [{"ch": "防", "hun": "막을", "eum": "방"}, {"ch": "止", "hun": "그칠", "eum": "지"}],
            "meme": "듀공북스: \"막을 방(防) 자에 그칠 지(止) 자! 안 좋은 일이 아예 못 일어나게 꽉 막는다는 뜻이야!\"",
            "related": [
                {"ch": "豫", "hun": "미리", "eum": "예", "blank": False},
                {"ch": "禁", "hun": "금할", "eum": "금", "blank": True},
                {"ch": "中", "hun": "가운데", "eum": "중", "blank": False},
                {"ch": "停", "hun": "머무를", "eum": "정", "blank": False},
            ],
            "sec2": [
                {"hanja": "豫防", "reading": "예방", "given": "예", "def": "질병이나 재해가 일어나기 전에 미리 대처하여 막음."},
                {"hanja": "防止", "reading": "방지", "given": "", "def": "어떤 일이나 현상이 일어나지 못하게 막음."},
                {"hanja": "禁止", "reading": "금지", "given": "", "def": "법이나 규칙으로 어떤 행동을 하지 못하게 막음."},
            ],
            "sec3": [
                {"before": "따라서 이러한 일을 ", "after": "하고, 효율적으로 글을 읽기 위한 전략이 필요하다.", "reading": "방지", "answer": "防止"},
                {"before": "시험 기간에는 감기 ", "after": "을 위해 손을 자주 씻어야 한다.", "reading": "예방", "answer": "豫防"},
                {"before": "도서관 열람실 안에서는 큰 소리로 떠드는 것이 ", "after": "되어 있다.", "reading": "금지", "answer": "禁止"},
            ],
        },
        {
            "no": 3, "word": "효율", "hanja": "效率", "star": False, "paragraph": "1문단",
            "chars": [{"ch": "效", "hun": "보람", "eum": "효"}, {"ch": "率", "hun": "비율", "eum": "률"}],
            "meme": "미니미니: \"효율 높인다더니 10분 공부하고 50분 쉬면 어때?\" / 듀공북스: \"보람 효(效)에 비율 률(率)! 들인 노력 대비 성과가 커야지!\"",
            "related": [
                {"ch": "果", "hun": "열매", "eum": "과", "blank": False},
                {"ch": "能", "hun": "능할", "eum": "능", "blank": True},
                {"ch": "比", "hun": "견줄", "eum": "비", "blank": False},
                {"ch": "確", "hun": "굳을", "eum": "확", "blank": False},
            ],
            "sec2": [
                {"hanja": "效果", "reading": "효과", "given": "효", "def": "어떤 목적을 지닌 행위에 의하여 드러나는 보람이나 좋은 결과."},
                {"hanja": "效率", "reading": "효율", "given": "", "def": "들인 노력과 얻은 결과의 비율."},
                {"hanja": "比率", "reading": "비율", "given": "", "def": "다른 수나 양에 대한 어떤 수나 양의 비."},
            ],
            "sec3": [
                {"before": "중요한 내용을 놓치지 않고 ", "after": "적으로 글을 읽는 방법이 필요하다.", "reading": "효율", "answer": "效率"},
                {"before": "SQ3R 독서법은 기억력을 높이는 데 탁월한 ", "after": "가 있다.", "reading": "효과", "answer": "效果"},
                {"before": "올해 수능 국어에서 독서 영역이 차지하는 ", "after": "을 확인했다.", "reading": "비율", "answer": "比率"},
            ],
        },
        {
            "no": 4, "word": "전략", "hanja": "戰略", "star": False, "paragraph": "1문단",
            "chars": [{"ch": "戰", "hun": "싸움", "eum": "전"}, {"ch": "略", "hun": "꾀", "eum": "략"}],
            "meme": "듀공북스: \"싸움 전(戰)에 꾀 략(略)! 수능 지문이라는 보스를 깨기 위한 치밀한 공략법이 바로 전략이야!\"",
            "related": [
                {"ch": "作", "hun": "지을", "eum": "작", "blank": False},
                {"ch": "省", "hun": "덜", "eum": "생", "blank": True},
                {"ch": "術", "hun": "재주", "eum": "술", "blank": False},
                {"ch": "挑", "hun": "돋울", "eum": "도", "blank": False},
            ],
            "sec2": [
                {"hanja": "作戰", "reading": "작전", "given": "작", "def": "싸움이나 일을 치르기 위해 미리 세우는 계획."},
                {"hanja": "戰略", "reading": "전략", "given": "", "def": "목표를 이루기 위해 전체적인 방향과 방법을 짜는 꾀."},
                {"hanja": "省略", "reading": "생략", "given": "", "def": "전체에서 일부분을 줄이거나 빼어 버림."},
            ],
            "sec3": [
                {"before": "이러한 방법의 하나로 읽기 ", "after": " SQ3R이 활용되고 있다.", "reading": "전략", "answer": "戰略"},
                {"before": "우리 팀은 경기 직전에 새로운 공격 ", "after": "을 세웠다.", "reading": "작전", "answer": "作戰"},
                {"before": "요약할 때는 불필요한 세부 사례를 과감히 ", "after": "해야 한다.", "reading": "생략", "answer": "省略"},
            ],
        },
        {
            "no": 5, "word": "활용", "hanja": "活用", "star": False, "paragraph": "1문단",
            "chars": [{"ch": "活", "hun": "살", "eum": "활"}, {"ch": "用", "hun": "쓸", "eum": "용"}],
            "meme": "듀공북스: \"살 활(活)에 쓸 용(用)! 죽은 지식으로 썩히지 말고 살아서 움직이게 써먹으라는 뜻이야!\"",
            "related": [
                {"ch": "生", "hun": "날", "eum": "생", "blank": False},
                {"ch": "利", "hun": "이로울", "eum": "이", "blank": True},
                {"ch": "動", "hun": "움직일", "eum": "동", "blank": False},
                {"ch": "使", "hun": "부릴", "eum": "사", "blank": False},
            ],
            "sec2": [
                {"hanja": "生活", "reading": "생활", "given": "생", "def": "살아서 활동함. 또는 살아가는 일상."},
                {"hanja": "活用", "reading": "활용", "given": "", "def": "충분히 잘 이용함."},
                {"hanja": "利用", "reading": "이용", "given": "", "def": "대상을 필요에 따라 이롭게 씀."},
            ],
            "sec3": [
                {"before": "독자가 자신의 배경지식을 적극적으로 ", "after": "하여 이해도를 높인다.", "reading": "활용", "answer": "活用"},
                {"before": "규칙적인 ", "after": " 습관이 수험생의 체력을 지킨다.", "reading": "생활", "answer": "生活"},
                {"before": "주말에는 시립 도서관을 ", "after": "해서 무료로 공부했다.", "reading": "이용", "answer": "利用"},
            ],
        },
        {
            "no": 6, "word": "개관", "hanja": "槪觀", "star": True, "paragraph": "2문단 · 필수",
            "chars": [{"ch": "槪", "hun": "대강", "eum": "개"}, {"ch": "觀", "hun": "볼", "eum": "관"}],
            "meme": "듀공북스: \"대강 개(槪)에 볼 관(觀)! 드론 띄워서 숲 전체를 한눈에 쫙 훑어보는 게 바로 개관이야!\"",
            "related": [
                {"ch": "要", "hun": "요긴할", "eum": "요", "blank": False},
                {"ch": "察", "hun": "살필", "eum": "찰", "blank": True},
                {"ch": "點", "hun": "점", "eum": "점", "blank": False},
                {"ch": "念", "hun": "생각", "eum": "념", "blank": False},
            ],
            "sec2": [
                {"hanja": "觀察", "reading": "관찰", "given": "관", "def": "사물의 현상을 주의하여 자세히 살펴봄."},
                {"hanja": "槪觀", "reading": "개관", "given": "", "def": "전체의 내용을 대강 살펴봄."},
                {"hanja": "觀點", "reading": "관점", "given": "", "def": "사물이나 현상을 바라보고 생각하는 태도나 방향."},
            ],
            "sec3": [
                {"before": "제목, 소제목, 목차 등을 보면서 글의 핵심 내용을 ", "after": "하고 예측한다.", "reading": "개관", "answer": "槪觀"},
                {"before": "저자의 ", "after": "에서 글을 다시 읽어 보면 숨은 의도가 보인다.", "reading": "관점", "answer": "觀點"},
                {"before": "과학 시간에는 현미경으로 세포의 변화를 자세히 ", "after": "했다.", "reading": "관찰", "answer": "觀察"},
            ],
        },
        {
            "no": 7, "word": "예측", "hanja": "豫測", "star": False, "paragraph": "2문단",
            "chars": [{"ch": "豫", "hun": "미리", "eum": "예"}, {"ch": "測", "hun": "잴", "eum": "측"}],
            "meme": "미니미니: \"치킨 배달 시간 예측하는 건 내가 1등급인데!\" / 듀공북스: \"미리 예(豫)에 잴 측(測)! 글 내용도 그렇게 미리 짐작해 봐!\"",
            "related": [
                {"ch": "習", "hun": "익힐", "eum": "습", "blank": False},
                {"ch": "定", "hun": "정할", "eum": "정", "blank": True},
                {"ch": "報", "hun": "알릴", "eum": "보", "blank": False},
                {"ch": "推", "hun": "밀", "eum": "추", "blank": False},
            ],
            "sec2": [
                {"hanja": "豫習", "reading": "예습", "given": "예", "def": "앞으로 배울 내용을 미리 익힘."},
                {"hanja": "豫測", "reading": "예측", "given": "", "def": "앞으로 일어날 일을 미리 헤아려 짐작함."},
                {"hanja": "測定", "reading": "측정", "given": "", "def": "일정한 양을 기준으로 삼아 대상의 크기나 값을 잼."},
            ],
            "sec3": [
                {"before": "훑어보기는 글의 핵심 내용을 개관하고 ", "after": "해 보는 단계이다.", "reading": "예측", "answer": "豫測"},
                {"before": "수업 전에 10분만 ", "after": "해도 이해 속도가 두 배 빨라진다.", "reading": "예습", "answer": "豫習"},
                {"before": "실험실에서 용액의 정확한 온도를 ", "after": "하였다.", "reading": "측정", "answer": "測定"},
            ],
        },
        {
            "no": 8, "word": "토대", "hanja": "土臺", "star": True, "paragraph": "2문단 · 필수",
            "chars": [{"ch": "土", "hun": "흙", "eum": "토"}, {"ch": "臺", "hun": "받침", "eum": "대"}],
            "meme": "듀공북스: \"흙 토(土)에 받침 대(臺)! 집 짓기 전에 단단하게 다져 놓는 밑바탕이자 기초를 뜻해!\"",
            "related": [
                {"ch": "地", "hun": "땅", "eum": "지", "blank": False},
                {"ch": "舞", "hun": "춤출", "eum": "무", "blank": True},
                {"ch": "國", "hun": "나라", "eum": "국", "blank": False},
                {"ch": "燈", "hun": "등", "eum": "등", "blank": False},
            ],
            "sec2": [
                {"hanja": "土地", "reading": "토지", "given": "토", "def": "사람이 이용하거나 소유하는 땅."},
                {"hanja": "土臺", "reading": "토대", "given": "", "def": "어떤 사물이나 일의 밑바탕이 되는 기초."},
                {"hanja": "舞臺", "reading": "무대", "given": "", "def": "연극이나 음악 따위를 공연하기 위해 꾸며 놓은 단."},
            ],
            "sec3": [
                {"before": "질문하기는 전 단계에서 얻은 정보를 ", "after": "로 질문을 만드는 단계이다.", "reading": "토대", "answer": "土臺"},
                {"before": "배우가 텅 빈 ", "after": " 위에 서자 관객의 상상이 시작되었다.", "reading": "무대", "answer": "舞臺"},
                {"before": "조상들은 비옥한 ", "after": "를 일구어 농사를 지었다.", "reading": "토지", "answer": "土地"},
            ],
        },
        {
            "no": 9, "word": "생성", "hanja": "生成", "star": False, "paragraph": "2문단",
            "chars": [{"ch": "生", "hun": "날", "eum": "생"}, {"ch": "成", "hun": "이룰", "eum": "성"}],
            "meme": "미니미니: \"AI 이미지 생성할 때 그 생성이구나!\" / 듀공북스: \"정답! 날 생(生)에 이룰 성(成), 새로운 질문이나 결과물을 만들어 내는 거야!\"",
            "related": [
                {"ch": "長", "hun": "길·자랄", "eum": "장", "blank": False},
                {"ch": "完", "hun": "완전할", "eum": "완", "blank": True},
                {"ch": "功", "hun": "공", "eum": "공", "blank": False},
                {"ch": "産", "hun": "낳을", "eum": "산", "blank": False},
            ],
            "sec2": [
                {"hanja": "成長", "reading": "성장", "given": "성", "def": "생물이나 능력이 자라서 점점 커짐."},
                {"hanja": "生成", "reading": "생성", "given": "", "def": "사물이나 생각이 생겨나 이루어짐."},
                {"hanja": "完成", "reading": "완성", "given": "", "def": "완전하게 다 이루어 냄."},
            ],
            "sec3": [
                {"before": "올바른 질문을 ", "after": "하기 위해서는 독서의 목적을 분명히 해야 한다.", "reading": "생성", "answer": "生成"},
                {"before": "매일 한 지문씩 꾸준히 읽으며 독해력이 크게 ", "after": "했다.", "reading": "성장", "answer": "成長"},
                {"before": "드디어 수능특강 1단원 오답 노트를 ", "after": "하였다.", "reading": "완성", "answer": "完成"},
            ],
        },
        {
            "no": 10, "word": "의도", "hanja": "意圖", "star": False, "paragraph": "2문단",
            "chars": [{"ch": "意", "hun": "뜻", "eum": "의"}, {"ch": "圖", "hun": "그림·꾀할", "eum": "도"}],
            "meme": "듀공북스: \"뜻 의(意)에 꾀할 도(圖)! 출제자가 이 선지에 무슨 함정을 파놓았는지 '출제 의도'를 읽어야 1등급이야!\"",
            "related": [
                {"ch": "見", "hun": "볼", "eum": "견", "blank": False},
                {"ch": "味", "hun": "맛", "eum": "미", "blank": True},
                {"ch": "地", "hun": "땅", "eum": "지", "blank": False},
                {"ch": "書", "hun": "글", "eum": "서", "blank": False},
            ],
            "sec2": [
                {"hanja": "意見", "reading": "의견", "given": "의", "def": "어떤 대상에 대하여 가지는 생각."},
                {"hanja": "意圖", "reading": "의도", "given": "", "def": "무엇을 하고자 하는 생각이나 계획."},
                {"hanja": "意味", "reading": "의미", "given": "", "def": "말이나 글, 행위가 지니는 뜻이나 가치."},
            ],
            "sec3": [
                {"before": "독자가 독서의 목적과 ", "after": "를 분명히 해야 올바른 질문을 만든다.", "reading": "의도", "answer": "意圖"},
                {"before": "모둠 토론에서 서로의 ", "after": "을 존중하며 합의점을 찾았다.", "reading": "의견", "answer": "意見"},
                {"before": "문맥 속에서 이 한자어가 지니는 정확한 ", "after": "를 파악하자.", "reading": "의미", "answer": "意味"},
            ],
        },
        {
            "no": 11, "word": "개념", "hanja": "槪念", "star": True, "paragraph": "2문단 · 필수",
            "chars": [{"ch": "槪", "hun": "대강", "eum": "개"}, {"ch": "念", "hun": "생각", "eum": "념"}],
            "meme": "듀공북스: \"대강 개(槪)에 생각 념(念)! 여러 사물의 공통점을 뽑아내 머릿속에 정리한 핵심 생각이자 글의 뼈대야!\"",
            "related": [
                {"ch": "觀", "hun": "볼", "eum": "관", "blank": False},
                {"ch": "信", "hun": "믿을", "eum": "신", "blank": True},
                {"ch": "記", "hun": "기록할", "eum": "기", "blank": False},
                {"ch": "理", "hun": "다스릴·이치", "eum": "이", "blank": False},
            ],
            "sec2": [
                {"hanja": "信念", "reading": "신념", "given": "신", "def": "굳게 믿는 마음이나 생각."},
                {"hanja": "槪念", "reading": "개념", "given": "", "def": "어떤 사물이나 현상에 대한 일반적이고 추상적인 생각."},
                {"hanja": "理念", "reading": "이념", "given": "", "def": "이상적인 것으로 여겨지는 생각이나 견해."},
            ],
            "sec3": [
                {"before": "훑어보기 단계에서는 제목 등에 있는 주제어나 ", "after": "어를 주로 본다.", "reading": "개념", "answer": "槪念"},
                {"before": "철학자는 끝까지 자신의 ", "after": "을 굽히지 않고 연구를 이어 갔다.", "reading": "신념", "answer": "信念"},
                {"before": "헌법에는 자유와 평등이라는 기본 ", "after": "이 담겨 있다.", "reading": "이념", "answer": "理念"},
            ],
        },
        {
            "no": 12, "word": "파악", "hanja": "把握", "star": False, "paragraph": "2문단",
            "chars": [{"ch": "把", "hun": "잡을", "eum": "파"}, {"ch": "握", "hun": "쥘", "eum": "악"}],
            "meme": "미니미니: \"파악! 손으로 꽉 움켜쥐는 소리 같네?\" / 듀공북스: \"맞아! 잡을 파(把)에 쥘 악(握), 핵심을 손에 꽉 쥐듯 이해하는 거야!\"",
            "related": [
                {"ch": "手", "hun": "손", "eum": "수", "blank": False},
                {"ch": "掌", "hun": "손바닥", "eum": "장", "blank": True},
                {"ch": "持", "hun": "가질", "eum": "지", "blank": False},
                {"ch": "捕", "hun": "잡을", "eum": "포", "blank": False},
            ],
            "sec2": [
                {"hanja": "握手", "reading": "악수", "given": "악", "def": "인사나 친선의 표시로 서로 손을 마주 잡음."},
                {"hanja": "把握", "reading": "파악", "given": "", "def": "어떤 대상의 내용이나 본질을 확실하게 이해하여 알아냄."},
                {"hanja": "掌握", "reading": "장악", "given": "", "def": "손아귀에 꽉 쥐어 자기 마음대로 다룸."},
            ],
            "sec3": [
                {"before": "이 단계에서는 문장과 단락을 중심으로 지식과 정보를 ", "after": "하며 읽는다.", "reading": "파악", "answer": "把握"},
                {"before": "두 나라 정상은 회담을 마친 뒤 환하게 웃으며 ", "after": "를 나누었다.", "reading": "악수", "answer": "握手"},
                {"before": "신기술을 선점한 기업이 세계 시장을 빠르게 ", "after": "하였다.", "reading": "장악", "answer": "掌握"},
            ],
        },
        {
            "no": 13, "word": "명확", "hanja": "明確", "star": False, "paragraph": "2문단",
            "chars": [{"ch": "明", "hun": "밝을", "eum": "명"}, {"ch": "確", "hun": "굳을", "eum": "확"}],
            "meme": "듀공북스: \"밝을 명(明)에 굳을 확(確)! 어두운 데 하나 없이 환하고 흔들림 없이 확실하다는 뜻이야!\"",
            "related": [
                {"ch": "說", "hun": "말씀", "eum": "설", "blank": False},
                {"ch": "認", "hun": "알", "eum": "인", "blank": True},
                {"ch": "正", "hun": "바를", "eum": "정", "blank": False},
                {"ch": "白", "hun": "흰", "eum": "백", "blank": False},
            ],
            "sec2": [
                {"hanja": "說明", "reading": "설명", "given": "설", "def": "어떤 일이나 대상의 내용을 상대편이 잘 알 수 있도록 밝혀 말함."},
                {"hanja": "明確", "reading": "명확", "given": "", "def": "명백하고 확실함."},
                {"hanja": "確認", "reading": "확인", "given": "", "def": "틀림없이 그러한지 다시 알아보아 확실히 함."},
            ],
            "sec3": [
                {"before": "확인하기는 글에서 중요한 부분을 확인하여 ", "after": "히 기억하는 단계이다.", "reading": "명확", "answer": "明確"},
                {"before": "아빠의 쉬운 비유 덕분에 어려운 철학 ", "after": "이 단번에 이해되었다.", "reading": "설명", "answer": "說明"},
                {"before": "답안을 제출하기 전에 마킹 실수가 없는지 다시 ", "after": "했다.", "reading": "확인", "answer": "確認"},
            ],
        },
        {
            "no": 14, "word": "비교", "hanja": "比較", "star": False, "paragraph": "2문단",
            "chars": [{"ch": "比", "hun": "견줄", "eum": "비"}, {"ch": "較", "hun": "견줄", "eum": "교"}],
            "meme": "듀공북스: \"둘 다 '견주다'라는 뜻이야! 수능 독서에서 두 학자·두 이론의 공통점과 차이점을 나란히 대조할 때 100% 나와!\"",
            "related": [
                {"ch": "例", "hun": "법식·본보기", "eum": "례", "blank": False},
                {"ch": "喩", "hun": "깨우칠·비유할", "eum": "유", "blank": True},
                {"ch": "率", "hun": "비율", "eum": "률", "blank": False},
                {"ch": "對", "hun": "대할", "eum": "대", "blank": False},
            ],
            "sec2": [
                {"hanja": "比例", "reading": "비례", "given": "비", "def": "한쪽의 양이 변할 때 다른 쪽도 일정한 비율로 함께 변하는 관계."},
                {"hanja": "比較", "reading": "비교", "given": "", "def": "둘 이상의 사물을 견주어 서로 간의 유사점과 차이점을 밝힘."},
                {"hanja": "比喩", "reading": "비유", "given": "", "def": "어떤 현상이나 사물을 비슷한 다른 사물에 빗대어 설명함."},
            ],
            "sec3": [
                {"before": "질문에 답한 내용을 다른 사람과 ", "after": "해 보는 활동을 할 수 있다.", "reading": "비교", "answer": "比較"},
                {"before": "표피 효과를 9호선 지옥철에 빗댄 ", "after": "가 머리에 쏙 들어왔다.", "reading": "비유", "answer": "比喩"},
                {"before": "전류 밀도는 흐르는 전류의 세기에 ", "after": "하여 커진다.", "reading": "비례", "answer": "比例"},
            ],
        },
        {
            "no": 15, "word": "비판", "hanja": "批判", "star": False, "paragraph": "2문단",
            "chars": [{"ch": "批", "hun": "비평할", "eum": "비"}, {"ch": "判", "hun": "판단할", "eum": "판"}],
            "meme": "미니미니: \"비판이면 악플 다는 거야?!\" / 듀공북스: \"아니! 비평할 비(批)에 판단할 판(判), 근거를 따져 옳고 그름을 가리는 거야!\"",
            "related": [
                {"ch": "斷", "hun": "끊을", "eum": "단", "blank": False},
                {"ch": "評", "hun": "평할", "eum": "평", "blank": True},
                {"ch": "決", "hun": "결단할", "eum": "결", "blank": False},
                {"ch": "審", "hun": "살필", "eum": "심", "blank": False},
            ],
            "sec2": [
                {"hanja": "判斷", "reading": "판단", "given": "판", "def": "사물을 인식하여 논리나 기준에 따라 판정을 내림."},
                {"hanja": "批判", "reading": "비판", "given": "", "def": "현상이나 사물의 옳고 그름을 따져 판단하거나 밝힘."},
                {"hanja": "批評", "reading": "비평", "given": "", "def": "사물의 옳고 그름, 아름다움과 추함 따위를 분석하여 가치를 논함."},
            ],
            "sec3": [
                {"before": "재검토하기 단계에서는 글에 대한 ", "after": "이나 평가 활동도 할 수 있다.", "reading": "비판", "answer": "批判"},
                {"before": "사실과 의견을 구분해야 합리적인 ", "after": "을 내릴 수 있다.", "reading": "판단", "answer": "判斷"},
                {"before": "문학 수업에서 현대 소설의 주제를 주제로 ", "after": "문을 작성했다.", "reading": "비평", "answer": "批評"},
            ],
        },
        {
            "no": 16, "word": "평가", "hanja": "評價", "star": False, "paragraph": "2문단",
            "chars": [{"ch": "評", "hun": "평할", "eum": "평"}, {"ch": "價", "hun": "값", "eum": "가"}],
            "meme": "듀공북스: \"평할 평(評)에 값 가(價)! 내가 글을 제대로 이해했는지, 이 주장이 얼마나 가치가 있는지 매겨 보는 거야!\"",
            "related": [
                {"ch": "値", "hun": "값", "eum": "치", "blank": False},
                {"ch": "論", "hun": "논할", "eum": "론", "blank": True},
                {"ch": "格", "hun": "격식", "eum": "격", "blank": False},
                {"ch": "物", "hun": "만물", "eum": "물", "blank": False},
            ],
            "sec2": [
                {"hanja": "價値", "reading": "가치", "given": "가", "def": "사물이 지니고 있는 쓸모나 중요성."},
                {"hanja": "評價", "reading": "평가", "given": "", "def": "사물의 가치나 수준을 따져 매김."},
                {"hanja": "評論", "reading": "평론", "given": "", "def": "사물의 가치·우열·선악 따위를 비평하여 논함."},
            ],
            "sec3": [
                {"before": "자신이 이해한 내용이 적절한지 ", "after": "해 보는 활동을 할 수 있다.", "reading": "평가", "answer": "評價"},
                {"before": "고전 문학은 시대를 초월하는 깊은 ", "after": "를 지니고 있다.", "reading": "가치", "answer": "價値"},
                {"before": "신문 문화면에 실린 영화 ", "after": "을 읽고 새로운 시각을 얻었다.", "reading": "평론", "answer": "評論"},
            ],
        },
        {
            "no": 17, "word": "변이", "hanja": "變異", "star": False, "paragraph": "3문단",
            "chars": [{"ch": "變", "hun": "변할", "eum": "변"}, {"ch": "異", "hun": "다를", "eum": "이"}],
            "meme": "미니미니: \"바이러스 변이할 때 그 변이?!\" / 듀공북스: \"맞아! 변할 변(變)에 다를 이(異), 원래 형태에서 다르게 바뀐 버전이야!\"",
            "related": [
                {"ch": "化", "hun": "될", "eum": "화", "blank": False},
                {"ch": "差", "hun": "다를", "eum": "차", "blank": True},
                {"ch": "更", "hun": "고칠", "eum": "경", "blank": False},
                {"ch": "常", "hun": "항상", "eum": "상", "blank": False},
            ],
            "sec2": [
                {"hanja": "變化", "reading": "변화", "given": "변", "def": "사물의 성질이나 모양, 상태 따위가 바뀌어 달라짐."},
                {"hanja": "變異", "reading": "변이", "given": "", "def": "원래의 모양이나 성질과 다르게 변함. 또는 그 형태."},
                {"hanja": "差異", "reading": "차이", "given": "", "def": "서로 같지 아니하고 다름. 또는 그런 정도."},
            ],
            "sec3": [
                {"before": "SQ3R의 ", "after": "형인 CSQ3R이 활용되기도 한다.", "reading": "변이", "answer": "變異"},
                {"before": "두 독서 전략 사이의 공통점과 ", "after": "점을 표로 정리했다.", "reading": "차이", "answer": "差異"},
                {"before": "디지털 시대의 급격한 ", "after": "에 맞춰 읽기 방식도 진화하고 있다.", "reading": "변화", "answer": "變化"},
            ],
        },
        {
            "no": 18, "word": "능동", "hanja": "能動", "star": False, "paragraph": "3문단",
            "chars": [{"ch": "能", "hun": "능할", "eum": "능"}, {"ch": "動", "hun": "움직일", "eum": "동"}],
            "meme": "듀공북스: \"능할 능(能)에 움직일 동(動)! 누가 시켜서 억지로(수동)가 아니라, 스스로 질문하며 움직이는 독자가 진짜 고수야!\"",
            "related": [
                {"ch": "力", "hun": "힘", "eum": "력", "blank": False},
                {"ch": "活", "hun": "살", "eum": "활", "blank": True},
                {"ch": "機", "hun": "틀", "eum": "기", "blank": False},
                {"ch": "作", "hun": "지을", "eum": "작", "blank": False},
            ],
            "sec2": [
                {"hanja": "能力", "reading": "능력", "given": "능", "def": "일을 감당해 낼 수 있는 힘."},
                {"hanja": "能動", "reading": "능동", "given": "", "def": "남의 힘에 의하지 않고 제 스스로 나아가 움직임."},
                {"hanja": "活動", "reading": "활동", "given": "", "def": "몸을 움직여 행동함. 또는 어떤 목적을 위해 활발히 움직임."},
            ],
            "sec3": [
                {"before": "시각 바꾸기를 통해 책의 내용을 ", "after": "적으로 이해하는 태도를 가질 수 있다.", "reading": "능동", "answer": "能動"},
                {"before": "꾸준한 독서는 비판적 사고 ", "after": "을 기르는 가장 좋은 길이다.", "reading": "능력", "answer": "能力"},
                {"before": "동아리에서 독서 토론 ", "after": "을 매주 진행하고 있다.", "reading": "활동", "answer": "活動"},
            ],
        },
        {
            "no": 19, "word": "전환", "hanja": "轉換", "star": False, "paragraph": "3문단",
            "chars": [{"ch": "轉", "hun": "구를", "eum": "전"}, {"ch": "換", "hun": "바꿀", "eum": "환"}],
            "meme": "듀공북스: \"구를 전(轉)에 바꿀 환(換)! 독자 자리에서 저자 자리로 휙! 관점을 바꾸는 게 바로 관점의 전환이야!\"",
            "related": [
                {"ch": "交", "hun": "사귈·바꿀", "eum": "교", "blank": False},
                {"ch": "回", "hun": "돌아올", "eum": "회", "blank": True},
                {"ch": "運", "hun": "옮길", "eum": "운", "blank": False},
                {"ch": "變", "hun": "변할", "eum": "변", "blank": False},
            ],
            "sec2": [
                {"hanja": "交換", "reading": "교환", "given": "교", "def": "서로 바꿈."},
                {"hanja": "轉換", "reading": "전환", "given": "", "def": "다른 방향이나 상태로 바꿈."},
                {"hanja": "回轉", "reading": "회전", "given": "", "def": "축을 중심으로 빙글빙글 돎."},
            ],
            "sec3": [
                {"before": "이러한 관점의 ", "after": "을 통해 책의 내용을 분석적으로 인식할 수 있다.", "reading": "전환", "answer": "轉換"},
                {"before": "친구와 각자 정리한 요약본을 서로 ", "after": "하여 읽어 보았다.", "reading": "교환", "answer": "交換"},
                {"before": "바람이 불자 언덕 위 풍차가 힘차게 ", "after": "하기 시작했다.", "reading": "회전", "answer": "回轉"},
            ],
        },
        {
            "no": 20, "word": "분석", "hanja": "分析", "star": False, "paragraph": "3문단",
            "chars": [{"ch": "分", "hun": "나눌", "eum": "분"}, {"ch": "析", "hun": "쪼갤", "eum": "석"}],
            "meme": "듀공북스: \"나눌 분(分)에 쪼갤 석(析)! 복잡한 수능 지문을 문단별·문장별로 칼같이 쪼개서 구조를 보는 거야!\"",
            "related": [
                {"ch": "類", "hun": "무리", "eum": "류", "blank": False},
                {"ch": "解", "hun": "풀", "eum": "해", "blank": True},
                {"ch": "野", "hun": "들", "eum": "야", "blank": False},
                {"ch": "離", "hun": "떠날", "eum": "리", "blank": False},
            ],
            "sec2": [
                {"hanja": "分類", "reading": "분류", "given": "분", "def": "종류에 따라 가름."},
                {"hanja": "分析", "reading": "분석", "given": "", "def": "얽혀 있거나 복잡한 내용을 여러 요소나 성분으로 나누어 밝힘."},
                {"hanja": "解析", "reading": "해석", "given": "", "def": "사물이나 글의 내용·뜻을 논리적으로 풀어 밝힘."},
            ],
            "sec3": [
                {"before": "관점의 전환을 통해 책의 내용을 ", "after": "적·비판적으로 인식할 수 있다.", "reading": "분석", "answer": "分析"},
                {"before": "도서관 사서는 새로 들어온 책을 주제별로 ", "after": "하였다.", "reading": "분류", "answer": "分類"},
                {"before": "같은 시를 읽고도 독자마다 다양한 ", "after": "을 내놓을 수 있다.", "reading": "해석", "answer": "解析"},
            ],
        },
        {
            "no": 21, "word": "유연", "hanja": "柔軟", "star": False, "paragraph": "4문단",
            "chars": [{"ch": "柔", "hun": "부드러울", "eum": "유"}, {"ch": "軟", "hun": "연할", "eum": "연"}],
            "meme": "듀공북스: \"부드러울 유(柔)에 연할 연(軟)! 1→2→3단계로 딱딱하게만 가지 말고, 필요하면 언제든 앞 단계로 부드럽게 돌아가!\"",
            "related": [
                {"ch": "和", "hun": "화할", "eum": "화", "blank": False},
                {"ch": "弱", "hun": "약할", "eum": "약", "blank": True},
                {"ch": "順", "hun": "순할", "eum": "순", "blank": False},
                {"ch": "性", "hun": "성품", "eum": "성", "blank": False},
            ],
            "sec2": [
                {"hanja": "柔和", "reading": "유화", "given": "유", "def": "성질이나 태도가 부드럽고 온화함."},
                {"hanja": "柔軟", "reading": "유연", "given": "", "def": "부드럽고 연함. 또는 상황에 따라 알맞게 대처하는 태도."},
                {"hanja": "軟弱", "reading": "연약", "given": "", "def": "부드럽고 약함."},
            ],
            "sec3": [
                {"before": "필요하다면 이전 단계로 돌아가 수행할 수 있는 ", "after": "성이 있음을 이해해야 한다.", "reading": "유연", "answer": "柔軟"},
                {"before": "그는 평소 ", "after": "한 말투로 상대방의 긴장을 풀어 준다.", "reading": "유화", "answer": "柔和"},
                {"before": "운동으로 체력을 키워 ", "after": "했던 몸이 한결 튼튼해졌다.", "reading": "연약", "answer": "軟弱"},
            ],
        },
        {
            "no": 22, "word": "인식", "hanja": "認識", "star": False, "paragraph": "4문단",
            "chars": [{"ch": "認", "hun": "알", "eum": "인"}, {"ch": "識", "hun": "알", "eum": "식"}],
            "meme": "듀공북스: \"둘 다 '알다'라는 뜻! 그냥 스쳐 지나가는 게 아니라 사물의 본질을 분별해서 분명히 아는 게 바로 인식이야!\"",
            "related": [
                {"ch": "知", "hun": "알", "eum": "지", "blank": False},
                {"ch": "常", "hun": "항상", "eum": "상", "blank": True},
                {"ch": "意", "hun": "뜻", "eum": "의", "blank": False},
                {"ch": "確", "hun": "굳을", "eum": "확", "blank": False},
            ],
            "sec2": [
                {"hanja": "知識", "reading": "지식", "given": "지", "def": "어떤 대상에 대하여 배우거나 실천을 통해 알게 된 명확한 이해."},
                {"hanja": "認識", "reading": "인식", "given": "", "def": "사물을 분별하고 판단하여 앎."},
                {"hanja": "常識", "reading": "상식", "given": "", "def": "보통 사람이 일반적으로 알고 있거나 알아야 할 지식."},
            ],
            "sec3": [
                {"before": "능동적으로 글을 읽는 습관과 읽기에 대한 긍정적인 ", "after": "을 형성할 수 있다.", "reading": "인식", "answer": "認識"},
                {"before": "배경 ", "after": "이 풍부할수록 비문학 지문을 이해하는 속도가 빨라진다.", "reading": "지식", "answer": "知識"},
                {"before": "기본적인 과학 ", "after": "을 알아 두면 일상생활에서도 큰 도움이 된다.", "reading": "상식", "answer": "常識"},
            ],
        },
        {
            "no": 23, "word": "지향", "hanja": "志向", "star": True, "paragraph": "팟캐스트 · 필수",
            "chars": [{"ch": "志", "hun": "뜻", "eum": "지"}, {"ch": "向", "hun": "향할", "eum": "향"}],
            "meme": "듀공북스: \"뜻 지(志)에 향할 향(向)! 나침반 바늘처럼 어떤 목표나 방향을 향해 뚜렷이 나아간다는 뜻이야!\"",
            "related": [
                {"ch": "方", "hun": "모·방향", "eum": "방", "blank": False},
                {"ch": "意", "hun": "뜻", "eum": "의", "blank": True},
                {"ch": "傾", "hun": "기울", "eum": "경", "blank": False},
                {"ch": "上", "hun": "위", "eum": "상", "blank": False},
            ],
            "sec2": [
                {"hanja": "方向", "reading": "방향", "given": "방", "def": "어떤 방위를 향한 쪽. 또는 나아가려는 목표나 지침."},
                {"hanja": "志向", "reading": "지향", "given": "", "def": "어떤 목표로 뜻이 쏠리어 향함."},
                {"hanja": "意志", "reading": "의지", "given": "", "def": "어떠한 일을 이루고자 하는 굳은 마음."},
            ],
            "sec3": [
                {"before": "SQ3R과 CSQ3R은 추론적이고 비판적인 읽기를 ", "after": "하고 있다.", "reading": "지향", "answer": "志向"},
                {"before": "독서 전에 질문부터 만들면 글 읽기의 ", "after": "이 뚜렷해진다.", "reading": "방향", "answer": "方向"},
                {"before": "끝까지 포기하지 않는 강한 ", "after": "가 목표를 이루게 한다.", "reading": "의지", "answer": "意志"},
            ],
        },
        {
            "no": 24, "word": "통합", "hanja": "統合", "star": True, "paragraph": "팟캐스트 · 필수",
            "chars": [{"ch": "統", "hun": "거느릴", "eum": "통"}, {"ch": "合", "hun": "합할", "eum": "합"}],
            "meme": "미니미니: \"통합? 통통한 핫도그 합세하자는 거야?!\" / 듀공북스: \"거느릴 통(統)에 합할 합(合)! 여러 개를 하나로 묶는다는 뜻이야!\"",
            "related": [
                {"ch": "一", "hun": "한", "eum": "일", "blank": False},
                {"ch": "結", "hun": "맺을", "eum": "결", "blank": True},
                {"ch": "綜", "hun": "모을", "eum": "종", "blank": False},
                {"ch": "傳", "hun": "전할", "eum": "전", "blank": False},
            ],
            "sec2": [
                {"hanja": "統一", "reading": "통일", "given": "통", "def": "나뉘어 있는 것들을 합쳐서 하나의 조직이나 체계로 만듦."},
                {"hanja": "統合", "reading": "통합", "given": "", "def": "둘 이상의 조직이나 개념, 방법 따위를 하나로 합침."},
                {"hanja": "結合", "reading": "결합", "given": "", "def": "둘 이상의 사물이나 사람이 서로 관계를 맺어 하나가 됨."},
            ],
            "sec3": [
                {"before": "SQ3R은 훑어보기·읽기·비판을 아우르는 ", "after": "적인 독서 방법이다.", "reading": "통합", "answer": "統合"},
                {"before": "과학 기술과 예술이 ", "after": "하여 새로운 공연 양식이 탄생했다.", "reading": "결합", "answer": "結合"},
                {"before": "글 전체의 주제가 하나의 방향으로 ", "after": "성 있게 이어져야 한다.", "reading": "통일", "answer": "統一"},
            ],
        },
    ],
}

# Validate every item thoroughly
assert len(EP01_DATA["words"]) == 24
for w in EP01_DATA["words"]:
    assert len(w["chars"]) == 2
    assert len(w["related"]) == 4
    assert sum(1 for r in w["related"] if r["blank"]) == 1
    assert len(w["sec2"]) == 3
    assert len(w["sec3"]) == 3
    for s3 in w["sec3"]:
        assert len(s3["answer"]) == 2

out_path = OUT_DIR / "ep01_p009_sq3r.json"
out_path.write_text(json.dumps(EP01_DATA, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Validated & saved 24-word curriculum -> {out_path}")
