"""English pages for overseas and English-speaking buyers → docs/en/index.html (대표 요청 2026-11-11).

대상: 해외 구매자와 한국에 있는 외국계 공장·플랜트·EPC 현장의 엔지니어·구매 담당.
국내 고객은 원화(KRW)·세금계산서, 해외 고객은 USD로 EXW·FOB 조건 견적(대표 결정 2026-12-04, 해외 고객이 주 고객).
문구는 사이트에 이미 있는 사실만 영어로 옮긴다(회신 영업일·응대 시간·연락처는 site/page.html에서 읽는다).
재고·가격·납기 약속, 실적·후기·인증, 회사·거래처 이름, 주소는 쓰지 않는다. 메일 앱을 여는 링크(mailto)는 두지 않는다.
"""
import html
import json
import pathlib
import re

from build_lib import page, site_info, MARK, KAKAO_MARK, org_graph
from catalog import SITE_URL, SITE_REV, table_data, catalog

ROOT = pathlib.Path(__file__).resolve().parent
DOCS = ROOT.parent / "docs"
e = html.escape

EN_CSS = """
.en-hero{padding:56px 0 40px;background:#0a0e13;color:#e8ecef}.en-hero .eyebrow{color:#93a0ac}.en-hero h1{color:#fff;font-size:clamp(30px,4.4vw,52px);max-width:900px}
.en-hero p.lead{color:#c3ccd4;max-width:760px;margin:18px 0 0}.en-actions{display:flex;flex-wrap:wrap;gap:12px;margin:26px 0 0;align-items:center}
.en-mail{display:inline-flex;align-items:center;gap:10px;min-height:50px;padding:0 20px;border-radius:999px;background:#F15A38;color:#10151B;font-weight:800;user-select:all}
.en-send{display:inline-flex;align-items:center;gap:10px;min-height:50px;padding:0 20px;border-radius:999px;background:#F15A38;color:#10151B;font-weight:800;text-decoration:none}
.en-actions a.ghost{display:inline-flex;align-items:center;gap:10px;min-height:50px;padding:0 20px;border:1px solid #5A6673;border-radius:999px;color:#F2F3EF;font-weight:800;text-decoration:none}
.en-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:18px 0}.en-grid .box h2{font-size:16px}
.en-steps{counter-reset:s;list-style:none;padding:0;margin:0;display:grid;gap:10px}.en-steps li{counter-increment:s;position:relative;padding:14px 16px 14px 52px;border:1px solid var(--hair-2);border-radius:10px;background:var(--sheet)}
.en-steps li:before{content:counter(s,decimal-leading-zero);position:absolute;left:16px;top:14px;font-weight:800;color:#F15A38}
.en-rfq{white-space:pre-wrap;overflow-wrap:anywhere;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:13.5px;background:#edf0f4;padding:18px;border-radius:8px}
.en-note{font-size:13px;color:var(--ink-3)}
.en-hero2{background:#0a0e13;color:#e8ecef;padding:48px 0 0}.en-hero2 .grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;align-items:center}
.en-hero2 .eyebrow{color:#93a0ac}.en-hero2 h1{color:#fff;font-size:clamp(30px,4.2vw,50px);line-height:1.18;margin:12px 0 0}.en-hero2 h1 span{display:block}.en-hero2 h1 span:first-child{font-weight:300;color:#b9c3cb}
.en-hero2 p.lead{color:#c3ccd4;margin:20px 0 0;max-width:560px}.en-hero2 .inv{font-size:13.5px;color:#93a0ac;margin:14px 0 0}
.en-hero2 figure{margin:0}.en-hero2 figure img{width:100%;height:auto;display:block;border-radius:6px}.en-hero2 figcaption{display:flex;justify-content:space-between;font-size:12px;color:#93a0ac;margin-top:8px}
.en-strip{display:grid;grid-template-columns:1.1fr 1fr 1fr 1fr;border-top:1px solid #26303a;margin-top:36px}.en-strip>*{padding:20px 22px;border-left:1px solid #26303a;color:#c3ccd4;text-decoration:none}.en-strip>*:first-child{border-left:0;padding-left:0}
.en-strip b{display:block;font-size:22px;color:#fff;font-weight:400}.en-strip b small{font-size:13px;margin-left:6px;color:#c3ccd4}.en-strip span{font-size:13px;color:#93a0ac}.en-strip strong{color:#fff;font-weight:500}
.en-sec{padding:56px 0 8px}.en-sec h2{font-size:clamp(24px,3vw,32px);line-height:1.25;margin:6px 0 10px}.en-sec .k{font-size:12px;letter-spacing:.12em;color:#F15A38;font-weight:800;margin:0}.en-sec .sub{color:var(--ink-2);max-width:620px}
.en-review{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;align-items:start}
.en-proof{counter-reset:p;list-style:none;padding:0;margin:20px 0 0;display:grid;gap:12px}.en-proof li{display:grid;grid-template-columns:36px 1fr;gap:10px}.en-proof li>span{font-weight:800;color:#F15A38}.en-proof b{display:block}.en-proof p{margin:2px 0 0;font-size:14.5px;color:var(--ink-2)}
.en-reviewer{margin:22px 0 0;padding:16px 18px;border:1px solid var(--hair-2);border-radius:10px;background:var(--sheet)}.en-reviewer .eyebrow{margin:0 0 6px}.en-reviewer b{font-size:17px}.en-reviewer span{display:block;font-size:14px;color:var(--ink-2)}
.en-sheet{border:1px solid var(--hair-2);border-radius:12px;background:#fff;padding:18px 20px}.en-sheet .hd{display:flex;justify-content:space-between;font-size:11.5px;letter-spacing:.08em;color:var(--ink-3);margin-bottom:12px}
.en-sheet .raw{font-family:ui-monospace,Menlo,Consolas,monospace;background:#edf0f4;border-radius:8px;padding:12px 14px;margin:6px 0 14px;font-size:14px}
.en-sheet dl{margin:0;display:grid;gap:10px}.en-sheet dt{font-weight:700;font-size:14px}.en-sheet dt span{color:#F15A38;margin-right:6px}.en-sheet dd{margin:2px 0 0;font-size:14px;color:var(--ink-2)}
.en-sheet .res{margin-top:16px;padding-top:14px;border-top:1px solid var(--hair-2)}.en-sheet .res b{display:block}.en-sheet .res small{color:var(--ink-3);font-size:12.5px}.en-sheet .disc{font-size:12px;color:var(--ink-3);margin:12px 0 0}
.en-tiles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:22px 0 10px}.en-tiles a{display:block;padding:18px;border:1px solid var(--hair-2);border-radius:12px;background:var(--sheet);text-decoration:none}
.en-tiles b{display:block;font-size:17px;color:var(--ink-1,#1d2330)}.en-tiles span{display:block;font-size:13px;color:var(--ink-3);margin-top:4px}
.en-ptiles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;margin:24px 0 10px;padding:0;list-style:none}
.en-ptiles a{display:block;text-decoration:none;color:inherit}.en-pvis{display:block;aspect-ratio:1;background:#f3f4f4 url('/media/boltnote-lineup.webp') no-repeat;background-size:300% 200%;border-radius:4px}
.en-pv-bolt{background-position:0 0}.en-pv-nut{background-position:50% 0}.en-pv-washer{background-position:100% 0}.en-pv-stud{background-position:0 100%}.en-pv-pin{background-position:50% 100%}.en-pv-rivet{background-position:100% 100%}
.en-ptop{display:flex;justify-content:space-between;font-size:11.5px;color:var(--ink-3);margin:12px 0 4px}.en-ptiles h3{font-size:18px;margin:0}.en-pdesc{display:block;font-size:13px;color:var(--ink-2);margin:6px 0 10px}.en-plink{display:flex;justify-content:space-between;font-size:12.5px;font-weight:700;border-top:1px solid var(--hair-2);padding-top:10px}
.en-colls{display:flex;flex-wrap:wrap;gap:8px 22px;align-items:center;border-top:1px solid var(--hair-2);border-bottom:1px solid var(--hair-2);padding:12px 0;margin:18px 0 0;font-size:13.5px}.en-colls span{color:var(--ink-3)}.en-colls a{font-weight:700;text-decoration:none}
.en-dark{background:#0e1319;color:#dfe5ea;padding:56px 0;margin-top:48px}.en-dark h2{color:#fff}.en-dark .sub{color:#aab5bf}.en-dark .en-steps li{background:#151c24;border-color:#26303a;color:#dfe5ea}
.en-card{background:#fff;color:#1b2129;border-radius:6px;padding:22px 24px;box-shadow:0 20px 40px rgba(0,0,0,.35);border-left:6px solid #F15A38}.en-card .row{display:flex;justify-content:space-between;align-items:center}.en-card small{font-size:11px;letter-spacing:.1em;color:#7a8590}
.en-card .who{margin:14px 0 4px;font-size:13px;color:#555}.en-card .nm{font-size:22px;font-weight:800}.en-card .en-mail{background:none;color:#1b2129;padding:0;min-height:0;border-radius:0}.en-card .mail{display:block;margin:14px 0;font-size:20px;font-weight:800;user-select:all;overflow-wrap:anywhere}
.en-card .bar{display:block;background:#F15A38;color:#10151B;font-weight:800;padding:12px 14px;border-radius:4px;text-decoration:none}.en-card a.ghost{color:#1b2129;border-color:#b9c0c8}.en-card .note{font-size:12.5px;color:#555;margin:10px 0 0}
.en-fcols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin:6px 0 10px}.en-fcols b{display:block;margin-bottom:6px}.en-fcols a{display:block;font-size:13px;margin:3px 0}
.en-links{display:flex;flex-wrap:wrap;gap:10px 18px;margin:14px 0 0}.en-links a{font-weight:700}
.en-contact .ghost{color:#10151B;border-color:#8a96a2}.en-contact{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;align-items:start}
.en-about{display:grid;gap:0;border-top:1px solid var(--hair-2);margin-top:18px}.en-about>div{display:grid;grid-template-columns:150px 1fr;gap:16px;padding:12px 0;border-bottom:1px solid var(--hair-2);font-size:14.5px}.en-about .lab{font-weight:800}
@media(max-width:860px){.en-ptiles{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.en-fcols{grid-template-columns:minmax(0,1fr)}.en-grid,.en-hero2 .grid,.en-review,.en-contact{grid-template-columns:minmax(0,1fr)}.en-tiles{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.en-strip{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.en-strip>*{border-left:0;padding-left:0}.en-about>div{grid-template-columns:minmax(0,1fr);gap:4px}}
"""


