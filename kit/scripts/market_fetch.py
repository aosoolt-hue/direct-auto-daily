#!/usr/bin/env python3
"""주요 시장 지표 자동 수집 — GitHub 자동 실행 '시장 지표 수집'(.github/workflows/market.yml)이 평일 아침에 부른다.

market.py urls 가 만든 주소(ECOS 시험용 키 sample·FRED CSV)를 직접 읽어 work/market-in.json 을 만들고
market.py merge 로 검사해 data/market.json 에 합친다. 검사 규칙(값 범위·하루 변동 한도·기존 값과 다르면 덮어쓰지 않음)은
market.py 가 그대로 적용한다.

사용법 (사이트 저장소 폴더 안에서)
  python3 kit/scripts/market_fetch.py [--days 14]
종료 코드: 0 = 정상, 1 = 일부 지표를 읽지 못했거나 merge 에서 문제가 나옴(나머지 지표는 반영됨)
"""
import csv
import io
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "data").is_dir())
MARKET_PY = ROOT / "kit" / "scripts" / "market.py"
UA = {"User-Agent": "Mozilla/5.0 (compatible; team-daily-market/1.0)", "Accept": "*/*"}


def get(url: str) -> str:
    last = None
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read().decode("utf-8")
        except Exception as e:  # 네트워크 일시 오류는 네 번까지 시도(FRED는 응답이 느릴 때가 있음)
            last = e
            time.sleep(10 * (i + 1))
    raise RuntimeError(f"읽기 실패: {last}")


def ecos_rows(text: str) -> list:
    d = json.loads(text)
    if "StatisticSearch" not in d:
        msg = (d.get("RESULT") or {}).get("MESSAGE", "")
        if "데이터가 없습니다" in msg or (d.get("RESULT") or {}).get("CODE") == "INFO-200":
            return []  # 그 기간에 값이 없음(휴장·아직 미발표)
        raise RuntimeError(f"ECOS 응답 이상: {text[:200]}")
    body = d["StatisticSearch"]
    rows = body.get("row") or []
    if int(body.get("list_total_count", len(rows))) != len(rows):
        raise RuntimeError("ECOS 줄 수가 list_total_count와 다름")
    out = []
    for r in rows:
        t, v = str(r["TIME"]), str(r["DATA_VALUE"]).strip()
        if not v:
            continue
        day = f"{t[:4]}-{t[4:6]}-{t[6:8]}" if len(t) == 8 else f"{t[:4]}-{t[4:6]}-01"
        out.append([day, float(v)])
    return out


def fred_rows(text: str) -> list:
    out = []
    rd = csv.reader(io.StringIO(text))
    next(rd, None)  # 머리줄
    for row in rd:
        if len(row) < 2 or row[1].strip() in ("", "."):
            continue  # '.' = 휴장
        out.append([row[0].strip(), float(row[1])])
    return out


def main() -> int:
    days = "14"
    if "--days" in sys.argv:
        days = sys.argv[sys.argv.index("--days") + 1]
    lines = subprocess.run([sys.executable, str(MARKET_PY), "urls", "--days", days],
                           cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    got, failed = {}, []
    for ln in lines:
        ln = ln.strip()
        if not ln.startswith("{"):
            continue
        u = json.loads(ln)
        try:
            text = get(u["url"])
            rows = fred_rows(text) if "fred.stlouisfed.org" in u["url"] else ecos_rows(text)
            got.setdefault(u["id"], []).extend(rows)
        except Exception as e:
            failed.append(u["id"])
            print(f"문제: {u['id']} {e}")
    for k in failed:
        got.pop(k, None)  # 한 주소라도 실패한 지표는 이번에 합치지 않음(다음 실행에서 2주치를 다시 읽음)
    for k in got:
        got[k] = sorted({d: v for d, v in got[k]}.items())
    work = ROOT / "work"
    work.mkdir(exist_ok=True)
    (work / "market-in.json").write_text(json.dumps(got, ensure_ascii=False), encoding="utf-8")
    print(f"읽음: {', '.join(f'{k} {len(v)}건' for k, v in got.items()) or '없음'}")
    code = subprocess.run([sys.executable, str(MARKET_PY), "merge", "work/market-in.json"], cwd=ROOT).returncode
    return 1 if failed or code else 0


if __name__ == "__main__":
    sys.exit(main())
