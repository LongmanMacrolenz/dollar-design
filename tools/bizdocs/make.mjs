#!/usr/bin/env node
/* 볼트노트 업무 문서 한 벌 (대표 요청 2026-12-04: RFQ부터 인보이스까지 같은 양식, 자동화).

   사용:  node tools/bizdocs/make.mjs <거래.json> [--docs ack,quote,...|all] [--out 폴더] [--no-pdf]
   입력:  tools/bizdocs/example-deal.json 을 복사해 tools/bizdocs/out/<거래>/deal.json 으로 두고 채운다 (out/은 git 무시: 고객·공급처·가격).
   로컬:  tools/quote/local.json (git 무시) — address(사업장 주소), bankUSD·bankKRW(입금 계좌), signer(서명자 직함) 등 저장소에 두지 않는 값.
   출력:  <out>/<문서번호>.pdf, <문서번호>_mail.txt(고객·공급처에 보내는 문서), <out>/../register.csv(문서 대장에 한 줄씩).
   양식 번호·개정은 FORMS 표 한 곳에서 정한다 (README.md의 문서 대장과 같다). 고객 문서에 공급처 이름·매입가·마진을 쓰지 않는다.
   지어내지 않는다: 인증·시험값·재고·납기는 입력(deal.json)에 있는 것만 쓰고, 비어 있으면 빈칸 또는 "to be confirmed"로 둔다. 볼트노트는 제조사가 아니므로 3.1 성적서를 발행하지 않는다. */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..', '..');
const args = process.argv.slice(2);
const flag = n => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : null; };
const dealPath = args.find((a, i) => !a.startsWith('--') && !(i > 0 && ['--docs', '--out'].includes(args[i - 1])));
if (!dealPath) { console.error('사용법: node tools/bizdocs/make.mjs <deal.json> [--docs all|ack,cd,quote,tds,srfq,po,oa,pi,ci,pl,coc,dn,insp,ncr,seval,review] [--out 폴더] [--no-pdf]'); process.exit(2); }
const D = JSON.parse(fs.readFileSync(path.resolve(dealPath), 'utf8'));
const OUT = path.resolve(flag('--out') || path.dirname(path.resolve(dealPath)));
const NO_PDF = args.includes('--no-pdf');
const LOCAL = (() => { const f = path.join(ROOT, 'tools/quote/local.json'); return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : {}; })();
const PAGE = fs.readFileSync(path.join(ROOT, 'site/page.html'), 'utf8');
const pv = re => (PAGE.match(re) || [])[1] || '';
const SELF = {
  name: 'Boltnote', nameKo: '볼트노트', owner: 'Park Sejung', ownerKo: pv(/ownerName: '([^']*)'/), bizNo: pv(/bizNo: '([^']*)'/),
  tel: pv(/tel: '([^']*)'/), email: pv(/rfq: '([^']*)'/), web: 'https://boltnote.net',
  address: LOCAL.address || 'Seoul, Republic of Korea', addressKo: LOCAL.addressKo || '서울특별시',
  bankUSD: LOCAL.bankUSD || '', bankKRW: LOCAL.bankKRW || LOCAL.account || '', signer: LOCAL.signer || 'Owner', signerKo: LOCAL.signerKo || '대표',
  bizType: LOCAL.bizType || '', bizItem: LOCAL.bizItem || '',
};

// ── 양식 대장 (README.md 표와 같게 유지). code·rev를 바꾸면 README의 개정 이력에도 적는다 ──
const FORMS = {
  ack:    { code: 'BN-F01', rev: 'A', pre: 'BNA',  to: 'customer', en: 'RFQ ACKNOWLEDGEMENT', ko: '견적 요청 접수 확인서' },
  cd:     { code: 'BN-F02', rev: 'A', pre: 'BNCD', to: 'customer', en: 'CLARIFICATION & DEVIATION LIST', ko: '확인·편차 목록 (C&D)' },
  quote:  { code: 'BN-F03', rev: 'A', pre: 'BNQ',  to: 'customer', en: 'QUOTATION', ko: '견적서' },
  tds:    { code: 'BN-F04', rev: 'A', pre: 'BNT',  to: 'customer', en: 'TECHNICAL DATA SHEET', ko: '기술 자료 (TDS)' },
  srfq:   { code: 'BN-F05', rev: 'A', pre: 'BNSR', to: 'supplier', en: 'REQUEST FOR QUOTATION (PURCHASE)', ko: '구매 견적 요청서' },
  po:     { code: 'BN-F06', rev: 'A', pre: 'BNP',  to: 'supplier', en: 'PURCHASE ORDER', ko: '발주서' },
  oa:     { code: 'BN-F07', rev: 'A', pre: 'BNO',  to: 'customer', en: 'ORDER ACKNOWLEDGEMENT', ko: '주문 확인서' },
  pi:     { code: 'BN-F08', rev: 'A', pre: 'BNPI', to: 'customer', en: 'PROFORMA INVOICE', ko: '견적 송장 (Proforma Invoice)' },
  ci:     { code: 'BN-F09', rev: 'A', pre: 'BNCI', to: 'customer', en: 'COMMERCIAL INVOICE', ko: '상업 송장 (Commercial Invoice)' },
  pl:     { code: 'BN-F10', rev: 'A', pre: 'BNPL', to: 'customer', en: 'PACKING LIST', ko: '포장 명세서 (Packing List)' },
  coc:    { code: 'BN-F11', rev: 'A', pre: 'BNC',  to: 'customer', en: 'CERTIFICATE OF CONFORMITY', ko: '적합성 확인서 (CoC)' },
  dn:     { code: 'BN-F12', rev: 'A', pre: 'BND',  to: 'customer', en: 'DELIVERY NOTE', ko: '거래명세서' },
  insp:   { code: 'BN-F13', rev: 'A', pre: 'BNI',  to: 'internal', en: 'INSPECTION RECORD (RECEIVING / PRE-SHIPMENT)', ko: '입고·출하 검사 기록' },
  ncr:    { code: 'BN-F14', rev: 'A', pre: 'BNN',  to: 'internal', en: 'NONCONFORMANCE REPORT', ko: '부적합 보고서 (NCR)' },
  seval:  { code: 'BN-F15', rev: 'A', pre: 'BNSE', to: 'internal', en: 'SUPPLIER EVALUATION', ko: '공급처 평가표' },
  review: { code: 'BN-F16', rev: 'A', pre: 'BNR',  to: 'internal', en: 'CONTRACT REVIEW', ko: '계약 검토표' },
};
const ORDER = Object.keys(FORMS);
const HAS_TDS = (D.items || []).some(x => x.tds);
const want = (flag('--docs') || D.docs || 'all') === 'all' ? ORDER.filter(k => k !== 'tds' || HAS_TDS) : String(flag('--docs') || D.docs).split(',').map(s => s.trim()).filter(Boolean);
if (want.includes('tds') && !HAS_TDS) { console.error('tds: items[].tds 가 없습니다 (example-deal.json 참고)'); process.exit(2); }
for (const k of want) if (!FORMS[k]) { console.error(`알 수 없는 문서: ${k} (가능: ${ORDER.join(', ')})`); process.exit(2); }

