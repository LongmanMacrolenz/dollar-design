"""Validate the built crawlable URL graph, metadata and purchasing entry points."""
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from catalog import SITE_URL, HOME_TITLE, HOME_DESC, SOCIAL_IMAGE, SOCIAL_NOTE, brand_copy, catalog, product_urls, table_data, table_path, TABLE_ALIAS, T2_NOTE
from build_lib import site_info


class Document(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.title = ""
        self.h1 = 0
        self.meta = {}
        self.canonical = []
        self.links = []
        self.images = []
        self.ld = []
        self.visible = []
        self.tag = None
        self.script = False
        self.style = False
        self.jsonld = False
        self.buffer = ""
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tag = tag
        if tag == "h1": self.h1 += 1
        if tag == "meta": self.meta[attrs.get("name", attrs.get("property"))] = attrs.get("content", "")
        if tag == "link" and attrs.get("rel") == "canonical": self.canonical.append(attrs["href"])
        if tag == "a": self.links.append(attrs.get("href", ""))
        if tag == "img": self.images.append(attrs.get("src", ""))
        if tag == "style": self.style = True
        if tag == "script":
            self.script = True
            self.jsonld = attrs.get("type") == "application/ld+json"
            self.buffer = ""

    def handle_data(self, data):
        if self.tag == "title": self.title += data
        if self.jsonld: self.buffer += data
        if not self.script and not self.style: self.visible.append(data)

    def handle_endtag(self, tag):
        if tag == "script":
            if self.jsonld: self.ld.append(json.loads(self.buffer))
            self.script = self.jsonld = False
        if tag == "style": self.style = False
        self.tag = None


def resolve(path):
    if path == "/": return ROOT / "docs/index.html"
    target = ROOT / "docs" / path.lstrip("/")
    if path.endswith("/"): return target / "index.html"
    if target.suffix: return target
    return target.with_suffix(".html")


def check_tables(families, paths):
    """규격표(docs/tables/): 근거 기록이 있는 표만 올라가 있고, 표마다 근거 문구가 보이며, 값이 원본과 같고, 출처 사이트 이름이 없다."""
    import html
    import re
    tables = table_data()
    out = ROOT / "docs/tables"
    assert {p.stem for p in out.glob("*.html")} == {paths[id] for id in tables} | {"index"}, "docs/tables does not match the publishable list"
    records = ROOT / "tools/t2/records"
    for id, f in families.items():   # 기록 없는 T2 표와 표시 없는 표는 올리지 않는다
        if f.get("dims") and not (f["dims"].get("basis") == "T2" and (records / f"{id}.json").exists()):
            assert id not in tables, f"table without a provenance record must not be published: {id}"
    sites = {s["site"].lower() for p in records.glob("*.json") for s in json.loads(p.read_text(encoding="utf-8"))["sources"]}
    titles, descs = set(), set()
    hub = Document((out / "index.html").read_text(encoding="utf-8"))
    assert {"/tables/" + paths[id] for id in tables} <= set(hub.links) and "규격서 원문의 표가 아닙니다" in " ".join(hub.visible), "tables index"
    for id, t in tables.items():
        file = out / f"{paths[id]}.html"
        source = file.read_text(encoding="utf-8")
        doc = Document(source)
        text = " ".join(" ".join(doc.visible).split())
        assert f'치수 근거 {t["standard"]} · {t["note"]}' in text and "규격서 원문의 표가 아닙니다" in text, f"provenance line: {file}"
        assert (t["note"] == T2_NOTE) == (t["basis"] == "T2") and (not t["scope"] or t["scope"] in text), file
        body = source[source.index("<tbody>"):source.index("</tbody>")]
        rows = re.findall(r'<tr><th scope="row">(.*?)</th>(.*?)</tr>', body)
        assert len(rows) == len(t["rows"]) and f'data-rows="{len(t["rows"])}"' in source, f"row count: {file}"
        for (size, cells), row in zip(rows, t["rows"]):   # 칸마다 원본 값과 같다 (빈 칸 없음)
            shown = re.findall(r"<td>(.*?)</td>", cells)
            want = [str(v)[:-2] if isinstance(v, float) and repr(v).endswith(".0") else (repr(v) if isinstance(v, float) else str(v)) for v in row[1:]]
            assert html.unescape(size) == str(row[0]) and [html.unescape(x) for x in shown] == want and all(shown), (file, size, shown, want)
        assert not any(site in source.lower() for site in sites), f"source site name on a public page: {file}"
        assert {"/#list", "/tables/", "/products/" + paths[id], "/#c-" + id} <= set(doc.links), f"table page links: {file}"
        if any(src.startswith("/media/shape/") for src in doc.images):
            assert SOCIAL_NOTE in text, file
        assert doc.title not in titles and doc.meta["description"] not in descs, f"duplicate table title or description: {file}"
        titles.add(doc.title); descs.add(doc.meta["description"])
    for id in families:   # 제품 안내는 자기 규격표만 잇는다 (반나사 육각볼트는 온나사 표)
        links = {x for x in Document((ROOT / "docs/products" / f"{paths[id]}.html").read_text(encoding="utf-8")).links if x.startswith("/tables/") and x != "/tables/"}
        assert links == ({table_path(id)} if TABLE_ALIAS.get(id, id) in tables else set()), f"product page table link: {id} {links}"
    print(f"{len(tables)} dimension tables: provenance lines, values and links PASS")


def main():
    files = [ROOT / "docs/index.html", *sorted((ROOT / "docs/lib").glob("*.html")), *sorted((ROOT / "docs/products").rglob("*.html")),
             *sorted((ROOT / "docs/tables").glob("*.html")), *sorted((ROOT / "docs/notes").glob("*.html")), ROOT / "docs/ads/index.html", *sorted((ROOT / "docs/en").rglob("*.html"))]
    urls = [x.text for x in ET.parse(ROOT / "docs/sitemap-all.xml").findall("{*}url/{*}loc")]   # 모든 주소(네이버·빙). 구글용 sitemap.xml 은 바로 아래에서 본다 (2026-12-04)
    google_urls = [x.text for x in ET.parse(ROOT / "docs/sitemap.xml").findall("{*}url/{*}loc")]
    google_off = {SITE_URL + p for p in json.loads((ROOT / "site/google_noindex.json").read_text(encoding="utf-8"))["paths"]}
    assert google_off <= set(urls) and google_urls == [u for u in urls if u not in google_off], "sitemap.xml must be sitemap-all.xml minus site/google_noindex.json"
    assert all("/products/" in u for u in google_off), "Google-only noindex is for thin product guides only"
    assert len(urls) == len(set(urls)), "Duplicate sitemap URLs"
    families, tiles, paths = catalog()
    kakao = site_info().get("kakaoChat", "")
    assert len(files) == len(urls), "Sitemap and generated pages disagree"
    canonical = set()
    product_titles = set()
    product_descs = set()
    for file in files:
        source = file.read_text(encoding="utf-8")
        doc = Document(source)
        assert len(doc.canonical) == 1 and doc.canonical[0] in urls, file
        url = doc.canonical[0]
        assert url not in canonical, f"Duplicate canonical: {url}"
        canonical.add(url)
        assert resolve(urlsplit(url).path) == file, (url, file)
        assert doc.h1 == 1 and doc.title.strip(), file
        en_page = file.relative_to(ROOT / "docs").parts[0] == "en"   # 영문 쪽 (site/build_en_site.py): 영어 설명은 80자보다 길다
        assert 0 < len(doc.meta["description"]) <= (160 if en_page else 80), file
        if en_page:   # 영문 설명은 한국어 기준 80자에서 자르지 않는다 (mk2 2026-12-04): 잘렸다면(…) 120자 이상은 남아야 한다
            assert not doc.meta["description"].endswith("…") or len(doc.meta["description"]) >= 120, f"English description cut too short: {file}"
            # 영문 쪽 회사 문구는 화면과 같은 말 (대표 결재 a11): 해외 USD·EXW/FOB, 국내 KRW. 전화는 국제 표기
            ld_text = json.dumps(doc.ld, ensure_ascii=False)
            assert "customers in Korea." not in ld_text and '"areaServed": "KR"' not in ld_text, f"English structured data says Korea only: {file}"
            assert "010-" not in " ".join(doc.visible) and not any(x.startswith("tel:0") for x in doc.links), f"English page phone must be international (+82): {file}"
        assert doc.meta["og:description"] == doc.meta["description"], file
        assert doc.meta["og:title"] == doc.title, file
        assert doc.meta["og:url"] == url, file
        assert doc.meta["og:image"] == SITE_URL + SOCIAL_IMAGE, file   # 공유 그림 주소는 한 곳(catalog.py)에서만 정한다
        assert "noindex" not in doc.meta.get("robots", ""), file
        assert ("noindex" in doc.meta.get("googlebot", "")) == (url in google_off), (file, "googlebot noindex must match site/google_noindex.json")
        assert doc.ld, f"Missing structured data: {file}"
        if en_page:
            assert "/en/rfq" in doc.links or file.name == "index.html" and file.parent.name == "en", f"Missing English inquiry link: {file}"
        elif file != files[0]:   # 정적 페이지(사전·제품)는 끝의 볼트노트 띠에 문의 길 두 개를 둔다: 사이트 안의 Sales 화면과 카카오톡 채널
            assert "/#list" in doc.links and (not kakao or kakao in doc.links), f"Missing inquiry links: {file}"
        for href in [*doc.links, *doc.images]:
            parsed = urlsplit(href)
            if parsed.scheme or parsed.netloc or not parsed.path: continue
            assert parsed.path.startswith("/"), (file, href)
            assert resolve(parsed.path).exists(), (file, href)
        if "products" in file.parts and not en_page:
            text = " ".join(doc.visible)
            assert "/#list" in doc.links and "BOM" in text, file
            assert "mailto:" not in " ".join(doc.links), file
            assert "참고용 렌더링 · 실제 제품 사진 아님" in text, file
            assert doc.title not in product_titles and doc.meta["description"] not in product_descs, file
            product_titles.add(doc.title); product_descs.add(doc.meta["description"])
            if file.parent.name == "products" and file.stem != "index":
                id = next(k for k, v in paths.items() if v == file.stem)
                assert families[id]["ko"] in text and families[id]["en"] in text, file
                assert "/#c-" + id in doc.links, file
                assert "공급처 확인 뒤 견적서" in text, file
                assert len(text) > 700, f"Thin product guide: {file}"
    assert canonical == set(urls)
    check_tables(families, paths)
    # 공유 그림: 파일이 있고, 그림 원본(app/brand/social.html)이 홈과 같은 문구와 렌더링 표기를 쓰며, 홈의 그림 설명이 그 문구를 읽는다
    copy, card = brand_copy(), (ROOT / "app/brand/social.html").read_text(encoding="utf-8")
    assert resolve("/" + SOCIAL_IMAGE.split("?")[0]).exists() and "?v=" in SOCIAL_IMAGE, "share image"
    assert all(part in card for part in (*copy["h1"], copy["stamp"], copy["lead"], SOCIAL_NOTE)), "share card copy differs from the home (app/brand/social.html)"
    assert copy["stamp"] in Document(files[0].read_text(encoding="utf-8")).meta["og:image:alt"], "share image alt"
    # 없는 주소 안내(404.html): 검색에 넣지 않고(noindex·표준 주소 없음·사이트맵에 없음), 어느 깊이에서도 링크가 풀리게 루트 주소만 쓴다
    missing = Document((ROOT / "docs/404.html").read_text(encoding="utf-8"))
    assert "noindex" in missing.meta.get("robots", "") and not missing.canonical and "og:url" not in missing.meta, "404 page must stay out of search"
    assert missing.h1 == 1 and missing.title.strip() and not any(urlsplit(u).path in ("/404", "/404.html") for u in urls), "404 page shape"
    assert {"/", "/products/", "/lib/", "/#list"} <= set(missing.links), "404 page links"
    for href in [*missing.links, *missing.images]:
        parsed = urlsplit(href)
        if parsed.scheme or parsed.netloc or not parsed.path: continue
        assert parsed.path.startswith("/") and resolve(parsed.path).exists(), ("docs/404.html", href)
    assert set(product_urls()) <= canonical
    directory = Document((ROOT / "docs/products/index.html").read_text())
    assert {"/products/" + x for x in paths.values()} <= set(directory.links)
    for tile in tiles:
        category = Document((ROOT / f'docs/products/category/{tile["id"]}.html').read_text())
        assert {"/products/" + paths[k] for k, f in families.items() if f["t"] == tile["id"]} <= set(category.links)
    home = Document((ROOT / "docs/index.html").read_text())
    assert home.title == HOME_TITLE and home.meta["description"] == HOME_DESC
    assert "/products/hex-nut" in home.links and "/products/stud-bolt-b7" in home.links
    assert "Disallow: /\n" not in (ROOT / "docs/robots.txt").read_text()
    assert SITE_URL + "sitemap.xml" in (ROOT / "docs/robots.txt").read_text()
    assert (ROOT / "docs/ads.txt").read_text() == "google.com, pub-6804110869369028, DIRECT, f08c47fec0942fa0\n"
    # AI 참조 입구 (대표 요청 2026-11-18): llms.txt·llms-full.txt, 사이트맵 lastmod, 규격표 Dataset, 홈 정적 본문
    import datetime, re as _re
    from catalog import SITE_REV
    assert datetime.date.fromisoformat(SITE_REV) <= datetime.date.today(), "SITE_REV must not be in the future"
    for name in ("llms.txt", "llms-full.txt"):
        text = (ROOT / "docs" / name).read_text(encoding="utf-8")
        assert text.startswith("# 볼트노트") and SITE_URL in text and "workers.dev" not in text and SITE_REV in text, name
        assert "delivery within Korea" not in text and "한국 국내 납품" not in text and "USD" in text, f"{name}: overseas quotation (USD, EXW/FOB) must match the English pages"
    assert (ROOT / "docs/llms.txt").read_text(encoding="utf-8").count("/tables/") >= len(table_data())
    for name in ("sitemap.xml", "sitemap-all.xml"):   # 구글용과 전체 (2026-12-04). 아래 영문 짝 수는 전체(sitemap-all.xml)로 센다
        sitemap = (ROOT / "docs" / name).read_text(encoding="utf-8")
        lastmods = _re.findall(r"<lastmod>([0-9-]+)</lastmod>", sitemap)   # 쪽마다의 본문 수정일 (site/lastmod.py, 2026-12-03)
        assert len(lastmods) == sitemap.count("<url>") and all(datetime.date(2026, 10, 1) <= datetime.date.fromisoformat(d) <= datetime.date.today() + datetime.timedelta(days=1) for d in lastmods), f"{name} lastmod"
    assert "sitemap-all.xml" not in (ROOT / "docs/robots.txt").read_text(), "sitemap-all.xml is submitted to Naver/Bing only, not listed in robots.txt"
    sample = next(iter(table_data()))
    ld = json.loads(_re.search(r'<script type="application/ld\+json">(.*?)</script>', (ROOT / "docs" / table_path(sample).lstrip("/")).with_suffix(".html").read_text(encoding="utf-8"), _re.S).group(1))
    kinds = {n["@type"] for n in ld["@graph"]}
    assert {"Dataset", "Organization", "Person", "WebPage"} <= kinds, kinds
    assert all(n.get("dateModified", SITE_REV) <= SITE_REV for n in ld["@graph"])
    assert "볼트노트는 이런 곳입니다" in (ROOT / "docs/index.html").read_text(encoding="utf-8")
    # 영문 사이트 (대표 요청 2026-11-18): 한국어 쪽과 같은 경로의 짝, hreflang, 한글 잔존 없음, 사이트맵 수록
    hangul = _re.compile(r"[\u3131-\u318e\uac00-\ud7a3]")
    pairs = 0
    for kind in ("tables", "products", "lib"):
        ko = {q.relative_to(ROOT / "docs") for q in (ROOT / "docs" / kind).rglob("*.html")}
        en = {q.relative_to(ROOT / "docs" / "en") for q in (ROOT / "docs" / "en" / kind).rglob("*.html")}
        assert ko == en, (kind, sorted(ko ^ en)[:5])
        pairs += len(ko)
    assert pairs >= 500, pairs
    en_sitemap = sitemap.count(SITE_URL + "en/")
    assert en_sitemap >= pairs, (en_sitemap, pairs)
    for q in sorted((ROOT / "docs" / "en").rglob("*.html")):
        rel = q.relative_to(ROOT / "docs")
        text = q.read_text(encoding="utf-8")
        assert '<html lang="en"' in text, rel
        if q.parent != ROOT / "docs" / "en":
            ko_path = str(rel)[3:-5].removesuffix("index") if q.name == "index.html" else str(rel)[3:-5]
            assert f'hreflang="ko" href="{SITE_URL}{ko_path}"' in text and f'hreflang="en" href="{SITE_URL}en/{ko_path}"' in text, rel
            assert f'<a href="/{ko_path}" lang="ko" hreflang="ko"' in text, rel
        visible = _re.sub(r"<script.*?</script>|<style.*?</style>", "", text, flags=_re.S).replace("(볼트노트)", "")
        visible = _re.sub(r'<(a|span|b|p|li|nav)\b[^>]*lang="ko"[^>]*>.*?</\1>', "", visible, flags=_re.S)
        assert not hangul.search(visible), (rel, visible[max(0, hangul.search(visible).start() - 40):hangul.search(visible).start() + 40])
        assert "workers.dev" not in text, rel
    for q in sorted((ROOT / "docs").rglob("*.html")):
        rel = q.relative_to(ROOT / "docs")
        if rel.parts[0] in ("tables", "products", "lib") and q.name != "index.html" or (rel.parts[0] in ("tables", "products", "lib") and q.name == "index.html"):
            pass
    print("English site: pairs, hreflang, no Hangul: PASS")
    # Transition 광고 자리 (대표 요청 2026-11-19): 한국어 낱장은 inline·side·foot, 목록·홈은 foot만, 영문·404는 없음. 견적 안내가 광고보다 먼저
    ads_on = site_info().get("adsOn", True)   # 광고 스위치 SHOP.adsOn (app/src/e1_data.js). 2026-12-04 대표 결정으로 끔
    slot = _re.compile(r'class="tr-ad[^"]*" data-slot="(\w+)"')
    for q in sorted((ROOT / "docs").rglob("*.html")):
        rel = q.relative_to(ROOT / "docs")
        text = q.read_text(encoding="utf-8")
        slots = slot.findall(text)
        if rel.parts[0] in ("admin",) or "googlee" in q.name or q.name.startswith("naver"):
            continue
        if not ads_on:   # 광고 끔: 어느 쪽에도 광고 스크립트·애드센스가 없고, 정적 쪽에는 빈 자리도 없다(홈 앱 조각의 빈 상자는 채울 스크립트가 없어 비어 있다)
            assert "/assets/tr-ad/" not in text and "adsbygoogle" not in text, rel
            assert not slots or rel.parts == ("index.html",), (rel, slots)
            continue
        if rel.parts[0] == "en" or rel.name == "404.html":
            assert not slots and "tr-ad" not in text, rel
        elif rel.parts[0] in ("tables", "products", "lib") and q.name != "index.html" and rel.parts[:2] != ("products", "category"):
            assert slots == ["inline", "side", "foot", "rail"], (rel, slots)   # 본문 끝 카드 · 옆 칸 카드 · 바닥 띠(하나만) · 떠 있는 배너
            assert "tr-ad-mid" not in text and text.index('href="/#list"') < text.index('data-slot="inline"'), rel
            assert text.rindex('class="bn-strip"') < text.rindex('data-slot="foot"') < text.index("<footer"), rel
        elif rel.parts[0] in ("tables", "products") and rel.name == "index.html" or rel.parts == ("lib", "index.html") or rel.parts[:2] == ("products", "category"):
            assert slots == ["inline", "foot", "rail"], (rel, slots)   # 모음 쪽: 위쪽 카드 하나와 바닥 띠
        elif rel.parts == ("index.html",):
            assert sorted(slots) == ["foot", "inline", "rail"], (rel, slots)   # 홈: 바닥 띠(정적)와 제품 목록 다음 카드(앱 화면 조각 안)
        elif rel.name == "index.html":
            assert slots == ["foot", "rail"], (rel, slots)
        if slots:
            assert "/assets/tr-ad/tr-ad.css" in text and "/assets/tr-ad/tr-ad.js" in text, rel
    for name in ("tr-ad.css", "tr-ad.js", "bn-ad.css", "bn-ad.js", "cover-01.jpg", "machine-compressor.jpg", "radar-globe.jpg"):
        assert (ROOT / "docs/assets/tr-ad" / name).stat().st_size > 1000, name
    ad_js = (ROOT / "docs/assets/tr-ad/tr-ad.js").read_text(encoding="utf-8")
    assert "localStorage" not in ad_js and "cookie" not in ad_js and "fetch(" not in ad_js and "XMLHttpRequest" not in ad_js and "sponsored" in ad_js
    bn_js = (ROOT / "docs/assets/tr-ad/bn-ad.js").read_text(encoding="utf-8")
    assert "localStorage" not in bn_js and "sessionStorage" not in bn_js and "cookie" not in bn_js and "fetch(" not in bn_js and "XMLHttpRequest" not in bn_js
    print("Transition ad slots: KO detail pages A·B·C(one strip)·rail, lists card+C, none on /en/ and 404: PASS" if ads_on else "Ads off (SHOP.adsOn false): no ad scripts, AdSense or ad slots on any page: PASS")
    for name, expected in [("googlee7950c29a2b5a35e.html", 53), ("naver873356c1ec7239a24ea882fae7172928.html", 67)]:
        assert len((ROOT / "docs" / name).read_bytes()) == expected, name
    print(f"{len(families)} product guides, {len(tiles)} categories, {len(urls)} canonical URLs: metadata and public links PASS")


if __name__ == "__main__":
    main()
