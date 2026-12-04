"""Build useful, crawlable product profiles from the existing public catalog.

Stable URLs are maintained in product-paths.json. These are purchasing guides,
not stock offers; specifications and documents are confirmed during quotation.
"""
import html
import json
import pathlib

from build_lib import page, header, footer, site_info, brand_strip, org_graph, ad_slot
import search_boost as sb
from catalog import catalog, declaration, public_label, compact_description, table_data, table_name, TABLE_ALIAS, SITE_URL, SITE_REV

ROOT = pathlib.Path(__file__).resolve().parent
DOCS = ROOT.parent / "docs"
e = html.escape
SYSTEM = {"metric": "미터", "inch": "인치", "both": "미터·인치"}
SYSTEM_EN = {"metric": "metric", "inch": "inch", "both": "metric and inch"}   # 영문 쪽 (site/build_en_site.py)
TIERS_EN = {"A": "Core family", "B": "Conditionally sourced item", "C": "Item reviewed from the standard text or drawing"}

TIERS = {"A": "주력 품목군", "B": "조건부 조달 품목", "C": "원문·도면 검토 품목"}
TITLE_NAMES = {"hn": "Hex Nut", "hh": "Heavy Hex Nut", "ihn": "Inch Hex Nut",
               "b7": "Stud Bolt B7", "b7m": "Stud Bolt B7M", "b8": "Stud Bolt B8/B8M",
               "l7": "Stud Bolt L7", "b16": "Stud Bolt B16", "scs": "Socket Head Cap Screw",
               "pw": "Plain Washer", "tr": "Threaded Rod"}