// ── 공통 값 ──
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const LANG = D.lang === 'ko' ? 'ko' : 'en';
const CUR = D.currency || (LANG === 'ko' ? 'KRW' : 'USD');
const VAT = CUR === 'KRW' && D.vat !== false ? 0.1 : 0;            // 국내 원화 거래만 부가세 10%. 수출(USD)은 0
const ID = D.id || (() => { throw Error('deal.id 가 없습니다 (예: 20261203-01)'); })();
const REV = D.rev || 'A';
const num = k => (D.numbers && D.numbers[k]) || `${FORMS[k].pre}-${ID}`;
const today = new Date().toISOString().slice(0, 10);
const dt = k => (D.dates && D.dates[k]) || today;
const fmtDate = iso => { if (!iso) return ''; const [y, m, d] = iso.split('-').map(Number); return CURL === 'ko' ? `${y}. ${m}. ${d}.` : new Date(Date.UTC(y, m - 1, d)).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }); };
const money = (v, cur = CUR) => v == null || v === '' ? '' : cur === 'KRW' ? Math.round(v).toLocaleString('ko-KR') : Number(v).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const BUYCUR = D.buyCurrency || CUR;                                // 매입 통화 (국내 매입은 KRW, 부가세 10%)
const BUYVAT = BUYCUR === 'KRW' ? 0.1 : 0;
const qtyS = v => Number(v || 0).toLocaleString('en-US');
const C = { name: '', attn: '', address: '', email: '', country: '', ref: '', ...(D.customer || {}) };
const S = { name: '', attn: '', address: '', email: '', ...(D.supplier || {}) };
const ITEMS = (D.items || []).map((x, i) => ({ no: i + 1, unit: 'EA', ...x }));
if (!ITEMS.length) { console.error('items 가 비었습니다'); process.exit(1); }
const sum = key => ITEMS.reduce((a, x) => a + (Number(x.qty) || 0) * (Number(x[key]) || 0), 0);
const NET = sum('price'), VATAMT = Math.round(NET * VAT * (CUR === 'KRW' ? 1 : 100)) / (CUR === 'KRW' ? 1 : 100), TOTAL = NET + VATAMT;
let CURL = LANG;                                                    // 지금 그리는 문서의 언어 (공급처 문서는 supplierLang)
const T = (en, ko) => (CURL === 'ko' ? ko : en);
const SUPL = D.supplierLang === 'en' ? 'en' : 'ko';
const langOf = k => (FORMS[k].to === 'supplier' ? SUPL : LANG);
const TERMS = {
  incoterms: D.incoterms || '', origin: D.origin || '', lead: D.leadTime || '', validity: D.validUntil || '', payment: D.payment || '',
  packing: D.packing || T('Export standard packing', '수출 표준 포장'), marking: D.marking || '', certs: D.certificates || '', deviations: D.deviations || '',
};

// ── HTML 틀 ──
const logo = (() => { try { return 'data:image/svg+xml;base64,' + fs.readFileSync(path.join(ROOT, 'docs/brand/boltnote-logo.svg')).toString('base64'); } catch { return ''; } })();
const CSS = `@page{size:A4;margin:15mm 14mm 18mm}body{font-family:Arial,"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;color:#1b2129;font-size:9.6pt;margin:0}
.top{display:flex;justify-content:space-between;align-items:flex-start;border-bottom:3px solid #F15A38;padding-bottom:9px}.top img{height:28px}.top .co{text-align:right;font-size:8.4pt;color:#444;line-height:1.5}
h1{font-size:17pt;letter-spacing:.06em;margin:14px 0 2px}.sub{font-size:9pt;color:#555;margin:0 0 10px}
.meta{display:grid;grid-template-columns:1fr 1fr;gap:3px 22px;font-size:9.2pt;margin:8px 0 12px}.meta div{display:flex}.meta b{flex:0 0 136px}.meta .fill{flex:1;border-bottom:1px solid #999;min-height:13px}
.parties{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:6px 0 12px}.party{border:1px solid #c9d0d6;border-radius:4px;padding:8px 10px;font-size:9pt;line-height:1.5}.party h3{margin:0 0 4px;font-size:8.4pt;letter-spacing:.08em;color:#666}
table{border-collapse:collapse;width:100%;font-size:9pt;margin:4px 0}th,td{border:1px solid #b9c0c8;padding:5px 6px;vertical-align:top;text-align:left}th{background:#10151B;color:#fff;white-space:nowrap}td.n,th.n{text-align:right;white-space:nowrap}
tr.tot td{font-weight:700;background:#f1f3f5}.blank{height:22px}
h2{font-size:10.5pt;margin:14px 0 5px;border-left:4px solid #F15A38;padding-left:7px}
.terms{display:grid;grid-template-columns:160px 1fr;font-size:9pt;border-top:1px solid #d3d8dd}.terms div{padding:4px 0;border-bottom:1px solid #d3d8dd}.terms div:nth-child(odd){font-weight:700}
.note{font-size:8.4pt;color:#555;line-height:1.5;margin-top:10px}.box{border:1px solid #c9d0d6;border-radius:4px;padding:8px 10px;margin:6px 0;min-height:44px;font-size:9pt}
.sign{display:flex;justify-content:space-between;gap:30px;margin-top:26px}.sign div{flex:1;border-top:1px solid #333;padding-top:5px;font-size:9pt}.sign .r{text-align:right}
.check td:first-child{width:40%}.int{display:inline-block;border:1px solid #F15A38;color:#F15A38;font-size:7.6pt;font-weight:700;padding:1px 6px;border-radius:3px;margin-left:8px;vertical-align:middle}`;
const head = f => `<div class="top"><img src="${logo}" alt="Boltnote"><div class="co"><b>${T('Boltnote', '볼트노트 (Boltnote)')}</b><br>${esc(T(SELF.address, SELF.addressKo))}<br>${T('Business Reg. No.', '사업자등록번호')} ${esc(SELF.bizNo)}<br>${esc(SELF.email)} · ${esc(SELF.tel)}</div></div>`
  + `<h1>${esc(T(FORMS[f].en, FORMS[f].ko))}${FORMS[f].to === 'internal' ? `<span class="int">${T('INTERNAL', '내부')}</span>` : ''}</h1>`;