def facts():
    """회신 영업일·경력 연수는 사이트 원본과 같은 값을 쓴다."""
    built = (ROOT / "page.html").read_text(encoding="utf-8")
    plan = re.search(r"sla: '(\w+)'", built).group(1)
    days = int(re.search(r"\b" + re.escape(plan) + r": \{[^}]*?days: (\d+)", built).group(1))
    years = re.search(r"ownerYears: '(\d+)'", built)
    return days, (years.group(1) if years else "")


def header(on: str = ""):
    """한국어 머리(site/build_lib.py header)와 같은 메뉴 순서·같은 단추. 영문 쪽은 규격표·제품·사전·노트가 /en/ 아래 짝이다."""
    nav = [("/en/products/", "Products", "products"), ("/en/tables/", '<span class="nd">Dimension tables</span><span class="nm">Tables</span>', "tables"), ("/en/rfq", "Sales", "rfq"), ("/en/lib/", "Glossary", "lib"), ("/en/notes/", "Notes", "notes"), ("/en/ads/", '<span class="nd">Advertise</span><span class="nm">Ads</span>', "ads"), ("/en/#about", "About", "")]
    return ('<header><div class="w"><a class="brand" href="/en/" aria-label="Boltnote home (English)">' + MARK + '</a>'
            '<nav class="top" aria-label="Main">' + "".join('<a href="%s"%s>%s</a>' % (h, ' class="on" aria-current="page"' if k and k == on else "", t) for h, t, k in nav) + '</nav>'
            '<nav class="lang" aria-label="Language"><a href="@@KO@@" lang="ko" hreflang="ko" title="한국어">KO</a> · <b aria-current="true">EN</b></nav>'
            '<a class="cta" href="/en/rfq">Send an RFQ →</a></div></header>')


