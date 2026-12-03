// 품목 2D 치수 도면을 정적 SVG 파일로 뽑는다 → docs/media/dwg/<id>.svg (한국어), <id>-en.svg (영문), index.json (대표 요청 2026-12-03: 영문 쪽도 한국어와 같은 도면).
//   node tools/render_drawings.mjs     (python3 tools/build_all.py 다음에 돌린다. Playwright 필요)
// 도면은 홈 앱의 품목 화면(#c-…) 2D 탭과 같은 함수(iaDrawSvg, app/src/v7_ia.js·v7_iadraw.js)가 그린다. 여기서는 값을 만들지 않고 그 결과를 파일로 옮길 뿐이다
// (값은 f.dims 원문 대조 행만 쓴다: app/SOURCE_RULE.md). 앱이 도면을 그리지 않는 품목은 파일을 만들지 않는다.
// 영문 파일은 도면 안의 한국어 글자만 영어로 바꾼다(EN 표). 바꾸지 못한 한글이 남으면 멈춘다.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DOCS = path.join(ROOT, 'docs');
const OUT = path.join(DOCS, 'media', 'dwg');

// 도면 글자 번역 (긴 것부터 바꾼다). 품목 이름은 카탈로그의 영문명(f.en)으로 바꾼다.
const EN = [
  ['인치,', ' in,'],
  [' 길이 ', ', length '],
  ['포인트 포함 여부는 주문 때 확인', 'point inclusion confirmed at order'],
  ['길이 기준: 도면', 'length basis: drawing'],
  ['구조용 볼트 세트', 'Structural bolt set'],
  ['인치 스테인리스', 'Inch stainless'],
  ['인치 육각볼트', 'Inch hex bolt'],
  ['헤비너트 2개', '2 heavy hex nuts'],
  ['스터드볼트', 'Stud bolt'],
  ['플랜트용 ', ''],
  ['해당 없음', 'n/a'],
  [' 온나사', ''],
  [' 반나사', ''],
  [' 스타일 1', ''],
  ['스터드', 'stud'],
  ['공개 자료 3곳 대조(원문 대조 전)', 'checked vs 3 public sources'],
  ['형상 참고도 / 제작 승인 도면 아님', 'reference only, not for manufacture'],
  ['둥근 부분 모양은 대표 형상', 'rounded part shown as typical'],
  ['길이 L은 주문 사양', 'length L per order'],
  ['2D 형상·치수도', '2D shape and dimensions'],
  ['접시머리 렌치볼트', 'flat head socket cap screw'],
  ['버튼머리 렌치볼트', 'button head socket cap screw'],
  ['구멍 깊이', 'socket depth'],
  ['L · 주문 길이', 'L · ordered length'],
  ['치수 도면', 'dimension drawing'],
  ['비례 없음', 'not to scale'],
  ['max(이론)', 'max (theoretical)'],
  ['단위', 'unit'],
  ['호칭', 'nominal'],
  ['참고', 'ref.'],
  ['끝면도', 'end view'],
  ['정면도', 'front view'],
  ['측면도', 'side view'],
];
const HANGUL = /[ㄱ-ㆎ가-힣]/;

