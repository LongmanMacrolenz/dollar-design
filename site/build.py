"""site/page.html(본문 조각)을 배포용 완전한 HTML 문서로 감싼다.

사용법: python3 site/build.py [출력 경로]   (기본값: docs/index.html, Cloudflare 배포 폴더)
공통 도메인·검색 문구는 site/catalog.py에서 관리한다.
"""
import hashlib
import html
import json
import pathlib
import re
import sys

from catalog import catalog, brand_copy, home_copy, table_data, SITE_URL, HOME_TITLE, HOME_DESC, SOCIAL_IMAGE
from build_lib import site_info, beacon_tag, adsense_tag, TRAD
from build_en import facts

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "page.html"

SEO_TITLE = HOME_TITLE
SEO_DESC = HOME_DESC
OG_IMAGE = SOCIAL_IMAGE  # docs/brand/boltnote-social.png, 1280x720 (catalog.py)
OG_W, OG_H = 1280, 720
BOOT_BG = "#0a0e13"     # 홈의 어두운 바탕 (app/src/zzzzzzzzzz_home.css). 휴대폰 브라우저 위쪽 색으로도 쓴다
PAPER_BG = "#f4f3ef"    # 다른 화면의 밝은 바탕 (app/src/zzz_experience.css --paper)
# 첫 그림 전에 도는 작은 스크립트. (1) 저장해 둔 화면 밝기를 먼저 적용해 밝은 화면이 번쩍이지 않게 한다 (app/base.html themePref와 같은 값).
# (2) <html class="bn-boot-home">은 정적으로 붙어 있다. 홈이 아닌 화면(#list 등)으로 바로 들어오면 bn-boot-route로 바꿔 홈 개요가 잠깐 보이지 않게 한다.
#     본 스크립트가 끝까지 돌면 iaAfterNav(app/src/v7_ia.js)가 두 클래스를 지운다. 실패해서 남아 있으면 개요를 다시 보인다.
#     본 스크립트는 APP_LOADER가 나중에 붙이므로(아래) 확인은 문서 load 때 한다. 붙인 스크립트가 끝나야 load가 오므로 정상이면 이미 지워져 있다.
BOOT_SCRIPT = (
    "(function(){var d=document.documentElement;"
    "try{var t=JSON.parse(localStorage.getItem('bn.theme')||'null');if(t==='dark'||t==='auto')d.setAttribute('data-theme',t);}catch(e){}"
    "try{var h=location.hash.slice(1);if(h&&h!=='home'){d.classList.remove('bn-boot-home');d.classList.add('bn-boot-route');"
    "var m=document.querySelector('meta[name=\"theme-color\"]');if(m&&!d.hasAttribute('data-theme'))m.content='" + PAPER_BG + "';"
    "addEventListener('load',function(){if(d.classList.contains('bn-boot-route')){d.classList.remove('bn-boot-route');d.classList.add('bn-boot-home');}});}}catch(e){}"
    "})();"
)


def social_alt() -> str:
    """공유 그림의 설명. 기존 브랜드 그림에 적힌 문구를 그대로 읽는다."""
    copy = brand_copy()
    return f"볼트노트 — {' '.join(copy['h1'])} {copy['stamp']} 체결부품으로 조립된 펌프 케이싱의 참고용 렌더링(개념 형상)."