QUESTIONS = {
    "bolt": ["호칭·피치 또는 산 수와 나사 공차", "머리 형상, 전체 길이 기준과 나사부 길이", "재질 규격·강도 등급, 짝이 되는 너트·와셔"],
    "nut": ["짝이 되는 볼트의 호칭·피치 또는 산 수와 나사 공차", "일반·헤비·낮은 너트 등 형상과 맞변·높이", "너트 재질·등급과 볼트 등급의 조합"],
    "washer": ["볼트 호칭과 필요한 내경·외경·두께", "평·스프링·경사·실링 등 형상과 좌면 조건", "재질·경도와 짝이 되는 볼트·너트"],
    "stud": ["미터·인치 호칭, 피치 또는 산 수와 나사 공차", "길이 측정 기준, 나사부 길이와 양끝 형상", "스터드·너트의 재질 등급과 세트당 너트 수"],
    "pin": ["핀·키·링의 종류와 적용 도면", "축·구멍 또는 홈 치수와 끼워맞춤 요구", "재질·경도와 조립 조건"],
    "rivet": ["리벳·인서트 종류와 적용 도면", "판 두께·그립 범위, 구멍 또는 나사 치수", "본체·심재 재질과 설치 공구 조건"],
}
QUESTIONS_EN = {
    "bolt": ["Nominal size, pitch (or threads per inch) and thread tolerance", "Head type, overall-length basis and threaded length", "Material standard and property class, matching nut and washer"],
    "nut": ["Nominal size, pitch (or threads per inch) and thread tolerance of the mating bolt", "Style (regular, heavy, thin) with width across flats and height", "Nut material and grade, and the combination with the bolt grade"],
    "washer": ["Bolt size and the required inside diameter, outside diameter and thickness", "Style (flat, spring, bevel, sealing) and bearing-face condition", "Material and hardness, and the mating bolt and nut"],
    "stud": ["Metric or inch size, pitch or threads per inch, and thread tolerance", "Length measuring basis, threaded length and end shapes", "Material grade of stud and nut, and number of nuts per set"],
    "pin": ["Type of pin, key or ring and the application drawing", "Shaft, hole or groove dimensions and the fit requirement", "Material, hardness and assembly conditions"],
    "rivet": ["Type of rivet or insert and the application drawing", "Plate thickness and grip range, hole or thread size", "Body and mandrel material and the installation tool condition"],
}
# 네이버 서치어드바이저 검색어(2026-11)에 맞춰 제목·설명·다른 이름을 손본 품목.
# 값은 모두 공개 카탈로그(ea_catdata.js)의 품목명·kw 별칭·안내 문구에서 가져왔습니다. 80자를 넘기지 않습니다.
# 검색어 맞춤 쪽(site/search_boost.json)에 든 품목은 제목·설명을 그쪽에서 정하고, 여기에는 다른 이름(aka)만 남깁니다.
SEARCH_META = {
    "clinch": {
        "aka": ["클린칭너트", "압입너트", "셀프클린칭", "압입스터드", "클린칭 스터드", "압입 스탠드오프"]},
    "standoff": {
        "title": "육각 서포트(스페이서) 암-암·암-수 선택·견적 | 볼트노트",
        "desc": "기판·패널을 띄워 고정하는 육각서포트. 나사 호칭·몸통 길이·형식(암-암·암-수)·맞변·재질로 견적합니다.",
        "aka": ["육각서포트", "서포트", "육각 스페이서", "기판 서포트", "PCB 서포트", "암수 서포트", "암암 서포트"]},
    "keyinsert": {
        "aka": ["키인서트", "키 인서트", "키락 인서트", "셀프태핑 인서트", "자체 탭 인서트"]},
    "cotter": {
        "title": "분할핀(코터핀) 규격 ISO 1234·KS B ISO 1234·DIN 94 | 볼트노트",
        "desc": "분할핀 규격: ISO 1234(구 DIN 94), KS B ISO 1234, 인치는 ASME B18.8.1. 호칭은 구멍 지름입니다.",
        "aka": ["코터핀", "할핀", "와리핀", "스플릿핀", "분할 핀"]},
    "ipw": {
        "title": "인치 평와셔 SAE·USS(Type A·B) 규격 ASME B18.21.1 | 볼트노트",
        "desc": "인치 평와셔(SAE 좁은형·USS 넓은형·펜더와셔). ASME B18.21.1·ASTM F844, 미국산 장비 일반 체결용.",
        "aka": ["인치 와셔", "SAE 와셔", "USS 와셔", "인치 펜더와셔", "Flat Washer", "Fender Washer"]},
    "mhh": {
        "title": "미터 헤비 육각너트 A194M 2H·2HM·8M 단품 | 볼트노트",
        "desc": "Heavy Hex 너트 미터(A194M 2H·2HM·8M). 미터 스터드볼트와 짝이 되는 고온·고압용 헤비너트 단품입니다.",
        "aka": ["heavy hex 너트", "미터 헤비너트", "헤비 육각너트", "2H 너트", "8M 너트", "Metric Heavy Hex Nut"]},
    "fbolt": {
        "aka": ["J형 기초볼트", "J볼트", "L볼트", "L형 앵커볼트", "J형 앵커볼트", "매립볼트", "LA형", "JA형"]},
    "weldstud": {
        "aka": ["머리붙이 스터드", "머리붙이 스터드볼트", "weld볼트", "용접볼트", "웰드 스터드", "Weld Stud"]},
    "weldnut": {
        "title": "용접너트 육각·사각·플랜지 규격 DIN 929·DIN 928·KS B 1058 | 볼트노트",
        "desc": "사각 weld nut은 DIN 928, 육각은 DIN 929, 플랜지형은 ISO 21670, KS는 KS B 1058. 보통 생지로 공급합니다.",
        "aka": ["사각 용접너트", "사각 weld nut", "육각 용접너트", "웰드너트", "weld nut", "플랜지 용접너트"]},
}
EXTRA_CSS = """
.product-hero{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:32px;align-items:center;margin:24px 0 32px}
.product-hero figure{margin:0;background:#edf0f4;border-radius:12px;padding:20px;text-align:center}
.product-hero img{width:100%;max-width:576px;height:auto;display:block;margin:auto}.product-hero figcaption{font-size:12px;color:var(--ink-3);margin-top:12px}
.product-en{font-size:18px;color:var(--ink-2);margin:12px 0;overflow-wrap:anywhere}.product-actions{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:22px}
.product-actions>a:not(.cta){padding:10px 0;font-weight:700}.product-meta{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}
.product-meta span{padding:5px 10px;border:1px solid var(--hair-2);border-radius:6px;font-size:12px}.product-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,340px);gap:32px}
.product-grid>*{min-width:0}.product-grid table td{overflow-wrap:anywhere}.product-grid details{margin:18px 0;padding:16px;border:1px solid var(--hair-2);background:var(--sheet);border-radius:10px}
.product-grid summary{cursor:pointer;font-weight:700}.product-card{display:grid;grid-template-columns:80px minmax(0,1fr);align-items:center;gap:14px;min-height:120px}
.product-card img{width:80px;height:60px;object-fit:contain}.product-card small{display:block;color:var(--ink-3);margin-top:5px}.product-card b,.product-card span{display:block;overflow-wrap:anywhere}
.category-nav{display:flex;flex-wrap:wrap;gap:10px;margin:24px 0}.product-category{scroll-margin-top:24px;margin:32px 0 52px}.product-category h2{font-size:24px}.product-count{font-size:13px;color:var(--ink-3)}
.product-search{max-width:720px;margin:24px 0}.product-search label{font-weight:700}.product-search p{font-size:13px;color:var(--ink-3)}
.product-note{color:var(--ink-2);font-size:14px}.product-intro{max-width:800px}.product-intro p{font-size:17px;color:var(--ink-2)}
.product-dwg{margin:0 0 30px}.product-dwg figure{margin:0;border:1px solid var(--hair-2);border-radius:10px;background:#fff;padding:12px}.product-dwg img{width:100%;max-width:760px;height:auto;display:block;margin:auto}.product-dwg figcaption{font-size:12.5px;color:var(--ink-3);margin-top:8px}
.rfq-example{white-space:pre-wrap;overflow-wrap:anywhere;font-family:inherit;font-size:14px;background:#edf0f4;padding:18px;border-radius:8px}
@media(max-width:860px){.product-hero,.product-grid{grid-template-columns:minmax(0,1fr)}.product-hero{gap:20px}.product-hero figure{max-width:640px}.product-hero figure img{max-width:400px}}
"""


