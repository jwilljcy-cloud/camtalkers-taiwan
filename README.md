# CAMTALKERS TAIWAN — `taiwan.camtalkers.co.kr`

캠톡커즈 **2027 대만 타이베이 CooMIC 二元創庫 5** 공식 부스 프로젝트 전용 사이트입니다.
`2027.04.24(토) – 04.25(일)` · 대만 타이베이 花博爭艷館 · 오직 캠톡커즈에서만.
행사 소개 · 프로그램 & 지원 · 공개용 선발 안내 · Taipei Journal(자동 칼럼) · 비공개 사전 문의 폼으로 구성됩니다.

- 라이브(도메인 연결 후): <https://taiwan.camtalkers.co.kr/>
- GitHub Pages 임시 주소: <https://jwilljcy-cloud.github.io/camtalkers-taiwan/>
- 저장소: `jwilljcy-cloud/camtalkers-taiwan` (public, `main` 브랜치)
- 문의처: 카카오톡 **hi2225** · 본사 대표 직통 **010-6387-7285** · 본사 <https://start.camtalkers.co.kr/> · 전속 모델 <https://model.camtalkers.co.kr/>
- DNS: `taiwan` CNAME → `jwilljcy-cloud.github.io` (도메인 관리 권한이 있는 개발자가 1줄 연결)

## 배포 방식

- **GitHub Pages → Source: Deploy from a branch → `main` / `/ (root)`**
  `main`에 커밋·푸시하면 1분 안에 그대로 반영됩니다. 별도 Actions 워크플로는 쓰지 않습니다.
- **커밋 전에 반드시 `python3 build_site.py` 를 실행**해 생성 파일(`columns/*.html`, `columns/index.html`,
  `assets/column.css`, `sitemap.xml`, `robots.txt`, `CNAME`, `index.html`의 JOURNAL 카드)을 최신으로 만든 뒤 함께 커밋합니다.
  (`bash scripts/publish.sh "커밋 메시지"` 가 빌드→검증→커밋→푸시를 한 번에 합니다.)
- `CNAME` 파일(`taiwan.camtalkers.co.kr`)은 빌드가 자동 생성합니다.

## 구조

```
index.html                  홈 (히어로 · 행사 핵심 정보 · EVENT · PROGRAM · CRITERIA · JOURNAL · APPLY)
build_site.py               정적 빌더 (Python 3 표준 라이브러리만 · 의존성 0)
templates/
  column.html               칼럼 상세 템플릿
  archive.html              칼럼 목록(Taipei Journal) 템플릿
  article.css               칼럼 · 아카이브 · CTA 스타일 (빌드 시 index.html 스타일에 이어 붙음)
columns/
  posts.json                발행 글 목록(메타데이터 · FAQ). 새 글은 여기에 1개 추가
  md/{slug}.md              본문(마크다운)
  {slug}.html               (자동 생성) 칼럼 상세 — 직접 수정 금지
  index.html                (자동 생성) Taipei Journal 목록 — 직접 수정 금지
assets/
  hero-taipei.png · taipei-duo.png · taipei-booth.png   에디토리얼 이미지 3종 (PNG 폴백 · taipei-booth.png = CAMTALK VIEWCHAT 공식 부스 시안 1344×756)
  webp/hero-taipei.webp · taipei-duo.webp · taipei-booth.webp   WebP q80 · 폭 1080px (실제 전송본 · `<picture>` source)
  og-cover.jpg              OG/Twitter 공유 이미지 (1200×630)
  logo.png · logo-96.png · logo-160.png · favicon.png   공식 CAMTALKERS 로고
  column.css                (자동 생성) 홈 스타일 + article.css
favicon.ico · sitemap.xml · robots.txt · CNAME   (자동 생성)
.nojekyll                  GitHub Pages Jekyll 비활성화
scripts/publish.sh          빌드 + 커밋 + 푸시 헬퍼
```

## 페이지 구성 (홈)

