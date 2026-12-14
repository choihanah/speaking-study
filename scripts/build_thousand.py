#!/usr/bin/env python3
"""
Google Sheets(Thousand 탭)에서 내보낸 data/thousand.csv를
오프라인 내장용 docs/thousand_data.js 로 변환합니다.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
INPUT_CSV = ROOT_DIR / "data" / "thousand.csv"
OUTPUT_JS = ROOT_DIR / "docs" / "thousand_data.js"


def normalize_bool(val: str) -> bool:
    return str(val or "").strip().upper() in {"TRUE", "1", "YES", "Y"}


def main() -> int:
    rows = []
    with INPUT_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if not str(row.get("id", "")).strip():
                continue
            rows.append(
                {
                    "id": str(row.get("id", "")).strip(),
                    "hanja": str(row.get("hanja", "")).strip(),
                    "huneum": str(row.get("huneum", "")).strip(),
                    "one_line_def": str(row.get("one_line_def", "")).strip(),
                    "breakdown": str(row.get("breakdown", "")).strip(),
                    "phrase_context": str(row.get("phrase_context", "")).strip(),
                    "completed": normalize_bool(row.get("completed", "")),
                    "study_date": str(row.get("study_date", "")).strip(),
                    "my_note": str(row.get("my_note", "")).strip(),
                    "common_words": str(row.get("common_words", "")).strip(),
                }
            )

    OUTPUT_JS.write_text(
        "window.THOUSAND_ITEMS = " + json.dumps(rows, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    print(f"[완료] {OUTPUT_JS} 생성 완료 (총 {len(rows)}자)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