def brand_strip(info):
    """한국어 쪽 끝의 볼트노트 띠(site/build_lib.py brand_strip)와 같은 자리·같은 뜻."""
    kakao = (f'<a class="bn-strip-btn ghost" href="{e(info["kakaoChat"])}" target="_blank" rel="noopener noreferrer">{KAKAO_MARK}KakaoTalk <span aria-hidden="true">↗</span></a>' if info.get("kakaoChat") else "")
    return ('<aside class="bn-strip" aria-label="Contact Boltnote"><div class="w">'
            '<p class="bn-strip-line"><img src="/brand/boltnote-mark.svg" width="34" height="34" alt="">An engineer reads the specification. We confirm the supply conditions.</p>'
            '<p class="bn-strip-lead"><b>Send your list as it is.</b> We take it from there: specification check and supplier confirmation.</p>'
            f'<p class="bn-strip-actions"><a class="bn-strip-btn" href="/en/rfq">Send a BOM / RFQ <span aria-hidden="true">→</span></a>{kakao}</p></div></aside>')


def intl_tel(tel):
    """국내 표기 전화(010-2093-0196, e1_data.js CONTACT.tel)를 해외에서 거는 국제 표기(+82-10-2093-0196)로. 영문 쪽만 쓴다 (대표 결재 a11 2026-12-04)."""
    digits = re.sub(r"[^0-9]", "", tel)
    if not digits.startswith("0"):
        return tel
    groups = re.findall(r"[0-9]+", tel)
    return "+82-" + "-".join([groups[0][1:]] + groups[1:])


def footer(info):
    cols = ('<div class="en-fcols"><div><b>Quotation</b><a href="/en/rfq">Send an RFQ</a><a href="/en/products/">Products</a><a href="/en/ads/">Advertise</a></div>'
            '<div><b>Collections</b><a href="/en/products/category/stud">Plant bolting</a><a href="/en/products/category/pin">Pump overhaul fasteners</a><a href="/en/products/category/stud">Flange bolt sets</a></div>'
            '<div><b>Drawings &amp; specs</b><a href="/en/lib/">Glossary</a><a href="/en/tables/">Dimension tables</a><a href="/en/notes/">Engineer notes</a></div></div>')
    return (brand_strip(info) + '<footer><div class="w"><a class="brand" href="/" aria-label="Boltnote home">' + MARK + '</a>' + cols
            + f'<div class="r"><span><b>Boltnote (볼트노트)</b> · fastener quotation and supply, Republic of Korea</span>'
            + (f'<span>Business registration no. {e(info["bizNo"])}</span>' if info["bizNo"] else "") + '</div>'
            f'<div class="r"><span>E-mail {e(info["rfq"])}</span>' + (f'<span>Phone <a href="tel:{intl_tel(info["tel"]).replace("-", "")}">{e(intl_tel(info["tel"]))}</a> (weekdays 09:00–18:00 KST)</span>' if info["tel"] else "")
            + '<span>Hosting: Cloudflare, Inc. (USA)</span></div>'
            '<div class="r"><span><a href="/#privacy" lang="ko">개인정보 처리방침 (privacy policy, Korean)</a></span><span><a href="/#terms" lang="ko">이용약관 (terms, Korean)</a></span><span><a href="/en/#about">About</a></span></div>'
            '</div></footer>')


ENGINE_START = "/* ───────── 상태 ───────── */"


def bom_engine():
    """영문 BOM 줄마다 읽기용 엔진 → docs/assets/bn-bom-engine.js (대표 요청 2026-12-04).
    한국어 홈 앱(site/page.html)의 스크립트에서 화면 부분(상태 이후) 앞까지만 잘라, 같은 엔진(bomRows·bomLine)과 카탈로그(CAT_F)를 window.BN_ENGINE으로 내보낸다.
    값·판정은 한국어 앱과 같다(엔진을 고치지 않는다). 화면 문구 번역은 영문 페이지(en/bom.html)가 맡는다."""
    t = (ROOT / "page.html").read_text(encoding="utf-8")
    scripts = re.findall(r"<script>(.*?)</script>", t, re.S)
    big = max(scripts, key=len).strip()
    i = big.find(ENGINE_START)
    assert big.startswith("(() => {") and i > 0, "engine boundary not found in site/page.html"
    js = ("// Generated by site/build_en.py from site/page.html (engine part of the Korean app). Do not edit.\n"
          + big[:i] + "\nwindow.BN_ENGINE = { CAT_F, bomRows, bomLine };\n})();\n")
    out = DOCS / "assets"
    out.mkdir(parents=True, exist_ok=True)
    (out / "bn-bom-engine.js").write_text(js, encoding="utf-8")


BOM_CSS = """
.br-wrap{max-width:1080px;margin:0 auto;padding:40px 0 30px}.br-wrap .k{font-size:11.5px;letter-spacing:.14em;color:var(--ink-3);font-weight:700;margin:0 0 12px}
.br-wrap h1{font-size:clamp(30px,4vw,46px);line-height:1.15;margin:0}.br-wrap h1 em{font-style:normal;color:#F15A38}.br-wrap .lead{color:var(--ink-2);font-size:16px;max-width:720px;margin:16px 0 22px}
.br-box{background:#fff;border:1px solid var(--hair-2);border-radius:12px;padding:18px}.br-box label{font-weight:700;font-size:14px}
#br-in{width:100%;min-height:170px;margin:10px 0;padding:12px;font:13.5px/1.6 ui-monospace,Menlo,Consolas,monospace;border:1px solid var(--hair-2);border-radius:8px;resize:vertical;box-sizing:border-box}
.br-bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center}.br-btn{background:#F15A38;color:#10151B;border:0;border-radius:999px;padding:12px 20px;font-weight:800;font-size:14.5px;cursor:pointer}
.br-sec{background:none;border:1px solid var(--hair-2);border-radius:999px;padding:10px 16px;font-weight:700;cursor:pointer;font-size:13.5px}.br-file{font-size:13px;color:var(--ink-3)}
.br-hint{font-size:12.5px;color:var(--ink-3);margin:10px 0 0}#br-res{margin-top:20px}.br-sum{font-weight:700;margin:0 0 10px}
.br-chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}.br-chip{border:1px solid var(--hair-2);background:#fff;border-radius:999px;padding:6px 12px;font-size:13px;cursor:pointer}.br-chip.on{background:#1b2129;color:#fff}
.br-table{overflow-x:auto;border:1px solid var(--hair-2);border-radius:10px;background:#fff}.br-table table{width:100%;border-collapse:collapse;font-size:13.5px}.br-table th,.br-table td{padding:8px 10px;border-bottom:1px solid var(--hair-2);text-align:left;vertical-align:top}
.br-table th{background:#f3f5f7;font-size:12px}.br-table td.n{white-space:nowrap;text-align:right}.br-muted{color:var(--ink-3)}
.br-k{display:inline-block;border-radius:4px;padding:2px 7px;font-size:12px;white-space:nowrap}.br-p{background:#e8f3ec;color:#1d5a35}.br-q{background:#eef1f6;color:#2c3e5a}.br-x{background:#fbeaea;color:#8a2323}
.br-note{font-size:13px;color:var(--ink-2);margin:12px 0}.br-actions{display:flex;gap:16px;align-items:center;margin:14px 0}
#br-out{margin-top:12px;background:#fff;border:1px solid var(--hair-2);border-radius:10px;padding:14px}.br-row{display:flex;gap:12px;align-items:center;font-size:13.5px;margin:6px 0}.br-row span{flex:1}
.br-link{background:none;border:0;text-decoration:underline;cursor:pointer;font-size:13px}#br-out pre{white-space:pre-wrap;font-size:13px;background:#f6f7f9;padding:12px;border-radius:8px}
#br-sample{display:none}
"""
BOM_SAMPLE = ("Item\tDescription\tQty\tUnit\n"
              "1\tSTUD BOLT 5/8\"-11UNC x 115MM, ASTM A193 B7, W/2 HVY HEX NUTS ASTM A194 2H, PLAIN\t600\tSET\n"
              "2\tHEX BOLT M16 x 60, ISO 4017, 8.8, HDG\t200\tEA\n"
              "3\tFLAT WASHER 3/4\", ASTM F436, HDG\t100\tEA\n"
              "4\tSOCKET HEAD CAP SCREW M8 x 25, ISO 4762, 12.9\t50\tEA\n"
              "5\tSTUD BOLT 3/4\"-10UNC x 120MM, ASTM A320 L7, W/2 HVY HEX NUTS A194 7\t64\tSET")


