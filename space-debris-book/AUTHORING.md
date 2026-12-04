# 『우주 쓰레기 — 궤도 환경의 위기와 지속가능한 우주』 집필 규칙

A4 양면 인쇄용 한국어 단행본, 전체 300~400쪽, 12개 장. 기준 시점: **2026년 12월**.
빌드: `python3 build.py --chapters N --bare --out chNN_test.pdf` (WeasyPrint; 표지·목차 없이 그 장만. 출력된 "총 페이지"가 그 장의 쪽수). `[경고]`가 하나도 없도록 할 것.

## 1. 파일 구성 (장 번호 NN = 01~12)
| 파일 | 내용 |
|---|---|
| `content/chNN.html` | 본문 (아래 마크업) |
| `refs/chNN.json` | 그 장의 참고문헌 (미주로 출력됨) |
| `images/chNN/` | 그 장의 그림·사진 (다른 장 폴더는 건드리지 말 것) |
| `scripts/chNN_*.py` | 그 장의 그래프를 만드는 스크립트 (재현 가능해야 함) |
| `data/` | 공용 데이터 (읽기 전용). `data/satcat.csv` = CelesTrak SATCAT 전체 목록(2026-12-02 기준, 약 71,500개 물체; 열: OBJECT_NAME, OBJECT_ID, NORAD_CAT_ID, OBJECT_TYPE[PAY/R/B/DEB/UNK], OPS_STATUS_CODE, OWNER, LAUNCH_DATE, LAUNCH_SITE, DECAY_DATE, PERIOD, INCLINATION, APOGEE, PERIGEE, RCS, ...). `data/gp_*.tle` = CelesTrak 현재 궤도요소(active, fengyun-1c-debris, iridium-33-debris, cosmos-2251-debris, cosmos-1408-debris). 필요하면 `pip install sgp4`(설치됨)로 전파 가능. |

## 2. 본문 마크업 (`content/chNN.html`)
```html
<chapter num="3" title="장 제목" opener="images/ch03/opener.jpg" opener-cap="사진 설명. 출처: NASA (퍼블릭 도메인)">
<abstract><p>이 장에서 다루는 내용 4~6문장 요약.</p></abstract>

<h2>절 제목</h2>          <!-- 자동으로 "3.1" 번호가 붙음. 번호를 직접 쓰지 말 것 -->
<h3>소절 제목</h3>        <!-- 3.1.1 -->
<h4>세부 제목</h4>        <!-- 3.1.1.1 (필요할 때만) -->

<p>본문 문단. 저궤도<fn term="저궤도(LEO, Low Earth Orbit)">고도 약 2,000 km 이하의 지구 궤도. ...</fn>에는 ...이 있다<cite ref="esa2025"/>.</p>

<fig src="images/ch03/leo_density.png" size="" src-note="자료: ESA Space Debris Office (2025) 수치를 바탕으로 저자 재작성">그림 캡션(무엇을 보여 주는지 1~3문장)</fig>
<fig src="images/ch03/a.jpg" src2="images/ch03/b.jpg" src-note="출처: ...">두 장을 나란히 놓는 그림</fig>

<tbl caption="표 제목" src-note="자료: ..."><table><tr><th>..</th></tr><tr><td>..</td></tr></table></tbl>

<box title="상자 제목"><p>보충 설명, 사례, 인물, 계산 예시 등</p></box>

<quote ref="kessler1978"><orig>원문 그대로의 인용(영문 등)</orig><ko>한글 번역</ko></quote>
</chapter>
```
* 그림/표 번호(그림 3-1, 표 3-2)는 자동. 본문에서 언급할 때는 "아래 그림", "다음 표"처럼 쓰거나 번호를 순서대로 직접 계산해 "그림 3-4"로 써도 된다(순서대로 등장하므로 계산 가능).
* `size`: `""`(기본, 본문 폭), `"half"`(72%), `"small"`(55%), `"full"`(세로로 긴 그림).
* `<fn>` = **용어 각주**. 그 쪽 하단에 각주로 표시되고 장마다 1부터 번호가 다시 매겨진다. 전문용어·약어·기관명·단위·인물이 장에서 **처음** 나올 때 단다. 한 장에 40~70개 정도. `term` 속성에 "한글 용어(영문, 약어)"를 쓰고, 내용은 1~3문장의 정확한 설명. 부록의 '용어 해설 색인'은 이것으로 자동 생성된다.
* `<cite ref="키"/>` 또는 `<cite ref="키1,키2"/>` = **미주 번호**. 장마다 1부터, 첫 인용 순서대로 자동 번호. 같은 문헌을 다시 인용하면 같은 번호가 붙는다. refs JSON에 있는 키만 쓸 것. JSON에 있는데 인용하지 않은 문헌은 출력되지 않는다(경고).
* `<quote>`는 본문 안의 블록 인용. 원문은 **반드시 출처에서 그대로 복사한 문장**이어야 한다.
* HTML 특수문자(`&`, `<`)는 `&amp;`, `&lt;`로. 수식은 `<p class="eq">...</p>` 와 `<sub>`, `<sup>` 사용.

