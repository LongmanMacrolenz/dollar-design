"""검색어 맞춤 쪽 (대표 지시 2026-12-04 "검색 유입 키우기 1단계").

네이버·구글에서 실제로 들어오는 검색어에 맞춰 손본 쪽의 제목·설명·맨 위 답·핵심 치수·자주 묻는 질문을 붙인다.
  site/search_boost.json      한국어 (키: 'products/<경로>' 또는 'lib/<id>')
  site/en/search_boost.json   영문 짝 (같은 키, 같은 뜻, 한글 없음)
치수는 여기서 만들지 않는다. keydims가 가리키는 원본 표에서 읽는다:
  {"table": <카탈로그 id>, "sizes": [...], "cols": [...]}  → catalog.table_data() (근거 기록이 있는 규격표) 의 몇 줄 + 전체 표 링크
  {"lib": <규격 사전 id>}                                   → site/lib.json 항목의 표 (영문은 site/en/lib.json 번역)
자주 묻는 질문은 화면에 보이는 그대로 FAQPage 구조화 데이터에도 넣는다 (보이지 않는 글을 구조화 데이터에만 넣지 않는다).
규칙은 site/SEARCH.md '검색어 맞춤 쪽'.
"""
import html
import json
import pathlib
import re

from catalog import SITE_URL, table_data, catalog, T2_NOTE

ROOT = pathlib.Path(__file__).resolve().parent
e = html.escape
H = re.compile(r"[ㄱ-ㆎ가-힣]")
KO = json.loads((ROOT / "search_boost.json").read_text(encoding="utf-8"))
EN = json.loads((ROOT / "en" / "search_boost.json").read_text(encoding="utf-8"))
KO.pop("_about", None)
EN.pop("_about", None)
if set(KO) != set(EN):
    raise ValueError(f"search_boost: Korean and English keys differ: {sorted(set(KO) ^ set(EN))}")
for key, b in EN.items():
    if H.search(json.dumps(b, ensure_ascii=False)):
        raise ValueError(f"search_boost: Hangul in English entry {key}")
    if len(b["faq"]) != len(KO[key]["faq"]):
        raise ValueError(f"search_boost: FAQ count differs for {key}")
for key, b in KO.items():
    if len(b["desc"]) > 80:
        raise ValueError(f"search_boost: Korean description over 80 characters: {key}")
    if "keydims" in b and "lib" not in b["keydims"] and "h2" not in EN[key]:
        raise ValueError(f"search_boost: English h2 missing for {key}")

CSS = """
.sb-answer{border-left:4px solid var(--ink);background:var(--sheet,#f6f7f4);padding:14px 18px;margin:16px 0 18px;border-radius:0 8px 8px 0}
.sb-answer p{margin:0;font-size:16.5px;line-height:1.75}.sb-answer b{display:block;font-size:13px;letter-spacing:.02em;color:var(--ink-3);margin-bottom:4px}
.sb-keydims{margin:0 0 30px}.sb-keydims .tw{overflow-x:auto}.sb-keydims table{min-width:420px}.sb-keydims p{font-size:13.5px;color:var(--ink-2);margin:8px 0 0}
.sb-faq{margin:28px 0}.sb-faq details{margin:10px 0;padding:12px 16px;border:1px solid var(--hair-2);border-radius:10px;background:#fff}
.sb-faq summary{cursor:pointer;font-weight:700;font-size:16px}.sb-faq details p{margin:10px 0 0;line-height:1.75}
"""


def cell(value):
    """표의 한 칸 (site/build_tables.py cell과 같은 꼴: 3.0 → 3, 분수 호칭은 글자 그대로)."""
    if isinstance(value, float):
        text = repr(value)
        return text[:-2] if text.endswith(".0") else text
    return str(value)


def get(path, lang="ko"):
    """path: 'products/<경로>' 또는 'lib/<id>' (영문도 같은 키). 손본 쪽이 아니면 None."""
    return (KO if lang == "ko" else EN).get(path)


def answer_html(b, lang="ko"):
    label = "요점" if lang == "ko" else "In short"
    return f'<div class="sb-answer"><b>{label}</b><p>{e(b["answer"])}</p></div>'


