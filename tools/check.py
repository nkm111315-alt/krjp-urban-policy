"""정보팀 저장 전 검사. 저장소 루트에서 `python3 tools/check.py`로 실행합니다.

- data/ 아래 모든 JSON이 읽히는지
- 가장 최근 브리핑에서, 사건 날짜가 (판 날짜 - 1일)보다 이른데
  headline이 "[뒤늦게 확인] "으로 시작하지 않는 항목
- 미래 예측의 도시별 확률 합이 100인지
- content.json updated, bills.json logged 날짜 형식
- 브리핑 pair와 법안 scope가 지금 다루는 범위(서울·도쿄, 전남광주, 국가)인지
- 자료실 목록과 파일이 서로 맞는지, 7일 지난 보관본이 남아 있지 않은지
문제가 있으면 목록을 출력하고 종료 코드 1로 끝납니다.
"""
import datetime as dt
import glob
import json
import re
import sys

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LATE = "[뒤늦게 확인] "
PAIRS = {"서울·도쿄", "전남광주", "국가"}
SCOPES = {"서울", "도쿄", "전남광주", "국가"}
problems = []


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


for path in glob.glob("data/**/*.json", recursive=True):
    try:
        load(path)
    except Exception as e:  # noqa: BLE001
        problems.append(f"{path}: JSON을 읽을 수 없음 ({e})")

if not problems:
    index = load("data/briefs/index.json")
    if index:
        d = index[0]
        brief = load(f"data/briefs/{d}.json")
        cutoff = (dt.date.fromisoformat(d) - dt.timedelta(days=1)).isoformat()
        for kind in ("realestate", "politics", "policy"):
            for item in brief.get(kind, []):
                if item.get("pair") not in PAIRS:
                    problems.append(f"briefs/{d}.json {kind}: 범위 밖 pair ({item.get('pair')})")
                date = str(item.get("date", ""))
                head = str(item.get("headline", ""))
                if DATE.match(date) and date < cutoff and not head.startswith(LATE):
                    problems.append(
                        f"briefs/{d}.json {kind}: 사건 날짜 {date}가 {cutoff}보다 이른데 "
                        f'"{LATE.strip()}" 표시가 없음 → {head}'
                    )

    content = load("data/content.json")
    for row in content.get("forecast", []):
        cases = row[2] if len(row) > 2 else []
        total = sum(float(c[1]) for c in cases)
        if cases and abs(total - 100) > 0.01:
            problems.append(f"content.json forecast {row[1]}: 확률 합이 {total}")
    for key, value in (content.get("updated") or {}).items():
        if not DATE.match(str(value)):
            problems.append(f"content.json updated.{key}: 날짜 형식이 아님 ({value})")
    for bill in load("data/bills.json"):
        if bill.get("scope") not in SCOPES:
            problems.append(f"bills.json {bill.get('id')}: 범위 밖 scope ({bill.get('scope')})")
        if "logged" in bill and not DATE.match(str(bill["logged"])):
            problems.append(f"bills.json {bill.get('id')}: logged 형식이 아님 ({bill['logged']})")

if not problems:
    entries = load("data/archive/index.json")
    listed = {e["file"] for e in entries}
    files = {p.replace("\\", "/").rsplit("/", 1)[-1] for p in glob.glob("data/archive/*.json")}
    files.discard("index.json")
    for name in sorted(listed ^ files):
        problems.append(f"자료실 목록과 파일이 맞지 않음: {name}")
    limit = (dt.date.fromisoformat(load("data/briefs/index.json")[0]) - dt.timedelta(days=7)).isoformat()
    for e in entries[1:]:
        if e["date"] <= limit:
            problems.append(f"7일 지난 보관본이 남음: {e['file']} → python3 tools/prune_archive.py 실행")

if problems:
    print("문제 있음:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("검사 통과")