def bom_page(info):
    """영문 BOM 줄마다 읽기 → docs/en/bom.html. 한국어 홈의 목록 붙여넣기(app/src/v7_ia.js sbListData)와 같은 엔진·같은 판정, 화면 문구만 영어.
    읽기는 브라우저 안에서만 하고 아무것도 보내지 않는다. 결과로 RFQ 메일 문안을 만들어 주되 메일 앱을 열지 않는다(AGENTS.md 3번)."""
    ui = (ROOT / "en" / "bom-reader.js").read_text(encoding="utf-8")
    body = (header("rfq") + '<main style="padding-top:0"><div class="w"><section class="br-wrap">'
            '<p class="k">BOM READER / LINE BY LINE</p><h1>Paste your BOM.<em> We read it line by line.</em></h1>'
            '<p class="lead">Copy the rows from Excel or your RFQ and paste them below. Each line is matched to the standard, size, grade and finish, the same way our engineer starts a review. '
            'Reading happens only in this browser; nothing is sent until you e-mail us.</p>'
            '<div class="br-box"><label for="br-in">BOM lines (one item per line; Excel cells can be pasted as they are)</label>'
            '<textarea id="br-in" spellcheck="false" autocomplete="off" placeholder="e.g. HEX BOLT M16 x 60, ISO 4017, 8.8, HDG    200    EA"></textarea>'
            '<div class="br-bar"><button type="button" class="br-btn" id="br-go">Read lines</button><button type="button" class="br-sec" id="br-ex">Try a sample BOM</button>'
            '<label class="br-sec" for="br-file">Open CSV / TXT</label><input type="file" id="br-file" accept=".csv,.tsv,.txt" hidden><span class="br-file">Ctrl + Enter also reads.</span></div>'
            '<p class="br-hint">Excel: select the cells and paste. PDF, photos and drawings: send them by e-mail as they are; an engineer reads every line.</p></div>'
            f'<pre id="br-sample">{e(BOM_SAMPLE)}</pre><div id="br-res" aria-live="polite"></div>'
            '<p class="br-note" style="margin-top:28px">The reading on this screen is a first match to help you send a complete RFQ. The quotation is based on your documents and the engineer\'s review. '
            'Price, lead time and documents are stated after the supplier confirms.</p></section></div></main>' + footer(info)
            + f'<script>window.BN_RFQ_MAIL={json.dumps(info["rfq"])};</script><script src="/assets/bn-bom-engine.js" defer></script><script>{ui}</script>')
    title = "BOM reader – paste your fastener BOM, read line by line | Boltnote"
    desc = "Paste a fastener BOM and see each line matched to standard, size, grade and finish, then turn it into an RFQ e-mail. Runs in your browser."
    ld = {"@context": "https://schema.org", "@graph": [{"@type": "WebApplication", "@id": SITE_URL + "en/bom", "name": "Boltnote BOM reader", "description": desc, "url": SITE_URL + "en/bom",
          "applicationCategory": "BusinessApplication", "operatingSystem": "Any (web browser)", "inLanguage": "en", "isAccessibleForFree": True, "publisher": {"@id": SITE_URL + "#organization"}}, *org_graph(info, "en")]}
    (DOCS / "en" / "bom.html").write_text(page(title, desc, "en/bom", body, ld, lang="en", alternates={"ko": "", "en": "en/bom", "x-default": "en/bom"}).replace("</style>", EN_CSS + BOM_CSS + "</style>", 1), encoding="utf-8")