def document(title, description, path, body, crumbs, collection=False, extra=None, main_entity=None, lang="ko", alternates=None):
    url = SITE_URL + path
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage" if collection else "WebPage", "@id": url,
         "name": title, "description": description, "url": url, "inLanguage": lang, "dateModified": SITE_REV,
         "isPartOf": {"@id": SITE_URL + "#website"}, "publisher": {"@id": SITE_URL + "#organization"},
         **({"mainEntity": {"@id": main_entity}} if main_entity else {})},
        *org_graph(lang=lang),
        {"@type": "WebSite", "@id": SITE_URL + "#website", "name": "볼트노트", "url": SITE_URL},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": label, "item": SITE_URL.rstrip("/") + link}
            for i, (label, link) in enumerate(crumbs, 1)]},
        *(extra or []),
    ]}
    return page(title, description, path, body, ld, lang=lang, alternates=alternates).replace("</style>", EXTRA_CSS + "</style>", 1)


DWG_INDEX = None


def drawing_html(id, lang="ko"):
    """홈 앱의 품목 2D 도면을 정적 SVG로 옮긴 것(tools/render_drawings.mjs → docs/media/dwg/)이 있으면 그림 칸을 만든다. 없으면 빈 문자열.
    도면 값은 원문 대조 행만 쓰므로(app/SOURCE_RULE.md) 앱이 도면을 그리지 않는 품목은 여기서도 나오지 않는다."""
    global DWG_INDEX
    if DWG_INDEX is None:
        f = DOCS / "media/dwg/index.json"
        DWG_INDEX = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    d = DWG_INDEX.get(id)
    if not d:
        return ""
    if lang == "en":
        return (f'<section class="product-dwg"><h2>2D dimension drawing</h2><figure><img src="/media/dwg/{id}-en.svg" width="560" height="250" loading="lazy" alt="{e(d["en"])}">'
                f'<figcaption>{e(d["en"])}. Shown for one typical size; values only where checked against the source. Other sizes are confirmed in the quotation. Reference drawing, not for manufacture.</figcaption></figure></section>')
    return (f'<section class="product-dwg"><h2>2D 치수 도면</h2><figure><img src="/media/dwg/{id}.svg" width="560" height="250" loading="lazy" alt="{e(d["ko"])}">'
            f'<figcaption>{e(d["ko"])}. 대표 호칭 하나로 그렸고 원문 대조 값만 썼습니다. 다른 호칭은 <a href="/#c-{id}">2D 도면·사양 선택</a>에서 보거나 견적 때 확인합니다. 참고 도면이며 제작 도면이 아닙니다.</figcaption></figure></section>')


