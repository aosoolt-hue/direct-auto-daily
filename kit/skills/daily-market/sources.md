# 지표 원천 목록 (indicators.json에 그대로 복사)

상태: 운영 = 기본 6종(시험에서 값 확인) / 확인 = 2026-12-08 원천 응답·항목명 확인, 템플릿 data/market.json에 약 1년치 포함(설치 때 빈 날짜만 읽음)
원천 종류: ecos(한국은행 Open API, 시험용 키 sample) · fred(미국 연준 FRED CSV). Claude가 아침 발행 때 직접 읽는다. derived(두 지표의 차이 계산)도 쓸 수 있다.
Yahoo Finance·네이버 금융은 Claude의 자동 읽기를 막고, 금융투자협회는 해외 서버 접속을 막아 쓰지 않는다.

## 1. 기본 6종 (템플릿 indicators.json과 같음)
```json
{"id": "kr3y", "label": "국고채 3년", "group": "금리", "unit": "%", "decimals": 3, "change": "bp", "source": "한국은행 경제통계시스템(ECOS)", "fetch": {"type": "ecos", "table": "817Y002", "item": "010200000", "cycle": "D"}, "lo": 0.1, "hi": 15, "jump": 0.5}
{"id": "cd91", "label": "CD 91일", "group": "금리", "unit": "%", "decimals": 2, "change": "bp", "source": "한국은행 경제통계시스템(ECOS)", "fetch": {"type": "ecos", "table": "817Y002", "item": "010502000", "cycle": "D"}, "lo": 0.1, "hi": 15, "jump": 0.5}
{"id": "usdkrw", "label": "원/달러 환율", "group": "환율", "unit": "원", "decimals": 1, "change": "abs", "source": "한국은행 경제통계시스템(ECOS)", "fetch": {"type": "ecos", "table": "731Y001", "item": "0000001", "cycle": "D"}, "lo": 500, "hi": 3000, "jump_pct": 5}
{"id": "kospi", "label": "KOSPI", "group": "주가", "unit": "", "decimals": 2, "change": "pct", "source": "한국은행 경제통계시스템(ECOS)", "fetch": {"type": "ecos", "table": "802Y001", "item": "0001000", "cycle": "D"}, "lo": 100, "hi": 100000, "jump_pct": 20}
{"id": "kosdaq", "label": "KOSDAQ", "group": "주가", "unit": "", "decimals": 2, "change": "pct", "source": "한국은행 경제통계시스템(ECOS)", "fetch": {"type": "ecos", "table": "802Y001", "item": "0089000", "cycle": "D"}, "lo": 50, "hi": 100000, "jump_pct": 20}
{"id": "nasdaq", "label": "NASDAQ", "group": "주가", "unit": "", "decimals": 2, "change": "pct", "source": "FRED(NASDAQCOM)", "fetch": {"type": "fred", "series": "NASDAQCOM"}, "lo": 1000, "hi": 1000000, "jump_pct": 15}
```

