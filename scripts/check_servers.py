#!/usr/bin/env python3
"""
유튜브 카드 노트 서버 상태 점검 (읽기 전용, AI 호출 없음)

  python scripts/check_servers.py

점검 항목:
  1) GitHub Pages (youtube.html) 응답
  2) Google Apps Script GET (YouTubeNotes / Speaking 탭)
  3) .env API 키 존재 여부 (키는 출력하지 않음)
  4) 파이썬 라이브러리 (yt-dlp / youtube-transcript-api / requests)
  5) 로컬 미리보기 서버(127.0.0.1:8765) — 개발용, 정보만
해결 방법은 YOUTUBE_MANUAL.md 참조.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PAGES_URL = "https://choihanah.github.io/speaking-study/youtube.html"
DEFAULT_API_URL = "https://script.google.com/macros/s/AKfycbxlkUwdXRIM_22FoYciH-4XVSn1G7u9nDb9UGCz24Yi1MPhMeRTrRcd9CVzXH6HgK8Xgw/exec"


def load_env() -> dict:
    vals = {}
    env_path = ROOT_DIR / ".env"
    if env_path.is_file():
        for line in env_path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                vals[k.strip()] = v.strip()
    return vals


def main() -> int:
    try:
        import requests
    except ImportError:
        print("[FAIL] requests 라이브러리 없음 → pip install requests")
        return 1

    env = load_env()
    api_url = env.get("YT_SHEET_API_URL") or DEFAULT_API_URL
    results = []

    def report(level, name, msg):
        print(f"[{level:<4}] {name}: {msg}")
        results.append(level)

    # 1) GitHub Pages
    try:
        r = requests.get(PAGES_URL, timeout=20)
        if r.status_code == 200:
            report("OK", "GitHub Pages (youtube.html)", f"응답 {r.status_code} — 폰에서 페이지가 열립니다")
        else:
            report("FAIL", "GitHub Pages (youtube.html)", f"응답 {r.status_code} → 설명서 2절 확인 (배포 중일 수 있음)")
    except Exception as e:
        report("FAIL", "GitHub Pages (youtube.html)", f"접속 실패: {e} → 설명서 2절 확인")

    # 2) Apps Script GET
    for sheet in ("YouTubeNotes", "Speaking"):
        try:
            sep = "&" if "?" in api_url else "?"
            r = requests.get(f"{api_url}{sep}sheet={sheet}", timeout=30)
            r.raise_for_status()
            data = r.json()
            if data.get("ok"):
                n = data.get("count", len(data.get("items", [])))
                extra = " (탭 비어 있음/없음 — 첫 적재 시 자동 생성)" if sheet == "YouTubeNotes" and not n else ""
                report("OK", f"Apps Script GET {sheet}", f"ok=true, {n}행{extra}")
            else:
                report("FAIL", f"Apps Script GET {sheet}", f"ok=false, error={data.get('error')} → 설명서 3절 확인")
        except Exception as e:
            report("FAIL", f"Apps Script GET {sheet}", f"접속 실패: {e} → 설명서 3절 확인")

    # 3) .env 키
    key = env.get("GEMINI_API_KEY") or env.get("OPENAI_API_KEY") or ""
    env_path = ROOT_DIR / ".env"
    if not env_path.is_file():
        report("FAIL", ".env 파일", "없음 → .env.example을 복사해 .env로 만들고 키 입력 (설명서 4절)")
    elif key:
        report("OK", ".env API 키", f"있음 (길이 {len(key)}자, {key[:4]}****{key[-4:] if len(key) > 8 else ''})")
    else:
        report("FAIL", ".env API 키", "키가 비어 있음 → GEMINI_API_KEY=줄에 발급받은 키 입력")

    # 4) 라이브러리
    missing = []
    for mod in ("youtube_transcript_api", "requests"):
        try:
            __import__(mod)
        except ImportError:
            missing.append(mod)
    import shutil
    if not shutil.which("yt-dlp"):
        missing.append("yt-dlp(실행파일)")
    if missing:
        report("WARN", "라이브러리", f"다음 없음: {', '.join(missing)} → pip install -U yt-dlp youtube-transcript-api")
    else:
        report("OK", "라이브러리", "yt-dlp / youtube-transcript-api / requests 준비됨")

    # 5) 로컬 미리보기 서버 (정보)
    try:
        r = requests.get("http://127.0.0.1:8765/youtube.html", timeout=3)
        report("INFO", "로컬 미리보기 서버(8765)", f"켜져 있음 (응답 {r.status_code}) — 개발용, 폰과 무관")
    except Exception:
        report("INFO", "로컬 미리보기 서버(8765)", "꺼져 있음 — 개발용이라 폰 사용에는 문제없음 (설명서 5절)")

    fails = results.count("FAIL")
    print()
    if fails:
        print(f"점검 완료: FAIL {fails}건 — 위 항목별 설명서 절을 확인하세요. (YOUTUBE_MANUAL.md)")
        return 1
    print("점검 완료: 핵심 서버 모두 정상입니다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
