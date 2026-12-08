---
name: daily-domain
description: 팀 데일리 사이트를 github.io 대신 고유 주소(예 financedaily.site, news.우리도메인)로 열리게 할 때 쓴다 — GitHub Pages Custom domain 설정, DNS 레코드, HTTPS, 텔레그램 버튼·채널 설명 주소 맞추기. "우리 사이트 주소를 ○○로 바꿔 줘", "도메인 연결해 줘".
---

# 고유 주소 연결 (GitHub Pages Custom domain)

axdaily.site처럼 사이트를 자기 주소로 여는 기능. 도메인은 **유료**(도메인 등록업체에서 구입, 연 단위)이고 교육 필수 범위가 아니다. 구입·결제는 교육생이 직접 한다. 기존 `https://<아이디>.github.io/<id>/` 주소는 연결 뒤 새 주소로 자동 이동한다.

## 0. 먼저 정하기 (교육생에게 묻기)
- 쓸 주소: **하위 도메인**(예 `news.example.com`, 이미 회사·개인 도메인이 있을 때 권장) 또는 **루트 도메인**(예 `financedaily.site`, 새로 살 때).
- DNS를 바꿀 곳: 도메인을 산 업체(가비아·Cloudflare·Namecheap 등)의 DNS 관리 화면. 로그인은 [직접].
- 회사 도메인의 하위 도메인은 사내 담당 부서 승인을 받은 뒤에만 한다.

## 1. GitHub에 주소 등록 (화면 제어)
1. 저장소 **Settings → Pages → Custom domain**에 주소를 넣고 **Save**. (브랜치 배포라서 저장소에 `CNAME` 파일이 자동 커밋된다 → 작업 폴더에서 `git pull`)
2. DNS를 바꾸기 전에 이 단계를 먼저 한다(남이 같은 주소를 가로채는 것을 막는 순서).

## 2. DNS 레코드 (화면 제어, 로그인·저장은 [직접] 확인)
| 주소 종류 | 레코드 | 이름(호스트) | 값 |
|---|---|---|---|
| 하위 도메인 `news.example.com` | CNAME | `news` | `<아이디>.github.io` (저장소 이름 없이) |
| 루트 도메인 `example.com` | A (4개) | `@` | `185.199.108.153` `185.199.109.153` `185.199.110.153` `185.199.111.153` |
| 루트 도메인을 쓸 때 함께 | CNAME | `www` | `<아이디>.github.io` |
- 같은 이름에 다른 A·CNAME 레코드(업체 기본 '주차' 레코드 등)가 있으면 지운다. 남아 있으면 HTTPS 인증서가 안 나온다.
- 반영은 몇 분~수 시간. Settings › Pages에 'DNS check successful'이 뜨면 다음으로.

## 3. HTTPS
- 인증서가 나오면 Settings › Pages의 **Enforce HTTPS**를 켠다. 체크 칸이 회색이면 아직 발급 중이다(보통 1시간 안, 최대 24시간). 교육 중에는 기다리지 말고 다음 단계로 간다.

## 4. 주소 맞추기 (Claude가 한다)
1. newsletter.yaml `site_url` = `https://<새 주소>` (끝 `/` 없이) → `python3 kit/scripts/build.py --meta` → `python3 kit/scripts/publish.py --message "고유 주소" newsletter.yaml data/meta.json`
2. 텔레그램 게시글의 「오늘 호 보기」 버튼은 site_url을 그대로 쓰므로 따로 할 일이 없다(다음 게시부터 새 주소).
3. 텔레그램 채널 설명의 사이트 주소를 새 주소로 바꾼다(텔레그램 웹 › 채널 › Edit › Description, 화면 제어).
4. 팀원 안내 문구의 사이트 주소를 바꾼다. github.io 주소도 새 주소로 자동 이동하므로 예전 안내는 그대로 써도 열린다.
확인 기준: `https://<새 주소>`에 오늘 호가 보이고, 다음 게시글 버튼이 새 주소로 열림.
- 검색 제외: index.html 머리의 `<meta name="robots" content="noindex, nofollow">`는 그대로 둔다. robots.txt로 막지 않는다(막으면 검색 엔진이 noindex 표시를 읽지 못해 이미 수집된 주소가 남을 수 있음).

## 되돌리기
Settings › Pages › Custom domain **Remove** → `site_url`을 github.io 주소로 되돌린다(1·4절 반대로). DNS 레코드는 지워도 되고 남겨도 된다.
