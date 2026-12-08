#!/usr/bin/env python3
"""주요 시장 지표 — Claude가 원천에서 직접 읽은 값을 검사해 data/market.json에 합친다.

값은 Claude가 매일 아침 발행 때(daily-run) 원천을 직접 읽어 모은다. 이 스크립트는 네트워크를 쓰지 않고,
① 읽을 주소를 만들고 ② 읽은 값을 검사해 합치고 ③ 현황을 보여 준다.

사용법 (사이트 저장소 폴더 안에서)
  python3 kit/scripts/market.py urls [--days 14]      읽을 주소 목록(id, 주소, 읽는 법). 1년치는 --days 370
  python3 kit/scripts/market.py urls --since-last [--ids a,b]   지표마다 마지막 값 다음 날부터 오늘까지(값이 없는 지표는 1년치)
  python3 kit/scripts/market.py adopt                 설치 때: 템플릿 샘플(원천 ECOS·FRED 값)을 이어 쓰기로 바꾸고, 대조할 주소를 보여 줌
  python3 kit/scripts/market.py drop <id>            그 지표의 값을 지움(대조가 틀렸을 때 → urls --since-last --ids <id>로 1년치 새로 읽기)
  python3 kit/scripts/market.py merge work/market-in.json   읽은 값을 검사해 data/market.json에 합침
  python3 kit/scripts/market.py merge work/market-in.json --fresh   기존 값(템플릿 샘플)을 버리고 새로 만듦(설치 때 1년치)
  python3 kit/scripts/market.py status                지표별 최근 값·일수·오래된 지표 표시

indicators.json = {indicators:[{id,label,group,unit,decimals,change,source,note?,fetch,lo?,hi?,jump?,jump_pct?}], sources:{원천이름: 주소}}
  fetch.type = 'ecos'  : {table, item, cycle:'D'|'M'}  한국은행 ECOS Open API(시험용 키 sample, 한 번에 10건) → WebFetch
  fetch.type = 'fred'  : {series}                      미국 연준 FRED 그래프 CSV (예 NASDAQCOM) → WebFetch
  fetch.type = 'derived': {a, b, scale}               두 지표의 차이를 계산(예 신용스프레드 = (회사채 − 국고채) × 100bp). 읽지 않음

work/market-in.json 형식
  {"kr3y": [["2026-12-01", 3.693], ...], ...}                 일반 지표: 날짜·값 목록(기존 값과 합침)
  {"hana3y": {"series": [...], "kind": "event", "names": [...], "amounts": [...], "mp_sp": [...]}}   통째 교체
  {"_hana": {...}}                                            '하나캐피탈 최근 발행' 칸 자료(통째 교체)
검사: 숫자, 값 범위(lo~hi), 하루 변동 한도(jump: 값 차이, jump_pct: %), 이미 있는 날짜의 값이 다르면 문제(덮어쓰지 않음).
문제가 있는 지표는 이전 값을 그대로 두고, 나머지는 합친다. 문제가 하나라도 있으면 종료 코드 1.
"""
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "data").is_dir())
KST = timezone(timedelta(hours=9))
KEEP_DAYS = 370
MARKET = ROOT / "data" / "market.json"
EVENT_KEYS = ("kind", "names", "amounts", "mp_sp")


def today() -> str:
    return datetime.now(KST).date().isoformat()


def shift(iso: str, n: int) -> str:
    return (date.fromisoformat(iso) + timedelta(days=n)).isoformat()


def load_cfg() -> dict:
    return json.loads((ROOT / "indicators.json").read_text(encoding="utf-8"))


def load_market() -> dict:
    if MARKET.exists():
        return json.loads(MARKET.read_text(encoding="utf-8"))
    return {"schema": "ax-market/1", "indicators": []}


# ── 1. 주소 ─────────────────────────────────────────────────

def weekend_series() -> set:
    """이미 모은 값에 토·일 날짜가 있는 지표 = 주말에도 값이 있는 지표(calendar 표시가 빠진 예전 저장소도 알아봄)"""
    out = set()
    for i in load_market().get("indicators", []):
        if any(date.fromisoformat(d).weekday() >= 5 for d, _ in i.get("series") or []):
            out.add(i["id"])
    return out


def last_dates() -> dict:
    return {i["id"]: i["series"][-1][0] for i in load_market().get("indicators", []) if i.get("series")}


