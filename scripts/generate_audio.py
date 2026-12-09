#!/usr/bin/env python3
"""
《말 잘하기 30일》 모범 스크립트(script)를 한국어 신경망 성우(edge-tts)로
MP3 오디오 파일(docs/audio/day-01.mp3 ...)로 생성합니다.
"""

from __future__ import annotations

import asyncio
import json
import re
import sys
from pathlib import Path

import edge_tts

ROOT_DIR = Path(__file__).resolve().parent.parent
INPUT_JSON = ROOT_DIR / "data" / "speaking_curated.json"
AUDIO_DIR = ROOT_DIR / "docs" / "audio"

VOICE = "ko-KR-SunHiNeural"
RATE = "-4%"


def id_to_slug(item_id: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", item_id.strip().lower()).strip("-")


async def synthesize_one(
    sem: asyncio.Semaphore, item: dict[str, str], force: bool = False
) -> tuple[str, int]:
    slug = id_to_slug(item["id"])
    out_path = AUDIO_DIR / f"{slug}.mp3"
    if out_path.exists() and out_path.stat().st_size > 1000 and not force:
        return slug, out_path.stat().st_size

    async with sem:
        communicate = edge_tts.Communicate(item["script"], voice=VOICE, rate=RATE)
        await communicate.save(str(out_path))
        size = out_path.stat().st_size
        if size < 500:
            raise RuntimeError(f"Audio too small for {item['id']}")
        return slug, size


async def main() -> int:
    force = "--force" in sys.argv[1:]
    items = json.loads(INPUT_JSON.read_text(encoding="utf-8"))
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    sem = asyncio.Semaphore(4)
    results = await asyncio.gather(*(synthesize_one(sem, item, force=force) for item in items))
    total_kb = sum(size for _, size in results) / 1024
    print(f"[완료] 총 {len(results)}개 한국어 모범 음성 MP3 생성 ({total_kb:.1f} KB) -> {AUDIO_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
