---
name: daily-market
description: 팀 데일리 사이트의 주요 시장 지표를 정하고 모을 때 쓴다 — 기본 6종을 보여 주고 팀·관심 주제에 맞는 지표를 추천해 추가·삭제하며, 설치 때 템플릿의 약 1년치 지표(원천 ECOS·FRED 값)를 이어 쓰고 빈 날짜만 Claude가 원천에서 직접 읽어 채운다. "○○ 지표 추가해 줘", "○○은 빼 줘", "우리 팀에 맞는 지표 추천해 줘".
---

# 주요 시장 지표 — 기본값·추천·추가·삭제·수집

값은 **Claude가 공식 공개 원천을 직접 읽어** 모은다. 별도 API 키·자동 실행·PC가 필요 없다.
- 매일: 예약 발행(daily-run 2-1절)이 최근 2주치를 다시 읽어 합친다.
- 설치 때: 아래 5절대로 템플릿의 약 1년치를 이어 쓰고 빈 날짜만 읽는다.
- `kit/scripts/market.py`는 네트워크를 쓰지 않는다. 읽을 주소를 만들고(`urls`), 읽은 값을 검사해 data/market.json에 합치고(`merge`), 현황을 보여 준다(`status`).

## 1. 기본 6종 (템플릿 indicators.json에 이미 들어 있음)
| 칸 | id | 지표 | 원천 |
|---|---|---|---|
| 금리 | kr3y | 국고채 3년 | 한국은행 ECOS |
| 금리 | cd91 | CD 91일 | 한국은행 ECOS |
| 환율 | usdkrw | 원/달러 환율 | 한국은행 ECOS |
| 주가 | kospi | KOSPI | 한국은행 ECOS |
| 주가 | kosdaq | KOSDAQ | 한국은행 ECOS |
| 주가 | nasdaq | NASDAQ | 미국 연준 FRED(NASDAQCOM) |
- 기본 6종과 2절 추가 후보 9종(sources.md)은 원천을 확인했고, 템플릿 data/market.json에 약 1년치가 들어 있다. 설치 때는 adopt의 대조(지표마다 1개 날짜)만 한다.
- 금융투자협회 원천(여전채 AA-·여전채 스프레드·하나캐피탈 발행금리)은 해외 서버 접속을 막아 Claude가 자동으로 읽을 수 없어 넣지 않는다.
- Yahoo Finance·네이버 금융은 Claude의 자동 읽기를 막아 쓰지 않는다.

## 2. 추천 → 고르기 (3단계 카드 4)
1. 기본 6종을 표로 보여 준다.
2. 팀(프리셋)과 '요즘 고민'·'받고 싶은 시사점'에 맞춰 **추가 후보 2~4개와 빼도 되는 지표**를 `sources.md` 3절 추천표에서 골라 한 줄씩 이유와 함께 제안한다. 예: "자동차금융 수요를 보신다면 WTI 유가를 추가하고, NASDAQ은 빼도 됩니다."
3. AskUserQuestion이 있으면 추가할 것(여러 개 선택)·뺄 것(여러 개 선택)을 선택지로 묻는다. 표에 없는 지표를 말하면 3절로 원천을 찾는다.
4. 화면 칸 배치: group `금리`는 왼쪽 칸, 나머지(`환율`·`주가`·`원자재`·`물가` 등)는 오른쪽 칸. 목록 순서 = 화면 순서. 전체 12개 이내.

## 3. 새 지표 원천 찾기
1. `sources.md` 2절(추가 후보)에 있으면 그 줄을 쓴다(상태 '확인' — 4절 대조 없이 adopt 대조로 충분). 2절에 없는 지표만 2·3번으로 원천을 찾고 4절 대조를 한다.
2. 없으면 한국은행 ECOS 통계(통계표·항목 코드) 또는 FRED 시리즈 기호를 찾는다. ECOS 항목 코드는 `https://ecos.bok.or.kr/api/StatisticItemList/sample/json/kr/1/10/<통계표>`로 확인한다.
3. ECOS·FRED에 없는 지표는 넣지 않고 "자동으로 읽을 원천이 없어 지금은 넣을 수 없음"으로 알린다.