def ecos_url(f: dict, s: str, e: str) -> str:
    cyc = f.get("cycle", "D")
    fmt = (lambda x: x[:4] + x[5:7]) if cyc == "M" else (lambda x: x.replace("-", ""))
    return "/".join(["https://ecos.bok.or.kr/api/StatisticSearch/sample/json/kr/1/10", f["table"], cyc, fmt(s), fmt(e), f["item"]])


def fred_url(f: dict, s: str, e: str) -> str:
    return f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={f['series']}&cosd={s}&coed={e}"


def urls(days: int, since_last: bool = False, ids: set | None = None) -> list:
    end = today()
    out = []
    wk = weekend_series()
    last = last_dates() if since_last else {}
    for d in load_cfg().get("indicators", []):
        if ids and d["id"] not in ids:
            continue
        start = shift(last[d["id"]], 1) if d["id"] in last else shift(end, -days)
        if start > end:
            continue
        f = d.get("fetch") or {}
        if f.get("type") == "ecos":
            cyc = f.get("cycle", "D")
            # 시험용 키는 한 번에 10건 → 영업일 지표는 14일(영업일 10일 이하)씩, 주말에도 값이 있는 지표(calendar)는 10일씩
            step = 300 if cyc == "M" else (9 if f.get("calendar") or d["id"] in wk else 13)
            s = start
            while s <= end:
                e = min(shift(s, step), end)
                out.append({"id": d["id"], "url": ecos_url(f, s, e),
                    "how": "첫 줄에 list_total_count, 이어서 row마다 TIME,DATA_VALUE. 받은 줄 수가 list_total_count와 다르면 다시 읽기. list_total_count가 10보다 크면 이 지표 fetch에 calendar:true를 넣고 urls를 다시 만들기"})
                s = shift(e, 1)
        elif f.get("type") == "fred":
            step = 31                                  # 한 번에 한 달치 — WebFetch가 줄을 빠뜨리지 않도록
            s = start
            while s <= end:
                e = min(shift(s, step), end)
                out.append({"id": d["id"], "url": fred_url(f, s, e),
                            "how": "CSV 줄마다 날짜,값 ('.'은 휴장 → 버림)"})
                s = shift(e, 1)
    return out


# ── 1-2. 템플릿 샘플 이어 쓰기 (설치 때) ─────────────────────