RFQ_CSS = """
.rq-hero{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:48px;align-items:start;padding:44px 0 34px;border-bottom:1px solid var(--hair-2)}
.rq-hero .k{font-size:11.5px;letter-spacing:.14em;color:var(--ink-3);font-weight:700;margin:40px 0 18px}.rq-hero h1{font-size:clamp(34px,4.6vw,54px);line-height:1.12;margin:0;color:#1b2129}.rq-hero h1 em{font-style:normal;color:#F15A38;display:block}
.rq-hero .lead{font-size:16.5px;color:var(--ink-2);margin:22px 0 0;max-width:520px}.rq-hero .free{font-size:13px;color:var(--ink-3);margin:18px 0 0}
.rq-card{background:#fff;border:1px solid var(--hair-2);border-radius:12px;padding:24px 26px;box-shadow:0 10px 30px rgba(16,21,27,.06)}.rq-card small{font-size:11px;letter-spacing:.12em;color:var(--ink-3)}
.rq-card h2{font-size:22px;margin:16px 0 8px}.rq-card .rq-addr{font-size:24px;font-weight:800;color:#1b2129;margin:0 0 14px;overflow-wrap:anywhere;user-select:all}
.rq-btn{display:flex;justify-content:space-between;align-items:center;width:100%;background:#F15A38;color:#10151B;border:0;border-radius:4px;padding:14px 16px;font-weight:800;font-size:15px;cursor:pointer}
.rq-card p{font-size:13px;color:var(--ink-2);margin:12px 0 0}.rq-kakao{display:inline-flex;gap:8px;align-items:center;margin-top:16px;padding:10px 16px;border-radius:999px;background:#FEE500;color:#191919;font-weight:800;text-decoration:none;font-size:14px}
.rq-fit{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:34px;padding:30px 0;border-bottom:1px solid var(--hair-2)}.rq-fit h2{font-size:15px;margin:0 0 10px}.rq-fit ul{margin:0;padding-left:18px}.rq-fit li{font-size:14px;color:var(--ink-2);margin:5px 0}.rq-fit p{font-size:13px;color:var(--ink-3)}
.rq-mail{margin:34px auto;max-width:980px;background:#fff;border:1px solid var(--hair-2);border-radius:12px;padding:24px 28px}.rq-mail .hd{display:flex;justify-content:space-between;gap:20px;border-bottom:1px solid var(--hair-2);padding-bottom:14px}
.rq-mail h2{font-size:20px;margin:6px 0 0}.rq-mail .hd p{font-size:13px;color:var(--ink-3);margin:0;max-width:340px}.rq-row{display:flex;justify-content:space-between;gap:14px;align-items:center;padding:14px 0;border-bottom:1px solid var(--hair-2);font-size:14px}
.rq-row .lab{color:var(--ink-3);font-size:12.5px;min-width:60px}.rq-row b{flex:1}.rq-link{background:none;border:0;color:#1b2129;text-decoration:underline;cursor:pointer;font-size:13px;padding:0 0 0 12px}
.rq-body{white-space:pre-wrap;font-family:inherit;font-size:14.5px;line-height:1.75;margin:14px 0 0;color:#1b2129}.rq-foot{font-size:12.5px;color:var(--ink-3);border-top:1px solid var(--hair-2);padding-top:12px;margin-top:16px}
.rq-more{max-width:980px;margin:0 auto}.rq-more details{border-bottom:1px solid var(--hair-2);padding:16px 0}.rq-more summary{cursor:pointer;font-weight:700;list-style:none;display:flex;justify-content:space-between}.rq-more summary::after{content:"+";font-weight:400}
.rq-more pre{white-space:pre-wrap;background:#edf0f4;border-radius:8px;padding:14px;font-size:13px}.rq-steps{max-width:980px;margin:34px auto 10px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}
.rq-steps div{font-size:13.5px;color:var(--ink-2)}.rq-steps b{display:block;color:#1b2129;font-size:15px;margin:4px 0}.rq-steps span{color:var(--ink-3);font-size:12px}.rq-note{max-width:980px;margin:0 auto 30px;font-size:12.5px;color:var(--ink-3)}
@media(max-width:860px){.rq-hero,.rq-fit,.rq-steps{grid-template-columns:minmax(0,1fr)}.rq-hero .k{margin-top:8px}.rq-mail .hd{flex-direction:column}}
"""
RFQ_BODY = ("Dear Boltnote Sales,\n\nRequest no.: {no}\n\nPlease quote based on the attached BOM / RFQ / drawing.\n"
            "Items, quantities, specifications and special requirements are in the attachment.\n\n"
            "Please quote: unit price, available quantity, lead time, documents available\n"
            "Scope: [standard items, price and lead time first / full quotation incl. special requirements]\n"
            "Required by: [only if fixed]\n"
            "Delivery: [city, country] / Incoterms: [EXW / FCA / FOB / CIF ...]\n"
            "Additional conditions: [documents, finish, whether alternatives are acceptable]\n"
            "Company / contact: [company / name]\n"
            "Reply to: [e-mail or phone]\n"
            "How you found Boltnote: [search term / referral, optional]\n\n"
            "Please send any open specification points as questions.")
RFQ_LINES = ("Line | Description | Standard | Size | Grade / material | Finish | Qty | Unit\n"
             "1    | Stud bolt w/ 2 heavy hex nuts | ASME B18.31.2 / B18.2.2 | 5/8\"-11 UNC x 115 mm | A193 B7 / A194 2H | plain | 600 | SET\n"
             "2    | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ]")
RFQ_JS = """<script>(()=>{const d=new Date(),p=n=>String(n).padStart(2,'0'),a='ABCDEFGHJKLMNPQRSTUVWXYZ';let r='';for(let i=0;i<4;i++)r+=a[Math.floor(Math.random()*a.length)];
const no=`Q-${String(d.getFullYear()).slice(2)}${p(d.getMonth()+1)}${p(d.getDate())}-${r}`;document.querySelectorAll('[data-no]').forEach(x=>x.textContent=x.textContent.split('{no}').join(no));
const copy=(t,b)=>{const done=()=>{const o=b.dataset.label||b.textContent;b.dataset.label=o;b.firstChild.textContent='Copied ';setTimeout(()=>b.firstChild.textContent=o.replace(/\\s*⧉$/,'')+' ',1500)};
if(navigator.clipboard)navigator.clipboard.writeText(t).then(done,()=>{});else{const x=document.createElement('textarea');x.value=t;document.body.append(x);x.select();document.execCommand('copy');x.remove();done()}};
document.querySelectorAll('[data-copy]').forEach(b=>b.addEventListener('click',()=>copy(document.getElementById(b.dataset.copy).textContent,b)));
const dl=document.getElementById('rq-dl');if(dl)dl.addEventListener('click',()=>{const t='Subject: '+document.getElementById('rq-subj').textContent+'\\n\\n'+document.getElementById('rq-body').textContent;const u=URL.createObjectURL(new Blob([t],{type:'text/plain'}));const a=document.createElement('a');a.href=u;a.download=no+'_RFQ.txt';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)});})();</script>"""