def head_meta() -> str:
    t, d = html.escape(SEO_TITLE), html.escape(SEO_DESC)
    img = SITE_URL + OG_IMAGE
    return (
        f'<meta name="description" content="{d}">\n'
        '<meta name="robots" content="index,follow">\n'
        f'<meta name="theme-color" content="{BOOT_BG}">\n'
        '<link rel="icon" href="/brand/boltnote-mark.svg" type="image/svg+xml">\n'
        f'<link rel="canonical" href="{SITE_URL}">\n'
        f'<link rel="alternate" hreflang="ko" href="{SITE_URL}">\n'
        f'<link rel="alternate" hreflang="en" href="{SITE_URL}en/">\n'
        f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}en/">\n'   # 해외 기본은 영문판 (2026-12-03)
        '<meta property="og:type" content="website">\n'
        '<meta property="og:locale" content="ko_KR">\n'
        '<meta property="og:site_name" content="볼트노트">\n'
        f'<meta property="og:url" content="{SITE_URL}">\n'
        f'<meta property="og:title" content="{t}">\n'
        f'<meta property="og:description" content="{d}">\n'
        f'<meta property="og:image" content="{img}">\n'
        f'<meta property="og:image:width" content="{OG_W}">\n'
        f'<meta property="og:image:height" content="{OG_H}">\n'
        f'<meta property="og:image:alt" content="{html.escape(social_alt())}">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        f'<meta name="twitter:title" content="{t}">\n'
        f'<meta name="twitter:description" content="{d}">\n'
        f'<meta name="twitter:image" content="{img}">\n'
        + '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@graph": [
                {"@type": "Organization", "@id": SITE_URL + "#organization", "name": "볼트노트",
                 "alternateName": "Boltnote", "url": SITE_URL, "logo": SITE_URL + "brand/boltnote-mark.svg"},
                {"@type": "WebSite", "@id": SITE_URL + "#website", "name": "볼트노트", "url": SITE_URL,
                 "publisher": {"@id": SITE_URL + "#organization"}},
                {"@type": "WebPage", "@id": SITE_URL, "url": SITE_URL, "name": SEO_TITLE,
                 "description": SEO_DESC, "inLanguage": "ko", "isPartOf": {"@id": SITE_URL + "#website"}},
            ]}, ensure_ascii=False) + '</script>\n'
    )