## 2. 추가 후보
```json
{"id": "kr10y", "label": "국고채 10년", "group": "금리", "unit": "%", "decimals": 3, "change": "bp", "source": "한국은행 경제통계시스템(ECOS)", "fetch": {"type": "ecos", "table": "817Y002", "item": "010210000", "cycle": "D"}, "lo": 0.1, "hi": 15, "jump": 0.5}
{"id": "aa3y", "label": "회사채 3년(AA-)", "group": "금리", "unit": "%", "decimals": 3, "change": "bp", "source": "한국은행 경제통계시스템(ECOS)", "fetch": {"type": "ecos", "table": "817Y002", "item": "010300000", "cycle": "D"}, "lo": 0.1, "hi": 15, "jump": 0.5}
{"id": "base", "label": "한국은행 기준금리", "group": "금리", "unit": "%", "decimals": 2, "change": "bp", "source": "한국은행 경제통계시스템(ECOS)", "fetch": {"type": "ecos", "table": "722Y001", "item": "0101000", "cycle": "D", "calendar": true}, "lo": 0, "hi": 15, "jump": 1}
{"id": "jpykrw", "label": "원/100엔 환율", "group": "환율", "unit": "원", "decimals": 2, "change": "abs", "source": "한국은행 경제통계시스템(ECOS)", "fetch": {"type": "ecos", "table": "731Y001", "item": "0000002", "cycle": "D"}, "lo": 300, "hi": 3000, "jump_pct": 5}
{"id": "eurkrw", "label": "원/유로 환율", "group": "환율", "unit": "원", "decimals": 2, "change": "abs", "source": "한국은행 경제통계시스템(ECOS)", "fetch": {"type": "ecos", "table": "731Y001", "item": "0000003", "cycle": "D"}, "lo": 500, "hi": 4000, "jump_pct": 5}
{"id": "cpi", "label": "소비자물가지수", "group": "물가", "unit": "", "decimals": 2, "change": "pct", "source": "한국은행 경제통계시스템(ECOS)", "note": "월 기준(2020=100)", "fetch": {"type": "ecos", "table": "901Y009", "item": "0", "cycle": "M"}, "lo": 50, "hi": 300, "jump_pct": 5}
{"id": "wti", "label": "WTI 유가", "group": "원자재", "unit": "달러", "decimals": 2, "change": "pct", "source": "FRED(DCOILWTICO)", "note": "미국 에너지정보청 현물가, 며칠 늦게 갱신", "fetch": {"type": "fred", "series": "DCOILWTICO"}, "lo": 0, "hi": 500, "jump_pct": 30}
{"id": "sp500", "label": "S&P 500", "group": "주가", "unit": "", "decimals": 2, "change": "pct", "source": "FRED(SP500)", "fetch": {"type": "fred", "series": "SP500"}, "lo": 500, "hi": 100000, "jump_pct": 15}
{"id": "us10y", "label": "미국 국채 10년", "group": "금리", "unit": "%", "decimals": 2, "change": "bp", "source": "FRED(DGS10)", "fetch": {"type": "fred", "series": "DGS10"}, "lo": 0, "hi": 20, "jump": 0.5}
```
FRED 후보를 넣을 때는 indicators.json `sources`에 해당 줄도 넣는다: `{"FRED(DCOILWTICO)": "https://fred.stlouisfed.org/series/DCOILWTICO", "FRED(SP500)": "https://fred.stlouisfed.org/series/SP500", "FRED(DGS10)": "https://fred.stlouisfed.org/series/DGS10"}`

| id | 지표 | 원천 | 상태 |
|---|---|---|---|
| kr3y·cd91·usdkrw·kospi·kosdaq | 기본 | ECOS | 운영 |
| nasdaq | 기본 | FRED NASDAQCOM | 운영 |
| kr10y | 국고채 10년 | ECOS 817Y002 / 010210000 | 확인 |
| aa3y | 회사채 3년(AA-) | ECOS 817Y002 / 010300000 | 확인 |
| base | 한국은행 기준금리 | ECOS 722Y001 / 0101000 | 확인 |
| jpykrw | 원/100엔 환율 | ECOS 731Y001 / 0000002 | 확인 |
| eurkrw | 원/유로 환율 | ECOS 731Y001 / 0000003 | 확인 |
| cpi | 소비자물가지수 | ECOS 901Y009 / 0 (월간 M) | 확인 |
| wti | WTI 유가 | FRED DCOILWTICO | 확인 |
| sp500 | S&P 500 | FRED SP500 | 확인 |
| us10y | 미국 국채 10년 | FRED DGS10 | 확인 |