def rfq_page(info, days):
    """영문 견적 요청 화면 → docs/en/rfq.html. 한국어 Sales 화면(app/src/v9_sales.js, 홈 #list)과 같은 구성:
    머리 문구, 보내실 곳 카드(주소 복사·카카오톡), 받는 의뢰·맞지 않는 의뢰·처음 보내시는 분께, RFQ 메일 예시(제목·본문 복사·내려받기), 접는 두 칸, 보낸 뒤 세 단계.
    메일 앱을 자동으로 열지 않는다(AGENTS.md 3번). 복사는 접수로 표시하지 않는다."""
    kakao = (f'<a class="rq-kakao" href="{e(info["kakaoChat"])}" target="_blank" rel="noopener noreferrer">{KAKAO_MARK}KakaoTalk ↗</a><p>Photos and short questions · weekdays 09:00–18:00 KST</p>' if info.get("kakaoChat") else "")
    body = (header("rfq") + '<main style="padding-top:0"><div class="w">'
            '<section class="rq-hero"><div><p class="k">SALES / QUOTATION DESK</p><h1>Your BOM, notes or RFQ,<em>send them as they are.</em></h1>'
            '<p class="lead">Start with the list or request you already have. Boltnote Sales takes it from there: specification check, supplier confirmation and the quotation.</p>'
            '<p class="free">No set format needed. Send what you know.</p></div>'
            f'<div class="rq-card"><small>TO / BOLTNOTE SALES</small><h2>Where to send it</h2><p class="rq-addr" id="rq-addr">{e(info["rfq"])}</p>'
            '<button class="rq-btn" type="button" data-copy="rq-addr">Copy e-mail address <span aria-hidden="true">⧉</span></button>'
            '<p>Attach your BOM, RFQ, drawing or photo in your own e-mail, or write a short note.</p><p>Use the RFQ example below and change only what you need.</p>'
            f'{kakao}</div></section>'
            '<section class="rq-fit" aria-label="What we take on"><div><h2>We handle these well</h2><ul>'
            '<li>One BOM or RFQ mixing bolts, nuts, washers, studs and special materials</li><li>English RFQs that need a clarification &amp; deviation (C&amp;D) list</li><li>Drawings, notes and photos whose specifications need reading</li></ul></div>'
            '<div><h2>May not be a fit</h2><ul><li>Common standard parts needed today. We hold no stock and source each order.</li><li>Fixed specifications where only a price comparison is needed</li></ul>'
            '<p>If unsure, send it anyway. We reply first on whether we can quote.</p></div>'
            '<div><h2>Sending for the first time</h2><ul><li>Asking for a quotation only is fine. Decide after you see it.</li>'
            '<li>Item and specification, quantity and unit (EA / SET) are enough to start. Missing specifications come back as one list of questions.</li>'
            '<li>Note any required documents such as certificates or tests. We confirm with suppliers what can be provided and state it in the quotation. With many special conditions, we can reply with a standard-item quotation first and the special conditions separately.</li></ul></div></section>'
            '<section class="rq-mail"><div class="hd"><div><small style="font-size:11px;letter-spacing:.12em;color:var(--ink-3)">RFQ EMAIL / EXAMPLE</small><h2>RFQ e-mail example</h2></div>'
            '<p>You can attach your existing BOM or request as it is. You do not need to fill in every line of the example.</p></div>'
            '<div class="rq-row"><span class="lab">Subject</span><b id="rq-subj" data-no>[RFQ] {no} Fastener quotation request</b><button class="rq-link" type="button" data-copy="rq-subj">Copy subject </button></div>'
            '<div class="rq-row" style="border-bottom:0"><span class="lab">Body</span><span style="flex:1"></span><button class="rq-link" type="button" data-copy="rq-body">Copy body </button><button class="rq-link" type="button" id="rq-dl">Download example</button></div>'
            f'<pre class="rq-body" id="rq-body" data-no>{e(RFQ_BODY)}</pre>'
            f'<p class="rq-foot">Paste the address, subject and body into your own e-mail, attach your files and send. Up to 20 lines are quoted within {days} business day{"s" if days > 1 else ""}; for longer lists we tell you the reply date first.</p></section>'
            '<div class="rq-more"><details><summary>No file? Send a short note.</summary><p>Write the item, standard, size, material or grade, finish and quantity in the e-mail body. A photo of the part, its marking or the equipment nameplate also helps. We read it and ask back what is missing.</p></details>'
            f'<details><summary>Prefer to list the items yourself? <small style="font-weight:400;color:var(--ink-3)">optional</small></summary><p>Paste your list into the <a href="/en/bom">BOM reader</a> to see each line matched and turned into an RFQ e-mail, or copy this line format into your e-mail or spreadsheet.</p><pre id="rq-lines">{e(RFQ_LINES)}</pre><button class="rq-link" type="button" data-copy="rq-lines">Copy line format </button></details></div>'
            '<p class="rq-note" style="margin-top:30px;color:var(--ink-3);font-size:12px">AFTER YOU SEND</p><section class="rq-steps">'
            '<div><span>01</span><b>Check the documents</b>Each line is read, and missing specifications and questions are collected and asked in one go.</div>'
            '<div><span>02</span><b>Confirm with suppliers</b>Once we have your answers, we confirm the conditions with suppliers.</div>'
            '<div><span>03</span><b>Quotation</b>Confirmed conditions go on the quotation; unconfirmed conditions and deviations go on the C&amp;D list.</div></section>'
            '<p class="rq-note">Price, lead time and documents are stated after the supplier confirms. Overseas customers are quoted in USD on EXW or FOB terms (Korea); customers in Korea in KRW. See <a href="/en/#about">About Boltnote</a> for how we work.</p>'
            '</div></main>' + footer(info) + RFQ_JS)
    title = "Send an RFQ – BOM, notes or drawings as they are | Boltnote"
    desc = "Send your BOM, RFQ, drawing or photo by e-mail as it is. An engineer reads every line and replies with a quotation and a C&D list."
    ld = {"@context": "https://schema.org", "@graph": [{"@type": "ContactPage", "@id": SITE_URL + "en/rfq", "name": title, "description": desc, "url": SITE_URL + "en/rfq", "inLanguage": "en",
          "dateModified": SITE_REV, "publisher": {"@id": SITE_URL + "#organization"}}, *org_graph(info, "en")]}
    (DOCS / "en" / "rfq.html").write_text(page(title, desc, "en/rfq", body, ld, lang="en", alternates={"ko": "", "en": "en/rfq", "x-default": "en/rfq"}).replace("</style>", EN_CSS + RFQ_CSS + "</style>", 1), encoding="utf-8")