def initial_home() -> str:
    """자바스크립트가 홈을 그리기 전의 첫 그림. 기업 홈과 같은 문구·제품 그림을 보인다.
    검색 엔진과 자바스크립트를 끈 방문자는 이 내용을 그대로 본다 (검색 전용으로 숨긴 본문은 없다, site/SEARCH.md).
    클래스는 bn-boot-*만 쓴다: .bn-tighten·.bn-brand-copy·#h-z-a는 본 화면의 것이라 여기서 쓰면 시험이 헷갈린다. 모양은 app/src/zzzzzzzzzz_home.css."""
    families, tiles, paths = catalog()
    copy = home_copy()
    products = ["hbf", "hbp", "hn", "hh", "b7", "b8", "l7", "scs", "pw", "tr"]
    links = ''.join(f'<li><a href="/products/{paths[id]}">{html.escape(families[id]["ko"])} · {html.escape(families[id]["en"])}</a></li>' for id in products)
    categories = ' · '.join(f'<a href="/products/category/{t["id"]}">{html.escape(t["ko"])}</a>' for t in tiles)
    email = html.escape(site_info()["rfq"])
    days, years = facts()
    info = site_info()
    n_tables = len(table_data())
    about = "".join(f"<li>{html.escape(x)}</li>" for x in [
        "하는 일: 산업용 볼트·너트·스터드 등 체결부품의 사양을 검토하고 견적·공급합니다. 거래 상대는 사업자입니다.",
        "받는 자료: BOM·RFQ(엑셀·PDF), 도면, 사진, 메모를 그대로 받습니다. 정해진 양식은 없습니다.",
        f"회신: 받은 요청은 접수 확인 메일을 드리고, 20줄 이하는 {days}영업일 안에 견적합니다.",
        "공급: 재고를 두지 않고 주문마다 국내 공급처에서 조달합니다. 단가와 납기는 공급처 확인 뒤 견적서에 적습니다.",
        (f"운영: 대표 {info['owner']}, 기계엔지니어" + (f", 회전기기 분야 {years}년." if years else ".")) if info["owner"] else "운영: 기계엔지니어가 견적 줄을 직접 읽습니다.",
        f"규격표: 볼트·너트·와셔·핀 등 {n_tables}종의 치수표를 공개합니다. 규격서 원문이 아니라 공개 자료를 대조한 참고 표이며 표마다 근거를 적습니다.",
    ])
    return ('<main id="view" class="wrap" tabindex="-1"><section class="search-overview bn-boot" aria-labelledby="initial-home-title">'
            '<div class="bn-boot-stage"><div class="bn-wrap bn-boot-grid"><div class="bn-boot-copy">'
            '<p class="bn-boot-eyebrow" lang="en">BOLTNOTE <span>/</span> INDUSTRIAL FASTENERS</p>'
            f'<h1 id="initial-home-title"><span>{html.escape(copy["h1"][0])}</span><span>{html.escape(copy["h1"][1])}</span></h1>'
            f'<p class="bn-boot-lead">{html.escape(copy["lead"])}</p>'
            '<p class="bn-boot-actions"><a class="bn-boot-btn" href="/#list">견적 문의 <span aria-hidden="true">↗</span></a>'
            '<a class="bn-boot-btn ghost" href="/products/">취급 제품 보기 <span aria-hidden="true">↗</span></a></p>'
            '<p class="bn-company-invitation">기존 BOM·RFQ·사진으로 시작하셔도 됩니다.</p></div>'
            '<figure><img src="/media/boltnote-hero.webp" width="1536" height="1024" fetchpriority="high" alt="육각볼트, 렌치볼트, 스터드, 너트, 와셔와 핀의 형상 예시">'
            '<figcaption>참고용 렌더링 · 실제 제품 사진 아님</figcaption></figure>'
            '</div></div><div class="bn-wrap bn-boot-more">'
            '<p>볼트노트는 기존 BOM·메모·RFQ를 읽고 체결부품의 사양, 공급 조건과 필요한 서류를 확인합니다. 미터·인치 볼트, 육각너트·헤비너트, ASTM 스터드와 기계 체결부품을 품목별로 살펴보세요.</p>'
            f'<p><a href="/#list">BOM·RFQ로 Sales 문의 →</a> · 견적 이메일 {email}</p>'
            f'<h2>볼트노트는 이런 곳입니다</h2><ul class="bn-boot-facts">{about}</ul>'
            f'<h2>제품별 규격·구매 안내</h2><p>{categories}</p><ul>{links}</ul>'
            '<p><a href="/products/">전체 제품 안내</a> · <a href="/tables/">볼트·너트 규격표 모음</a> · <a href="/lib/">체결부품 규격·구매 지식 라이브러리</a></p>'
            '<p>주력 품목군, 조건부 조달 품목, 원문·도면 검토 품목을 구분합니다. 재고·단가·납기와 서류 제공 여부는 공급처 확인 뒤 견적서에 적습니다.</p>'
            '<noscript><p>견적은 위 이메일로 기존 자료를 보내 주세요. 제품 안내와 라이브러리는 자바스크립트 없이도 읽을 수 있습니다.</p></noscript>'
            '</div></section></main>')


# 홈 모바일 속도 (2026-12-04, 대표 지시 "검색 유입 키우기 1단계"): 예전에는 앱 스크립트(약 2.5MB)가 홈 HTML 안에 통째로 있어
# 휴대폰에서 첫 그림·LCP가 늦었다(PageSpeed 모바일 60점, LCP 9.3초). 배포용 문서에서만 그 스크립트를 바깥 파일
# docs/assets/app/app.<내용 해시>.js 로 뺀다. 첫 화면은 initial_home()의 정적 본문(글·제품 그림)이 먼저 그리고,
# 본문 끝의 작은 APP_LOADER가 제품 그림이 한 번 그려진 뒤에 앱 스크립트를 붙인다. 그래서 LCP(제품 그림)가 앱 스크립트를
# 내려받는 일과 겹치지 않는다. 그림이 3초 안에 안 오거나 창이 숨겨져 있어도 붙이고, 다른 화면(#list 등)으로 바로 오면 곧바로 붙인다.
# 앱은 그때 location.hash 를 읽어 화면을 그리므로 그 사이에 누른 링크도 그대로 열린다.
# site/page.html(엔진 점검 3종이 여는 본문 조각)은 그대로 한 파일이다. 내용이 바뀔 때만 파일 이름이 바뀌므로
# docs/_headers 에서 /assets/app/* 를 오래 캐시한다. 지난 이름의 파일은 빌드가 지운다.
APP_DIR = "assets/app"
APP_SCRIPT_START = "<script>\n(() => {\n'use strict';\n"
APP_LOADER = (
    "(function(){var d=document,i=d.querySelector('.bn-boot-grid img'),done=0;"
    "function go(){if(done)return;done=1;var s=d.createElement('script');s.src='__SRC__';d.body.appendChild(s);}"
    "if(i&&!d.documentElement.classList.contains('bn-boot-route')){"
    "var paint=function(){requestAnimationFrame(function(){setTimeout(go,0);});};"
    "if(i.complete)paint();else{i.addEventListener('load',paint);i.addEventListener('error',go);}"
    "setTimeout(go,3000);}else go();"
    "})();"
)
FONT_CSS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=B612:wght@400;700&family=Barlow+Condensed:wght@600'
            '&family=Manrope:wght@400;500;600;700;800&family=Gothic+A1:wght@400;700;800&display=swap">')