def image_for(id, shapes):
    looks = shapes.get(id, [])
    look = next((x for x in ["PL", "SS", *looks] if x in looks and (DOCS / f"media/shape/{id}-{x}.webp").exists()), None)
    return f"/media/shape/{id}-{look}.webp" if look else None


def related_library(id, library):
    return sorted([x for x in library if id in x.get("fam", []) or id in x.get("famko", {})],
                  key=lambda x: (x["kind"] != "part", x["kind"] != "std"))


def card(id, f, paths):
    thumb = f"/media/shape/{id}-s.webp"
    img = f'<img src="{thumb}" width="240" height="180" alt="{e(f["ko"])} 참고 형상" loading="lazy" decoding="async">' if (DOCS / thumb.lstrip("/")).exists() else ""
    return (f'<a class="card product-card" href="/products/{paths[id]}" data-product data-search="{e(f["ko"] + " " + f["en"] + " " + " ".join(x[1] for x in f["std"]))}">'
            + img + f'<div><b>{e(f["ko"])}</b><span lang="en">{e(f["en"])}</span><small>{TIERS[f["p"]]} · {SYSTEM[f["sys"]]}</small></div></a>')


def table_note(id, families, paths):
    """규격표(site/build_tables.py)가 있는 품목의 제품 안내에 한 줄로 잇는다. 표 자체는 규격표 페이지 한 곳에만 둔다."""
    if not hasattr(table_note, "tables"):
        table_note.tables = table_data()
    target = TABLE_ALIAS.get(id, id)
    t = table_note.tables.get(target)
    if not t:
        return ""
    name = table_name(families[target])
    lead = (f'머리 치수는 {e(name)}와 같은 표를 봅니다.' if target != id else
            f'{e(t["standard"])} 기준 {e(str(t["rows"][0][0]))}–{e(str(t["rows"][-1][0]))} {len(t["rows"])}개 호칭의 치수를 표로 정리했습니다.')
    return f'<h2>치수표</h2><p>{lead} <a href="/tables/{paths[target]}">{e(name)} 규격표 보기 →</a></p>'