const BLANK = Symbol('blank');                                      // 손으로 채울 칸 (내부 기록)
const meta = rows => `<div class="meta">${rows.filter(r => r && r[1]).map(([k, v]) => `<div><b>${esc(k)}</b>${v === BLANK ? '<span class="fill"></span>' : `<span>${esc(v)}</span>`}</div>`).join('')}</div>`;
const party = (title, p) => `<div class="party"><h3>${esc(title)}</h3><b>${esc(p.name)}</b>${p.attn ? `<br>${T('Attn.', '담당')} ${esc(p.attn)}` : ''}${p.address ? `<br>${esc(p.address)}` : ''}${p.country ? `<br>${esc(p.country)}` : ''}${p.email ? `<br>${esc(p.email)}` : ''}${p.tel ? ` · ${esc(p.tel)}` : ''}${p.bizNo ? `<br>${T('Business Reg. No.', '사업자등록번호')} ${esc(p.bizNo)}` : ''}</div>`;
const selfParty = () => ({ name: T('Boltnote', '볼트노트'), attn: T(`${SELF.owner}, ${SELF.signer}`, `${SELF.ownerKo} ${SELF.signerKo}`), address: T(SELF.address, SELF.addressKo), email: SELF.email, tel: SELF.tel, bizNo: SELF.bizNo });
const termsBox = rows => `<div class="terms">${rows.filter(r => r[1]).map(([k, v]) => `<div>${esc(k)}</div><div>${esc(v)}</div>`).join('')}</div>`;
const sign = (left, right) => `<div class="sign"><div${left ? '' : ' style="border:0"'}>${left}</div><div class="r">${right}</div></div>`;
const itemCells = x => `<td>${esc((CURL === 'ko' && x.descKo) || x.desc || '')}${x.spec ? `<br><span style="color:#555">${esc(x.spec)}</span>` : ''}</td>`;
function itemsTable({ price = true, buy = false, extra = [], t = T } = {}) {
  const pk = buy ? 'buy' : 'price', cur = buy ? BUYCUR : CUR, rate = buy ? BUYVAT : VAT;
  const th = `<tr><th style="width:26px">No.</th><th>${t('Description / specification', '품명 / 사양')}</th>${extra.map(e => `<th>${esc(e[0])}</th>`).join('')}<th class="n">${t('Qty', '수량')}</th><th>${t('Unit', '단위')}</th>${price ? `<th class="n">${t('Unit price', '단가')} (${cur})</th><th class="n">${t('Amount', '금액')} (${cur})</th>` : ''}</tr>`;
  const rows = ITEMS.map(x => `<tr><td>${x.no}</td>${itemCells(x)}${extra.map(e => `<td>${esc(e[1](x) ?? '')}</td>`).join('')}<td class="n">${qtyS(x.qty)}</td><td>${esc(x.unit)}</td>${price ? `<td class="n">${money(x[pk], cur)}</td><td class="n">${money((Number(x.qty) || 0) * (Number(x[pk]) || 0), cur)}</td>` : ''}</tr>`).join('');
  let tot = '';
  if (price) {
    const net = sum(pk), cols = 4 + extra.length + 2;               // No · 품명 · (추가 칸) · 수량 · 단위 · 단가 · 금액
    const vat = buy ? Math.round(net * rate) : VATAMT;
    tot = `<tr class="tot"><td colspan="${cols - 1}" class="n">${t('Subtotal', '공급가액')}</td><td class="n">${money(net, cur)}</td></tr>`
      + (rate ? `<tr class="tot"><td colspan="${cols - 1}" class="n">${t('VAT 10%', '부가세 10%')}</td><td class="n">${money(vat, cur)}</td></tr>` : '')
      + `<tr class="tot"><td colspan="${cols - 1}" class="n">${t('TOTAL', '합계')} ${esc(buy ? '' : TERMS.incoterms)}</td><td class="n">${cur} ${money(net + vat, cur)}</td></tr>`;
  }
  return `<table><thead>${th}</thead><tbody>${rows}${tot}</tbody></table>`;
}
const svgData = f => { try { return 'data:image/svg+xml;base64,' + fs.readFileSync(path.resolve(ROOT, f)).toString('base64'); } catch { console.error(`도면 파일을 못 읽음: ${f}`); process.exit(1); } };
const kv = rows => `<table class="check"><tbody>${(rows || []).map(([k, v]) => `<tr><td><b>${esc(k)}</b></td><td>${esc(v)}</td></tr>`).join('')}</tbody></table>`;
const ref = () => [[T('Your reference', '귀사 참조'), C.ref], [T('Our deal no.', '거래 번호'), ID]];

