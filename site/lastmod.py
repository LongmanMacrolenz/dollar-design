"""사이트맵의 lastmod 를 쪽마다의 실제 수정일로 적는다 (2026-12-03, 검색 색인 개선).

왜: 지금까지 docs/sitemap.xml 의 lastmod 는 모든 주소가 SITE_REV(2026-11-18) 하나였다. 영문판을 고치거나 새 쪽(/en/rfq,
엔지니어 노트)을 만들어도 날짜가 그대로라, 구글·빙이 어느 쪽을 다시 읽어야 하는지 알 수 없었다.

하는 일: 사이트맵의 주소마다 docs 의 결과물에서 '본문 지문'(<title>, meta description, <main> 안쪽)을 만들어 site/lastmod.json 에 둔다.
지문이 바뀐 쪽만 날짜를 오늘(한국 날짜)로 바꾸고, 사이트맵의 lastmod 를 쪽마다의 날짜로 다시 쓴다.
머리·바닥·메뉴·hreflang 만 바뀐 것은 날짜를 바꾸지 않는다(본문이 그대로이므로).
기록이 없는 주소(처음 한 번, 또는 새 쪽)는 git 에 마지막으로 커밋된 날짜를 쓰고, git 기록도 없는 새 파일은 오늘로 둔다.
빌드는 그대로 결정적이다: 원본이 같으면 지문이 같아 날짜도 같으므로 tools/build_all.py --check 의 비교가 그대로 통과한다.

    python3 site/lastmod.py        # tools/build_all.py 가 마지막 단계로 부른다
"""
import datetime
import hashlib
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
STORE = ROOT / "site" / "lastmod.json"
sys.path.insert(0, str(ROOT / "site"))
from catalog import SITE_URL  # noqa: E402


def file_of(url: str) -> pathlib.Path:
    path = url[len(SITE_URL):]
    if path == "":
        return DOCS / "index.html"
    if path.endswith("/"):
        return DOCS / path / "index.html"
    return DOCS / (path + ".html")


def fingerprint(text: str) -> str:
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    desc = re.search(r'<meta name="description" content="([^"]*)"', text)
    main = re.search(r"<main\b[^>]*>(.*)</main>", text, re.S)
    body = main.group(1) if main else re.sub(r"(?s)^.*?<body[^>]*>", "", text)
    h = hashlib.sha1()
    for part in (title.group(1) if title else "", desc.group(1) if desc else "", body):
        h.update(part.encode("utf-8"))
        h.update(b"\x00")
    return h.hexdigest()[:16]


def today_kst() -> str:
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date().isoformat()


def git_dates() -> dict:
    """docs/ 아래 파일마다 마지막 커밋 날짜 (git 저장소가 아니면 빈 표)"""
    try:
        r = subprocess.run(["git", "log", "--format=@%cs", "--name-only", "--", "docs"], cwd=ROOT, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return {}
    if r.returncode:
        return {}
    dates, current = {}, ""
    for line in r.stdout.splitlines():
        if line.startswith("@"):
            current = line[1:]
        elif line and line not in dates:
            dates[line] = current
    return dates


def main() -> None:
    files = [f for f in (DOCS / "sitemap.xml", DOCS / "sitemap-all.xml") if f.exists()]   # 구글용과 전체(네이버·빙) 두 사이트맵 (2026-12-04)
    texts = {f: f.read_text(encoding="utf-8") for f in files}
    urls = list(dict.fromkeys(u for t in texts.values() for u in re.findall(r"<loc>([^<]+)</loc>", t)))
    store = json.loads(STORE.read_text(encoding="utf-8")) if STORE.exists() else {}
    today, gits = today_kst(), None
    out, changed, added = {}, 0, 0
    for url in urls:
        f = file_of(url)
        old = store.get(url)
        if not f.exists():   # 결과물이 없는 주소는 지문 없이 예전 날짜(없으면 오늘)를 둔다
            out[url] = old or {"h": "", "d": today}
            continue
        fp = fingerprint(f.read_text(encoding="utf-8"))
        if old and old.get("h") == fp:
            out[url] = old
        elif old:
            out[url] = {"h": fp, "d": today}
            changed += 1
        else:
            if gits is None:
                gits = git_dates()
            out[url] = {"h": fp, "d": gits.get(str(f.relative_to(ROOT)).replace("\\", "/")) or today}
            added += 1
    items = sorted(out.items())
    STORE.write_text("{\n" + ",\n".join(f"  {json.dumps(u)}: {json.dumps(v, sort_keys=True)}" for u, v in items) + "\n}\n", encoding="utf-8")
    for f, sitemap in texts.items():
        new = re.sub(r"<url><loc>([^<]+)</loc><lastmod>[^<]*</lastmod></url>",
                     lambda m: f"<url><loc>{m.group(1)}</loc><lastmod>{out[m.group(1)]['d']}</lastmod></url>", sitemap)
        if new != sitemap:
            f.write_text(new, encoding="utf-8")
    print(f"sitemap lastmod: {len(urls)} urls, changed {changed}, new {added}, latest {max(v['d'] for v in out.values()) if out else '-'}")


if __name__ == "__main__":
    main()
