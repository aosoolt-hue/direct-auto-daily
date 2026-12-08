---
name: daily-telegram
description: 팀 데일리를 텔레그램 채널로 평일 받는 시각(기본 08:00)에 배포하도록 연결할 때 쓴다 — 텔레그램 웹에서 BotFather로 봇 만들기, 공개 채널 만들기, 봇을 채널 관리자로 추가, 봇 토큰을 GitHub 저장소 비밀값에 저장, 시험 게시까지 화면 제어로 진행.
---

# 텔레그램 채널 연결 (화면 제어, 약 10분)

발송은 사이트 저장소의 GitHub 자동 실행(`.github/workflows/telegram.yml` → `kit/scripts/telegram.py`)이 맡는다.
오늘 호가 올라오면 실행되어 평일 받는 시각(newsletter.yaml `schedule.send_at`)까지 기다렸다가 채널에 게시한다. Claude가 매일 할 일은 없다.

교육생이 직접 하는 것은 두 가지뿐이다: **[직접] 텔레그램 웹 로그인**, **[직접] 봇 토큰을 GitHub 비밀값에 붙여넣기**.
봇 토큰은 비밀번호와 같은 접속 키다. Claude는 토큰을 읽어 옮기거나 입력하지 않고, 대화에 적지도 않는다.

