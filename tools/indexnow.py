"""IndexNow 로 새로 만들거나 바꾼 주소를 빙·네이버·얀덱스 등에 바로 알린다 (2026-12-03, 검색 색인 개선).

열쇠 파일은 docs/<KEY>.txt (공개 파일, 내용은 열쇠 그대로). 배포(병합)가 끝나 쪽이 열린 뒤에 돌린다. 한 번에 1만 개까지.

    python3 tools/indexnow.py --since 2026-12-03   # 사이트맵 lastmod 가 그 날 이후인 주소 (site/lastmod.py 가 쪽마다 적는 날짜)
    python3 tools/indexnow.py --all                # 사이트맵 전체
    python3 tools/indexnow.py https://boltnote.net/en/rfq ...   # 주소 몇 개
"""
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY = "283c005bdf78f6bc31fc4a695590667c"
HOST = "boltnote.net"


def main() -> int:
    args = sys.argv[1:]
    sitemap = (ROOT / "docs" / ("sitemap-all.xml" if (ROOT / "docs" / "sitemap-all.xml").exists() else "sitemap.xml")).read_text(encoding="utf-8")   # 빙·네이버에는 모든 주소 (2026-12-04)
    pairs = re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", sitemap)
    if "--all" in args:
        urls = [u for u, _ in pairs]
    elif "--since" in args:
        since = args[args.index("--since") + 1]
        urls = [u for u, d in pairs if d >= since]
    else:
        urls = [a for a in args if a.startswith("https://" + HOST + "/")]
    if not urls:
        print("알릴 주소가 없습니다")
        return 0
    if not (ROOT / "docs" / f"{KEY}.txt").exists():
        print("열쇠 파일 docs/<KEY>.txt 가 없습니다")
        return 1
    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls[:10000]}).encode("utf-8")
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print(f"IndexNow {r.status}: {len(urls[:10000])}개 주소")
            return 0
    except urllib.error.HTTPError as e:
        print(f"IndexNow {e.code}: {e.read()[:300]!r}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
