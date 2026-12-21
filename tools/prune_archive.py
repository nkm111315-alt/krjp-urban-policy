"""자료실 정리. 저장소 루트에서 `python3 tools/prune_archive.py`로 실행합니다.

최신 브리핑 날짜(판 날짜 D)를 기준으로 7일이 지난 보관본을 지우고
data/archive/index.json에서도 뺍니다. 예: 14일 판은 21일 판을 만들 때 지워집니다.
가장 최근 보관본 하나는 오래됐어도 남깁니다("갱신" 아이콘이 직전 판과 비교하기 때문).
--dry-run을 붙이면 지울 목록만 보여 줍니다.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

KEEP_DAYS = 7
ARCHIVE = Path("data/archive")
NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})(-\d+)?\.json$")


def expired(entries, today):
    """지울 항목. entries는 최신이 앞이고, 맨 앞 하나는 항상 남긴다."""
    limit = (dt.date.fromisoformat(today) - dt.timedelta(days=KEEP_DAYS)).isoformat()
    return [e for e in entries[1:] if e["date"] <= limit]


def main():
    dry = "--dry-run" in sys.argv
    index_path = ARCHIVE / "index.json"
    entries = json.loads(index_path.read_text(encoding="utf-8"))
    today = json.loads(Path("data/briefs/index.json").read_text(encoding="utf-8"))[0]
    old = expired(entries, today)
    for e in old:
        if not NAME.match(e["file"]):
            sys.exit(f"파일 이름이 이상해 멈춤: {e['file']}")
    for e in old:
        print(("지울 예정: " if dry else "지움: ") + e["file"])
    if old and not dry:
        kept = [e for e in entries if e not in old]
        index_path.write_text(json.dumps(kept, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for e in old:
            (ARCHIVE / e["file"]).unlink(missing_ok=True)
    print(f"기준 {today}, 정리 {len(old)}개, 남은 보관본 {len(entries) - len(old)}개")


if __name__ == "__main__":
    main()