def build():
    info, (days, years) = site_info(), facts()
    families, tiles, paths = catalog()
    n_tables = len(table_data())
    kakao = (f'<a class="ghost" href="{e(info["kakaoChat"])}" target="_blank" rel="noopener noreferrer">{KAKAO_MARK}KakaoTalk channel ↗</a>'
             if info.get("kakaoChat") else "")
    rfq = ("Subject: RFQ – [project / plant name] – [number of lines] lines\n\n"
           "Company / plant: [name, country]\nContact: [name, e-mail, phone]\nDelivery: [EXW / FOB Busan, or destination city and country]   Needed by: [date]\n\n"
           "Line | Description | Standard | Size | Grade / material | Finish | Qty\n"
           "1    | Stud bolt w/ 2 heavy hex nuts | ASME B18.31.2 / B18.2.2 | 3/4\"-10UNC x 120 mm | A193 B7 / A194 2H | HDG | 64 sets\n"
           "2    | [ ] | [ ] | [ ] | [ ] | [ ] | [ ]\n\n"
           "Documents required: [e.g. EN 10204 3.1 mill certificate, CoC]\nSpecial requirements: [NACE, impact test, PMI, marking …]\n"
           "Attachments: [BOM .xlsx / drawing / photo]")
    from catalog import catalog as _cat
    n_items = len(families)
    count = lambda t: sum(1 for f in families.values() if f["t"] == t["id"])
    subs = lambda t: " · ".join(re.sub(r" \(.*?\)", "", x["en"]) for x in t["subs"][:3])
    tile_cards = "".join(f'<li><a href="/en/products/category/{t["id"]}"><span class="en-pvis en-pv-{t["id"]}" role="img" aria-label="{e(t["en"])}, reference rendering"></span><span class="en-ptop"><span>0{i + 1}</span><span>{count(t)} items</span></span><h3>{e(t["en"])}</h3><span class="en-pdesc">{e(subs(t))}</span><span class="en-plink">View products <span aria-hidden="true">↗</span></span></a></li>' for i, t in enumerate(tiles))
    body = (header() + '<main style="padding-top:0">'
            # hero (한국어 홈 첫 화면과 같은 구성: 제목·소개·단추·그림·띠)
            '<section class="en-hero2"><div class="w"><div class="grid"><div>'
            '<p class="eyebrow">BOLTNOTE / INDUSTRIAL FASTENERS</p>'
            '<h1><span>An engineer reads the specification,</span><span>and sources your fasteners.</span></h1>'
            '<p class="lead">A mechanical engineer reads your BOM and drawings line by line, sources each item from manufacturers and suppliers, mainly in Korea, and returns the supplier-confirmed result as a quotation and a clarification &amp; deviation (C&amp;D) list. '
            'Mixed lists of bolts, nuts, washers and special materials, and English RFQs, are accepted as they are.</p>'
            '<div class="en-actions" id="rfq"><a class="en-send" href="/en/rfq">Send a BOM / drawing →</a><a class="ghost" href="/en/tables/">Dimension tables →</a></div>'
            '<p class="inv">Excel, PDF, photos or the e-mail text as it is. No need to reformat anything.</p>'
            '</div><figure><img src="/media/boltnote-hero.webp" alt="Examples of hex bolts, socket screws, studs, nuts, washers and pins" width="1536" height="1024" fetchpriority="high" decoding="async">'
            '<figcaption><span>METRIC &amp; INCH</span><span>Reference rendering · not a product photo</span></figcaption></figure></div>'
            f'<div class="en-strip"><p>Reading the specification,<br><strong>confirming supply conditions.</strong></p><div><b>{len(tiles)}<small>product groups</small></b><span>From bolts to machine fasteners</span></div>'
            f'<div><b>{n_items}<small>item guides</small></b><span>Standards and dimensions per item</span></div><a href="/en/lib/"><b>Glossary ↗</b><span>Threads, materials, documents</span></a></div>'
            '</div></section><div class="w">'
            # 01 review
            '<section class="en-sec"><div class="en-review"><div><p class="k">01 / ENGINEER TO ENGINEER</p><h2>Send your list.<br>This is how we read it.</h2>'
            '<p class="sub">We do not judge by the designation alone. Confirmed conditions go on the quotation; questions and deviations go on the C&amp;D list.</p>'
            '<ol class="en-proof">'
            '<li><span>01</span><div><b>Reading the specification</b><p>Standard, material, grade and thread are checked line by line. Anything unclear comes back as a question.</p></div></li>'
            '<li><span>02</span><div><b>Mixed lists on one sheet</b><p>BOMs mixing bolts, nuts, washers and special materials are accepted as they are. No need to ask several places separately.</p></div></li>'
            '<li><span>03</span><div><b>English RFQs</b><p>English BOMs and RFQs are read line by line; questions and deviations are collected on the C&amp;D list.</p></div></li>'
            '<li><span>04</span><div><b>Required documents</b><p>We ask suppliers whether the required documents, such as mill certificates, can be provided, and state the result in the quotation.</p></div></li></ol>'
            + (f'<div class="en-reviewer"><p class="eyebrow">REVIEWED BY</p><b>Park Sejung <small>Mechanical engineer</small></b>'
               f'<span>{e(years)} years in rotating equipment · Owner of Boltnote</span><span>Reviews every quoted line personally.</span><a href="/en/#about">About Boltnote ↗</a></div>' if years and info.get("owner") else "")
            + '</div><div class="en-sheet"><div class="hd"><span>SPECIFICATION / REVIEW NOTE</span><span>Fictional review example</span></div>'
            '<p class="k" style="color:var(--ink-3);font-size:12.5px;letter-spacing:0;font-weight:600">A line in the BOM</p><p class="raw">STUD BOLT · 3/4"-10 UNC-2A<br>ASTM A193 B7</p>'
            '<dl><div><dt><span>01</span>Thread</dt><dd>Designation, pitch and external thread tolerance are told apart.</dd></div>'
            '<div><dt><span>02</span>Material and mating parts</dt><dd>The stud grade and the matching nut requirement are checked.</dd></div>'
            '<div><dt><span>03</span>Further questions</dt><dd>Length, quantity, finish and required documents are confirmed.</dd></div></dl>'
            '<div class="res"><b>Confirmed conditions go on the quotation.<br>Questions and deviations are kept apart.</b><small>Price, lead time and whether the manufacturer can provide documents are stated after the supplier confirms.</small></div>'
            '<p class="disc">An example of how we review. It is not a real customer document or a supply decision.</p></div></div></section>'
            # 02 products
            '<section class="en-sec"><p class="k">02 / FASTENER COLLECTION</p><h2>Start with the part you need.</h2>'
            '<p class="sub">Industrial fasteners in metric and inch standards. Check the item that fits the shape and the use.</p>'
            f'<ul class="en-ptiles" role="list">{tile_cards}</ul>'
            '<p class="en-note">Reference renderings of each group, not product photos. Check dimensions, material and finish per item.</p>'
            '<nav class="en-colls" aria-label="Find by use"><span>Find by use</span><a href="/en/products/category/stud">Plant bolting (ASME · ASTM) ↗</a><a href="/en/products/category/pin">Pump overhaul fasteners ↗</a><a href="/en/products/category/stud">Flange bolt sets (KS · JIS) ↗</a></nav>'
            f'<nav class="en-links" aria-label="Resources"><a href="/en/products/">All products →</a><a href="/en/lib/">Glossary ↗</a><a href="/en/tables/">Dimension tables ↗</a><a href="/en/notes/">Engineer notes →</a></nav></section>'
            # 03 contact (한국어 홈의 「지금 가지고 계신 자료로 시작하세요」)
            '</div><section class="en-dark" id="contact"><div class="w"><div class="en-contact"><div><p class="k">03 / START WITH YOUR LIST</p><h2>Start with<br>the documents you have.</h2>'
            '<p class="sub">BOMs, RFQs, drawings and photos, as they are. No need to send the same request to several places.</p>'
            '<ol class="en-steps"><li><b>Check the documents</b> — each line is read, and missing specifications are asked in one go.</li>'
            '<li><b>Confirm with suppliers</b> — once we have your answers, we confirm the conditions with suppliers.</li>'
            '<li><b>Quotation</b> — confirmed conditions go on the quotation; unconfirmed conditions and deviations go on the C&amp;D list. Lines we cannot supply are listed with the reason.</li></ol>'
            '<p style="margin-top:16px"><a href="#rfq-example" style="color:#fff;font-weight:700">RFQ example ↗</a></p></div>'
            f'<div class="en-card"><div class="row"><img src="/brand/boltnote-logo.svg" alt="Boltnote" height="24"><small>SALES · RFQ</small></div>'
            f'<p class="who">Where to send your list</p><div class="nm">Park Sejung <small style="letter-spacing:0;font-size:12px">Owner · specification review &amp; quotation</small></div>'
            f'<span class="mail en-mail" title="Select to copy">{e(info["rfq"])}</span>'
            f'<span class="bar">E-mail your BOM, RFQ, drawing or photo</span>'
            f'<p class="note">Weekdays 09:00–18:00 KST. Up to 20 lines are quoted within {days} business day{"s" if days > 1 else ""}; for longer lists we tell you the reply date first.</p>'
            f'<div class="en-actions" style="margin-top:12px">{kakao}</div></div></div></div></section><div class="w">'
            '<section class="en-sec" id="rfq-example"><h2 style="font-size:22px">RFQ example</h2><p class="sub">Copy it into your own e-mail and replace the brackets. Your existing format is fine too.</p>'
            f'<pre class="en-rfq">{e(rfq)}</pre></section>'
            # About (한국어 「회사 소개」)
            '<section class="en-sec" id="about"><p class="k">ABOUT</p><h2>About Boltnote</h2><div class="en-about">'
            + (f'<div><span class="lab">Who</span><span>Park Sejung, mechanical engineer, {e(years)} years in rotating equipment. A one-person business, so the owner personally looks at every quoted line.</span></div>' if years and info.get("owner") else "")
            + '<div><span class="lab">How we work</span><span>Business-to-business quotation and supply. An order is placed after the quotation and an e-mail confirmation. We hold no stock; each order is sourced from manufacturers and suppliers, mainly in Korea. Overseas customers are quoted in USD on EXW or FOB terms (Korea); customers in Korea are quoted in KRW with Korean tax invoices.</span></div>'
            f'<div><span class="lab">Replies</span><span>Weekdays 09:00–18:00 KST. Up to 20 lines are quoted within {days} business day{"s" if days > 1 else ""}.</span></div>'
            '<div><span class="lab">Documents</span><span>Mill certificates and other documents are quoted only when the supplier confirms they can be provided. Nothing is ordered automatically from this website.</span></div>'
            '<div><span class="lab">We do</span><span>Check specification, mating parts and documents line by line · list lines we cannot supply with the reason · state any change in the confirmation e-mail</span></div>'
            '<div><span class="lab">We do not</span><span>Promise same-day shipping · substitute without approval · issue mill certificates ourselves · disclose drawings we receive</span></div>'
            '<div><span class="lab">Review principle</span><span>We read standard, material, grade and dimensions against what the drawing and BOM state, and ask before quoting if in doubt. The final judgement of the design and its fitness for use rests with the designer; substitutions and deviations proceed only with approval.</span></div>'
            '</div><p class="en-note" style="margin-top:22px">The quotation tool, privacy policy and terms are available in Korean only. Korean-speaking colleagues can use the '
            '<a href="/#list" lang="ko">Sales inquiry page (Korean)</a>.</p></section>'
            '</div></main>' + footer(info))
    title = "Industrial fasteners from Korea – RFQ in English | Boltnote"
    desc = "Bolts, nuts and studs to ASTM, ASME, ISO and DIN, sourced in Korea. Send your BOM or RFQ in English; quoted in USD (EXW or FOB) or KRW."
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": SITE_URL + "en/", "name": title, "description": desc, "url": SITE_URL + "en/", "inLanguage": "en", "dateModified": SITE_REV,
         "publisher": {"@id": SITE_URL + "#organization"}},
        *org_graph(info, "en")]}
    out = DOCS / "en"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page(title, desc, "en/", body, ld, lang="en", alternates={"ko": "", "en": "en/", "x-default": "en/"}).replace("</style>", EN_CSS + "</style>", 1), encoding="utf-8")
    rfq_page(info, days)
    bom_engine()
    bom_page(info)
    print("wrote English page + RFQ page")


if __name__ == "__main__":
    build()