def split_app_script(body: str, docs: pathlib.Path) -> str:
    """본문 끝의 앱 스크립트를 떼어 docs/assets/app/app.<해시>.js 로 쓰고, 그 자리에 APP_LOADER를 둔 본문을 돌려준다."""
    if body.count(APP_SCRIPT_START) != 1:
        raise ValueError("앱 스크립트 시작을 한 번만 찾아야 합니다 (app/base.html의 <script> 첫 줄)")
    start = body.index(APP_SCRIPT_START)
    end = body.index("</script>", start)
    if body[end + len("</script>"):].strip():
        raise ValueError("앱 스크립트는 본문의 맨 끝에 있어야 합니다 (정적 본문을 다 읽은 뒤에 붙도록)")
    js = body[start + len("<script>"):end]
    name = f"app.{hashlib.sha256(js.encode('utf-8')).hexdigest()[:12]}.js"
    folder = docs / APP_DIR
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("app.*.js"):
        if old.name != name:
            old.unlink()
    (folder / name).write_text(js, encoding="utf-8")
    return body[:start].rstrip() + "\n<script>" + APP_LOADER.replace("__SRC__", f"/{APP_DIR}/{name}") + "</script>\n"


def async_fonts(body: str) -> str:
    """글꼴 CSS가 첫 그림을 막지 않게 한다 (display=swap 이라 글꼴이 오면 바꿔 그린다). 자바스크립트가 꺼져 있으면 noscript 로 그대로 부른다."""
    if body.count(FONT_CSS) != 1:
        raise ValueError("app/base.html의 글꼴 <link>를 한 번만 찾아야 합니다")
    href = FONT_CSS[len('<link rel="stylesheet" href="'):-2]
    return body.replace(FONT_CSS, f'<link rel="stylesheet" href="{href}" media="print" onload="this.media=\'all\'">'
                                  f'<noscript>{FONT_CSS}</noscript>', 1)


def build(out: pathlib.Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    body = SRC.read_text(encoding="utf-8")
    body = split_app_script(body, out.parent)
    body = async_fonts(body)
    m = re.match(r"\s*<title>(.*?)</title>\s*", body, re.S)
    if m:
        body = body[m.end():]
    anchor = '<main id="view" class="wrap" tabindex="-1"></main>'
    if body.count(anchor) != 1:
        raise ValueError("Expected one interactive main placeholder")
    body = body.replace(anchor, initial_home(), 1)
    doc = (
        "<!doctype html>\n"
        '<html lang="ko" class="bn-boot-home">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        f"<title>{html.escape(SEO_TITLE)}</title>\n"
        "<style>[hidden]{display:none!important}body{margin:0}img{max-width:100%}</style>\n"
        f"{head_meta()}"
        f"<script>{BOOT_SCRIPT}</script>\n"
        f"{beacon_tag()}"
        f"{adsense_tag()}"
        f"{TRAD}"
        "</head>\n<body>\n"
        f"{body}\n"
        "</body>\n</html>\n"
    )
    out.write_text(doc, encoding="utf-8")
    print(f"wrote {out} ({len(doc):,} chars)")


if __name__ == "__main__":
    build(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "docs" / "index.html")