## 0. 이름 정하기
| 항목 | 규칙 | 예 (id `finance-daily`) |
|---|---|---|
| 봇 이름 | newsletter.yaml `name` | 자금팀 Daily Newsletter |
| 봇 아이디 | `hc_` + id(하이픈→밑줄) + `_bot` | `hc_finance_daily_bot` |
| 채널 이름 | newsletter.yaml `name` | 자금팀 Daily Newsletter |
| 채널 공개 주소 | `hc_` + id(하이픈→밑줄) | `hc_finance_daily` → t.me/hc_finance_daily |
| 채널 설명 | description + ` 전체 보기: ` + 사이트 주소(https:// 없이) | |
아이디·주소는 텔레그램 전체에서 하나뿐이어야 하고, **영문·숫자·밑줄 5~32자**(봇 아이디는 `bot`으로 끝남)만 된다. 같은 팀 교육생이 먼저 만들었으면 이미 쓰이고 있다.
이미 쓰이면 GitHub 아이디(소문자, 영문·숫자만)를 앞에서부터 잘라 붙이되 **32자를 넘지 않게** 자른다. 봇과 채널에 같은 꼬리를 쓴다.
| 단계 | 봇 아이디 | 채널 공개 주소 |
|---|---|---|
| 기본 | `hc_<id>_bot` | `hc_<id>` |
| 이미 쓰임 | `hc_<id>_<꼬리>_bot` — 꼬리 길이 = 32 − (`hc_<id>_bot` 길이 + 1), 최소 2자 | `hc_<id>_<꼬리>` |
| 그래도 쓰임 | 꼬리 끝 1자를 숫자 2·3…으로 바꿈 | 같게 |
예: id `credit-review-daily`, GitHub 아이디 `hongkildong77` → `hc_credit_review_daily_bot`(26자) 사용 중 → 꼬리 5자 `hongk` → `hc_credit_review_daily_hongk_bot`(32자), 채널 `hc_credit_review_daily_hongk`.
보내기 전에 길이를 센다(`python3 -c "print(len('…'))"`). 32자를 넘으면 BotFather가 거절한다.

## 1. 텔레그램 웹 열기 → [직접] 로그인
1. 내장 브라우저로 `https://web.telegram.org/a/`를 연다. **반드시 `/a/` 판**을 쓴다(`/k/` 판은 내장 브라우저에서 빈 화면).
2. 로그인 화면(QR 코드)이면 [직접] 부탁: "휴대폰 텔레그램 앱 › 설정 › 기기 › 데스크톱 기기 연결로 화면의 QR을 찍어 주세요. 끝나면 '다 했어요'라고 말해 주세요."
   텔레그램 계정이 없으면 휴대폰에 텔레그램을 설치하고 전화번호로 가입부터 한다(사전 준비물).
3. 처음 열면 대화 목록이 'Updating…'으로 수십 초 걸린다. 10초씩 기다리며 본다.

## 2. 봇 만들기 (BotFather)
1. 검색창에 `BotFather` → 결과에서 **파란 인증 표시가 있는 BotFather**(@BotFather, 사용자 수백만)만 연다. 비슷한 이름의 다른 계정은 열지 않는다.
2. **START** → 메시지 칸에 `/newbot` 입력·전송 → 봇 이름 → 봇 아이디(0절) 순서로 보낸다. 각 답장을 확인하고 다음을 보낸다.
3. "Done! Congratulations on your new bot" 답장이 오면 완료. 이 답장에 토큰이 있다. **Claude는 토큰을 읽거나 옮기지 않는다.**
   아이디가 이미 쓰이면("Sorry, this username is already taken") 0절 규칙대로 바꿔 다시 보낸다.

## 3. 공개 채널 만들기
1. 대화 목록으로 돌아가(주소를 `https://web.telegram.org/a/`로 다시 열면 빠르다) 오른쪽 아래 연필 버튼(**New Message**) → **New Channel**.
2. 'Add Members' 화면은 비워 두고 오른쪽 아래 화살표 → 채널 이름·설명 입력 → 화살표(만들기).
3. 채널 위쪽 이름을 눌러 **Channel Info** → 연필(**Edit**) → **Channel Type** → **Public Channel** → Link 칸에 공개 주소 입력 → 'Link is available.' 확인 → **Save**(체크 버튼).
확인: Channel Type 화면에 `@<공개 주소>`가 보임.

## 4. 봇을 채널 관리자로 추가 (권한 최소)
1. Edit 화면 → **Administrators** → 오른쪽 아래 추가 버튼 → 검색칸에 봇 아이디 → 결과의 봇(설명 'bot')을 누른다.
2. 권한은 **Post Messages**, **Edit Messages of Others** 두 개만 켜고 나머지는 모두 끈다 → 체크 버튼(저장).
확인: Administrators 목록에 봇이 'Promoted by …'로 보임.

## 5. [직접] 봇 토큰을 GitHub 비밀값에 저장
1. 새 탭으로 `https://github.com/<github_repo>/settings/secrets/actions/new`를 연다(로그인이 풀려 404가 나면 [직접] GitHub 로그인).
2. **Name** 칸에 `TELEGRAM_BOT_TOKEN`은 Claude가 입력해도 된다. **Secret** 칸과 저장은 교육생이 한다. 안내 문구:
   "보안상 봇 토큰은 제가 옮기지 않아요. 텔레그램 탭의 BotFather 대화에서 마지막 메시지의 `숫자:영문` 형태 긴 값을 복사해, 열어 둔 GitHub 화면 'Secret' 칸에 붙여넣고 'Add secret'을 눌러 주세요. 토큰은 저에게 보내지 마세요."
3. 끝나면 `Settings › Secrets and variables › Actions` 목록에 `TELEGRAM_BOT_TOKEN`이 보이는지만 확인한다(값은 볼 수 없다).

## 6. 사이트에 채널 연결 → 자동 점검
1. 작업 폴더에서 newsletter.yaml `telegram: <공개 주소>`(@·t.me 없이) → `python3 kit/scripts/build.py --meta` → `python3 kit/scripts/publish.py --message "텔레그램 채널 연결" newsletter.yaml data/meta.json`
2. newsletter.yaml이 올라가면 '텔레그램 발송' 자동 실행이 봇·채널을 점검한다(약 1분). 1분 뒤 `git -C <작업 폴더> pull -q` → `data/delivery/telegram.json`의 `check.ok`가 `true`인지 본다.
   - `false`면 `check.error` 문구대로 고친다(토큰 오타 → 5절 다시, 봇 권한 → 4절, 채널 주소 → newsletter.yaml).
   - 파일이 없으면 저장소 Actions 탭의 '텔레그램 발송' 실행 결과를 열어 '문제:' 줄을 읽는다.
   - **고친 뒤 점검 다시 돌리기**: 비밀값(토큰)이나 텔레그램 쪽(봇 권한·채널 공개)만 고친 경우에는 저장소에 올라가는 파일이 없어 자동 실행이 다시 돌지 않는다. 화면 제어로 `https://github.com/<github_repo>/actions/workflows/telegram.yml`을 열고 「Run workflow」 → mode `send` 그대로 → 초록 「Run workflow」를 누른다(로그인 화면이 나오면 [직접] GitHub 로그인). 약 1분 뒤 `git pull -q` 후 `check.ok`를 다시 본다. newsletter.yaml을 고친 경우에는 publish.py로 올리면 자동으로 다시 돈다.
3. 사이트 상단·구독 띠에 「텔레그램으로 받기」 버튼이 보인다(설정이 비어 있으면 숨겨진다).
4. 같은 자동 실행이 점검 뒤 **오늘 호를 채널에 바로 게시**한다(설치 첫 게시 규칙, 06:00~22:00). `telegram.json`의 `posts`에 오늘 날짜가 생기면 교육생에게 휴대폰 텔레그램을 확인해 달라고 한다. 오늘 호가 없으면(날을 넘겨 이어 하는 경우) daily-run으로 오늘 호를 먼저 올린다.
확인 기준: `check.ok = true`, `posts`에 오늘 날짜, 사이트에 텔레그램 버튼.

## 발송 규칙 (telegram.py)
- 오늘(KST) 정식 발행호(status final)가 있을 때만 보낸다.
- 평일: 받는 시각부터 2시간 안. 받는 시각 전에 발행되면 그 시각까지 기다렸다가 게시한다.
- **설치 첫날**(게시 기록 없음): 06:00~22:00이면 요일과 관계없이 바로 게시 → 교육 중 첫 호를 바로 확인할 수 있다.
- 같은 날 정정 발행이 올라오면 새 글을 올리지 않고 기존 글을 수정한다.
- 기록: `data/delivery/telegram.json`(점검 결과·날짜별 게시 번호). 실패하면 GitHub가 저장소 주인에게 메일을 보낸다.
- 게시글: 첫 줄 `[이름] 12.2.(수) 제N호`(굵게), 주요 소식 1~3줄, 「오늘 호 보기」 버튼(사이트 주소).

## 문제 해결
| 증상 | 확인 |
|---|---|
| 텔레그램 웹이 하얀 화면 | `/k/` 판을 열었는지 → `https://web.telegram.org/a/`로 |
| 메시지 입력칸이 막혀 글자가 안 들어감(BotFather 대화 등) | 브라우저 창이 숨겨진 상태에서 텔레그램을 열면 생긴다. 같은 주소로 새로고침(navigate)하면 풀린다. 계속되면 교육생에게 브라우저 창을 띄워 달라고 부탁한다 |
| 클릭이 반응하지 않음 | find/read_page의 ref로 누른다. 저장 버튼이 화면 아래로 잘려 있으면 `document.querySelector('button[aria-label="Save"]').click()` |
| 입력칸에 글자가 두 번 들어감 | 입력값을 `[...document.querySelectorAll('input,textarea')].map(e=>e.value)`로 읽어 확인하고, 틀리면 칸을 비우고 다시 입력 |
| check.error '봇 토큰이 맞지 않습니다' | 5절 비밀값을 다시 저장(같은 이름으로 Update) → 6절 '점검 다시 돌리기' |
| check.error '채널을 찾지 못했습니다' | 채널이 Public인지(고쳤으면 6절 '점검 다시 돌리기'), newsletter.yaml telegram 주소 철자(고쳐 publish.py로 올리면 다시 돎) |
| check.error '봇이 채널 관리자가 아니거나…' | 4절 관리자·권한 → 6절 '점검 다시 돌리기' |
| BotFather가 아이디를 거절('Sorry, this username is invalid' 등) | 32자 초과·`bot`으로 끝나지 않음·허용 안 되는 글자 → 0절 규칙으로 다시 |
| 받는 시각에 안 올라옴 | 사이트에 오늘 호가 있는지(data/index.json), Actions 탭 '텔레그램 발송' 실행 결과 |
| 토큰이 노출됨 | 「@BotFather」에서 `/revoke` → 새 토큰을 5절처럼 다시 저장 |
- 텔레그램 페이지는 가끔 PC 클립보드를 바꾼다. 교육생에게 토큰은 BotFather 메시지에서 직접 복사하라고 안내한다.
- 운영 중인 다른 뉴스레터(예: AX Daily)의 봇·채널은 열지도 고치지도 않는다.