## 3. 참고문헌 (`refs/chNN.json`)
```json
{
  "esa2025": {
    "short": "ESA Space Debris Office (2025)",
    "cite": "ESA Space Debris Office. ESA's Annual Space Environment Report, GEN-DB-LOG-00288-OPS-SD, Issue 9.0. Darmstadt: ESA ESOC, 1 April 2025.",
    "url": "https://www.esa.int/...",
    "summary": ["요지 1행", "요지 2행", "… 약 10행 (8~12개 문장)"],
    "quotes": [
      {"orig": "원문 문장 그대로", "ko": "한글 번역", "loc": "p. 12"}
    ]
  }
}
```
* 각 장 **18~30개** 문헌. 논문(학술지·학회), 각국 공식 기관 자료(NASA ODPO·ODQN, ESA SDO, UNOOSA/COPUOS, IADC, JAXA, FCC, 미 GAO·OSTP, 한국 우주항공청(KASA)·한국천문연구원(KASI) 등)을 균형 있게.
* `summary`: 그 문헌의 요지를 **10줄 내외**(8~12개 문장)의 한국어로 요약. 문헌이 실제로 말하는 내용만 쓴다.
* `quotes`: 본문에서 발췌·인용한 내용은 **원문 그대로 + 한글 번역**. 주요 문헌마다 1~3개. 
* **날조 금지 (가장 중요)**: 원문 인용(`orig`)은 반드시 실제로 내려받은 원문(PDF→`pdftotext`, 웹페이지)에서 복사한 문장이어야 한다. 원문을 확인하지 못한 문헌에는 `quotes`를 넣지 말고 요지만 쓴다. 서지사항(저자, 연도, 학술지, 권·호·쪽, DOI)은 확실한 것만 쓰고, 불확실한 부분은 빼라. 존재가 불확실한 문헌은 쓰지 마라. 수치(물체 수, 날짜, 고도 등)는 출처와 일치해야 한다.