def keydims_html(path, lang="ko", label_fn=None, text_fn=None, table_link=None, lib=None, lib_en=None):
    """핵심 치수 몇 줄. 원본 표(규격표 또는 규격 사전 표)에서 고른 호칭·칸만 그대로 옮긴다. 없는 호칭·칸이면 빌드를 멈춘다."""
    ko, en = KO[path], EN[path]
    spec = ko.get("keydims")
    note = (ko if lang == "ko" else en).get("dimnote", "")
    out = ""
    if spec and "table" in spec:
        id = spec["table"]
        t = table_data()[id]
        syms = [c[0] for c in t["cols"]]
        idx = []
        for c in spec["cols"]:
            if c not in syms:
                raise ValueError(f"search_boost {path}: column {c} not in table {id}")
            idx.append(syms.index(c) + 1)
        rows = {str(r[0]): r for r in t["rows"]}
        missing = [s for s in spec["sizes"] if s not in rows]
        if missing:
            raise ValueError(f"search_boost {path}: sizes {missing} not in table {id}")
        label = (lambda ko_label: ko_label) if lang == "ko" else label_fn
        head = ('<th scope="col">' + ("호칭" if lang == "ko" else "Nominal size") + "</th>"
                + "".join(f'<th scope="col">{e(label(t["cols"][i - 1][1]))}</th>' for i in idx))
        body = "".join('<tr><th scope="row">' + e(s) + "</th>" + "".join(f"<td>{e(cell(rows[s][i]))}</td>" for i in idx) + "</tr>" for s in spec["sizes"])
        h2 = spec["h2"] if lang == "ko" else en["h2"]
        if lang == "ko":
            how = "제조·유통사 공개 기술자료 3곳 이상 대조 (규격서 원문 대조 전)" if t["note"] == T2_NOTE else t["note"]
            basis = f'치수 근거 {t["standard"]} · {how} · 단위 {t["u"]}. 전체 {len(t["rows"])}개 호칭 가운데 자주 찾는 호칭만 옮겼습니다.'
            more = f'<a href="{table_link}">전체 규격표 보기 ({len(t["rows"])}개 호칭) →</a>'
        else:
            how = ("Cross-checked against three or more manufacturer and distributor datasheets (not yet checked against the original standard)"
                   if t["note"] == T2_NOTE else "Checked against the issuing body's official preview")
            basis = f'Basis: {text_fn(t["standard"])} · {how} · units {t["u"]}. Common sizes only, out of {len(t["rows"])} in the full table.'
            more = f'<a href="{table_link}">Open the full dimension table ({len(t["rows"])} sizes) →</a>'
        out = (f'<section class="sb-keydims"><h2>{e(h2)}</h2><div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
               f'<p>{e(basis)} {more}</p>' + (f"<p>{e(note)}</p>" if note else "") + "</section>")
    elif spec and "lib" in spec:
        t = (lib if lang == "ko" else lib_en)["table"]
        h2 = spec["h2"] if lang == "ko" else en["h2"]
        out = (f'<section class="sb-keydims"><h2>{e(h2)}</h2><div class="tw"><table><thead><tr>' + "".join(f"<th>{e(h)}</th>" for h in t["head"]) + "</tr></thead><tbody>"
               + "".join("<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in r) + "</tr>" for r in t["rows"]) + "</tbody></table></div>"
               + (f'<p>{e(t["note"])}</p>' if t.get("note") else "") + (f"<p>{e(note)}</p>" if note else "") + "</section>")
    elif note:
        out = f'<section class="sb-keydims"><h2>{"치수" if lang == "ko" else "Dimensions"}</h2><p>{e(note)}</p></section>'
    return out


def faq_html(b, lang="ko"):
    h2 = "자주 묻는 질문" if lang == "ko" else "Frequently asked questions"
    return (f'<section class="sb-faq" id="faq"><h2>{h2}</h2>'
            + "".join(f"<details open><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in b["faq"]) + "</section>")


def faq_ld(b, url, lang="ko"):
    return {"@type": "FAQPage", "@id": url + "#faq", "url": url, "inLanguage": lang,
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in b["faq"]]}
