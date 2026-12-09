#!/usr/bin/env python3
"""
《말 잘하기 30일》 큐레이션 JSON(data/speaking_curated.json)을
Google Sheets(Speaking 탭) 업로드용 CSV(output/speaking_sheets.csv)로 변환·검증합니다.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
INPUT_JSON = ROOT_DIR / "data" / "speaking_curated.json"
OUTPUT_DIR = ROOT_DIR / "output"
OUTPUT_CSV = OUTPUT_DIR / "speaking_sheets.csv"

CSV_COLUMNS = [
    "id",
    "category",
    "situation",
    "framework",
    "before_after",
    "script",
    "quest",
    "completed",
    "study_date",
    "my_note",
]

REQUIRED_FIELDS = [
    "id",
    "category",
    "situation",
    "framework",
    "before_after",
    "script",
    "quest",
]


def build_csv() -> int:
    items = json.loads(INPUT_JSON.read_text(encoding="utf-8"))
    rows = []
    seen = set()
    for idx, item in enumerate(items, start=1):
        for field in REQUIRED_FIELDS:
            if not str(item.get(field, "")).strip():
                print(f"[오류] {idx}번째 항목 '{field}' 누락", file=sys.stderr)
                return 1
        item_id = str(item["id"]).strip()
        if item_id in seen:
            print(f"[오류] 중복 id: {item_id}", file=sys.stderr)
            return 1
        seen.add(item_id)
        rows.append(
            {
                "id": item_id,
                "category": str(item["category"]).strip(),
                "situation": str(item["situation"]).strip(),
                "framework": str(item["framework"]).strip(),
                "before_after": str(item["before_after"]).strip(),
                "script": str(item["script"]).strip(),
                "quest": str(item["quest"]).strip(),
                "completed": "FALSE",
                "study_date": "",
                "my_note": "",
            }
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with OUTPUT_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        writer.writerows(rows)

    print(f"[완료] {OUTPUT_CSV} 생성 완료 (총 {len(rows)}강, {len(CSV_COLUMNS)}개 컬럼)")
    return 0


if __name__ == "__main__":
    raise SystemExit(build_csv())