| 섹션 | 내용 |
|---|---|
| 히어로 | `hero-taipei.webp`(PNG 폴백 `<picture>`, `fetchpriority="high"`) 풀블리드 · `★ 오직 캠톡커즈에서만` pill · `TAIPEI 2027.`(H1 안에 `<span class="sr-only">대만 타이베이 코스프레 CooMIC 5 캠톡커즈 공식 부스</span>`) · `CooMIC 二元創庫 5 · 2027.04.24–25` · `사전 신청 문의 →` / `행사 일정 보기` |
| 핵심 정보 | 행사명 · 일정 · 장소(타이베이 花博爭艷館) · 대상(성인 본인인증 가능하신 분) |
| `#event` | CooMIC 5 공식 부스 프로젝트 개요 + `taipei-duo.webp` · `taipei-booth.webp`(CAMTALK VIEWCHAT 브랜딩 공식 부스, 16:9 · `※ 공식 부스 연출 시안 이미지` 캡션) 에디토리얼 2장 + `★ 오직 캠톡커즈에서만` 배지 1개(섹션 상단, 사진 좌상단 중복 배지 없음) + **한국 테마 온리전 Katch-UP! 5** 블록 + 공식 출처 링크(BooGooTEAM) |
| `#contact` | 상담 · 사전 문의 — 카카오채널(`pf.kakao.com/_NKDxjn` `상담하기 →` · 카카오톡 ID `hi2225`) · 전화·문자 `010-6387-7285` · `#apply` 비공개 사전 문의 폼 링크 + 행사 정보 한 줄(BooGooTEAM 공식 페이지). 대만 현장 주소·MRT·공항철도 블록은 홈에서 제거 |
| `#program` | 항공·숙박·의상/메이크업 협의 지원 · 공식 부스 활동 · 현지 촬영·릴스 제작 · 1:1 전담 동행 케어 |
| `#criteria` | 공개용 선발 안내(활동량·성과 및 내부 심사 기준 충족 크리에이터 우선 선발 / 귀국 후 활동 유지·사후 홍보 협조 약정) + 4단계 타임라인 + `성인 본인인증 가능하신 분 대상` |
| `#faq` | 화면에 보이는 FAQ 5문항(`<details class="hfaq-item">`, 5번은 상담·사전 문의 안내) — 홈 `FAQPage` JSON-LD 와 같은 문구(빌더가 동기화 검증) |
| `#journal` | `columns/posts.json` 자동 연동 카드(최신 3편) + 전체 칼럼 링크 |
| `#apply` | 비공개 사전 문의 폼 — 관심 구분 / 이름·연락처·SNS·한 줄 소개 → 복사 + 카카오톡 열기 · 복사만 하기 · 문자 · 전화 · `hi2225` 복사 |

## 비공개 사전 문의 폼 (백엔드 없음)

- 입력 내용을 한 통의 메시지로 만들어 **복사 → 카카오톡(`https://pf.kakao.com/_NKDxjn`) 열기**.
- `복사만 하기` · `문자로 보내기`(`sms:01063877285?body=…` 자동 갱신) · `전화 상담 010-6387-7285` · `hi2225 복사`.
- 실제 전송 없이 "접수 완료"처럼 보이는 문구는 넣지 않습니다.
- 빈 필수칸(이름·연락처)은 카카오톡 버튼 클릭을 막고 해당 칸을 표시합니다.

## 새 칼럼 발행 방법 (딱 2개 파일)

1. `columns/md/{slug}.md` 에 본문을 쓴다.
   - `slug`: 소문자·숫자·하이픈만, 예 `2027-01-08-taipei-packing-list`
   - 마크다운: `##` 소제목(필수 3개 이상 — CSS가 `01`, `02` 번호를 자동으로 붙임), `###`, 문단,
     `-` 목록, `1.` 번호 목록, `> ` 인용, `**굵게**`, `==크림슨 강조==`, `[링크](주소)`, `---` 구분선
   - 내부 링크: `[비공개 사전 문의](../#apply)`, `[행사 소개](../#event)` (홈 링크는 `../` 로 통일 — `../index.html` 금지)
2. `columns/posts.json` 배열에 글 1개를 추가한다.
   ```json
   {
     "slug": "2027-01-08-taipei-packing-list",
     "kind": "JOURNAL",
     "title": "칼럼 제목",
     "summary": "한 줄 요약(카드·검색결과·메타 description에 그대로 표시).",
     "date": "2027-01-08",
     "updated": "2027-01-08",
     "keywords": ["CooMIC 二元創庫 5", "타이베이"],
     "faq": [
       {"q": "질문", "a": "답변"}
     ]
   }
   ```
   - `kind`: `JOURNAL`(타이베이 저널) · `GUIDE`(준비 가이드) · `NOTICE`(프로젝트 소식) — 생략하면 `JOURNAL`
   - `summary` 는 카드 요약과 메타 description 에 그대로 쓰이므로 **110자 이하**로 쓴다
   - `faq`를 2~4개 넣으면 본문 아래 FAQ 아코디언과 `FAQPage` JSON-LD가 자동 생성됩니다.
3. `python3 build_site.py` → `python3 build_site.py --check` → 커밋·푸시.