def adopt() -> int:
    """템플릿 data/market.json(원천 ECOS·FRED에서 모은 약 1년치)을 이 사이트 값으로 이어 쓴다.
    sample 표시를 지우고, indicators.json에 없는 지표는 빼고, 1년 넘은 값은 자른다.
    그리고 지표마다 가운데 날짜 1개의 대조용 주소를 보여 준다(원천 값과 같은지 확인)."""
    cur = load_market()
    if not cur.get("sample"):
        print("이미 이 사이트 값입니다(샘플 아님). 빈 날짜는 urls --since-last로 읽으세요.")
        return 0
    cfg = {d["id"]: d for d in load_cfg().get("indicators", [])}
    cut = shift(today(), -KEEP_DAYS)
    keep = []
    for i in cur.get("indicators", []):
        if i["id"] in cfg and i.get("kind") != "event":
            i["series"] = [p for p in i.get("series") or [] if p[0] >= cut]
            keep.append(i)
    cur["indicators"] = keep
    cur.pop("sample", None)
    MARKET.write_text(json.dumps(cur, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    have = {i["id"] for i in keep}
    for i in keep:
        s, f = i["series"], cfg[i["id"]].get("fetch") or {}
        for p in (s[len(s) // 2],) if s else ():           # 지표마다 1개 날짜(가운데)만 대조 — 교육생이 동시에 읽어 WebFetch 한도에 걸리지 않게
            u = ecos_url(f, p[0], p[0]) if f.get("type") == "ecos" else fred_url(f, p[0], p[0]) if f.get("type") == "fred" else None
            if u:
                print(json.dumps({"verify": i["id"], "date": p[0], "expect": p[1], "url": u}, ensure_ascii=False))
    new = [k for k, d in cfg.items() if k not in have and (d.get("fetch") or {}).get("type") in ("ecos", "fred")]
    print(f"이어 쓰기: {', '.join(sorted(have)) or '없음'} / 1년치 새로 읽을 지표: {', '.join(new) or '없음'}")
    print("다음: verify 줄의 주소를 WebFetch로 읽어 expect와 같은지 확인 → 다르면 drop <id> → urls --since-last")
    return 0


def drop(ident: str) -> int:
    cur = load_market()
    n = 0
    for i in cur.get("indicators", []):
        if i["id"] == ident:
            n, i["series"] = len(i.get("series") or []), []
    MARKET.write_text(json.dumps(cur, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{ident}: {n}일치 지움. urls --since-last --ids {ident}로 1년치를 새로 읽으세요.")
    return 0


# ── 2. 합치기 ──────────────────────────────────────────────

def check(d: dict, s: list) -> str:
    for i, (day, v) in enumerate(s):
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            return f"숫자가 아닌 값 {day}"
        if (d.get("lo") is not None and v < d["lo"]) or (d.get("hi") is not None and v > d["hi"]):
            return f"범위를 벗어난 값 {day} {v}"
        if i and d.get("kind") != "event":
            p = s[i - 1][1]
            if d.get("jump") is not None and abs(v - p) > d["jump"]:
                return f"하루 변동 한도 초과 {s[i - 1][0]}→{day} {p}→{v}"
            if d.get("jump_pct") is not None and p and abs(v / p - 1) * 100 > d["jump_pct"]:
                return f"하루 변동 한도 초과 {s[i - 1][0]}→{day} {p}→{v}"
    return ""


def clean(rows) -> list:
    out = []
    for r in rows or []:
        day, v = str(r[0])[:10], r[1]
        date.fromisoformat(day)
        if isinstance(v, str):
            v = float(v.replace(",", ""))
        out.append([day, v])
    return out


def merge(path: str, fresh_start: bool = False) -> int:
    cfg, cur = load_cfg(), ({"indicators": []} if fresh_start else load_market())
    if cur.get("sample"):
        print("문제: data/market.json은 템플릿 샘플 값입니다. 먼저 market.py adopt로 이어 쓰기로 바꾸세요(daily-market 5절).")
        return 1
    fresh = json.loads(Path(path).read_text(encoding="utf-8"))
    old = {i["id"]: i for i in cur.get("indicators", [])}
    t, cut = today(), shift(today(), -KEEP_DAYS)
    out, problems = [], []
    for d in cfg.get("indicators", []):
        prev = old.get(d["id"], {})
        series = prev.get("series") or []
        extra = {k: prev[k] for k in EVENT_KEYS if k in prev}
        got = fresh.get(d["id"])
        if isinstance(got, dict):                       # 통째 교체(사건형 지표)
            try:
                cand = clean(got.get("series"))
                cand_extra = {k: got[k] for k in EVENT_KEYS if k in got}
                bad = check({**d, **cand_extra}, cand)
                n = len(cand)
                if not bad and any(len(cand_extra.get(k, [None] * n)) != n for k in ("names", "amounts", "mp_sp")):
                    bad = "series와 names·amounts·mp_sp 길이가 다름"
            except Exception as e:
                bad = f"형식 오류 {e}"
            if bad:
                problems.append(f"{d['label']}: {bad}")
            else:
                series, extra = cand, cand_extra
        elif got:
            try:
                rows = clean(got)
                by = {p[0]: p[1] for p in series}
                clash = [f"{k} {by[k]}≠{v}" for k, v in rows if k in by and abs(by[k] - v) > 1e-9]
                if clash:
                    raise ValueError("이미 있는 날짜의 값이 다름 " + ", ".join(clash[:3]))
                by.update({k: v for k, v in rows})
                cand = [[k, by[k]] for k in sorted(by) if cut <= k <= t]
                bad = check(d, cand)
                if bad:
                    raise ValueError(bad)
                series = cand
            except Exception as e:
                problems.append(f"{d['label']}: {str(e)[:160]}")
        item = {"id": d["id"], "label": d["label"], "group": d.get("group", ""), "unit": d.get("unit", ""),
                "decimals": 2 if d.get("decimals") is None else d["decimals"], "change": d.get("change", "pct"),
                "source": d.get("source", ""), "series": series, **extra}
        if d.get("note"):
            item["note"] = d["note"]
        out.append(item)
    by_id = {i["id"]: i for i in out}
    for d in cfg.get("indicators", []):
        f = d.get("fetch") or {}
        if f.get("type") != "derived":
            continue
        a = dict(by_id.get(f["a"], {}).get("series") or [])
        b = dict(by_id.get(f["b"], {}).get("series") or [])
        cand = [[k, round((a[k] - b[k]) * f.get("scale", 1), 4)] for k in sorted(set(a) & set(b))]
        bad = check(d, cand)
        if bad:
            problems.append(f"{d['label']}: {bad}")
        else:
            by_id[d["id"]]["series"] = cand
    mk = {"schema": "ax-market/1", "updated_at": datetime.now(KST).isoformat(timespec="seconds"),
          "indicators": out, "sources": cfg.get("sources", {})}
    hana = fresh.get("_hana") if "_hana" in fresh else cur.get("hana")
    if hana and any(i["id"] == "hana3y" for i in out):
        mk["hana"] = hana
    same = {k: v for k, v in mk.items() if k != "updated_at"} == {k: v for k, v in cur.items() if k != "updated_at"}
    if same and cur.get("updated_at"):
        mk["updated_at"] = cur["updated_at"]   # 값이 그대로면 파일도 그대로(불필요한 커밋 방지)
    MARKET.write_text(json.dumps(mk, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    status(mk)
    for p in problems:
        print("문제:", p)
    return 1 if problems else 0


# ── 3. 현황 ────────────────────────────────────────────────

def gaps(mk: dict) -> dict:
    """같은 ECOS 통계표의 일간 지표끼리 날짜를 맞춰(예 국고채·CD, KOSPI·KOSDAQ), 짝 지표에는 있는데 빠진 날짜를 찾는다.
    WebFetch가 한 줄을 빠뜨린 경우를 잡기 위함. 짝이 없는 지표는 검사하지 않는다."""
    cfg = {d["id"]: d.get("fetch") or {} for d in load_cfg().get("indicators", [])}
    groups = {}
    for i in mk.get("indicators", []):
        f = cfg.get(i["id"], {})
        if f.get("type") == "ecos" and f.get("cycle", "D") == "D" and not f.get("calendar") and i.get("series"):
            groups.setdefault(f["table"], []).append(i)
    out = {}
    for members in groups.values():
        for i in members:
            own = {d for d, _ in i["series"]}
            first, last = i["series"][0][0], i["series"][-1][0]
            peers = set().union(*[{d for d, _ in j["series"]} for j in members if j is not i]) if len(members) > 1 else set()
            miss = sorted(d for d in peers if first <= d <= last and d not in own)
            if miss:
                out[i["id"]] = miss
    return out


def status(mk: dict | None = None) -> int:
    mk = mk or load_market()
    if mk.get("sample"):
        print("※ 템플릿 샘플 값입니다(market.py adopt 전).")
    t = date.fromisoformat(today())
    bad = 0
    holes = gaps(mk)
    cyc = {d["id"]: (d.get("fetch") or {}).get("cycle", "D") for d in load_cfg().get("indicators", [])}
    for i in mk.get("indicators", []):
        s = i.get("series") or []
        last = s[-1] if s else None
        limit = 40 if i.get("kind") == "event" else 70 if cyc.get(i["id"]) == "M" else 6   # 월간 지표(cpi)는 한 달 늦게 나옴
        old = last and (t - date.fromisoformat(last[0])).days > limit
        bad += bool(old) or not last or i["id"] in holes
        note = ("  ← 오래됨" if old else "") + (f"  ← 빠진 날짜 {', '.join(holes[i['id']][:5])}" if i["id"] in holes else "")
        print(f"{i['id']:8} {i['label']:<18} {('%s %s' % tuple(last)) if last else '없음':<22} {len(s):>3}일{note}")
    return 1 if bad else 0


def main(argv: list) -> int:
    if not argv or argv[0] not in ("urls", "merge", "status", "adopt", "drop"):
        print(__doc__)
        return 2
    if argv[0] == "adopt":
        return adopt()
    if argv[0] == "drop":
        return drop(argv[1])
    if argv[0] == "urls":
        since = "--since-last" in argv
        days = int(argv[argv.index("--days") + 1]) if "--days" in argv else (370 if since else 14)
        ids = set(argv[argv.index("--ids") + 1].split(",")) if "--ids" in argv else None
        for u in urls(days, since, ids):
            print(json.dumps(u, ensure_ascii=False))
        return 0
    if argv[0] == "merge":
        return merge(argv[1], "--fresh" in argv)
    return status()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
