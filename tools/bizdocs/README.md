# 볼트노트 업무 문서 체계 (대표 요청 2026-12-04)

RFQ 접수부터 인보이스·성적서·사후 관리까지, 거래 한 건에 쓰는 문서를 **같은 양식·같은 번호 규칙**으로 한 번에 만듭니다.
거래 정보를 `deal.json` 한 파일에 적으면 고객용·공급처용·내부용 문서 16종 PDF, 보낼 메일 문안, 내부 원가표, 문서 대장(`register.csv`)이 나옵니다.

```bash
mkdir -p tools/bizdocs/out/20261204-01
cp tools/bizdocs/example-deal.json tools/bizdocs/out/20261204-01/deal.json     # 채운다 (out/ 은 git 무시)
node tools/bizdocs/make.mjs tools/bizdocs/out/20261204-01/deal.json --docs ack       # 접수 확인서만
node tools/bizdocs/make.mjs tools/bizdocs/out/20261204-01/deal.json --docs cd,quote  # C&D + 견적서
node tools/bizdocs/make.mjs tools/bizdocs/out/20261204-01/deal.json                  # 전부
node tools/bizdocs/make.mjs 거래.json --no-pdf                                        # 브라우저 없이 HTML만 (점검용)
```

같은 `deal.json`을 거래가 진행될 때마다 채워 가며 다시 돌립니다. 번호는 거래 번호에서 나오므로 다시 만들어도 바뀌지 않고, 대장의 같은 줄이 갱신됩니다.
주소·입금 계좌는 `tools/quote/local.json`(git 무시)에서 읽습니다. 보기: `tools/quote/local.example.json`.

> 클라우드 세션에서 만든 `out/` 파일은 세션이 끝나면 사라집니다. 받은 PDF와 `register.csv`는 대표 드라이브의 거래 폴더(예: `볼트노트/거래/20261204-01/`)에 보관합니다.

## 문서 대장 (양식 목록)

| 양식 | 문서 | 받는 곳 | 언제 | 번호 |
|---|---|---|---|---|
| BN-F01 | RFQ Acknowledgement · 견적 요청 접수 확인서 | 고객 | RFQ 받은 날 | BNA-거래번호 |
| BN-F02 | Clarification & Deviation List · 확인·편차 목록 | 고객 | 견적서와 함께 | BNCD-거래번호 |
| BN-F03 | Quotation · 견적서 | 고객 | 공급처 회신 뒤 | BNQ-거래번호 (Rev. A, B…) |
| BN-F04 | Technical Data Sheet · 기술 자료 | 고객 | 고객이 요청할 때 (`items[].tds`가 있을 때만) | BNT-거래번호 |
| BN-F05 | Request for Quotation (Purchase) · 구매 견적 요청서 | 공급처 | RFQ 받은 날 | BNSR-거래번호 |
| BN-F06 | Purchase Order · 발주서 | 공급처 | 선금 받은 뒤 | BNP-거래번호 |
| BN-F07 | Order Acknowledgement · 주문 확인서 | 고객 | 고객 PO 받은 날 | BNO-거래번호 |
| BN-F08 | Proforma Invoice · 견적 송장 | 고객 | PO 확인 뒤 (선금 청구) | BNPI-거래번호 |
| BN-F09 | Commercial Invoice · 상업 송장 | 고객·세관 | 선적 때 | BNCI-거래번호 |
| BN-F10 | Packing List · 포장 명세서 | 고객·세관 | 선적 때 | BNPL-거래번호 |
| BN-F11 | Certificate of Conformity · 적합성 확인서 | 고객 | 선적 때 (제조사 3.1 원본 첨부) | BNC-거래번호 |
| BN-F12 | Delivery Note · 거래명세서 | 고객 | 국내 납품 때 | BND-거래번호 |
| BN-F13 | Inspection Record · 입고·출하 검사 기록 | 내부 | 물품 받은 날 | BNI-거래번호 |
| BN-F14 | Nonconformance Report · 부적합 보고서 | 내부 | 문제가 생기면 | BNN-거래번호 |
| BN-F15 | Supplier Evaluation · 공급처 평가표 | 내부 | 반기마다, 첫 거래 뒤 | BNSE-거래번호 |
| BN-F16 | Contract Review · 계약 검토표 | 내부 | 견적 전, 수주 전 | BNR-거래번호 |

양식 번호·개정(Rev)은 `make.mjs`의 `FORMS` 표 한 곳에서 정합니다. 양식을 고치면 그 줄의 `rev`를 올리고 아래 개정 이력에 적습니다. 모든 PDF 아래쪽에 `양식 번호 Rev · 문서 번호 · 쪽`이 찍힙니다.

## 업무 흐름 (A부터 Z까지)