## `--check` 가 검사하는 것

- **금지 표현 0건**: 공개 산출물에 나오면 안 되는 표현 목록은 `build_site.py` 안에 압축 인코딩되어 있고
  (저장소가 공개이므로 목록 원문을 파일에 그대로 두지 않음), 원본·생성물 전체를 검사해 하나라도 걸리면 빌드를 차단합니다.
  `시급`·`수수료`·`정산`·`급여` 처럼 일반 모집 사이트 문구는 오류는 아니지만 경고로 표시합니다.
- **깨진 링크 0건**: 모든 `href`/`src`(상대 경로·앵커)와 `og:image` 파일 존재 여부.
- **메타 누락 0건**: title · description · canonical · OG/Twitter · viewport · `lang="ko"` · JSON-LD 파싱 및 필수 노드
  (홈: Organization + WebSite + WebPage + Event + FAQPage + 화면 FAQ 5문항 문구 일치 / 칼럼: Organization + WebSite + Article + BreadcrumbList + FAQPage / 목록: CollectionPage).
- **산출물 최신 여부**(`--check`): 생성 파일이 `build_site.py` 결과와 같은지.
- sitemap.xml URL 누락 · robots.txt Sitemap 주소 · CNAME 값.

## 콘텐츠 규칙 (요약)

- 톤: 화이트 `#FFFFFF` · 크림슨 `#C71E36` · 차콜 `#292929` · 라이트그레이 `#F3F3F3`, Pretendard + Bodoni Moda 에디토리얼 매거진.
- 공식 행사 정보: **CooMIC 二元創庫 5**, **2027.04.24(토) – 04.25(일)**, 대만 타이베이 **花博爭艷館**.
- 독점성 문구는 `★ 오직 캠톡커즈에서만`, 푸터 하단에 `일부 화보는 콘셉트 이해를 돕기 위한 에디토리얼 샘플입니다.` 한 줄.
- 선발 안내는 공개용 문구만: “활동량·성과 및 내부 심사 기준 충족 크리에이터 우선 선발”, “귀국 후 일정 기간 활동 유지 및 사후 홍보 협조 약정(상세 조건 개별 안내)”, “성인 본인인증 가능하신 분 대상”.
- 홈 `<title>`·`description`·`og:`·`twitter:` 는 `오직 캠톡커즈에서만 — 대만 타이베이 코스프레 코믹파이브(CooMIC 5) 크리에이터 모집` / `오직 캠톡커즈에서만 진행하는 대만 타이베이 코스프레 행사 코믹파이브(CooMIC 二元創庫 5, 2027.04.24–25 花博爭艷館) 공식 부스 크리에이터 모집. 일정·준비물·지원 범위를 확인하세요.` 로 통일하고, 홈 본문에 `코스프레`·`캠톡`·`한국 테마 온리전 Katch-UP! 5`·`찾아가는 길`을 자연스럽게 둔다. 공식 행사 출처는 <https://boogooteam.com/zhTW/activity/28>.
- 구조화 데이터: 홈 `Organization`(founder 조한결 · sameAs 4개) · `WebSite` · `WebPage` · `Event`(organizer 布穀町 BooGooTEAM · image) · `FAQPage`(5문항, 화면 FAQ 와 동일 문구).
- 이미지는 WebP 우선(`assets/webp/`, q80 · 폭 1080px 이하) + PNG 폴백 `<picture>`. 히어로만 `fetchpriority="high"`+preload, 나머지는 `loading="lazy"`. 홈 전송량 목표 0.5MB 이하.
- 내부 수치·내부 운영 기준·타 담당자 연락처·구 행사 일정은 공개 산출물에 쓰지 않습니다(빌더가 차단).
- 연락처는 본사 전용(`hi2225`, `010-6387-7285`, `pf.kakao.com/_NKDxjn`)만 씁니다.

## QA

`work/taiwan-upgrade-qa/qa.py` — Playwright로 390×844 · 1440×900 에서 홈(히어로 · `#event` Katch · `#contact` · `#faq` · `#journal`) · 칼럼 3편 · 아카이브를 캡처하고,
WebP 실제 사용 · 홈 전송량 · 콘솔 오류 · 가로 넘침 · 메타/JSON-LD · `../` 홈 링크 · FAQ 아코디언 동작을 검사합니다(결과 `work/taiwan-upgrade-qa/report.json`).
초기 5뷰포트 QA(`work/taiwan-pages-qa/qa.py`)는 칼럼 1편·FAQ 3문항 기준의 구버전입니다.
