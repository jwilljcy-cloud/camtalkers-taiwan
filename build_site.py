#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CAMTALKERS TAIWAN (taiwan.camtalkers.co.kr) 정적 사이트 빌더
============================================================
- 의존성 0 (Python 3 표준 라이브러리만)
- 입력:  index.html(홈 템플릿) · columns/posts.json · columns/md/{slug}.md
         · templates/column.html · templates/archive.html · templates/article.css
- 출력:  columns/{slug}.html · columns/index.html · index.html 의 JOURNAL 카드(최신 3개)
         · assets/column.css · sitemap.xml · robots.txt · CNAME · .nojekyll

대만 CooMIC 二元創庫 5 (2027.04.24–25, 타이베이) 프로젝트 전용 사이트입니다.

실행:
  python3 build_site.py            # 빌드 + 검증(금지 표현 · 깨진 링크 · 메타 누락)
  python3 build_site.py --check    # 산출물이 최신인지 + 검증만 (종료코드 0/1)

새 칼럼을 발행할 때는 두 곳만 건드리면 됩니다.
  1) columns/md/{slug}.md   — 본문(마크다운, ## 소제목 2개 이상)
  2) columns/posts.json     — 메타데이터 1개 추가 (title, summary, date, keywords, faq)
그다음 `python3 build_site.py` → `git add -A && git commit -m "..." && git push`
"""
from __future__ import annotations

import base64
import html as html_lib
import json
import re
import sys
import zlib
from pathlib import Path
from urllib.parse import urlparse

# ────────────────────────────────────────────────────────────────────────────
#  사이트 주소 — 커스텀 도메인. 끝에 / 는 넣지 않습니다.
#  (github.io 가 아니면 CNAME 파일이 자동 생성됩니다.)
# ────────────────────────────────────────────────────────────────────────────
SITE_URL = "https://taiwan.camtalkers.co.kr"
# ────────────────────────────────────────────────────────────────────────────

SITE_URL = SITE_URL.rstrip("/")
ROOT = Path(__file__).resolve().parent
COLUMNS_DIR = ROOT / "columns"
MD_DIR = COLUMNS_DIR / "md"
POSTS_JSON = COLUMNS_DIR / "posts.json"
TEMPLATES = ROOT / "templates"
INDEX_HTML = ROOT / "index.html"

SITE_NAME = "CAMTALKERS TAIWAN"
SITE_NAME_KO = "캠톡커즈 2027 타이베이 CooMIC 二元創庫 5 프로젝트"
ORG_ID = "https://camtalkers.co.kr/#organization"
ORG_NAME = "캠톡커즈"
ORG_URL = "https://camtalkers.co.kr/"
CONTACT_PHONE_DISPLAY = "010-6387-7285"
CONTACT_PHONE_INTL = "+82-10-6387-7285"
CONTACT_KAKAO = "hi2225"
KAKAO_CHANNEL_URL = "https://pf.kakao.com/_NKDxjn"
START_URL = "https://start.camtalkers.co.kr/"
OG_IMAGE_PATH = "assets/og-cover.jpg"
OG_IMAGE_W = 1200
OG_IMAGE_H = 630
HOME_TITLE = "대만 타이베이 코스프레 코믹파이브(CooMIC 5) 크리에이터 모집 | 캠톡 공식 1위 채용센터 캠톡커즈"
HOME_DESC = "2027년 4월 24~25일 대만 타이베이 花博爭艷館 코스프레 행사 코믹파이브(CooMIC 二元創庫 5). 캠톡 공식 1위 채용센터 캠톡커즈 공식 부스 크리에이터 모집·일정·지원 범위를 확인하세요."

# 캠톡커즈 공식 Organization 식별자 (본사 camtalkers.co.kr · start.camtalkers.co.kr 와 동일한 확인값)
ORG_FOUNDER = "조한결"
ORG_SAME_AS = [
    "https://pf.kakao.com/_NKDxjn",
    "https://blog.naver.com/angkm540",
    "https://www.instagram.com/camtalkers_life/",
    "https://open.kakao.com/o/sM4E7FYi",
]

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,80}$")
KINDS = ("JOURNAL", "GUIDE", "NOTICE")
SECTION_LABELS = {"JOURNAL": "타이베이 저널", "GUIDE": "준비 가이드", "NOTICE": "프로젝트 소식"}

# ────────────────────────────────────────────────────────────────────────────
#  자동 발행 안전장치
#  · 공개 산출물에 절대 나오면 안 되는 표현 목록과, 있으면 눈으로 확인만 하도록
#    남겨 두는 주의 표현 목록. 이 파일 자체가 공개 저장소에 올라가므로 원문은
#    압축 인코딩(zlib + base85)해 두고 실행할 때 복원한다.
# ────────────────────────────────────────────────────────────────────────────
_FORBIDDEN_Z85 = "c-n1K%Wm3G5dD=ar0!~DjKQ$4(humOQmZad<t9jJhzO089YrRh;0UVXVu+2Pr6o~W7y`t!@I$`if9TwCfJW--&N(xl$C>f#*z?dd!@AFnTI?x{y?BJ+TQ#(9;nL(^Trhk=DRJeAc$4uYy>Q)vnFC`BYBu5DEoeBx3Y!yfeN0B6F%2(=dyBhkaOd1N_Y`}?@yQ$pEzCi{^DsROC~x4E`FO=w29>ivLZ=G-7XKcl>R$1?IolJ#stlb8|4GqD`K*?b$;zFcUTndIUMT7x-v47tx$|5pR}{>ddX#$h>ZLAhIU!4FHJg^?w5kdskxC^bP0grVZ$?oxDTy&VBBg0kBCSy&une3KHa0g#C=6U*L48C6&WvC>=j}E{4L$HS(7UAy;211yo4o%kY_7@ubsa3`3<U`87J=t5AxQm4w2U@W5@|j*8SaG=SLS?KW+)(E8sOYeRAU4KgYl{#S~m1N(#>9@W(-#c{m+6P<45BfE**O9Xq%tFT_ZOVkI=W-WxTN>G_asTX$}j8!(&}K%a?TNTrcL|<=^H?`NE0to#c@Dzbh%r*z-fn5!eoZBVp;_e!!5YiLisE!{E>TZekgmAmA8aZ34fx2YeP?)6FWZmmh{l<xmhi>_!J`Oz}*)hi5*FR?$H~(r34+hMw5Y*yI%w5S7Cgq9TLPCF!|Y-f;_*M_303YKHz9S<!gaU<!7-#c?JpJ3BIE^1t~Dc2B0$"
_WARN_Z85 = "c-o6rdec4U)s9Xj9R;N~9W#LF_2M2dXTj7rO&dTgpzNFJYm{OE;RhAA"
FORBIDDEN_TERMS: list[str] = json.loads(
    zlib.decompress(base64.b85decode(_FORBIDDEN_Z85)).decode("utf-8")
)
SOFT_WARN_TERMS: list[str] = json.loads(
    zlib.decompress(base64.b85decode(_WARN_Z85)).decode("utf-8")
)

HEADERS = {
    "journal": "<!-- JOURNAL:START",
    "end": "<!-- JOURNAL:END -->",
}


# ────────────────────────────── 유틸 ──────────────────────────────
def esc(s: str) -> str:
    return html_lib.escape(str(s), quote=True)


def date_dot(d: str) -> str:
    return d.replace("-", ".")


def url_for(path: str) -> str:
    """사이트 루트 기준 경로 → 절대 URL"""
    return f"{SITE_URL}/{path.lstrip('/')}"


def rel_to_root(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT))
    except Exception:
        return str(p)


# ────────────────────────────── 데이터 ──────────────────────────────
def load_posts() -> list[dict]:
    raw = json.loads(POSTS_JSON.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and "posts" in raw:
        raw = raw["posts"]
    if not isinstance(raw, list):
        raise SystemExit("posts.json 은 글 객체의 배열이어야 합니다.")

    posts: list[dict] = []
    seen: set[str] = set()
    for i, p in enumerate(raw):
        slug = str(p.get("slug", "")).strip()
        if not SLUG_RE.match(slug):
            raise SystemExit(f"posts.json[{i}]: slug 형식 오류: {slug!r} (소문자·숫자·하이픈만)")
        if slug in seen:
            raise SystemExit(f"posts.json[{i}]: slug 중복: {slug}")
        seen.add(slug)

        title = str(p.get("title", "")).strip()
        summary = str(p.get("summary", "")).strip()
        date = str(p.get("date", "")).strip()
        updated = str(p.get("updated", "") or date).strip()
        kind = str(p.get("kind", "JOURNAL")).strip().upper()
        if not title:
            raise SystemExit(f"posts.json[{i}] ({slug}): title 이 비었습니다.")
        if not summary:
            raise SystemExit(f"posts.json[{i}] ({slug}): summary 가 비었습니다.")
        if not DATE_RE.match(date) or not DATE_RE.match(updated):
            raise SystemExit(f"posts.json[{i}] ({slug}): date/updated 는 YYYY-MM-DD 형식이어야 합니다.")
        if kind not in KINDS:
            raise SystemExit(f"posts.json[{i}] ({slug}): kind 는 {' / '.join(KINDS)} 중 하나여야 합니다: {kind}")
        if p.get("draft"):
            continue

        md_path = MD_DIR / f"{slug}.md"
        if not md_path.exists():
            raise SystemExit(f"본문 파일이 없습니다: columns/md/{slug}.md")
        md = md_path.read_text(encoding="utf-8")

        keywords = p.get("keywords") or []
        if isinstance(keywords, str):
            keywords = [k.strip() for k in keywords.split(",") if k.strip()]
        faq = p.get("faq") or []
        posts.append(
            {
                "slug": slug,
                "kind": kind,
                "title": title,
                "summary": summary,
                "date": date,
                "updated": updated,
                "keywords": [str(k).strip() for k in keywords if str(k).strip()],
                "faq": [
                    {"q": str(x.get("q", "")).strip(), "a": str(x.get("a", "")).strip()}
                    for x in faq
                    if str(x.get("q", "")).strip() and str(x.get("a", "")).strip()
                ],
                "md": md,
            }
        )

    posts.sort(key=lambda x: (x["date"], x["slug"]))  # 오래된 글 → 최신 글
    kind_counts: dict[str, int] = {}
    for p in posts:
        kind_counts[p["kind"]] = kind_counts.get(p["kind"], 0) + 1
        p["seq"] = kind_counts[p["kind"]]  # 종류별 연재 번호 (JOURNAL 01, GUIDE 01 …)
    return posts


# ────────────────────────────── 금지 표현 ──────────────────────────────
def find_terms(text: str, terms: list[str]) -> list[str]:
    return [t for t in terms if t in text]


def strip_verification_meta(html_text: str) -> str:
    return re.sub(r'<meta name="(?:google|naver)-site-verification"[^>]*>\s*', "", html_text)


# ────────────────────────── 마크다운 렌더러 ──────────────────────────
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def _inline(text: str) -> str:
    t = html_lib.escape(text, quote=False)
    t = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", t)

    def repl_link(m: re.Match) -> str:
        label, url = m.group(1), m.group(2)
        if not re.match(r"^(https?://|mailto:|tel:|#|/|\.\./|[a-z0-9][a-z0-9./-]*\.html)", url):
            return m.group(0)
        ext = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
        return f'<a href="{url}"{ext}>{label}</a>'

    t = LINK_RE.sub(repl_link, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    # 브랜드 크림슨 선택 강조: ==텍스트== → <span class="em-red">텍스트</span>
    t = re.sub(r"==(.+?)==", r'<span class="em-red">\1</span>', t)
    return t


def render_markdown(md: str) -> tuple[str, list[dict]]:
    lines = md.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    toc: list[dict] = []
    i = 0
    sec = 0
    n = len(lines)

    def is_block_start(s: str) -> bool:
        return bool(
            not s
            or re.match(r"^#{2,3}\s+", s)
            or s.startswith(">")
            or s in ("---", "***")
            or re.match(r"^[-*]\s+", s)
            or re.match(r"^\d+\.\s+", s)
        )

    while i < n:
        line = lines[i].strip()
        if not line:
            i += 1
            continue

        if line in ("---", "***"):
            out.append("<hr>")
            i += 1
            continue

        m = re.match(r"^(#{2,3})\s+(.+)$", line)
        if m:
            level = len(m.group(1))
            sec += 1
            hid = f"sec-{sec}"
            text = m.group(2).strip()
            toc.append({"level": level, "id": hid, "text": text})
            tag = "h2" if level == 2 else "h3"
            out.append(f'<{tag} id="{hid}">{_inline(text)}</{tag}>')
            i += 1
            continue

        if line.startswith(">"):
            buf: list[list[str]] = [[]]
            while i < n and lines[i].strip().startswith(">"):
                content = lines[i].strip()[1:].strip()
                if content:
                    buf[-1].append(content)
                elif buf[-1]:
                    buf.append([])
                i += 1
            paras = [" ".join(chunk) for chunk in buf if chunk]
            out.append("<blockquote>" + "".join(f"<p>{_inline(p)}</p>" for p in paras) + "</blockquote>")
            continue

        if re.match(r"^[-*]\s+", line):
            items: list[str] = []
            while i < n:
                mm = re.match(r"^[-*]\s+(.+)$", lines[i].strip())
                if not mm:
                    break
                items.append(mm.group(1).strip())
                i += 1
            out.append("<ul>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + "</ul>")
            continue

        if re.match(r"^\d+\.\s+", line):
            items = []
            while i < n:
                mm = re.match(r"^\d+\.\s+(.+)$", lines[i].strip())
                if not mm:
                    break
                items.append(mm.group(1).strip())
                i += 1
            out.append("<ol>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + "</ol>")
            continue

        buf = []
        while i < n and not is_block_start(lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        if buf:
            out.append(f"<p>{_inline(' '.join(buf))}</p>")

    return "\n".join(out), toc


def render_toc(toc: list[dict]) -> str:
    if len(toc) < 3:
        return ""
    lis = []
    for item in toc:
        classes = []
        if item["level"] == 3:
            classes.append("toc-sub")
        elif re.match(r"^\d+\.\s", item["text"]):
            classes.append("toc-num")
        cls = f' class="{" ".join(classes)}"' if classes else ""
        lis.append(f'      <li{cls}><a href="#{item["id"]}">{esc(item["text"])}</a></li>')
    return (
        '<nav class="art-toc" aria-label="목차">\n'
        '      <p class="art-toc-h">Contents</p>\n'
        "      <ol>\n" + "\n".join(lis) + "\n      </ol>\n"
        "    </nav>"
    )


# ────────────────────────── 카드 · 공통 조각 ──────────────────────────
def card_html(post: dict, href: str, indent: str = "      ") -> str:
    no = f'{post["seq"]:02d}'
    kind = post["kind"]
    return (
        f'{indent}<a class="j-card" href="{esc(href)}">\n'
        f'{indent}  <div class="j-top"><span class="j-no">{no}</span>'
        f'<span class="j-kind">{esc(kind)}</span>'
        f'<span class="j-date"><time datetime="{post["date"]}">{date_dot(post["date"])}</time></span></div>\n'
        f'{indent}  <h3 class="j-title">{esc(post["title"])}</h3>\n'
        f'{indent}  <p class="j-sum">{esc(post["summary"])}</p>\n'
        f'{indent}  <span class="j-more">읽기 <i aria-hidden="true">→</i></span>\n'
        f"{indent}</a>"
    )


def row_html(post: dict, href: str, indent: str = "      ") -> str:
    no = f'{post["seq"]:02d}'
    return (
        f'{indent}<a class="jc-row" href="{esc(href)}">\n'
        f'{indent}  <span class="jc-no">{no}</span>\n'
        f'{indent}  <div class="jc-body">\n'
        f'{indent}    <p class="jc-meta">{esc(post["kind"])} {no} · {date_dot(post["date"])}</p>\n'
        f'{indent}    <h2 class="jc-title">{esc(post["title"])}</h2>\n'
        f'{indent}    <p class="jc-sum">{esc(post["summary"])}</p>\n'
        f"{indent}  </div>\n"
        f'{indent}  <span class="jc-arrow" aria-hidden="true">→</span>\n'
        f"{indent}</a>"
    )


def faq_html(post: dict) -> str:
    if not post["faq"]:
        return ""
    items = "\n".join(
        '      <details class="faq-item">\n'
        f'        <summary>{esc(x["q"])}</summary>\n'
        f'        <p class="faq-a">{esc(x["a"])}</p>\n'
        "      </details>"
        for x in post["faq"]
    )
    return (
        '<section class="art-faq" aria-labelledby="faq-title">\n'
        '      <h2 id="faq-title">자주 묻는 질문</h2>\n'
        f"{items}\n"
        "    </section>"
    )


# ────────────────────────── 공통 크롬(칼럼·아카이브) ──────────────────────────
HEADER = """<header class="hd is-solid">
  <div class="hd-in">
    <a class="logo" href="../" aria-label="CAMTALKERS TAIWAN — 홈으로">CAMTALKERS <span>TAIWAN</span></a>
    <nav class="nav-links" aria-label="주요 메뉴">
      <a href="../#event">EVENT</a>
      <a href="../#access">ACCESS</a>
      <a href="../#program">PROGRAM</a>
      <a href="../#criteria">CRITERIA</a>
      <a href="../#faq">FAQ</a>
      <a href="../#journal" aria-current="true">JOURNAL</a>
      <a href="../#apply">APPLY</a>
    </nav>
    <a class="nav-cta" href="../#apply">사전 문의</a>
  </div>