1. **RFQ 접수** — 거래 번호를 정합니다: `접수일-그날 순번` (예: `20261204-01`). `out/<거래번호>/deal.json`을 만들고 고객·품목을 적습니다.
2. **계약 검토 (F16)** — 규격·등급·서류·납기·결제·수출 통제를 확인합니다. 하나라도 "아니오"면 C&D로 묻습니다.
3. **접수 확인 (F01)** — 그날 고객에게 보냅니다. 회신 예정일(`dates.quoteDue`)을 적습니다.
4. **공급처 견적 요청 (F05)** — 고객 이름 없이 보냅니다. 회신을 받으면 `items[].buy`, `supplier.quoteRef`를 채웁니다.
5. **견적 (F03) + 확인·편차 목록 (F02)** — 판매가 `items[].price`, 조건, `cd[]`를 채웁니다. `_내부원가.txt`로 이익률을 확인합니다.
6. **고객 발주** — `customer.po`, `dates.customerPo`(고객 PO 일자)를 채우고 **주문 확인 (F07)** 과 **견적 송장 (F08, 선금 청구)** 을 보냅니다.
7. **선금 확인 → 공급처 발주 (F06)** — `dates.po`(볼트노트 발주일), `dates.poDelivery`, `poPayment`, 공급처 연락처를 채웁니다(비면 경고). 대체품 금지, 제조사 3.1 원본, 히트·로트 표시를 발주서에 적습니다.
8. **입고 검사 (F13)** — 수량·각인·성적서 히트 번호를 대조합니다. 맞지 않으면 **부적합 보고서 (F14)** 를 쓰고 출하하지 않습니다.
9. **선적 서류** — `items[].heat`, `certRef`, `shipping.packages`를 채우고 **상업 송장 (F09)**, **포장 명세서 (F10)**, **적합성 확인서 (F11)** 를 만듭니다. 제조사 성적서는 받은 그대로 붙입니다.
10. **국내 납품** 이면 `lang: "ko"`, `currency: "KRW"`로 **거래명세서 (F12)** 를 만들고 세금계산서를 발행합니다 (부가세 10%는 자동).
11. **사후** — 거래가 끝나면 **공급처 평가 (F15)** 를 채우고, 대장을 드라이브에 보관합니다.

## 지키는 것

- **지어내지 않습니다.** 인증·시험값·재고·납기는 `deal.json`에 적은 것만 나갑니다. 비어 있으면 빈칸입니다.
- **볼트노트는 제조사가 아닙니다.** EN 10204 3.1은 제조사가 발행하며, 볼트노트는 원본을 수정 없이 첨부합니다. F11은 공급자로서 발주 요구에 맞음을 확인하는 문서입니다.
- **ISO 9001 인증을 받지 않았습니다.** 이 체계는 ISO 9001의 문서 관리 방식(양식 번호·개정·기록 보관, 요구 사항 검토, 외부 공급자 관리, 출하 승인, 부적합 관리)을 따른 틀일 뿐, 고객 문서에 인증을 쓰지 않습니다. 점검(`tools/check.py`)이 인증 문구를 막습니다.
- 고객 문서에 공급처 이름·매입가·이익률을 쓰지 않습니다. 매입가는 F06(공급처)과 `_내부원가.txt`(대표만)에만 나옵니다.
- 수출(USD)은 부가세 0, 국내(KRW)는 부가세 10%. 해외 송금 수수료는 구매자 부담으로 적습니다.

## ISO 9001과 이어지는 곳 (참고)

| ISO 9001:2015 조항 | 볼트노트 기록 |
|---|---|
| 7.5 문서화된 정보 | 양식 번호·Rev, `register.csv`, 거래 폴더 보관 |
| 8.2 제품 요구 사항 검토 | F16 계약 검토, F01 접수 확인, F02 C&D |
| 8.4 외부 공급자 관리 | F05 구매 견적 요청, F06 발주서, F15 공급처 평가 |
| 8.5.2 식별·추적성 | 히트·로트 번호 (F06 → F13 → F10·F11) |
| 8.6 출하 승인 | F13 입고·출하 검사, F11 적합성 확인서 |
| 8.7 부적합 출력물 관리 | F14 NCR |

## 보관

거래 폴더(PDF, `deal.json`, 받은 고객 PO·공급처 견적·제조사 성적서 원본)를 **10년** 보관합니다. 세금·수출입 서류의 법정 보관 기간(5년)보다 길게, 상법의 영업 서류 기준(10년)에 맞춥니다.

## 개정 이력

| 날짜 | 양식 | Rev | 내용 |
|---|---|---|---|
| 2026-12-04 | BN-F01 ~ F16 | A | 처음 만듦 |