def product_html(id, f, families, tiles, paths, library, shapes, info):
    category = next(t for t in tiles if t["id"] == f["t"])
    related = related_library(id, library)
    intro = f.get("use") or next((x["sum"] for x in related if x["kind"] == "part"), f["notes"][0]["d"])
    name = f["ko"]
    title = f'{name} ({TITLE_NAMES.get(id, f["en"])}) 규격·견적 | 볼트노트'
    if len(title) > 70:
        title = f'{name} 규격·구매·견적 | 볼트노트'
    desc = compact_description(f'{name} 구매·견적 안내. {f["en"]}. 사양·규격과 필요한 서류를 확인하고 BOM·RFQ로 문의하세요.')
    search = SEARCH_META.get(id, {})
    title, desc = search.get("title", title), search.get("desc", desc)
    boost = sb.get("products/" + paths[id])   # 검색어 맞춤 쪽 (site/search_boost.py): 제목·설명·요점·핵심 치수·자주 묻는 질문
    if boost:
        title, desc = boost["title"], boost["desc"]
    aka = f'<p class="product-note" style="margin:-6px 0 14px">다른 이름·검색어: {e(" · ".join(search["aka"]))}</p>' if search.get("aka") else ""
    image = image_for(id, shapes)
    visual = (f'<figure><img src="{image}" width="576" height="432" alt="{e(name)} 참고용 3D 형상" fetchpriority="high">'
              '<figcaption>참고용 렌더링 · 실제 제품 사진 아님<br>치수·재질·표면처리는 요청 사양으로 확인합니다.</figcaption></figure>') if image else ""
    notes = "".join(f'<li>{("<b>" + e(public_label(n["t"])) + "</b> ") if n.get("t") else ""}{e(public_label(n["d"]))}</li>' for n in f["notes"])
    standards = "".join(f'<tr><th scope="row">{e(org)}</th><td>{e(public_label(std))}</td></tr>' for org, std in f["std"])
    questions = QUESTIONS[f["t"]] + ["표면처리·사용 환경과 프로젝트 특수요건", "수량·단위, 필요한 날짜·납품지와 검사·추적 서류"]
    context = ("적용 원문·도면과 공급 조건을 먼저 검토하는 품목입니다." if f["p"] == "C" else
               "호칭·재질·표면처리와 공급 조건에 따라 조달 가능 여부를 확인합니다.")
    related_products = [k for k, x in families.items() if x["sg"] == f["sg"] and k != id][:6]
    options = ""
    for key, label in [("mats", "재질·강도 표기"), ("fins", "표면처리 표기")]:
        if f.get(key):
            options += f'<h3>{label}</h3><p>{e(" · ".join(public_label(v) for v in f[key]))}</p>'
    if options:
        options = '<details><summary>견적 검토 시 구분할 재질·표면처리</summary>' + options + '<p class="product-note">카탈로그의 검토 항목입니다. 모든 조합의 공급을 뜻하지 않습니다. 적용 규격·사용 조건과 공급처 회신을 함께 확인합니다.</p></details>'
    breadcrumb = [("홈", "/"), ("제품", "/products/"), (category["ko"], "/products/category/" + category["id"]), (name, "/products/" + paths[id])]
    crumbs = ' › '.join(f'<a href="{url}">{e(label)}</a>' for label, url in breadcrumb[:-1]) + " › " + e(name)
    example = f'품목: {name} / {f["en"]}\n적용 규격·판본: [BOM·도면의 표기]\n호칭·피치·길이: [원래 표기 그대로]\n재질·등급 / 표면처리: [요구 사양]\n수량·단위 / 필요 날짜·납품지: [요청 조건]\n특수요건·필요 서류 / 첨부: [BOM·RFQ·도면]'
    body = (header("products") + f'<main><div class="w"><p class="crumbs">{crumbs}</p>'
            + '<section class="product-hero"><div><p class="eyebrow">FASTENER PRODUCT GUIDE</p>'
            + f'<h1>{e(name)}</h1><p class="product-en" lang="en">{e(f["en"])}</p>'
            + (sb.answer_html(boost) if boost else "")
            + f'<div class="product-meta"><span>{TIERS[f["p"]]}</span><span>{SYSTEM[f["sys"]]} 표기 확인</span></div>{aka}<p class="lead">{e(public_label(intro))}</p>'
            + f'<div class="product-actions"><a class="cta" href="/#list">BOM·RFQ로 Sales 문의 →</a><a href="/#c-{id}">2D 도면·사양 선택 보기 ↗</a></div></div>{visual}</section>'
            + drawing_html(id)
            + (sb.keydims_html("products/" + paths[id], table_link="/tables/" + paths.get(boost.get("keydims", {}).get("table"), ""),
                               lib=next((x for x in library if x["id"] == boost.get("keydims", {}).get("lib")), None)) if boost else "")
            + '<div class="product-grid"><article><h2>적용 규격·구매 시 구분할 표기</h2>'
            + '<p class="product-note">아래 규격은 같은 치수·요건을 보장하는 대체 규격 목록이 아닙니다. BOM의 규격과 판본, 도면 요구를 기준으로 대조합니다.</p>'
            + f'<table><caption class="sr">{e(name)} 카탈로그 규격 표기</caption><thead><tr><th>기관·기준</th><th>규격과 적용 범위</th></tr></thead><tbody>{standards}</tbody></table>'
            + table_note(id, families, paths)
            + f'<h2>구매 전에 확인할 차이</h2><ul class="f">{notes}</ul>{options}'
            + (sb.faq_html(boost) if boost else "")
            + '<h2>이 품목의 RFQ에 넣을 내용</h2><p>새 양식을 작성할 필요 없이 기존 BOM·메모·요청서를 보내세요. 빠진 사양은 확인 질문으로 이어갑니다.</p>'
            + f'<pre class="rfq-example">{e(example)}</pre><a class="cta" href="/#list">이메일 주소·RFQ 예시 보기 →</a>'
            + '<p class="src">기존 공개 카탈로그의 규격 표기·안내를 정리했습니다. 개별 품목 검토일은 별도 기록되지 않았습니다. 설계·계약에는 적용 규격 원문과 고객 도면을 확인하며, 공개 치수표의 범위 밖 값은 추정하지 않습니다.</p>'
            + ad_slot("inline", f'{f["en"]} ' + " ".join(x[1] for x in f["std"]))
            + '</article><aside><div class="box dark"><h2>견적에서 확인하는 조건</h2>'
            + f'<p>{context}</p><p>재고·단가·납기와 제조사 서류 제공 여부는 공급처 확인 뒤 견적서에 적습니다.</p><a class="cta" href="/#list">Sales 문의 →</a></div>'
            + '<div class="box"><h2>사양 확인 질문</h2><ul class="f">' + ''.join(f'<li>{e(q)}</li>' for q in questions) + '</ul></div>'
            + ('<div class="box"><h2>관련 규격·구매 지식</h2><div class="chips">' + ''.join(f'<a class="chip" href="/lib/{x["id"]}">{e(x["t"])}</a>' for x in related[:8]) + '</div></div>' if related else '')
            + '<div class="box"><h2>구매 결정 경로</h2><p>단위 → 나사 → 재질·등급 → 코팅·환경 → 서류 순서로 확인합니다.</p><a href="/#lib?path=purchase">라이브러리에서 확인하기 →</a></div>' + ad_slot("side", f'{f["en"]} ' + " ".join(x[1] for x in f["std"])) + '</aside></div>'
            + ('<section class="product-category"><h2>함께 비교할 품목</h2><p class="product-note">참고용 렌더링 · 실제 제품 사진 아님</p><div class="cards">' + ''.join(card(k, families[k], paths) for k in related_products) + '</div></section>' if related_products else '')
            + '</div></main>' + brand_strip(info) + ad_slot("foot") + footer(info))
    out = document(title, desc, "products/" + paths[id], body, breadcrumb, extra=[sb.faq_ld(boost, SITE_URL + "products/" + paths[id])] if boost else None)
    return out.replace("</style>", sb.CSS + "</style>", 1) if boost else out