## 4. 값 대조 (sources.md 2절에 없는 지표를 새로 넣을 때만, 교육생과 함께)
`python3 kit/scripts/market.py urls`가 보여 주는 그 지표의 주소를 WebFetch로 읽어 최근 값·기준일을 보여 주고, ECOS 웹 화면이나 FRED 시리즈 화면의 값과 같은지 "맞나요?"라고 묻는다. 원천을 열지 못하면 넣지 않는다.

## 5. indicators.json 고치기 → 1년치 채우기
- 추가: `sources.md`의 JSON 한 줄을 `indicators` 배열의 알맞은 자리(같은 group끼리)에 넣는다. `sources`에 원천 이름·주소가 없으면 함께 넣는다.
  change: 금리 `bp`, 지수·가격 `pct`, 환율 `abs`. 월간 지표는 `note`에 "월 기준". 검사 한도(lo·hi·jump·jump_pct)는 sources.md 값을 따른다.
- 삭제: 그 항목 한 줄을 지운다. 다음 merge 때 market.json에서도 빠진다.
- **설치 때: 템플릿 샘플 이어 쓰기** (기본 6종은 템플릿 data/market.json에 원천 ECOS·FRED에서 모은 약 1년치가 이미 있다)
  1. **indicators.json에 추가·삭제를 먼저 마친 뒤** `python3 kit/scripts/market.py adopt` → 샘플 표시를 지우고, indicators.json에 없는 지표(고르지 않은 후보 포함)는 버리고, 1년 넘은 값은 자른다.
  2. 출력의 `verify` 줄(지표마다 1개)의 주소를 WebFetch로 읽어 값이 `expect`와 같은지 확인한다. 다르면 `python3 kit/scripts/market.py drop <id>`(그 지표만 1년치 새로 읽게 됨).
  3. `python3 kit/scripts/market.py urls --since-last` → 지표마다 **마지막 값 다음 날부터 오늘까지**(템플릿에 값이 없는 지표만 1년치) 주소가 나온다. 주소마다 WebFetch(한 번에 여러 개씩 불러도 된다). 프롬프트와 줄 수 확인은 daily-run 2-1절과 같다.
     설치가 템플릿 갱신 직후면 지표당 1번(약 1분), 한 달 뒤여도 지표당 3번 안팎이다(추천 후보 포함). 템플릿에 없는 지표만 지표당 약 27번(ECOS 일간)·38번(주말 포함 일간)·12번(FRED).
     WebFetch가 'RATE_LIMIT'(읽기 한도)로 실패하면 다른 지표 주소를 먼저 읽고 그 주소를 한 번 더 읽는다. 같은 원천은 한 번에 5개 안팎씩 나눠 읽는다(교육생 여럿이 동시에 읽으므로).
  4. 값을 `work/market-in.json`에 `{"<id>": [["YYYY-MM-DD", 값], ...]}`로 적고 `python3 kit/scripts/market.py merge work/market-in.json`.
  5. '문제:' 줄이 있으면 그 주소를 다시 읽어 고친다. `python3 kit/scripts/market.py status`로 지표별 일수(약 250일)와 **빠진 날짜**를 확인하고, 빠진 날짜가 있으면 그 구간 주소를 다시 읽어 합친다. 다른 지표 값으로 빈칸을 채우지 않는다.
  6. WebFetch가 승인을 요청하면 교육생에게 "한국은행·미국 연준 자료를 읽으려면 승인이 필요해요. 허용해 주세요"라고 부탁한다. 답이 없어 건너뛴 지표가 있으면 마지막 정리에 적는다.
- **설치 뒤 지표를 추가했을 때**: indicators.json에 넣고 `urls --since-last --ids <id>`(1년치) → WebFetch → merge. 주소는 market.py가 만든 것을 그대로 쓴다(기간을 임의로 바꾸지 않는다). 기준금리처럼 주말에도 값이 있는 지표는 10일씩 나눠 준다(fetch `"calendar": true`).
- `merge --fresh`(기존 값을 모두 버리고 새로 만들기)는 값이 크게 꼬였을 때만 쓴다.
- 올리기: `python3 kit/scripts/publish.py --message "지표 변경" indicators.json data/market.json`
- 확인 기준: 사이트 '주요 시장 지표'에 고른 지표와 1년 추이가 보임.
