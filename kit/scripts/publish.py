#!/usr/bin/env python3
"""사이트에 올리기 — 파일을 커밋해 main에 푸시하고, GitHub Pages 반영이 끝났는지 확인한다.

사용법 (사이트 저장소 폴더 안에서)
  python3 kit/scripts/publish.py --message "2026-12-02 제3호" data/issues/2026-12-02.json data/index.json data/meta.json
  python3 kit/scripts/publish.py --message "편집 지침 변경" editorial.md
  python3 kit/scripts/publish.py --check            마지막 커밋의 Pages 반영만 확인

올릴 수 있는 경로: data/*.json, data/issues/*.json, indicators.json, newsletter.yaml, editorial.md, index.html, CNAME(고유 주소)
- 자료 파일을 먼저, 발행 목록(data/index.json)을 함께 한 커밋으로 올린다.
- 푸시가 앞선 커밋(예: 텔레그램 발송 기록) 때문에 거절되면 rebase 후 다시 푸시(최대 3번).
- 푸시 뒤 'pages build and deployment' 실행을 최대 6분 기다려 결과를 알린다.
종료 코드: 0 반영 완료(또는 바뀐 것 없음), 1 푸시 실패, 2 푸시는 됐으나 Pages 반영 실패·확인 불가
"""
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ALLOWED = re.compile(r"^(data/[\w.\-/]+\.json|indicators\.json|newsletter\.yaml|editorial\.md|index\.html|CNAME)$")


def git(*args, check=True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)} 실패: {(r.stderr or r.stdout).strip()[:300]}")
    return r


def repo_slug() -> str:
    url = git("remote", "get-url", "origin").stdout.strip()
    m = re.search(r"github\.com[/:]([\w.-]+/[\w.-]+?)(?:\.git)?$", url)
    if not m:
        raise RuntimeError(f"origin이 GitHub 저장소가 아닙니다: {url}")
    return m.group(1)


def push() -> None:
    last = ""
    for _ in range(3):
        r = git("-c", "push.negotiate=true", "push", "origin", "HEAD:main", check=False)
        if r.returncode == 0:
            return
        last = (r.stderr or r.stdout).strip()
        if re.search(r"rejected|non-fast-forward|fetch first", last):
            git("pull", "--rebase", "-q", "origin", "main")
            continue
        break
    raise RuntimeError("푸시 실패: " + last[-400:])


def wait_pages(sha: str, minutes: int = 6) -> int:
    """이 커밋의 Pages 빌드, 또는 그 뒤에 시작된 더 새 빌드(예: 곧이어 커밋된 지표 갱신)가 성공하면 반영 완료.
    main은 한 줄로 쌓이므로(rebase 후 푸시) 더 새 빌드에는 이 커밋이 포함된다. 앞 빌드는 이때 '취소'로 끝난다."""
    url = f"https://api.github.com/repos/{repo_slug()}/actions/runs?branch=main&per_page=30"
    deadline = time.time() + minutes * 60
    seen = False
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"}), timeout=20) as r:
                runs = json.loads(r.read().decode("utf-8")).get("workflow_runs", [])
        except Exception as e:
            print(f"Pages 확인 불가(API): {e}")
            return 2
        pages = [x for x in runs if "pages" in (x.get("name") or "").lower()]
        mine = [x for x in pages if x.get("head_sha") == sha]
        if mine:
            seen = True
            start = min(x["created_at"] for x in mine)
            newest = max((x for x in pages if x["created_at"] >= start), key=lambda x: x["created_at"])
            if newest.get("status") == "completed":
                if newest.get("conclusion") == "success":
                    extra = "" if newest.get("head_sha") == sha else f", 뒤이은 커밋 {newest['head_sha'][:7]}과 함께"
                    print(f"Pages 반영 완료 ({sha[:7]}{extra})")
                    return 0
                if newest.get("conclusion") != "cancelled":
                    print(f"Pages 반영 실패: {newest.get('conclusion')} {newest.get('html_url')}")
                    return 2
        time.sleep(20)
    print("Pages 반영 확인 시간 초과" + ("" if seen else " — 실행 기록이 없음(Settings › Pages가 켜져 있는지 확인)"))
    return 2


def main() -> int:
    args = sys.argv[1:]
    if args == ["--check"]:
        return wait_pages(git("rev-parse", "HEAD").stdout.strip())
    msg = "Claude 발행"
    if "--message" in args:
        i = args.index("--message")
        msg = args[i + 1]
        del args[i:i + 2]
    if not args:
        print(__doc__)
        return 1
    for p in args:
        if not ALLOWED.match(p):
            print(f"올릴 수 없는 경로: {p}")
            return 1
        if not (ROOT / p).exists():
            print(f"파일이 없습니다: {p}")
            return 1
    try:
        git("add", "--", *args)
        if git("diff", "--cached", "--quiet", check=False).returncode == 0:
            print("바뀐 내용이 없어 올리지 않았습니다.")
            return 0
        git("-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m", msg)
        push()
    except RuntimeError as e:
        print(e)
        return 1
    sha = git("rev-parse", "HEAD").stdout.strip()
    print(f"푸시 완료 {sha[:7]} — {msg}")
    return wait_pages(sha)


if __name__ == "__main__":
    sys.exit(main())