</header>"""

FOOTER = """<footer class="ft">
  <div class="ft-in">
    <p class="ft-brand">CAMTALKERS<span class="dot">·</span>taiwan.camtalkers.co.kr<span class="dot">·</span>2027 대만 CooMIC 5 공식 프로젝트</p>
    <p>대표 조한결 · 본사 대표 직통 <a href="tel:01063877285">010-6387-7285</a> · 카카오톡 hi2225</p>
    <p><a href="https://start.camtalkers.co.kr/" target="_blank" rel="noopener">본사 start.camtalkers.co.kr</a> · <a href="https://model.camtalkers.co.kr/" target="_blank" rel="noopener">전속 모델 model.camtalkers.co.kr</a></p>
    <p class="ft-note">일부 화보는 콘셉트 이해를 돕기 위한 에디토리얼 샘플입니다.</p>
  </div>
</footer>"""

CTA = """<section class="cta" aria-labelledby="cta-title">
  <div class="cta-in">
    <div class="eyebrow">Taipei 2027</div>
    <h2 class="cta-title serif" id="cta-title">COOMIC 5<span class="dot">.</span></h2>
    <p class="cta-sub">2027년 4월 24~25일, 대만 타이베이. 캠톡커즈 공식 부스에서 함께할 크리에이터의 비공개 사전 문의를 받습니다.</p>
    <div class="cta-actions">
      <a class="cta-primary" href="../#apply">사전 신청 문의하기 →</a>
      <a class="cta-ghost" href="../#event">행사 일정 보기</a>
    </div>
    <p class="cta-direct">카카오톡 hi2225 · 본사 대표 직통 010-6387-7285</p>
  </div>