def listing_html(families, tiles, paths, info, category=None):
    selected = [category] if category else tiles
    label = category["ko"] if category else "볼트·너트·체결부품"
    title = f'{label} 구매·규격·견적 안내 | 볼트노트'
    desc = f'{label} 제품별 규격과 구매 확인 사항. 기존 BOM·메모·RFQ로 사양·공급 조건과 서류를 문의하세요.'
    path = "products/category/" + category["id"] if category else "products/"
    sections = []
    for tile in selected:
        count = sum(f["t"] == tile["id"] for f in families.values())
        groups = []
        for sub in tile["subs"]:
            ids = [id for id in sub["f"] if families[id]["t"] == tile["id"]]
            groups.append(f'<section data-product-group><h3>{e(sub["ko"])}</h3><div class="cards">' + ''.join(card(id, families[id], paths) for id in ids) + '</div></section>')
        sections.append(f'<section class="product-category" id="{tile["id"]}" data-product-category><h2><a href="/products/category/{tile["id"]}">{e(tile["ko"])}</a> <span class="product-count">{count}개 품목</span></h2><p lang="en">{e(tile["en"])}</p>' + ''.join(groups) + '</section>')
    crumbs = [("홈", "/"), ("제품", "/products/")] + ([(category["ko"], "/" + path)] if category else [])
    body = (header("products") + '<main><div class="w"><p class="crumbs"><a href="/">홈</a> › <a href="/products/">제품 안내</a></p>'
            + f'<div class="product-intro"><p class="eyebrow">FASTENER PRODUCT DIRECTORY</p><h1>{e(label)} 구매 안내</h1><p>모양이 비슷해도 규격과 용도는 다릅니다. 품목별로 사양·도면·구매 확인 사항을 읽고, 기존 BOM·RFQ를 Sales로 보내세요.</p></div>'
            + '<div class="product-actions"><a class="cta" href="/#list">BOM·RFQ로 Sales 문의 →</a><a href="/#products">도면·사양 선택 카탈로그 ↗</a></div>'
            + '<nav class="category-nav" aria-label="제품군">' + ''.join(f'<a class="chip" href="/products/category/{t["id"]}">{e(t["ko"])}</a>' for t in tiles) + '</nav>'
            + '<p class="product-note">주력 품목군 · 조건부 조달 품목 · 원문·도면 검토 품목을 구분합니다. 품목 수는 탐색 분류이며 재고·공급 확약이 아닙니다. 실제 가능 여부와 납기는 견적 시 확인합니다.</p>'
            + '<form class="product-search" role="search" id="product-search"><label for="product-q">품목명·영문명·규격으로 찾기</label><input class="q" id="product-q" type="search" placeholder="예: 육각너트, Hex Nut, A193 B7" autocomplete="off"><p id="product-count" aria-live="polite">제품 카드를 누르면 구매 안내로 이동합니다.</p></form>'
            + ad_slot("inline", "플랜트 플랜지 스터드") + '<p class="product-note">참고용 렌더링 · 실제 제품 사진 아님</p>' + ''.join(sections) + '</div></main>' + brand_strip(info) + ad_slot("foot") + footer(info)
            + '<script>' + (ROOT / "product-index.js").read_text(encoding="utf-8") + '</script>')
    return document(title, compact_description(desc), path, body, crumbs, True)


def main():
    families, tiles, paths = catalog()
    library = json.loads((ROOT / "lib.json").read_text(encoding="utf-8"))
    shapes = declaration(ROOT.parent / "app/src/v9_shape.js", "SHAPE_IMG")
    info = site_info()
    out = DOCS / "products"
    (out / "category").mkdir(parents=True, exist_ok=True)
    for old in out.rglob("*.html"):
        old.unlink()
    for id, f in families.items():
        (out / (paths[id] + ".html")).write_text(product_html(id, f, families, tiles, paths, library, shapes, info), encoding="utf-8")
    for tile in tiles:
        (out / "category" / (tile["id"] + ".html")).write_text(listing_html(families, tiles, paths, info, tile), encoding="utf-8")
    (out / "index.html").write_text(listing_html(families, tiles, paths, info), encoding="utf-8")
    print(f"wrote {len(families)} product guides + {len(tiles)} categories + directory")


if __name__ == "__main__":
    main()
