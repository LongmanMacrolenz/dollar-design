// English BOM reader UI for /en/bom (site/build_en.py inlines this file). Engine: /assets/bn-bom-engine.js (window.BN_ENGINE).
// Reading happens only in this browser. Nothing is sent anywhere. The engine's Korean spec words are translated with TERMS;
// any Korean left over is dropped rather than shown. Status labels follow the Korean Sales screen (app/src/v7_ia.js sbListData).
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const HANGUL = /[ㄱ-ㆎ가-힣]/;
  // Korean words that appear in the engine's spec line → English. Longest first when applied.
  const TERMS = [
    ['수소취성 제거 베이킹', 'hydrogen embrittlement relief baking'], ['흑착색 (흑색 산화피막)', 'black oxide'], ['흑착색', 'black oxide'],
    ['소켓 제품 기본', 'standard for socket products'], ['공급 상태', 'as supplied'], ['방청유', 'rust-preventive oil'], ['패시베이션', 'passivated'],
    ['무처리', 'plain'], ['용융아연도금', 'hot-dip galvanized'], ['전기아연도금', 'zinc electroplated'], ['아연-니켈 전기도금', 'zinc-nickel electroplated'],
    ['아연 플레이크', 'zinc flake'], ['지오메트계', 'Geomet type'], ['6가 크롬 무함유', 'Cr(VI)-free'], ['염수분무', 'salt spray'], ['윤활 포함', 'with lubricant'],
    ['황색아연', 'yellow zinc'], ['3가 백색', 'trivalent clear'], ['3가', 'trivalent'], ['카드뮴 도금', 'cadmium plated'], ['RoHS 제한 물질', 'RoHS restricted'],
    ['불소수지', 'fluoropolymer'], ['코팅', 'coating'], ['인산염 전처리', 'phosphate pretreatment'], ['청색', 'blue'], ['녹색', 'green'], ['적색', 'red'], ['흑색', 'black'],
    ['베이킹', 'baking'], ['기호', 'symbol'], ['너트 오버탭', 'nut overtapped'], ['오버탭', 'overtapped'], ['기본값', 'default'], ['나일론 패치', 'nylon patch'],
    ['소입·소려', 'quenched and tempered'], ['합금강', 'alloy steel'], ['탄소강', 'carbon steel'], ['스프링강', 'spring steel'], ['스테인리스', 'stainless'],
    ['강종 미기재', 'grade not stated'], ['내식강', 'corrosion-resistant steel'], ['니켈-구리 합금', 'nickel-copper alloy'], ['모넬', 'Monel'], ['인코넬', 'Inconel'],
    ['티타늄', 'titanium'], ['바이톤', 'Viton'], ['흑연 충전재', 'graphite filler'], ['알루미늄 몸체', 'aluminium body'], ['강 맨드럴', 'steel mandrel'],
    ['접시머리 감소 하중', 'countersunk, reduced load'], ['고온용', 'high temperature'], ['가공경화', 'strain hardened'], ['전체 경화', 'through hardened'],
    ['저온 충격시험', 'low-temperature impact test'], ['충격시험', 'impact test'], ['사워', 'sour service'], ['준용', 'per'], ['너트 강도', 'nut property class'],
    ['머리 드릴링', 'drilled head'], ['바깥지름', 'outside diameter'], ['축 지름', 'shaft diameter'], ['계열', 'series'], ['와인딩', 'winding'],
    ['제조사 카탈로그 사양', "manufacturer's catalogue specification"], ['제조사 규격', "manufacturer's standard"], ['표기', 'designation'],
    ['헤비너트 2개', '2 heavy hex nuts'], ['헤비너트', 'heavy hex nut'], ['스터드볼트', 'Stud bolt'], ['전산볼트', 'Threaded rod'], ['육각볼트', 'Hex bolt'], ['렌치볼트', 'Socket head cap screw'],
    ['무두볼트', 'Set screw'], ['기계 키', 'Machine key'], ['평행 키', 'Parallel key'], ['멈춤링', 'Retaining ring'], ['스프링와셔', 'Spring washer'], ['평와셔', 'Flat washer'], ['와셔', 'Washer'],
    ['너트', 'Nut'], ['볼트', 'Bolt'], ['나사', 'Screw'], ['리벳', 'Rivet'], ['핀', 'Pin'], ['키', 'Key'], ['플러그', 'Plug'], ['개', ' pcs'], ['이하', 'max.'], ['이상', 'min.'], ['초과', 'over'], ['강', 'steel'],
  ].sort((a, b) => b[0].length - a[0].length);
  // Item names the engine gives for lines outside the catalogue (spec first segment) → English
  const NAMES = {"육각 구멍붙이 멈춤나사, 컵 포인트": "Hex socket set screw, cup point", "육각 구멍붙이 멈춤나사, 평끝": "Hex socket set screw, flat point", "육각 구멍붙이 멈춤나사, 원뿔끝": "Hex socket set screw, cone point", "육각 구멍붙이 멈춤나사, 하프 도그": "Hex socket set screw, half-dog point", "육각 구멍붙이 멈춤나사, 봉끝(도그)": "Hex socket set screw, dog point", "육각 구멍붙이 멈춤나사, 널링 컵": "Hex socket set screw, knurled cup point", "렌치볼트 (육각 구멍붙이)": "Socket head cap screw", "육각 캡스크루": "Hex cap screw", "스터드볼트 + 헤비너트 2개": "Stud bolt + 2 heavy hex nuts", "전산 스터드 + 헤비너트 2개": "Continuous-thread stud + 2 heavy hex nuts", "헤비 육각너트": "Heavy hex nut", "전산볼트": "Threaded rod", "앵커볼트 (L형) + 너트·와셔": "Anchor bolt (L-type) + nut and washer", "헤비 육각볼트": "Heavy hex bolt", "탭엔드 스터드": "Tap-end stud", "작은 나사": "Machine screw", "평와셔": "Flat washer", "볼트 (머리 형상 미기재)": "Bolt (head type not stated)", "클린칭 너트": "Clinch nut", "나사 인서트": "Threaded insert", "블라인드 리벳": "Blind rivet", "멈춤링": "Retaining ring", "핀": "Pin", "O링": "O-ring", "개스킷": "Gasket", "기계 키": "Machine key", "캡스크루 (머리 형상 미기재)": "Cap screw (head type not stated)", "후설치 앵커": "Post-installed anchor", "접시 스프링": "Disc spring", "나비너트": "Wing nut", "플랜지 너트": "Flange nut", "캡너트 (둥근 머리)": "Cap nut (domed)", "커플링(롱) 너트": "Coupling (long) nut", "육각 플랜지 볼트": "Hex flange bolt", "소프트 팁 멈춤나사 (나일론·황동 팁), 소프트 팁 (나일론·황동)": "Soft-tip set screw (nylon or brass tip)", "사각머리 멈춤나사, 컵 포인트": "Square head set screw, cup point", "홈붙이 멈춤나사 (일자 홈), 컵 포인트": "Slotted set screw, cup point", "배관 부품 (체결부품 아님)": "Piping component (not a fastener)", "밸브 (체결부품 아님)": "Valve (not a fastener)", "공구 (체결부품 아님)": "Tool (not a fastener)", "체결부품 아님": "Not a fastener", "스터드볼트": "Stud bolt", "저두 렌치볼트": "Low head socket cap screw", "대와셔 (큰 바깥지름)": "Large OD washer", "쐐기형 풀림방지 와셔 (제조사 전용품)": "Wedge-locking washer (proprietary)", "아이볼트": "Eye bolt"};
  const tr = s => {
    let out = String(s);
    for (const [k, v] of TERMS) out = out.split(k).join(v);
    out = out.replace(/[ㄱ-ㆎ가-힣]+/g, ' ');           // anything still Korean is dropped
    return out.replace(/\(\s*[,·]?\s*\)/g, '').replace(/\s*,\s*\)/g, ')').replace(/\(\s+/g, '(').replace(/\s+\)/g, ')').replace(/\s{2,}/g, ' ').replace(/\s+([,·])/g, '$1').trim();
  };
  const STATUS = {
    catalog: ['p', 'Standard item · price in quotation'],
    'engineer-quote': ['q', 'Engineer review · quotation'],
    'not-available': ['x', 'Not supplied · reason in quotation'],
  };
  const MAX = 300;
  let rows = [], filter = '';

  function read(text) {
    const E = window.BN_ENGINE; if (!E) return [];
    let R = [];
    try { R = E.bomRows(text).rows; } catch { R = text.split(/\r?\n/).filter(x => x.trim()).map(t => ({ text: t, qty: '' })); }
    return R.slice(0, MAX).map((r, i) => {
      let m = {};
      try { m = E.bomLine(r).m || {}; } catch { m = {}; }
      const f = m.fam && E.CAT_F[m.fam], segs = String(m.spec || '').split(' / ');
      const name = f ? f.en : (m.catFam && E.CAT_F[m.catFam] ? E.CAT_F[m.catFam].en : (NAMES[segs[0]] || tr(segs[0])));
      const spec = m.unreadable ? '' : [name, ...segs.slice(1).map(tr)].filter(Boolean).join(' / ');
      const [k, why] = STATUS[m.status] || ['q', 'Quotation'];
      return { i: i + 1, t: r.text || '', qty: m.qty != null ? `${Number(m.qty).toLocaleString('en-US')} ${m.unit === 'SET' ? 'SET' : 'EA'}` : '—', k, why, spec, unread: !!m.unreadable };
    });
  }
  function render() {
    const out = $('br-res');
    if (!rows.length) { out.innerHTML = ''; return; }
    const c = { p: 0, q: 0, x: 0 }; rows.forEach(r => c[r.k]++);
    const shown = rows.filter(r => !filter || r.k === filter), unread = rows.filter(r => r.unread).length;
    const chip = (k, label) => c[k] ? `<button type="button" class="br-chip${filter === k ? ' on' : ''}" data-f="${k}" aria-pressed="${filter === k}">${label} ${c[k]}</button>` : '';
    out.innerHTML = `<p class="br-sum" aria-live="polite">Read ${rows.length} line${rows.length > 1 ? 's' : ''}.</p>
      <div class="br-chips">${chip('p', 'Standard items')}${chip('q', 'Engineer review')}${chip('x', 'Not supplied')}${filter ? '<button type="button" class="br-chip" data-f="">Show all</button>' : ''}</div>
      <div class="br-table" role="region" aria-label="Lines read" tabindex="0"><table><thead><tr><th>#</th><th>Your line</th><th>Read as</th><th>Qty</th><th>Next step</th></tr></thead><tbody>
      ${shown.map(r => `<tr><td class="n">${r.i}</td><td>${esc(r.t)}</td><td>${r.spec ? esc(r.spec) : '<span class="br-muted">Not read on screen · our engineer reads it</span>'}</td><td class="n">${esc(r.qty)}</td><td><span class="br-k br-${r.k}">${esc(r.why)}</span></td></tr>`).join('')}
      </tbody></table></div>
      ${unread ? `<p class="br-note">${unread} line${unread > 1 ? 's' : ''} could not be read on screen. Send them as they are; an engineer reads every line.</p>` : ''}
      <p class="br-note">You receive: a quotation (price, lead time and documents per line), one C&amp;D list, and a list of lines we cannot supply with the reason. Price, lead time and documents are stated after the supplier confirms.</p>
      <div class="br-actions"><button type="button" class="br-btn" id="br-mail">Create RFQ e-mail →</button><a href="/en/rfq">How to send an RFQ</a></div>
      <div id="br-out" hidden><div class="br-row"><b>Subject</b><span id="br-subj"></span><button type="button" class="br-link" data-copy="br-subj">Copy subject</button></div>
      <div class="br-row"><b>Body</b><span></span><button type="button" class="br-link" data-copy="br-body">Copy body</button><button type="button" class="br-link" id="br-dl">Download</button></div>
      <pre id="br-body"></pre><p class="br-note">Paste into your own e-mail to <b>${esc(window.BN_RFQ_MAIL || '')}</b> and attach your original file if you have one. Nothing has been sent yet.</p></div>`;
  }
  function reqNo() {
    const d = new Date(), p = n => String(n).padStart(2, '0'), a = 'ABCDEFGHJKLMNPQRSTUVWXYZ'; let r = '';
    for (let i = 0; i < 4; i++) r += a[Math.floor(Math.random() * a.length)];
    return `Q-${String(d.getFullYear()).slice(2)}${p(d.getMonth() + 1)}${p(d.getDate())}-${r}`;
  }
  function mail() {
    const no = reqNo();
    $('br-subj').textContent = `[RFQ] ${no} Fastener quotation request – ${rows.length} line${rows.length > 1 ? 's' : ''}`;
    $('br-body').textContent = ['Dear Boltnote Sales,', '', `Request no.: ${no}`, '', 'Please quote the lines below.', '',
      ...rows.map(r => `${r.i}. ${r.t}${r.qty !== '—' ? ` | Qty: ${r.qty}` : ''}`), '',
      'Please quote: unit price, available quantity, lead time, documents available',
      'Delivery: [city, country] / Incoterms: [EXW / FCA / FOB / CIF ...]',
      'Required documents: [e.g. EN 10204 3.1, CoC]', 'Company / contact: [company / name]', 'Reply to: [e-mail or phone]', '',
      'Please send any open specification points as questions.'].join('\n');
    $('br-out').hidden = false;
  }
  function copy(id, b) {
    const t = $(id).textContent, done = () => { const o = b.textContent; b.textContent = 'Copied'; setTimeout(() => { b.textContent = o; }, 1500); };
    if (navigator.clipboard) navigator.clipboard.writeText(t).then(done, () => {});
  }
  function run() {
    const v = $('br-in').value;
    if (!v.trim()) { rows = []; render(); return; }
    if (!window.BN_ENGINE) { $('br-res').innerHTML = '<p class="br-sum">Loading the reader…</p>'; setTimeout(run, 300); return; }
    filter = ''; rows = read(v); render();
  }
  function file(f) {
    const ext = (f.name.split('.').pop() || '').toLowerCase();
    if (!['csv', 'tsv', 'txt'].includes(ext)) { $('br-res').innerHTML = `<p class="br-sum"><b>${esc(f.name)}</b>: this screen reads CSV, TSV and text files. For Excel, select the cells and paste them above. PDF, photos and drawings: send them by e-mail as they are.</p>`; return; }
    const rd = new FileReader();
    rd.onload = () => { $('br-in').value = ext === 'csv' ? String(rd.result).split(/\r?\n/).map(l => l.split(',').join('\t')).join('\n') : String(rd.result); run(); };
    rd.readAsText(f);
  }
  document.addEventListener('DOMContentLoaded', () => {
    $('br-go').addEventListener('click', run);
    $('br-ex').addEventListener('click', () => { $('br-in').value = $('br-sample').textContent; run(); });
    $('br-file').addEventListener('change', e => { const f = e.target.files[0]; if (f) file(f); e.target.value = ''; });
    $('br-in').addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); run(); } });
    $('br-res').addEventListener('click', e => {
      const f = e.target.closest('[data-f]'); if (f) { filter = f.dataset.f; render(); return; }
      if (e.target.closest('#br-mail')) { mail(); $('br-out').scrollIntoView({ block: 'nearest' }); return; }
      const c = e.target.closest('[data-copy]'); if (c) { copy(c.dataset.copy, c); return; }
      if (e.target.closest('#br-dl')) {
        const t = 'Subject: ' + $('br-subj').textContent + '\n\n' + $('br-body').textContent, u = URL.createObjectURL(new Blob([t], { type: 'text/plain' })), a = document.createElement('a');
        a.href = u; a.download = 'Boltnote_RFQ.txt'; a.click(); setTimeout(() => URL.revokeObjectURL(u), 1000);
      }
    });
  });
  window.__enBomTest = { read, tr };
})();