</section>"""

PAGE_JS = """<script>
(function () {
  "use strict";
  var bar = document.getElementById("artProgress");
  var doc = document.documentElement;
  var ticking = false;
  function onScroll() {
    ticking = false;
    if (!bar) return;
    var y = window.pageYOffset || doc.scrollTop || 0;
    var max = Math.max(1, doc.scrollHeight - window.innerHeight);
    bar.style.transform = "scaleX(" + Math.min(1, y / max).toFixed(4) + ")";
  }
  function requestScroll() {
    if (!ticking) { ticking = true; window.requestAnimationFrame(onScroll); }
  }
  window.addEventListener("scroll", requestScroll, { passive: true });
  window.addEventListener("resize", requestScroll);
  onScroll();
})();
</script>"""


# ────────────────────────── JSON-LD ──────────────────────────
def org_node() -> dict:
    return {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": ORG_NAME,
        "alternateName": "CAMTALKERS",
        "url": ORG_URL,
        "logo": {
            "@type": "ImageObject",
            "url": url_for("assets/logo.png"),
            "width": 320,
            "height": 320,
        },
        "founder": {"@type": "Person", "name": ORG_FOUNDER},
        "sameAs": ORG_SAME_AS,
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "대만 CooMIC 5 프로젝트 사전 문의",
            "telephone": CONTACT_PHONE_INTL,
            "availableLanguage": "ko",
        },
    }


def website_node() -> dict:
    return {
        "@type": "WebSite",
        "@id": f"{SITE_URL}/#website",
        "name": SITE_NAME,
        "alternateName": SITE_NAME_KO,
        "url": f"{SITE_URL}/",
        "inLanguage": "ko-KR",
        "publisher": {"@id": ORG_ID},
    }


def jsonld_script(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def read_minutes(md: str) -> int:
    plain = re.sub(r"[#>*`\[\]()!_\-=]", "", md)
    chars = len(re.sub(r"\s+", "", plain))
    return max(1, int(round(chars / 480.0)))


# ────────────────────────── 칼럼 상세 페이지 ──────────────────────────
def render_column(post: dict, posts: list[dict], template: str) -> str:
    canonical = url_for(f'columns/{post["slug"]}.html')
    body_html, toc = render_markdown(post["md"])
    toc_html = render_toc(toc)
    faq_block = faq_html(post)

    # 관련 칼럼 (같은 종류 우선, 최신순, 최대 3편)
    others = [p for p in posts if p["slug"] != post["slug"]]
    others.sort(key=lambda x: (x["kind"] != post["kind"], -int(x["date"].replace("-", "")), x["slug"]))
    others = others[:3]
    if others:
        cards = "\n".join(card_html(p, f'{p["slug"]}.html', indent="      ") for p in others)
        related_html = (
            '<section class="rel" aria-labelledby="rel-title">\n'
            "  <div>\n"
            '    <div class="eyebrow">More from the Journal</div>\n'
            '    <h2 class="rel-title" id="rel-title">다음에 읽을 매거진</h2>\n'
            '    <div class="journal-grid rel-grid">\n'
            f"{cards}\n"
            "    </div>\n"
            '    <p class="rel-foot"><a href="index.html">전체 칼럼 보기 →</a></p>\n'
            "  </div>\n"
            "</section>"
        )
    else:
        related_html = (
            '<section class="rel" aria-labelledby="rel-title">\n'
            "  <div>\n"
            '    <div class="eyebrow">More from the Journal</div>\n'
            '    <h2 class="rel-title" id="rel-title">다음 매거진도 이어집니다</h2>\n'
            '    <p class="sec-sub">새 칼럼은 Taipei Journal과 홈페이지 JOURNAL 섹션에 차례로 올라갑니다.</p>\n'
            '    <p class="rel-foot"><a href="index.html">전체 칼럼 보기 →</a> · <a href="../#journal">홈페이지 JOURNAL</a></p>\n'
            "  </div>\n"
            "</section>"
        )

    graph = [
        org_node(),
        website_node(),
        {
            "@type": "Article",
            "@id": f"{canonical}#article",
            "headline": post["title"],
            "description": post["summary"],
            "datePublished": post["date"],
            "dateModified": post["updated"],
            "inLanguage": "ko-KR",
            "articleSection": SECTION_LABELS.get(post["kind"], "타이베이 저널"),
            "keywords": ", ".join(post["keywords"]),
            "wordCount": len(re.sub(r"\s+", " ", post["md"]).split()),
            "author": {"@id": ORG_ID},
            "publisher": {"@id": ORG_ID},
            "isPartOf": {"@id": f"{SITE_URL}/#website"},
            "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
            "image": {
                "@type": "ImageObject",
                "url": url_for(OG_IMAGE_PATH),
                "width": OG_IMAGE_W,
                "height": OG_IMAGE_H,
            },
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "홈", "item": f"{SITE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": "Taipei Journal", "item": url_for("columns/index.html")},
                {"@type": "ListItem", "position": 3, "name": post["title"], "item": canonical},
            ],
        },
    ]
    if post["faq"]:
        graph.append(
            {
                "@type": "FAQPage",
                "@id": f"{canonical}#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": x["q"],
                        "acceptedAnswer": {"@type": "Answer", "text": x["a"]},
                    }
                    for x in post["faq"]
                ],
            }
        )

    repl = {
        "TITLE": esc(post["title"]),
        "DESCRIPTION": esc(post["summary"]),
        "SUMMARY": esc(post["summary"]),
        "CANONICAL": canonical,
        "SITE_URL": SITE_URL,
        "OG_IMAGE": url_for(OG_IMAGE_PATH),
        "DATE_ISO": post["date"],
        "UPDATED_ISO": post["updated"],
        "DATE_DOT": date_dot(post["date"]),
        "SECTION": SECTION_LABELS.get(post["kind"], "타이베이 저널"),
        "KIND_NO": f'{post["kind"]} {post["seq"]:02d}',
        "READ_MIN": str(read_minutes(post["md"])),
        "TOC": toc_html,
        "BODY": body_html,
        "FAQ": faq_block,
        "RELATED": related_html,
        "JSONLD": jsonld_script({"@context": "https://schema.org", "@graph": graph}),
        "HEADER": HEADER,
        "CTA": CTA,
        "FOOTER": FOOTER,
        "JS": PAGE_JS,
    }
    out = template
    for k, v in repl.items():
        out = out.replace("{{" + k + "}}", v)
    return out


# ────────────────────────── 칼럼 목록(아카이브) ──────────────────────────
def render_archive(posts: list[dict], template: str) -> str:
    canonical = url_for("columns/index.html")
    latest = list(reversed(posts))  # 최신순
    if latest:
        rows = "\n".join(row_html(p, f'{p["slug"]}.html', indent="      ") for p in latest)
    else:
        rows = '      <p class="arch-empty">첫 칼럼을 준비하고 있습니다. 곧 이곳에 매거진이 올라갑니다.</p>'

    graph = [
        org_node(),
        website_node(),
        {
            "@type": "CollectionPage",
            "@id": f"{canonical}#page",
            "url": canonical,
            "name": "Taipei Journal — 캠톡커즈 대만 프로젝트 매거진",
            "description": "2027년 4월 대만 타이베이 CooMIC 二元創庫 5 개요부터 출국 준비 체크리스트, 비공개 사전 문의 안내까지. 캠톡커즈 대만 프로젝트 팀이 직접 쓰는 에디토리얼 매거진 아카이브.",
            "inLanguage": "ko-KR",
            "isPartOf": {"@id": f"{SITE_URL}/#website"},
            "about": {"@id": ORG_ID},
            "hasPart": [
                {
                    "@type": "Article",
                    "headline": p["title"],
                    "url": url_for("columns/" + p["slug"] + ".html"),
                    "datePublished": p["date"],
                }
                for p in latest
            ],
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "홈", "item": f"{SITE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": "Taipei Journal", "item": canonical},
            ],
        },
    ]
    repl = {
        "CANONICAL": canonical,
        "SITE_URL": SITE_URL,
        "OG_IMAGE": url_for(OG_IMAGE_PATH),
        "COUNT": str(len(latest)),
        "LIST": rows,
        "JSONLD": jsonld_script({"@context": "https://schema.org", "@graph": graph}),
        "HEADER": HEADER,
        "CTA": CTA,
        "FOOTER": FOOTER,
        "JS": PAGE_JS,
    }
    out = template
    for k, v in repl.items():
        out = out.replace("{{" + k + "}}", v)
    return out


# ────────────────────────── 홈페이지 갱신 ──────────────────────────
def update_homepage(html: str, posts: list[dict]) -> str:
    # 1) JOURNAL 카드 (최신 3개)
    latest = list(reversed(posts))[:3]
    if latest:
        cards = "\n".join(card_html(p, f'columns/{p["slug"]}.html', indent="      ") for p in latest)
        block = f'<div class="journal-grid">\n{cards}\n    </div>'
    else:
        block = '<p class="journal-empty">첫 칼럼을 준비하고 있습니다. 곧 이곳에 매거진이 올라갑니다.</p>'
    pat = re.compile(r"(<!-- JOURNAL:START[^>]*-->).*?(<!-- JOURNAL:END -->)", re.S)
    if not pat.search(html):
        raise SystemExit("index.html 에 <!-- JOURNAL:START --> / <!-- JOURNAL:END --> 마커가 없습니다.")
    html = pat.sub(lambda m: m.group(1) + "\n    " + block + "\n    " + m.group(2), html, count=1)

    # 2) canonical · og:url · og:image · twitter:image
    html = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITE_URL}/">', html, count=1)
    html = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{SITE_URL}/">', html, count=1)
    html = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{url_for(OG_IMAGE_PATH)}">', html, count=1)
    html = re.sub(r'<meta name="twitter:image" content="[^"]*">', f'<meta name="twitter:image" content="{url_for(OG_IMAGE_PATH)}">', html, count=1)
    return html


# ────────────────────────── sitemap · robots · CNAME ──────────────────────────
def render_sitemap(posts: list[dict]) -> str:
    lastmod = max((p["updated"] for p in posts), default="2027-01-01")
    rows = [
        f"  <url>\n    <loc>{SITE_URL}/</loc>\n    <lastmod>{lastmod}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>1.0</priority>\n  </url>",
        f"  <url>\n    <loc>{url_for('columns/index.html')}</loc>\n    <lastmod>{lastmod}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>",
    ]
    for p in reversed(posts):  # 최신 글부터
        loc = url_for("columns/" + p["slug"] + ".html")
        rows.append(
            f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{p['updated']}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(rows)
        + "\n</urlset>\n"
    )


def render_robots() -> str:
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n"


def render_cname() -> str | None:
    host = urlparse(SITE_URL).netloc
    if host.endswith(".github.io"):
        return None
    return host + "\n"


# ────────────────────────── 검증 ──────────────────────────
REQUIRED_META = [
    ("title", r"<title>[^<]+</title>"),
    ("meta description", r'<meta name="description" content="[^"]+"'),
    ("canonical", r'<link rel="canonical" href="https?://[^"]+"'),
    ("og:type", r'<meta property="og:type" content="[^"]+"'),
    ("og:title", r'<meta property="og:title" content="[^"]+"'),
    ("og:description", r'<meta property="og:description" content="[^"]+"'),
    ("og:url", r'<meta property="og:url" content="https?://[^"]+"'),
    ("og:image", r'<meta property="og:image" content="https?://[^"]+"'),
    ("twitter:card", r'<meta name="twitter:card" content="[^"]+"'),
    ("twitter:title", r'<meta name="twitter:title" content="[^"]+"'),
    ("twitter:description", r'<meta name="twitter:description" content="[^"]+"'),
    ("twitter:image", r'<meta name="twitter:image" content="https?://[^"]+"'),
    ("viewport", r'<meta name="viewport" content="[^"]+"'),
    ("html lang=ko", r'<html lang="ko">'),
    ("JSON-LD", r'<script type="application/ld\+json">\s*\{.*?\}\s*</script>'),
]

ATTR_RE = re.compile(r'\b(?:href|src)\s*=\s*"([^"]*)"')
ID_RE = re.compile(r'\bid="([^"]+)"')
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "tel:", "sms:", "javascript:", "data:", "//")


def check_meta(label: str, text: str, canonical: str, need_types: list[str]) -> list[str]:
    issues: list[str] = []
    for name, pat in REQUIRED_META:
        if not re.search(pat, text, re.S):
            issues.append(f"{label}: 메타 누락 — {name}")
    m = re.search(r'<link rel="canonical" href="([^"]+)">', text)
    if m and m.group(1) != canonical:
        issues.append(f"{label}: canonical 불일치 — {m.group(1)} (기대값 {canonical})")
    m = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', text, re.S)
    if m:
        try:
            data = json.loads(m.group(1))
            types = [n.get("@type") for n in data.get("@graph", [])]
            for t in need_types:
                if t not in types:
                    issues.append(f"{label}: JSON-LD 에 {t} 노드 없음")
        except Exception as e:  # noqa: BLE001
            issues.append(f"{label}: JSON-LD 파싱 실패 — {e}")
    # og:image 가 이 사이트 주소면 실제 파일이 있어야 한다
    for prop in ("og:image", "twitter:image"):
        m = re.search(rf'<meta (?:property|name)="{prop}" content="([^"]+)">', text)
        if m and m.group(1).startswith(SITE_URL + "/"):
            p = ROOT / m.group(1)[len(SITE_URL) + 1 :]
            if not p.exists():
                issues.append(f"{label}: {prop} 파일 없음 — {rel_to_root(p)}")
    return issues


def check_links(label: str, file_path: Path, text: str, cache: dict[Path, str], planned: dict[Path, str] | None = None) -> list[str]:
    issues: list[str] = []
    ids = set(ID_RE.findall(text))
    planned_paths = {p.resolve() for p in planned} if planned else set()
    for raw in ATTR_RE.findall(text):
        url = html_lib.unescape(raw.strip())
        if not url:
            issues.append(f"{label}: 빈 href/src")
            continue
        if url.startswith(EXTERNAL_PREFIXES):
            continue
        if url.startswith("#"):
            frag = url[1:]
            if frag and frag not in ids:
                issues.append(f"{label}: 페이지 안에 앵커 없음 — '{url}'")
            continue
        path_part, _, frag = url.partition("#")
        path_part = path_part.split("?", 1)[0]
        if not path_part:
            if frag and frag not in ids:
                issues.append(f"{label}: 페이지 안에 앵커 없음 — '{url}'")
            continue
        if path_part.startswith("/"):
            target = ROOT / path_part.lstrip("/")
        else:
            target = file_path.parent / path_part
        if path_part.endswith("/") or target.is_dir():
            target = target / "index.html"
        try:
            target = target.resolve()
        except Exception:  # noqa: BLE001
            issues.append(f"{label}: 링크 경로 해석 실패 — '{url}'")
            continue
        try:
            target.relative_to(ROOT)
        except ValueError:
            issues.append(f"{label}: 사이트 밖을 가리키는 링크 — '{url}'")
            continue
        in_plan = target in planned_paths
        if not in_plan and not target.exists():
            issues.append(f"{label}: 깨진 링크 — '{url}' → {rel_to_root(target)} 없음")
            continue
        if frag and target.suffix.lower() in (".html", ".htm"):
            if in_plan:
                ttext = planned.get(target)
            else:
                ttext = cache.get(target)
                if ttext is None:
                    ttext = target.read_text(encoding="utf-8")
                    cache[target] = ttext
            if frag not in set(ID_RE.findall(ttext)):
                issues.append(f"{label}: 링크 대상에 앵커 없음 — '{url}'")
    return issues


def validate(pages: dict[Path, str], posts: list[dict], sources: dict[str, str]) -> tuple[list[str], list[str]]:
    """pages: 생성/갱신될 HTML·CSS·XML 파일 경로→내용, sources: 사람이 쓴 원본 텍스트"""
    errors: list[str] = []
    warnings: list[str] = []
    cache: dict[Path, str] = {}

    # 1) 금지 표현 — 사람이 쓴 원본 + 생성 산출물 전부
    for label, text in sources.items():
        for term in find_terms(strip_verification_meta(text) if label == "index.html" else text, FORBIDDEN_TERMS):
            errors.append(f"{label}: 금지 표현 '{term}'")
    for path, text in pages.items():
        label = rel_to_root(path)
        if path.suffix.lower() in (".html", ".xml", ".txt", ".css"):
            for term in find_terms(strip_verification_meta(text) if label == "index.html" else text, FORBIDDEN_TERMS):
                errors.append(f"{label}: 금지 표현 '{term}'")
    for label, text in sources.items():
        if label.startswith("columns/") and label.endswith((".md", ".json")):
            hits = find_terms(text, SOFT_WARN_TERMS)
            if hits:
                warnings.append(f"{label}: 확인 권장 표현 {sorted(set(hits))} — 대만 CooMIC 5 프로젝트·공개용 안내 중심인지 확인")

    # 2) 메타 · JSON-LD · 링크
    home_expected = f"{SITE_URL}/"
    home_text = pages[INDEX_HTML]
    errors += check_meta("index.html", home_text, home_expected, ["Organization", "WebSite", "WebPage", "Event", "FAQPage"])
    errors += check_links("index.html", INDEX_HTML, home_text, cache, pages)
    # 홈 FAQ: 화면에 보이는 FAQ(<details class="hfaq-item">)와 FAQPage JSON-LD 문항 수·문구가 같아야 한다
    hm = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', home_text, re.S)
    if hm:
        try:
            hdata = json.loads(hm.group(1))
            hfaq = [n for n in hdata.get("@graph", []) if n.get("@type") == "FAQPage"]
            visible = re.findall(r'<details class="hfaq-item">\s*<summary>(.*?)</summary>\s*<p class="hfaq-a">(.*?)</p>\s*</details>', home_text, re.S)
            if hfaq:
                ents = hfaq[0].get("mainEntity", [])
                if len(ents) < 4:
                    errors.append(f"index.html: 홈 FAQPage 문항이 {len(ents)}개 — 4개 이상이어야 합니다")
                if len(visible) != len(ents):
                    errors.append(f"index.html: 홈 FAQ 화면 문항({len(visible)})과 FAQPage({len(ents)}) 수가 다릅니다")
                else:
                    for i, (q, a) in enumerate(visible):
                        if html_lib.unescape(q).strip() != str(ents[i].get("name", "")).strip():
                            errors.append(f"index.html: 홈 FAQ {i + 1}번 질문이 FAQPage 와 다릅니다")
                        if html_lib.unescape(a).strip() != str(ents[i].get("acceptedAnswer", {}).get("text", "")).strip():
                            errors.append(f"index.html: 홈 FAQ {i + 1}번 답변이 FAQPage 와 다릅니다")
        except Exception as e:  # noqa: BLE001
            errors.append(f"index.html: 홈 FAQPage 확인 실패 — {e}")

    archive_path = COLUMNS_DIR / "index.html"
    errors += check_meta("columns/index.html", pages[archive_path], url_for("columns/index.html"), ["Organization", "WebSite", "CollectionPage"])
    errors += check_links("columns/index.html", archive_path, pages[archive_path], cache, pages)

    for p in posts:
        path = COLUMNS_DIR / f'{p["slug"]}.html'
        label = f'columns/{p["slug"]}.html'
        need = ["Organization", "WebSite", "Article", "BreadcrumbList"]
        if p["faq"]:
            need.append("FAQPage")
        errors += check_meta(label, pages[path], url_for(label), need)
        errors += check_links(label, path, pages[path], cache, pages)
        if p["faq"]:
            m = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', pages[path], re.S)
            if m:
                data = json.loads(m.group(1))
                faq_nodes = [n for n in data.get("@graph", []) if n.get("@type") == "FAQPage"]
                if faq_nodes and len(faq_nodes[0].get("mainEntity", [])) != len(p["faq"]):
                    errors.append(f"{label}: FAQPage 문항 수({len(faq_nodes[0].get('mainEntity', []))})가 posts.json FAQ({len(p['faq'])})와 다릅니다")

    # 3) sitemap · robots · CNAME
    sitemap = pages[ROOT / "sitemap.xml"]
    for need_loc in [f"{SITE_URL}/", url_for("columns/index.html")] + [url_for("columns/" + p["slug"] + ".html") for p in posts]:
        if f"<loc>{need_loc}</loc>" not in sitemap:
            errors.append(f"sitemap.xml: {need_loc} 누락")
    if f"Sitemap: {SITE_URL}/sitemap.xml" not in pages[ROOT / "robots.txt"]:
        errors.append("robots.txt: Sitemap 주소 누락")
    cname = render_cname()
    if cname is not None and pages.get(ROOT / "CNAME") != cname:
        errors.append("CNAME 내용이 SITE_URL 과 다릅니다")
    return errors, warnings


# ────────────────────────── 메인 ──────────────────────────
def main() -> int:
    check_only = "--check" in sys.argv[1:]
    posts = load_posts()
    template_column = (TEMPLATES / "column.html").read_text(encoding="utf-8")
    template_archive = (TEMPLATES / "archive.html").read_text(encoding="utf-8")
    article_css = (TEMPLATES / "article.css").read_text(encoding="utf-8")
    home = INDEX_HTML.read_text(encoding="utf-8")
    new_home = update_homepage(home, posts)

    # 칼럼 상세·목록
    generated: dict[Path, str] = {}
    for p in posts:
        generated[COLUMNS_DIR / f'{p["slug"]}.html'] = render_column(p, posts, template_column)
    generated[COLUMNS_DIR / "index.html"] = render_archive(posts, template_archive)

    # assets/column.css = index.html 인라인 <style> + article.css
    m = re.search(r"<style>(.*?)</style>", new_home, re.S)
    css = (m.group(1).strip() + "\n\n" + article_css.strip() + "\n") if m else article_css

    sitemap = render_sitemap(posts)
    robots = render_robots()
    cname = render_cname()

    planned: dict[Path, str] = {
        INDEX_HTML: new_home,
        ROOT / "assets" / "column.css": css,
        ROOT / "sitemap.xml": sitemap,
        ROOT / "robots.txt": robots,
        ROOT / ".nojekyll": "",
        **generated,
    }
    if cname is not None:
        planned[ROOT / "CNAME"] = cname

    # 사람이 쓴 원본 (금지 표현 검사 대상)
    sources: dict[str, str] = {
        "index.html": home,
        "columns/posts.json": POSTS_JSON.read_text(encoding="utf-8"),
        "templates/column.html": template_column,
        "templates/archive.html": template_archive,
        "templates/article.css": article_css,
        "build_site.py": Path(__file__).read_text(encoding="utf-8"),
    }
    readme = ROOT / "README.md"
    if readme.exists():
        sources["README.md"] = readme.read_text(encoding="utf-8")
    for p in posts:
        sources[f'columns/md/{p["slug"]}.md'] = p["md"]

    errors, warnings = validate(planned, posts, sources)

    # 금지 표현이 있으면 산출물을 쓰지 않고 차단
    forbidden_errors = [e for e in errors if "금지 표현" in e]
    if forbidden_errors:
        print("✗ 발행 차단 — 아래 표현을 고친 뒤 다시 실행하세요:", file=sys.stderr)
        for e in forbidden_errors:
            print("  -", e, file=sys.stderr)
        return 1

    if check_only:
        stale = [rel_to_root(p) for p, content in planned.items() if not p.exists() or p.read_text(encoding="utf-8") != content]
        cname_path = ROOT / "CNAME"
        if cname is None and cname_path.exists():
            stale.append("CNAME(있어야 하지 않음)")
        if stale:
            errors.append("빌드 산출물이 최신이 아닙니다 — `python3 build_site.py` 를 먼저 실행하세요: " + ", ".join(stale))
        for w in warnings:
            print("  ⚠", w)
        if errors:
            print("✗ 검사 실패 — 아래 항목을 고친 뒤 다시 실행하세요:", file=sys.stderr)
            for e in errors:
                print("  -", e, file=sys.stderr)
            return 1
        print(f"✓ 최신 상태 · 금지 표현 0건 · 깨진 링크 0건 · 메타 누락 0건 · 글 {len(posts)}편 · {SITE_URL}")
        return 0

    for path, content in planned.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    if cname is None and (ROOT / "CNAME").exists():
        (ROOT / "CNAME").unlink()

    print(f"✓ 빌드 완료 — 글 {len(posts)}편 · {SITE_URL}")
    print(f"  · columns/: {', '.join(p['slug'] + '.html' for p in reversed(posts))} · index.html")
    print("  · index.html JOURNAL 카드 최신 3개 · sitemap.xml · robots.txt · assets/column.css")
    if cname:
        print(f"  · CNAME → {cname.strip()}")
    for w in warnings:
        print("  ⚠", w)
    if errors:
        print("✗ 검증 실패 — 아래 항목을 고친 뒤 다시 실행하세요:", file=sys.stderr)
        for e in errors:
            print("  -", e, file=sys.stderr)
        return 1
    print("✓ 검증 통과 — 금지 표현 0건 · 깨진 링크 0건 · 메타 누락 0건")
    return 0


if __name__ == "__main__":
    sys.exit(main())