- 금융투자협회 원천(여전채 금리·하나캐피탈 발행금리 등)은 Claude가 자동으로 읽을 수 없어 넣지 않는다.
- 금 가격·필라델피아 반도체지수처럼 자동으로 읽을 원천이 없는 지표는 넣지 않는다.
- 월간 지표(cpi)는 사이트 추이가 월 단위로 표시된다. 한 달 늦게 나오므로 `status`의 '오래됨'은 70일이 지나야 뜬다.
- WTI(DCOILWTICO)는 원천이 며칠 늦게 갱신되어 '오래됨'이 뜰 수 있다. 발행은 계속하고 보고에만 적는다.
- **템플릿 샘플 갱신**(배포 전 권장): 2절 후보 9종도 기본 6종과 함께 템플릿 data/market.json에 넣어 둔다. 교육생이 후보를 골라도 1년치를 새로 읽지 않는다.
- 기준금리(base)처럼 주말·공휴일에도 값이 있는 ECOS 일간 지표는 fetch에 `"calendar": true`를 넣는다(10일씩 나눠 읽음). 새 ECOS 일간 지표를 넣을 때 4절 대조에서 주말 날짜가 나오면 이 표시를 넣는다.

## 3. 추천표 (3단계 카드 4에서 '추가 후보 2~4개 + 빼도 되는 지표'를 고를 때)
### 팀별
업무 유형은 daily-design `presets/조직.md`에서 본부·팀으로 찾는다.

| 업무 유형(해당 팀) | 추가 추천 | 빼도 되는 지표 | 이유 |
|---|---|---|---|
| 기획(기획팀) | base, cpi, sp500 | kosdaq | 거시 환경(통화정책·물가·해외 증시) 점검 |
| 자금재무(자금팀) | aa3y, kr10y, base | nasdaq, kosdaq | 조달 금리 비교(회사채 AA- 신용스프레드), 장기 금리·통화정책 |
| 사업마케팅(마케팅전략팀) | sp500, cpi | cd91 | 소비·글로벌 시장 분위기 |
| 개인금융영업(서울소비자금융·플랫폼영업팀) | base, cpi | nasdaq, kosdaq | 금리·물가가 대출 수요와 상환 능력에 주는 영향 |
| 자동차금융영업(다이렉트오토팀·강남지점·경기중고차지점) | wti, base, cpi | nasdaq, kosdaq | 유가·금리·물가가 차량 수요와 고객 금리에 주는 영향 |
| 렌탈(카렌탈지점·카렌탈운영팀) | wti, base | nasdaq, kosdaq | 유가·금리가 렌탈료와 차량 조달 비용에 주는 영향 |
| 헬스케어금융(헬스케어팀) | base | nasdaq, kosdaq | 금리가 병·의원 금융 수요에 주는 영향 |
| 리스크(신용리스크관리팀) | aa3y, kr10y, us10y | nasdaq | 신용스프레드·금리 변동 위험 |
| 심사(기업심사팀) | aa3y, base | nasdaq, kosdaq | 기업 조달 여건·신용 위험 |
| 감사준법(감사팀·준법지원팀) | — | nasdaq, kosdaq, cd91 | 업무와 직접 관련이 적어 3종(kr3y·usdkrw·kospi)만 남겨도 됨 |
| 인사(인사팀) | — | nasdaq, kosdaq, cd91 | 위와 같음 |
| IT인프라(인프라운영팀) | sp500 | cd91, kr3y | 기술 업종 흐름(NASDAQ과 함께) |
| 정보보호(정보보호팀) | — | cd91, kosdaq | 기술 업종 흐름은 NASDAQ로 충분 |

### 관심 주제별 ('요즘 고민'이나 '받고 싶은 시사점'에 이 말이 있으면)
| 주제 | 추천 |
|---|---|
| 조달·회사채·신용스프레드 | aa3y, kr10y |
| 기준금리·통화정책·연준 | base, us10y |
| 자동차금융·차량 수요·유가 | wti |
| 물가·소비·연체 | cpi |
| 해외·글로벌·수출입 | sp500, jpykrw, eurkrw |
| 금융시장 불안·안전자산 | us10y, kr10y |
| AI·반도체·기술주 | nasdaq, sp500 |
