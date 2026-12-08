---
name: daily-schedule
description: 팀 데일리를 매일 자동으로 발행하는 Claude 예약 작업(평일, 받는 시각 50분 전 「뉴스레터 이름 발행」)을 만들거나 받는 시각·내용을 바꿀 때 쓴다.
---

# 매일 자동화 (예약 작업 1개)

예약 작업 도구(create_trigger)로 만든다. 예약 작업은 교육생 개인 계정 소속이며, 실행마다 새 세션에서 시작하므로 프롬프트에 필요한 정보를 모두 넣는다.
Claude 예약 작업은 **발행 하나**뿐이다. 이 안에서 지표 읽기·기사 작성·발행을 모두 한다. 받는 시각(send_at)의 텔레그램 게시는 사이트 저장소의 GitHub 자동 실행이 한다(게시 실패는 GitHub가 메일로 알림).

## 공통 설정
- 커넥터: 붙이지 않는다(Gmail 불필요). 저장소는 실행 때 add_repo로 붙인다.
- 알림: 휴대폰 푸시 켬
- 시각: newsletter.yaml `schedule.publish_at`(받는 시각 50분 전)으로 `CRON_TZ=Asia/Seoul <분> <시> * * 1-5`. 기본 07:10 → `CRON_TZ=Asia/Seoul 10 7 * * 1-5`

## 「<name> 발행」 프롬프트
```
「<name>」 오늘 호를 작성해 사이트에 올려라. 사용자가 평일 아침 자동 발행을 요청했다.
저장소: <github_repo> (공개). 아래 순서대로 한다.
1. add_repo(owner "<아이디>", repo "<id>", access "push")로 저장소를 붙이고 안내대로 clone 한다.
2. hana-daily-kit 플러그인의 daily-run 스킬이 있으면 그것을, 없으면 clone한 폴더의 kit/skills/daily-run/SKILL.md 를 읽고 1~9단계를 처음부터 끝까지 그대로 따른다.
3. 무인 실행 규칙을 지킨다: 거절된 단계는 건너뛰고 기록, 검사 우회 금지, 이 저장소 외에는 쓰지 않기, 메일 보내지 않기.
4. 마무리 보고(한국어 5줄): 발행 여부·호수, 섹션별 기사 수, 푸시·Pages 반영 결과, 실패 사유.
```

## 확인
- 만든 뒤 다음 실행 시각(다음 평일 publish_at)을 보여 준다.
- 설치 당일에는 '지금 실행'을 하지 않는다. 오늘 호가 이미 있으면 중복 방지 규칙(daily-run 2단계)으로 바로 끝난다.
- 결과의 승인 설정(derived_state.permission_mode)을 확인한다. 'auto'가 아니면 아무도 없는 아침에 멈추므로, 교육생에게 알리고 작업 설정에서 **자동 승인**으로 바꾸는 방법(조직이 허용한 경우)을 안내한다.

## 바꾸기
- 받는 시각 변경 ("9시에 받고 싶어"): daily-design 3절 표대로 newsletter.yaml `send_at`·`publish_at`·`collection_window`·`frequency_label`·`description`을 고쳐
  `build.py --meta` → `publish.py --message "받는 시각 변경" newsletter.yaml data/meta.json`으로 올리고, update_trigger로 cron을 publish_at에 맞춘다.
  publish_at은 받는 시각보다 40분 이상 앞서게 한다(받는 시각 2시간이 지나 발행되면 그날은 텔레그램에 게시하지 않음).
- 잠시 멈추기: update_trigger로 enabled=false. 다시 켜면 다음 평일부터.