function serve() {
  const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.png': 'image/png', '.json': 'application/json' };
  const srv = http.createServer((req, res) => {
    let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (p.endsWith('/')) p += 'index.html';
    const f = path.join(DOCS, p);
    if (!f.startsWith(DOCS) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise(r => srv.listen(0, '127.0.0.1', () => r(srv)));
}

const srv = await serve();
const browser = await chromium.launch();
const page = await browser.newPage();
await page.route(/^(?!http:\/\/127\.0\.0\.1)/, r => r.abort());
await page.goto(`http://127.0.0.1:${srv.address().port}/`, { waitUntil: 'load' });
await page.waitForFunction(() => window.__iaTest && window.__iaTest.drawings);
// 품목 화면(#c-…)을 하나씩 열어, 그 화면의 2D 도면 칸에 실제로 보이는 그림을 그대로 가져온다 (앱이 고른 기본 호칭 기준)
const ids = await page.evaluate(() => window.__iaTest.drawings().map(x => x.id));
const items = [];
for (const id of ids) {
  await page.evaluate(i => { location.hash = '#c-' + i; }, id);
  await page.waitForTimeout(120);
  const svg = await page.evaluate(() => {
    const el = document.querySelector('.shp-tabs .dbox svg.dw, #ia-draw svg.dw, #fam-draw svg.dw, .fam-l svg.dw');
    return el ? el.outerHTML : null;
  });
  if (svg) items.push({ id, svg });
}
const { css } = await page.evaluate(() => {
  const root = getComputedStyle(document.documentElement);
  const rules = [];
  for (const ss of document.styleSheets) {
    let list; try { list = ss.cssRules; } catch { continue; }
    for (const r of list) if (r.selectorText && /(^|[\s,])\.dw[\s.,:]/.test(r.selectorText + ' ') && !/:hover|:focus|\.bal|\.dw-m|\.dw-d/.test(r.selectorText)) rules.push(r.cssText);
  }
  return { css: rules.join('\n').replace(/var\((--[\w-]+)\)/g, (_, v) => root.getPropertyValue(v).trim() || '#222') };
});
// 품목 이름(한국어·영문)은 카탈로그 원본에서 읽는다
const cat = fs.readFileSync(path.join(ROOT, 'app/src/ea_catdata.js'), 'utf8');
const CAT_F = JSON.parse(cat.match(/const CAT_F = (\{.*?\});\n/s)[1]);
await browser.close();
srv.close();

fs.mkdirSync(OUT, { recursive: true });
for (const f of fs.readdirSync(OUT)) fs.unlinkSync(path.join(OUT, f));
const style = `<style>${css}\n.dw text{font-family:ui-monospace,Menlo,Consolas,monospace}.dw .cap{font-family:Arial,Helvetica,sans-serif}</style>`;
// 앱 화면은 글자가 그림 틀 밖으로 조금 나가도 보이게 그린다(overflow: visible). 파일로 쓸 때는 틀을 좌우 44·위아래 18만큼 넓혀 잘리지 않게 한다
const pad = svg => svg.replace(/viewBox="([-\d.]+) ([-\d.]+) ([\d.]+) ([\d.]+)"/, (_, x, y, w, h) => `viewBox="${+x - 44} ${+y - 18} ${+w + 88} ${+h + 36}"`);
const standalone = svg => pad(svg)
  .replace('<svg ', `<svg xmlns="http://www.w3.org/2000/svg" `)
  .replace(/(<svg[^>]*>)/, `$1${style}<rect width="100%" height="100%" fill="#ffffff"/>`);
const index = {};
const LEFT = new Set();
for (const x of items) {
  const f = CAT_F[x.id];
  const ko = standalone(x.svg);
  let en = ko.replace('</style>', '.dw .cap{font-size:10.5px}</style>');
  const names = [f.ko, f.short].filter(Boolean).sort((a, b) => b.length - a.length);
  for (const n of names) en = en.split(n).join(f.en);
  for (const [k, v] of [...EN].sort((a, b) => b[0].length - a[0].length)) en = en.split(k).join(v);
  en = en.replace(/ {2,}/g, ' ');
  const left = en.replace(/<style>[\s\S]*?<\/style>/, '').match(new RegExp('.{0,30}' + HANGUL.source + '.{0,30}'));
  if (left) {
    if (process.argv.includes('--list')) { for (const m of en.replace(/<style>[\s\S]*?<\/style>/, '').matchAll(/(?:>|="|aria-label=")([^<"]*[\u3131-\u318e\uac00-\ud7a3][^<"]*)/g)) LEFT.add(m[1]); continue; }
    console.error(`${x.id}: untranslated Korean in drawing: ${left[0]}`); process.exit(1);
  }
  fs.writeFileSync(path.join(OUT, `${x.id}.svg`), ko);
  fs.writeFileSync(path.join(OUT, `${x.id}-en.svg`), en);
  const lab = h => (h.match(/aria-label="([^"]*)"/) || ['', ''])[1].replace(/&quot;/g, '"').replace(/&amp;/g, '&');
  index[x.id] = { ko: lab(ko), en: lab(en) };
}
if (process.argv.includes('--list')) { console.log([...LEFT].sort().join('\n')); process.exit(0); }
fs.writeFileSync(path.join(OUT, 'index.json'), JSON.stringify(index, null, 1) + '\n');
console.log(`wrote ${items.length} drawings (ko + en) to docs/media/dwg`);