// ── 문서별 본문 ──
const BODY = {
  ack: () => head('ack') + meta([[T('Document no.', '문서 번호'), num('ack')], [T('Date', '일자'), fmtDate(dt('ack'))], ...ref(), [T('RFQ received', '요청 접수'), fmtDate(dt('rfq'))], [T('Quotation due', '견적 회신 예정'), fmtDate(D.dates && D.dates.quoteDue)]])
    + `<div class="parties">${party(T('TO', '수신'), C)}${party(T('FROM', '발신'), selfParty())}</div>`
    + `<p>${T(`Thank you for your request for quotation${C.ref ? ` ${esc(C.ref)}` : ''}. We confirm receipt of ${ITEMS.length} line${ITEMS.length > 1 ? 's' : ''} as listed below. Each line is reviewed by an engineer against the stated standard, grade, finish and documents. Open points will be sent to you as a Clarification &amp; Deviation (C&amp;D) list together with the quotation.`, `견적 요청${C.ref ? ` ${esc(C.ref)}` : ''}을 받았습니다. 아래 ${ITEMS.length}줄을 접수했으며, 줄마다 규격·등급·표면처리·서류 조건을 엔지니어가 검토합니다. 확인이 필요한 점은 견적서와 함께 확인·편차 목록(C&amp;D)으로 보내 드립니다.`)}</p>`
    + itemsTable({ price: false })
    + `<p class="note">${T('Price, lead time and document availability are stated in the quotation after supplier confirmation.', '단가·납기·서류 제공 범위는 공급처 확인 뒤 견적서에 적습니다.')}</p>` + sign(`${T('Prepared by', '작성')}: ${esc(T(SELF.owner, SELF.ownerKo))}`, `${T('Boltnote', '볼트노트')}`),
  cd: () => head('cd') + meta([[T('Document no.', '문서 번호'), num('cd')], [T('Date', '일자'), fmtDate(dt('quote'))], ...ref(), [T('Related quotation', '관련 견적서'), num('quote')]])
    + `<div class="parties">${party(T('TO', '수신'), C)}${party(T('FROM', '발신'), selfParty())}</div>`
    + `<p>${T('Please review each point and reply in the last column. Deviations are not applied without your written approval.', '항목마다 검토 후 마지막 칸에 회신 부탁드립니다. 편차는 서면 승인 전에는 적용하지 않습니다.')}</p>`
    + `<table><thead><tr><th style="width:28px">No.</th><th style="width:38px">${T('Line', '줄')}</th><th style="width:70px">${T('Type', '구분')}</th><th>${T('Requirement', '요구 사항')}</th><th>${T('Our query / proposal', '확인 사항 / 제안')}</th><th style="width:22%">${T('Customer reply', '고객 회신')}</th></tr></thead><tbody>`
    + ((D.cd && D.cd.length ? D.cd : [{ line: '', type: '', req: '', text: T('No clarifications or deviations.', '확인·편차 사항 없음.') }]).map((c, i) => `<tr><td>${i + 1}</td><td>${esc(c.line)}</td><td>${esc(c.type)}</td><td>${esc(c.req || '')}</td><td>${esc(c.text || '')}</td><td>${esc(c.answer || '')}</td></tr>`).join(''))
    + `</tbody></table><p class="note">${T('Type: C = clarification (information needed), D = deviation (offer differs from requirement, approval needed), E = exception (line cannot be supplied).', '구분: C = 확인(정보 필요), D = 편차(요구와 다른 제안, 승인 필요), E = 제외(공급 불가).')}</p>`,
  quote: () => head('quote') + meta([[T('Quotation no.', '견적 번호'), `${num('quote')} (Rev. ${REV})`], [T('Date', '일자'), fmtDate(dt('quote'))], ...ref(), [T('Valid until', '유효기간'), fmtDate(TERMS.validity)]])
    + `<div class="parties">${party(T('TO', '수신'), C)}${party(T('FROM', '발신'), selfParty())}</div>`
    + itemsTable() + `<h2>${T('Commercial terms', '거래 조건')}</h2>`
    + termsBox([[T('Incoterms', '인도 조건'), TERMS.incoterms], [T('Country of origin', '원산지'), TERMS.origin], [T('Make', '제조'), D.make || ''], [T('Delivery time', '납기'), TERMS.lead], [T('Offer validity', '유효기간'), fmtDate(TERMS.validity)], [T('Payment terms', '결제 조건'), TERMS.payment], [T('Packing', '포장'), TERMS.packing], [T('Marking', '각인·표시'), TERMS.marking], [T('Test certificate', '성적서'), TERMS.certs], [T('Deviations', '편차'), TERMS.deviations || (D.cd && D.cd.length ? T(`See C&D list ${num('cd')}`, `확인·편차 목록 ${num('cd')} 참조`) : T('None', '없음'))]])
    + (D.quoteNote ? `<p class="note">${esc(D.quoteNote)}</p>` : '') + `<p class="note">${T('Prices exclude taxes and duties at destination. Quantity and price are subject to final confirmation on receipt of the purchase order.', '목적지의 세금·관세는 포함하지 않습니다. 수량과 단가는 발주를 받은 뒤 최종 확인합니다.')}</p>`
    + sign(`${T('Accepted by buyer (name, signature, date)', '발주 확인 (성명·서명·일자)')}:`, `<b>${esc(T(SELF.owner, SELF.ownerKo))}</b><br>${esc(T(SELF.signer, SELF.signerKo))}, ${T('Boltnote', '볼트노트')}`),
  tds: () => ITEMS.filter(x => x.tds).map((x, i) => { const t = x.tds; let n = 0;
    return `<section${i ? ' style="break-before:page"' : ''}>` + head('tds') + `<p class="sub"><b>${esc(t.title || `${x.desc} ${x.spec || ''}`)}</b><br>${T('Ref.', '참조')} ${esc(C.ref || '')} · ${T('Quotation', '견적서')} ${num('quote')} · ${fmtDate(dt('quote'))}</p>`
    + (t.product ? `<h2>${++n}. ${T('Product', '제품')}</h2>` + kv([...t.product, [T('Quantity', '수량'), `${qtyS(x.qty)} ${x.unit}`], [T('Country of origin', '원산지'), TERMS.origin]].filter(r => r[1])) : '')
    + (t.tables || []).map(tb => `<h2>${++n}. ${esc(tb.title)}</h2><table><thead><tr>${tb.cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${tb.rows.map(r => `<tr>${r.map(c => `<td>${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table>`).join('')
    + (t.tests ? `<h2>${++n}. ${T('Testing and documents', '시험·서류')}</h2>` + kv(t.tests) : '')
    + (t.drawing ? `<h2>${++n}. ${T('Shape reference', '형상 참고도')}</h2><img src="${svgData(t.drawing)}" style="width:100%;max-height:330px;object-fit:contain;border:1px solid #d3d8dd"><p class="note">${T('For identification of the offered item only. Dimensions and tolerances are governed by the applicable standards and the values on this sheet.', '품목 식별용입니다. 치수·공차는 적용 규격과 이 자료의 값을 따릅니다.')}</p>` : '')
    + `<p class="note">${T('Values are the specified requirements of the standards listed; actual results for the delivered heat/lot are stated on the manufacturer\'s inspection certificate. Where this sheet and the applicable standard differ, the standard (edition in force) governs.', '값은 적용 규격의 요구치이며, 납품 히트·로트의 실측값은 제조사 검사 성적서에 적힙니다. 이 자료와 규격이 다르면 규격(유효 판)을 따릅니다.')}</p></section>`; }).join(''),
  srfq: () => { const t = T;
    return head('srfq') + meta([[t('Document no.', '문서 번호'), num('srfq')], [t('Date', '일자'), fmtDate(dt('srfq'))], [t('Reply by', '회신 기한'), fmtDate(D.dates && D.dates.srfqDue)], [t('Deal no.', '거래 번호'), ID]])
    + `<div class="parties">${party(t('TO', '수신'), S)}${party(t('FROM', '발신'), selfParty())}</div>`
    + `<p>${t('Please quote the items below. Customer identity is not disclosed.', '아래 품목의 견적을 요청드립니다. 고객 정보는 밝히지 않습니다.')}</p>`
    + itemsTable({ price: false, extra: [[t('Required documents', '필요 서류'), x => x.cert || TERMS.certs]] })
    + `<h2>${t('Please reply with', '회신 부탁드리는 내용')}</h2><table><thead><tr><th>No.</th><th>${t('Unit price', '단가')}</th><th>${t('Lead time', '납기')}</th><th>${t('MOQ / packing', '최소수량·포장')}</th><th>${t('Documents available', '제공 서류')}</th><th>${t('Remarks / deviations', '비고·차이')}</th></tr></thead><tbody>${ITEMS.map(x => `<tr><td>${x.no}</td><td class="blank"></td><td></td><td></td><td></td><td></td></tr>`).join('')}</tbody></table>`
    + `<p class="note">${t('Alternatives that differ from the specification must be stated as deviations. Manufacturer test certificates must be the original manufacturer documents (unaltered).', '사양과 다른 대체품은 차이를 명시해 주세요. 제조사 성적서는 제조사 원본(수정하지 않은 것)이어야 합니다.')}</p>`; },
  po: () => { const t = T;
    return head('po') + meta([[t('PO no.', '발주 번호'), num('po')], [t('Date', '일자'), fmtDate(dt('po'))], [t('Your quotation', '귀사 견적'), S.quoteRef], [t('Required delivery', '납기 요청'), fmtDate(D.dates && D.dates.poDelivery)], [t('Deal no.', '거래 번호'), ID]])
    + `<div class="parties">${party(t('SUPPLIER', '공급자'), S)}${party(t('BUYER', '발주자'), selfParty())}</div>`
    + itemsTable({ buy: true, extra: [[t('Documents', '서류'), x => x.cert || TERMS.certs]] })
    + termsBox([[t('Delivery place', '납품 장소'), D.poDeliveryPlace || ''], [t('Payment', '결제'), D.poPayment || ''], [t('Packing / marking', '포장·표시'), D.poPacking || t('Export packing; heat/lot number on each carton label', '수출 포장, 상자마다 히트·로트 번호 표시')], [t('Certificates', '성적서'), t('Original manufacturer EN 10204 3.1 (unaltered), matching heat/lot of the delivered goods', '제조사 원본 EN 10204 3.1 (수정 없음), 납품품 히트·로트와 일치')], [t('Substitution', '대체'), t('Not permitted without written approval', '서면 승인 없는 대체 금지')]])
    + sign(`${t('Accepted by supplier (signature, date)', '공급자 확인 (서명·일자)')}:`, `<b>${esc(T(SELF.owner, SELF.ownerKo))}</b> · ${t('Boltnote', '볼트노트')}`); },
  oa: () => head('oa') + meta([[T('Document no.', '문서 번호'), num('oa')], [T('Date', '일자'), fmtDate(dt('oa'))], [T('Your PO no.', '귀사 발주 번호'), C.po], [T('Your PO date', '발주 일자'), fmtDate(D.dates && D.dates.customerPo)], [T('Our quotation', '견적 번호'), num('quote')]])
    + `<div class="parties">${party(T('TO', '수신'), C)}${party(T('FROM', '발신'), selfParty())}</div>`
    + `<p>${T('We acknowledge and accept your purchase order on the terms below. Any difference from your order is listed under Deviations.', '아래 조건으로 귀사 발주를 확인합니다. 발주와 다른 점은 편차 칸에 적었습니다.')}</p>`
    + itemsTable() + termsBox([[T('Incoterms', '인도 조건'), TERMS.incoterms], [T('Delivery', '납기'), TERMS.lead], [T('Payment', '결제'), TERMS.payment], [T('Certificates', '성적서'), TERMS.certs], [T('Deviations', '편차'), TERMS.deviations || T('None', '없음')]])
    + sign('', `<b>${esc(T(SELF.owner, SELF.ownerKo))}</b><br>${esc(T(SELF.signer, SELF.signerKo))}, ${T('Boltnote', '볼트노트')}`),
  pi: () => { const adv = D.advancePct ?? 100, due = Math.round(TOTAL * adv) / 100;
    return head('pi') + meta([[T('Proforma invoice no.', '송장 번호'), num('pi')], [T('Date', '일자'), fmtDate(dt('pi'))], [T('Your PO no.', '귀사 발주 번호'), C.po], [T('Our quotation', '견적 번호'), num('quote')], [T('Valid until', '유효기간'), fmtDate(D.piValidUntil || TERMS.validity)]])
    + `<div class="parties">${party(T('SELLER', '판매자'), selfParty())}${party(T('BUYER', '구매자'), C)}</div>`
    + itemsTable() + termsBox([[T('Incoterms', '인도 조건'), TERMS.incoterms], [T('Country of origin', '원산지'), TERMS.origin], [T('Delivery', '납기'), TERMS.lead], [T('Payment terms', '결제 조건'), TERMS.payment], [T('Amount due now', '지금 입금하실 금액'), `${CUR} ${money(due)} (${adv}%)`], [T('Bank details', '입금 계좌'), CUR === 'KRW' ? SELF.bankKRW : SELF.bankUSD || T('Provided separately by e-mail', '메일로 따로 안내')]])
    + `<p class="note">${T('Bank charges outside Korea are for the buyer\'s account. Please quote the proforma invoice number with your payment.', '해외 송금 수수료는 구매자 부담입니다. 입금 시 송장 번호를 적어 주세요.')}</p>` + sign('', `<b>${esc(T(SELF.owner, SELF.ownerKo))}</b><br>${T('Boltnote', '볼트노트')}`); },
  ci: () => head('ci') + meta([[T('Invoice no.', '송장 번호'), num('ci')], [T('Date', '일자'), fmtDate(dt('ci'))], [T('Buyer PO no.', '구매자 발주 번호'), C.po], [T('Incoterms', '인도 조건'), TERMS.incoterms], [T('Country of origin', '원산지'), TERMS.origin], [T('Shipment', '선적'), (D.shipping && D.shipping.via) || '']])
    + `<div class="parties">${party(T('SHIPPER / EXPORTER', '수출자'), selfParty())}${party(T('CONSIGNEE', '수하인'), D.consignee || C)}</div>`
    + itemsTable({ extra: [[T('HS code', 'HS 코드'), x => x.hs || '']] })
    + (D.shipping && D.shipping.packages ? `<p>${T('Packages', '포장 수')}: ${esc(D.shipping.packages.length)} · ${T('Net', '순중량')} ${esc(D.shipping.packages.reduce((a, p) => a + (+p.net || 0), 0))} kg · ${T('Gross', '총중량')} ${esc(D.shipping.packages.reduce((a, p) => a + (+p.gross || 0), 0))} kg · ${T('Marks', '화인')}: ${esc(D.shipping.marks || '')}</p>` : '')
    + `<p class="note">${T('We certify that this invoice is true and correct, and that the goods described are of the stated origin.', '이 송장의 내용이 사실이며 물품의 원산지가 기재한 바와 같음을 확인합니다.')}</p>` + sign('', `<b>${esc(T(SELF.owner, SELF.ownerKo))}</b><br>${esc(T(SELF.signer, SELF.signerKo))}, ${T('Boltnote', '볼트노트')}`),
  pl: () => { const P = (D.shipping && D.shipping.packages) || [];
    return head('pl') + meta([[T('Packing list no.', '명세서 번호'), num('pl')], [T('Date', '일자'), fmtDate(dt('ci'))], [T('Invoice no.', '송장 번호'), num('ci')], [T('Buyer PO no.', '구매자 발주 번호'), C.po], [T('Marks', '화인'), (D.shipping && D.shipping.marks) || '']])
    + `<div class="parties">${party(T('SHIPPER', '송하인'), selfParty())}${party(T('CONSIGNEE', '수하인'), D.consignee || C)}</div>`
    + `<table><thead><tr><th>${T('Package', '포장')}</th><th>${T('Type', '형태')}</th><th>${T('Contents (line / qty)', '내용 (줄 / 수량)')}</th><th>${T('Dimensions (cm)', '크기 (cm)')}</th><th class="n">${T('Net kg', '순중량 kg')}</th><th class="n">${T('Gross kg', '총중량 kg')}</th></tr></thead><tbody>`
    + (P.length ? P : [{ no: '1/1', type: '', contents: ITEMS.map(x => `${x.no}: ${qtyS(x.qty)} ${x.unit}`).join(', '), dims: '', net: '', gross: '' }]).map(p => `<tr><td>${esc(p.no)}</td><td>${esc(p.type)}</td><td>${esc(p.contents)}</td><td>${esc(p.dims)}</td><td class="n">${esc(p.net)}</td><td class="n">${esc(p.gross)}</td></tr>`).join('')
    + `<tr class="tot"><td colspan="4" class="n">${T('TOTAL', '합계')} (${P.length || 1} ${T('package(s)', '개')})</td><td class="n">${P.reduce((a, p) => a + (+p.net || 0), 0) || ''}</td><td class="n">${P.reduce((a, p) => a + (+p.gross || 0), 0) || ''}</td></tr></tbody></table>`
    + `<h2>${T('Items', '품목')}</h2>` + itemsTable({ price: false, extra: [[T('Heat / lot no.', '히트·로트'), x => x.heat || '']] }); },
  coc: () => head('coc') + meta([[T('Certificate no.', '확인서 번호'), num('coc')], [T('Date', '일자'), fmtDate(dt('ci'))], [T('Buyer PO no.', '구매자 발주 번호'), C.po], [T('Invoice no.', '송장 번호'), num('ci')]])
    + `<div class="parties">${party(T('ISSUED BY (SUPPLIER)', '발행 (공급자)'), selfParty())}${party(T('ISSUED TO', '수신'), C)}</div>`
    + `<p>${T('We certify that the goods listed below, supplied against the purchase order stated above, conform to the requirements of that order. The manufacturer\'s inspection certificates listed are attached as issued by the manufacturer, without alteration.', '위 발주에 따라 공급한 아래 물품이 발주 요구 사항에 적합함을 확인합니다. 제조사 검사 성적서는 제조사가 발행한 그대로, 수정 없이 첨부합니다.')}</p>`
    + itemsTable({ price: false, extra: [[T('Heat / lot no.', '히트·로트'), x => x.heat || ''], [T('Manufacturer certificate', '제조사 성적서'), x => x.certRef || x.cert || '']] })
    + `<p class="note">${T('Boltnote is the supplier, not the manufacturer, of these goods. Test results are those stated on the manufacturer\'s certificates.', '볼트노트는 이 물품의 공급자이며 제조사가 아닙니다. 시험값은 제조사 성적서에 적힌 값입니다.')}</p>` + sign('', `<b>${esc(T(SELF.owner, SELF.ownerKo))}</b><br>${esc(T(SELF.signer, SELF.signerKo))}, ${T('Boltnote', '볼트노트')}`),
  dn: () => head('dn') + meta([[T('Document no.', '문서 번호'), num('dn')], [T('Date', '일자'), fmtDate(dt('dn'))], [T('Your PO no.', '귀사 발주 번호'), C.po], [T('Delivery place', '납품 장소'), D.deliveryPlace || '']])
    + `<div class="parties">${party(T('SUPPLIER', '공급자'), { ...selfParty(), address: T(SELF.address, SELF.addressKo) + (SELF.bizType && CURL === 'ko' ? ` · 업태 ${SELF.bizType} / 종목 ${SELF.bizItem}` : '') })}${party(T('RECEIVER', '공급받는자'), C)}</div>`
    + itemsTable() + sign(`${T('Received by (name, signature, date)', '인수자 (성명·서명·일자)')}:`, `${T('Delivered by', '인도자')}: ${esc(T(SELF.owner, SELF.ownerKo))}`),
  insp: () => head('insp') + meta([[T('Record no.', '기록 번호'), num('insp')], [T('Date', '일자'), BLANK], [T('Deal no.', '거래 번호'), ID], [T('PO to supplier', '공급처 발주'), num('po')], [T('Inspector', '검사자'), BLANK]])
    + `<table class="check"><thead><tr><th>${T('Check', '확인 항목')}</th>${ITEMS.map(x => `<th>${T('Line', '줄')} ${x.no}</th>`).join('')}</tr></thead><tbody>`
    + [T('Quantity matches PO / delivery note', '수량이 발주·명세서와 일치'), T('Size and length (sample check)', '호칭·길이 (샘플 측정)'), T('Grade marking on parts (e.g. B7 / 2H)', '각인 등급 (예: B7 / 2H)'), T('Manufacturer ID marking', '제조사 식별 각인'), T('Finish / surface condition', '표면처리·외관'), T('Certificate heat/lot matches parts and labels', '성적서 히트·로트가 제품·라벨과 일치'), T('Certificate is manufacturer original (EN 10204 3.1)', '성적서가 제조사 원본 (EN 10204 3.1)'), T('Test values meet the grade requirements', '시험값이 등급 기준 충족'), T('Packing and labels', '포장·라벨'), T('Result (accept / hold / reject)', '판정 (합격 / 보류 / 불합격)')].map(r => `<tr><td>${r}</td>${ITEMS.map(() => '<td class="blank"></td>').join('')}</tr>`).join('')
    + `</tbody></table><h2>${T('Notes / photos', '메모·사진 번호')}</h2><div class="box"></div>` + sign(`${T('Inspected by', '검사')}:`, `${T('Approved by', '승인')}:`),
  ncr: () => head('ncr') + meta([[T('NCR no.', 'NCR 번호'), num('ncr')], [T('Date raised', '발행일'), BLANK], [T('Deal no.', '거래 번호'), ID], [T('Customer / supplier', '고객·공급처'), C.name]])
    + [[T('1. Description of nonconformance (what, where, how many, evidence)', '1. 부적합 내용 (무엇·어디·몇 개·증거)')], [T('2. Immediate containment (segregate, notify, stop shipment)', '2. 즉시 조치 (격리·통보·출하 중지)')], [T('3. Root cause', '3. 근본 원인')], [T('4. Corrective action and responsibility', '4. 시정 조치·담당')], [T('5. Verification of effectiveness', '5. 효과 확인')], [T('6. Customer communication', '6. 고객 소통 기록')]].map(([h]) => `<h2>${h}</h2><div class="box" style="min-height:62px"></div>`).join('')
    + sign(`${T('Raised by', '발행')}:`, `${T('Closed by / date', '종결·일자')}:`),
  seval: () => head('seval') + meta([[T('Record no.', '기록 번호'), num('seval')], [T('Supplier', '공급처'), S.name], [T('Period', '평가 기간'), D.evalPeriod || BLANK], [T('Evaluated by', '평가자'), T(SELF.owner, SELF.ownerKo)]])
    + `<table><thead><tr><th>${T('Criterion', '평가 항목')}</th><th style="width:70px">${T('Weight', '가중치')}</th><th style="width:90px">${T('Score 1–5', '점수 1–5')}</th><th>${T('Evidence / remarks', '근거·비고')}</th></tr></thead><tbody>`
    + [[T('Quality (nonconformances, test results)', '품질 (부적합·시험값)'), 30], [T('Documents (original 3.1, traceability)', '서류 (3.1 원본·추적성)'), 20], [T('On-time delivery', '납기 준수'), 20], [T('Response to RFQ (speed, completeness)', '견적 회신 (속도·완결성)'), 15], [T('Price competitiveness', '가격'), 15]].map(([k, w]) => `<tr><td>${k}</td><td class="n">${w}%</td><td></td><td></td></tr>`).join('')
    + `<tr class="tot"><td>${T('Weighted score / decision (approved, conditional, not approved)', '가중 점수 / 판정 (승인·조건부·불가)')}</td><td></td><td></td><td></td></tr></tbody></table>`,
  review: () => head('review') + meta([[T('Record no.', '기록 번호'), num('review')], [T('Date', '일자'), fmtDate(dt('quote'))], [T('Customer', '고객'), C.name], [T('Customer ref.', '고객 참조'), C.ref], [T('Deal no.', '거래 번호'), ID]])
    + `<table class="check"><thead><tr><th>${T('Check before quotation / order acceptance', '견적·수주 전 확인')}</th><th style="width:70px">${T('Yes / No', '예 / 아니오')}</th><th>${T('Remarks', '비고')}</th></tr></thead><tbody>`
    + [T('Requirements defined per line: standard, edition, size, grade, finish, quantity', '줄마다 요구가 정해짐: 규격·판·호칭·등급·표면처리·수량'), T('Documents required are identified (3.1, CoC, PMI, impact test …)', '요구 서류 확인 (3.1·CoC·PMI·충격시험 …)'), T('Delivery date and Incoterms agreed', '납기·인도 조건 합의'), T('All C&D points answered or listed in the quotation', 'C&D 항목이 회신됐거나 견적서에 명시'), T('Supplier confirmed price, lead time and documents in writing', '공급처가 단가·납기·서류를 서면 확인'), T('Margin checked against cost (goods, freight, bank fees, FX)', '원가 대비 마진 확인 (물품·운임·송금 수수료·환율)'), T('Payment terms secure (advance / L/C)', '결제 조건 안전 (선금·신용장)'), T('End use and destination screened (sanctions / export control)', '최종 용도·목적지 확인 (제재·수출 통제)'), T('Customer\'s order matches the quotation (or differences accepted)', '고객 발주가 견적과 일치 (또는 차이 수용)')].map(r => `<tr><td>${r}</td><td></td><td></td></tr>`).join('')
    + `</tbody></table>` + sign(`${T('Reviewed by', '검토')}: ${esc(T(SELF.owner, SELF.ownerKo))}`, `${T('Date', '일자')}:`),
};

// ── 메일 문안 (고객·공급처 문서만) ──
const MAIL = {
  ack: () => T(`Subject: RFQ received – ${C.ref || ID} – Boltnote ${num('ack')}\n\nDear ${C.attn || 'Sir/Madam'},\n\nThank you for your RFQ${C.ref ? ' ' + C.ref : ''}. We confirm receipt of ${ITEMS.length} line(s) (acknowledgement attached).\nWe will send our quotation${D.dates && D.dates.quoteDue ? ' by ' + fmtDate(D.dates.quoteDue) : ''}, with a C&D list for any open points.\n\nOne short question, if you do not mind: how did you find Boltnote (search term, website or directory)? It helps us serve buyers like you better.\n`, `제목: [접수 확인] ${C.ref || ID} – 볼트노트 ${num('ack')}\n\n${C.attn || '담당자'}님께\n\n견적 요청을 잘 받았습니다. ${ITEMS.length}줄 접수를 확인합니다 (첨부).\n견적서는${D.dates && D.dates.quoteDue ? ' ' + fmtDate(D.dates.quoteDue) + '까지' : ''} 확인·편차 목록과 함께 보내 드리겠습니다.\n\n한 가지만 여쭙겠습니다. 볼트노트를 어떻게 찾으셨는지(검색어, 사이트, 소개) 알려 주시면 더 잘 준비하는 데 도움이 됩니다.\n`),
  cd: () => T(`Subject: Clarifications – ${C.ref || ID} – Boltnote ${num('cd')}\n\nDear ${C.attn || 'Sir/Madam'},\n\nPlease find attached our clarification & deviation list. Your reply in the last column lets us finalise the quotation.\n`, `제목: [확인 요청] ${C.ref || ID} – 볼트노트 ${num('cd')}\n\n${C.attn || '담당자'}님께\n\n확인·편차 목록을 첨부합니다. 마지막 칸에 회신 주시면 견적을 확정하겠습니다.\n`),
  quote: () => T(`Subject: Quotation – ${C.ref || ID} – Boltnote ${num('quote')}\n\nDear ${C.attn || 'Sir/Madam'},\n\nPlease find attached our quotation ${num('quote')}: ${CUR} ${money(TOTAL)}, ${TERMS.incoterms}. Offer valid until ${fmtDate(TERMS.validity)}.\n`, `제목: [견적서] ${C.ref || ID} – 볼트노트 ${num('quote')}\n\n${C.attn || '담당자'}님께\n\n견적서 ${num('quote')}를 첨부합니다. 합계 ${CUR} ${money(TOTAL)}, 유효기간 ${fmtDate(TERMS.validity)}.\n`),
  tds: () => T(`Subject: Technical data sheet – ${C.ref || ID} – Boltnote ${num('tds')}\n\nDear ${C.attn || 'Sir/Madam'},\n\nAs requested, please find attached the technical data sheet for the offered item(s), referring to our quotation ${num('quote')}.\n`, `제목: [기술 자료] ${C.ref || ID} – 볼트노트 ${num('tds')}\n\n${C.attn || '담당자'}님께\n\n요청하신 기술 자료(TDS)를 첨부합니다. 견적서 ${num('quote')} 기준입니다.\n`),
  srfq: () => T(`Subject: RFQ – ${ITEMS.length} item(s) – Boltnote ${num('srfq')}\n\nDear ${S.attn || 'Sir/Madam'},\n\nPlease quote unit price, lead time and available documents for the items in the attached request.${D.dates && D.dates.srfqDue ? '\nReply by: ' + fmtDate(D.dates.srfqDue) : ''}\n`, `제목: [견적 요청] ${ITEMS.length}품목 – 볼트노트 ${num('srfq')}\n\n${S.attn || '담당자'}님께\n\n첨부한 구매 견적 요청서의 품목에 대해 단가·납기·제공 서류를 회신 부탁드립니다.${D.dates && D.dates.srfqDue ? '\n회신 기한: ' + fmtDate(D.dates.srfqDue) : ''}\n`),
  po: () => T(`Subject: Purchase order ${num('po')} – Boltnote\n\nDear ${S.attn || 'Sir/Madam'},\n\nPlease find our purchase order attached. Kindly confirm by signature or reply.\n`, `제목: [발주] ${num('po')} – 볼트노트\n\n${S.attn || '담당자'}님께\n\n첨부 발주서대로 발주합니다. 확인(서명 또는 회신) 부탁드립니다.\n`),
  oa: () => T(`Subject: Order acknowledgement – PO ${C.po || ''} – Boltnote ${num('oa')}\n\nDear ${C.attn || 'Sir/Madam'},\n\nThank you for your order. Our order acknowledgement is attached.\n`, `제목: [주문 확인] 발주 ${C.po || ''} – 볼트노트 ${num('oa')}\n\n${C.attn || '담당자'}님께\n\n발주 감사합니다. 주문 확인서를 첨부합니다.\n`),
  pi: () => T(`Subject: Proforma invoice – PO ${C.po || ''} – Boltnote ${num('pi')}\n\nDear ${C.attn || 'Sir/Madam'},\n\nPlease find attached proforma invoice ${num('pi')}. Production / purchase starts on receipt of the advance payment.\n`, `제목: [견적 송장] 발주 ${C.po || ''} – 볼트노트 ${num('pi')}\n\n${C.attn || '담당자'}님께\n\n견적 송장을 첨부합니다. 입금 확인 후 진행합니다.\n`),
  ci: () => T(`Subject: Shipping documents – PO ${C.po || ''} – Boltnote ${num('ci')}\n\nDear ${C.attn || 'Sir/Madam'},\n\nAttached: commercial invoice ${num('ci')}, packing list ${num('pl')}, certificate of conformity ${num('coc')} and the manufacturer's certificates.\n`, `제목: [선적 서류] 발주 ${C.po || ''} – 볼트노트 ${num('ci')}\n\n${C.attn || '담당자'}님께\n\n상업 송장, 포장 명세서, 적합성 확인서와 제조사 성적서를 첨부합니다.\n`),
  dn: () => `제목: [거래명세서] ${num('dn')} – 볼트노트\n\n${C.attn || '담당자'}님께\n\n납품 거래명세서를 첨부합니다. 인수 확인 부탁드립니다.\n`,
};
const signoff = `\nBest regards,\n${SELF.owner}\nBoltnote\n${SELF.email} | ${SELF.tel}\n${SELF.web}\n`;

// 발주서(F06)에 꼭 있어야 할 값이 비면 경고 (dates.po = 볼트노트 발주일, dates.customerPo = 고객 PO 일자로 서로 다르다)
if (want.includes('po')) {
  const miss = [[!(D.dates && D.dates.poDelivery), 'dates.poDelivery (납기 요청일)'], [!D.poPayment, 'poPayment (결제 조건·시점)'], [!(S.email || S.attn), 'supplier.email/attn (공급처 연락처)'], [!S.quoteRef, 'supplier.quoteRef (공급처 견적 번호)']].filter(x => x[0]).map(x => x[1]);
  if (miss.length) console.log('주의: 발주서에 빈 값 — ' + miss.join(', '));
}
// ── 출력 ──
fs.mkdirSync(OUT, { recursive: true });
const docs = want.map(k => { CURL = langOf(k); return { k, no: num(k), html: `<!doctype html><html lang="${CURL}"><head><meta charset="utf-8"><title>${num(k)}</title><style>${CSS}</style></head><body>${BODY[k]()}</body></html>` }; });
for (const d of docs) {
  CURL = langOf(d.k);
  fs.writeFileSync(path.join(OUT, `${d.no}.html`), d.html);
  if (MAIL[d.k]) fs.writeFileSync(path.join(OUT, `${d.no}_mail.txt`), MAIL[d.k]() + T(signoff, `\n감사합니다.\n볼트노트 ${SELF.ownerKo}\n${SELF.email} · ${SELF.tel}\n${SELF.web}\n`));
}
CURL = LANG;
if (!NO_PDF) {
  const { chromium } = await import('playwright');
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.route(/^(?!file:|data:)/, r => r.abort());
  for (const d of docs) {
    await page.setContent(d.html, { waitUntil: 'domcontentloaded' });
    const f = FORMS[d.k];
    await page.pdf({ path: path.join(OUT, `${d.no}.pdf`), format: 'A4', printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
      footerTemplate: `<div style="width:100%;font-size:7px;color:#777;padding:0 14mm;display:flex;justify-content:space-between;font-family:Arial"><span>${f.code} Rev.${f.rev} · ${d.no}</span><span>Boltnote · boltnote.net</span><span>Page <span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`,
      margin: { top: '15mm', bottom: '18mm', left: '14mm', right: '14mm' } });
    fs.unlinkSync(path.join(OUT, `${d.no}.html`));
  }
  await browser.close();
}
// 내부 원가표 (대표만 봄, 고객에게 보내지 않음): 줄마다 매입가·판매가·이익률
if (ITEMS.some(x => x.buy != null && x.buy !== '')) {
  const fx = Number(D.fx) || 0;                                    // 매입 통화 → 판매 통화 환율 (KRW 매입·USD 판매면 1 USD = fx KRW)
  const conv = v => BUYCUR === CUR ? v : BUYCUR === 'KRW' && fx ? v / fx : CUR === 'KRW' && fx ? v * fx : NaN;
  const L = ITEMS.map(x => { const b = conv(Number(x.buy)), p = Number(x.price); return `${x.no}. ${x.desc} ${x.spec || ''}\n   수량 ${qtyS(x.qty)} ${x.unit} · 매입 ${BUYCUR} ${money(x.buy, BUYCUR)} (= ${CUR} ${isNaN(b) ? '?' : money(b)}) · 판매 ${CUR} ${money(p)} · 이익률 ${isNaN(b) || !p ? '?' : ((1 - b / p) * 100).toFixed(1) + '%'}`; });
  const buyTot = conv(sum('buy'));
  fs.writeFileSync(path.join(OUT, `${ID}_내부원가.txt`), `내부 원가표 (대표만. 고객에게 보내지 않음) – 거래 ${ID}\n환율: ${fx ? `1 USD = ${fx} KRW` : '(없음)'} · 매입 부가세는 매입세액 공제라 원가에 넣지 않음\n\n${L.join('\n')}\n\n매입 합계 ${BUYCUR} ${money(sum('buy'), BUYCUR)} (= ${CUR} ${isNaN(buyTot) ? '?' : money(buyTot)})\n판매 합계 ${CUR} ${money(NET)}\n총 이익률 ${isNaN(buyTot) || !NET ? '?' : ((1 - buyTot / NET) * 100).toFixed(1) + '%'} (운임·송금 수수료·검사비 전)\n`);
}
// 문서 대장: 같은 번호가 이미 있으면 줄을 바꾸고, 없으면 더한다
const OUTROOT = path.join(HERE, 'out');                             // 대장은 tools/bizdocs/out/register.csv 하나 (다른 곳에 만들면 그 폴더 안에)
const REG = OUT.startsWith(OUTROOT + path.sep) ? path.join(OUTROOT, 'register.csv') : path.join(OUT, 'register.csv');
const head0 = 'issued,doc_no,form,form_rev,doc_type,deal,party,currency,amount,file';
const lines = fs.existsSync(REG) ? fs.readFileSync(REG, 'utf8').trim().split('\n').slice(1) : [];
const keep = lines.filter(l => !docs.some(d => l.split(',')[1] === d.no));
const q = s => `"${String(s ?? '').replace(/"/g, '""')}"`;
for (const d of docs) {
  const f = FORMS[d.k], party = f.to === 'supplier' ? S.name : f.to === 'internal' ? '(internal)' : C.name;
  const amt = ['quote', 'oa', 'pi', 'ci', 'dn'].includes(d.k) ? money(TOTAL) : d.k === 'po' ? money(sum('buy') * (1 + BUYVAT), BUYCUR) : '';
  const issued = (D.dates && D.dates[{ cd: 'quote', tds: 'quote', pl: 'ci', coc: 'ci', review: 'quote' }[d.k] || d.k]) || today;
  keep.push([issued, d.no, f.code, f.rev, q(f.en), ID, q(party), d.k === 'po' ? BUYCUR : ['quote', 'oa', 'pi', 'ci', 'dn'].includes(d.k) ? CUR : '', q(amt), q(path.relative(path.dirname(REG), path.join(OUT, d.no + (NO_PDF ? '.html' : '.pdf'))))].join(','));
}
fs.writeFileSync(REG, [head0, ...keep.sort()].join('\n') + '\n');
console.log(`${docs.length} documents → ${path.relative(ROOT, OUT)} (register: ${path.relative(ROOT, REG)})`);
if (!SELF.bankUSD && want.includes('pi') && CUR !== 'KRW') console.log('참고: tools/quote/local.json 에 bankUSD(외화 입금 계좌)가 없어 견적 송장에 "메일로 따로 안내"로 나갑니다.');