## 4. 그림·사진 (최대한 많이: 장당 **14~22개** 그림 + 표 3~6개)
접근 가능한 호스트(이 외에는 프록시가 차단): images-api.nasa.gov, images-assets.nasa.gov, www.nasa.gov, science.nasa.gov, svs.gsfc.nasa.gov, ntrs.nasa.gov, orbitaldebris.jsc.nasa.gov, www.esa.int, upload.wikimedia.org, commons.wikimedia.org, api.wikimedia.org, en.wikipedia.org, www.unoosa.org, celestrak.org(불안정 — 재시도), www.jaxa.jp, www.kasa.go.kr, arxiv.org, export.arxiv.org.
* **사진**: NASA(퍼블릭 도메인) 사진은 `https://images-api.nasa.gov/search?q=...&media_type=image` → `https://images-api.nasa.gov/asset/{nasa_id}` 에서 `~medium.jpg`/`~large.jpg`. ESA 사진은 www.esa.int 페이지의 이미지(대개 CC BY-SA 3.0 IGO). Wikimedia Commons는 라이선스를 확인(퍼블릭 도메인/CC BY/CC BY-SA만). commons API가 429를 내면 잠시 쉬고 재시도, 요청 사이 1~2초 간격, 헤더 `User-Agent: SpaceDebrisBookBuilder/1.0 (educational)`.
* **공식 보고서 그림**: NASA 문서(ODQN, NTRS 보고서)는 퍼블릭 도메인이므로 PDF 페이지를 `pdftoppm -r 150`으로 렌더링해 PIL로 잘라 사용 가능. 캡션 출처에 "NASA ODPO, ODQN Vol.xx Iss.x, p.x" 식으로 명시.
* **논문·보고서 데이터의 그래프**: 저작권 있는 그림은 복제하지 말고, 공개된 수치를 바탕으로 matplotlib으로 **재작성**하고 "자료: ○○(연도)의 수치로 재작성"이라 표기. `data/satcat.csv`로 직접 만든 그래프(연도별 물체 수, 고도 분포, 경사각-고도 산점도, 가바드 다이어그램, 국가별 막대, 붕괴(재진입) 연도 분포 등)는 "자료: CelesTrak SATCAT(2026-12-02) 분석"으로 표기. 개념도(궤도 종류, 휘플 실드 단면, 케슬러 연쇄, 충돌 기하 등)도 matplotlib으로 그린다. 연표는 가로/세로 타임라인 그림이나 표로.
* matplotlib 공통 설정: 한글 폰트 `NanumGothic`(또는 `Noto Sans CJK KR`), `plt.rcParams['axes.unicode_minus']=False`, dpi=200, 그림 폭 7~8인치, 깔끔한 색(주색 #0d2a52, 보조 #c8642a, #1d5fa8, #6a9fd8, #9aa5b1). 그래프에도 출처 문구는 넣지 말고 캡션 `src-note`에.
* 파일 크기: 사진은 PIL로 긴 변 1600px 이하 JPEG(품질 82)로 저장. 장 전체 이미지 합계 15 MB 이하.
* 장 첫머리 오프너 사진(`opener`)은 가로가 긴 인상적인 사진 1장.
* 모든 그림 캡션 `src-note`에 출처와 라이선스(예: "출처: NASA (퍼블릭 도메인)", "출처: ESA (CC BY-SA 3.0 IGO)", "출처: Wikimedia Commons, 작성자 X, CC BY-SA 4.0")를 쓴다.

## 5. 분량과 문체
* 장 전체(본문+그림+미주)가 **26~32쪽**이 되게 한다. 본문 텍스트만 한글 **약 22,000~28,000자**(공백 포함). h2 절 5~8개, 각 절에 h3 2~5개.
* 문체: 학술 교양서체 "~이다/~한다". 정확하고 구체적으로(연도, 수치, 기관명, 임무명). 원어 병기는 처음 한 번 "케슬러 증후군(Kessler syndrome)". 숫자는 천 단위 쉼표, 단위 띄어쓰기(550 km, 10 cm).
* 다른 장과의 중복은 짧게 언급하고 "제5장 참조"처럼 넘긴다(장 목록은 아래 표).
* 최신성: 2025~2026년 동향(ESA 보고서 2025, 메가 컨스텔레이션, 최근 파쇄 사건 등)을 반영. 확인하지 못한 2026년 사건을 지어내지 말 것.

## 6. 장 구성
| 장 | 제목 | 핵심 내용 |
|---|---|---|
| 1 | 우주 쓰레기란 무엇인가 | 정의(IADC·UN), 분류(크기·유형·궤도), 현황 수치, 왜 문제인가, 책의 구성 |
| 2 | 우주 쓰레기의 역사 | 1957 스푸트니크~2026 연표, 초기 경고(케슬러 1978), 주요 정책·사건의 흐름, 시대별 물체 수 증가 |
| 3 | 궤도역학과 우주 환경 | 케플러 궤도, LEO/MEO/GEO/HEO·SSO, 섭동(J2, 대기항력, 태양복사압, 3체), 태양활동과 궤도수명, 폐기궤도 |
| 4 | 우주 쓰레기의 발생원 | 임무관련 물체, 상단 로켓, 폭발 파쇄, 충돌, 고체모터 슬래그·Al2O3, NaK, 페인트·MLI, 이상(anomalous) 사건, NASA 표준 파쇄 모델 |
| 5 | 주요 파쇄·충돌 사건 | 펑윈-1C(2007), 이리듐33-코스모스2251(2009), 코스모스1408(2021), USA-193(2008), 미션 샥티(2019), 인텔샛33e(2024), 장정 상단 파쇄 등 사례 분석 |
| 6 | 우주 감시·추적·목록화 | 레이더·광학·레이저 거리측정, 미 우주감시망·Space Fence, ESA SST·EU SST, 러시아·중국·일본, 상업 SSA, TLE/카탈로그, 한국의 우주감시(KASI OWL-Net 등) |
| 7 | 환경 모델링과 위험 평가 | ORDEM·MASTER, 진화 모델(LEGEND·DELTA 등), 케슬러 증후군·임계밀도, 충돌확률 계산, 환경 지수, 미래 전망 시나리오 |
| 8 | 우주선 보호와 충돌 회피 | 초고속충돌 물리, 휘플 실드·스터프드 실드, 탄도한계식, ISS 회피기동, LDEF·허블·셔틀 손상, 컨정션 평가(CA)·Pc, 자동 회피 |
| 9 | 재진입과 지상·항공 위험 | 대기 재진입 물리, 통제/비통제 재진입, 1:10,000 기준, Skylab·코스모스954·창정5B 등 사례, 디자인 포 디마이즈, 해양 투하(포인트 니모), 대기 오염(알루미나) |
| 10 | 경감 가이드라인과 국제 법·규범 | 우주조약·책임협약·등록협약, IADC 가이드라인, UN COPUOS 경감 가이드라인(2007)·LTS 가이드라인(2019), ISO 24113, 25년→5년 규칙(FCC 2022), ESA 제로 데브리 정책·헌장, 국내법, 준수율 |
| 11 | 능동 제거와 궤도상 서비싱 | ADR 필요성(연 5~10개), 포획 기술(그물·작살·로봇팔·자석), RemoveDEBRIS, ELSA-d, ADRAS-J, ClearSpace-1, 레이저·이온빔·드래그세일, MEV, 경제성 |
| 12 | 메가 컨스텔레이션·우주교통관리와 한국의 과제 | Starlink·OneWeb·Kuiper·중국 컨스텔레이션, 천문 관측 영향, 우주교통관리(STM), 지속가능성 지표·경제학, 한국의 위성·발사체 현황과 대응(KASA, 우주위험대비 기본계획), 미래 전망 |
