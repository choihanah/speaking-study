#!/usr/bin/env python3
"""
YouTube URL -> 자막 추출 -> AI 요약(카드 JSON) -> 검증 -> 기존 Google Sheet의 YouTubeNotes 탭 적재

사용법:
  # 1) URL 하나로 바로 처리 (API 키/시트 URL은 .env 또는 환경변수)
  python scripts/youtube_to_sheet.py "https://youtu.be/4OPydtgtxxM" --cards 7

  # 2) 폰에서 youtube.html 인박스에 쌓인 대기열 일괄 처리
  python scripts/youtube_to_sheet.py --pending --limit 5

  # 3) 시트에 쓰기 전에 미리보기만
  python scripts/youtube_to_sheet.py "https://youtu.be/..." --dry-run

  # 4) 자막 추출만 테스트
  python scripts/youtube_to_sheet.py "https://youtu.be/..." --transcript-only

환경변수 (.env 파일도 지원): GEMINI_API_KEY / OPENAI_API_KEY, YT_SHEET_API_URL
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CSV = ROOT_DIR / "output" / "youtube_sheets.csv"
# 기존 배포 URL 재사용 (scripts/apps_script.gs 통합본을 배포 관리에서 새 버전으로 배포했을 때 그대로 동작)
DEFAULT_API_URL = "https://script.google.com/macros/s/AKfycbxlkUwdXRIM_22FoYciH-4XVSn1G7u9nDb9UGCz24Yi1MPhMeRTrRcd9CVzXH6HgK8Xgw/exec"
HEADERS = [
    "id", "video_id", "source_url", "channel", "video_title", "topic",
    "card_no", "card_type", "theme", "chapter", "title", "one_line",
    "key_points", "quote", "before", "after", "action", "timestamp",
    "completed", "study_date", "my_note", "status", "created_at",
]
THEMES = ["cream", "sage", "sand", "lavender"]
CARD_TYPES = {"cover", "concept", "quote", "contrast", "action"}


# ── .env ──────────────────────────────────────────────────────────────
def load_env() -> None:
    for candidate in (ROOT_DIR / ".env", Path.cwd() / ".env"):
        if candidate.is_file():
            for line in candidate.read_text(encoding="utf-8", errors="replace").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


# ── URL / 메타데이터 ──────────────────────────────────────────────────
def extract_video_id(url: str) -> str:
    url = url.strip()
    m = re.search(r"(?:v=|youtu\.be/|shorts/|live/|embed/)([A-Za-z0-9_-]{11})", url)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", url):
        return url
    raise ValueError(f"유튜브 URL에서 video_id를 찾지 못했습니다: {url}")


def get_metadata(video_id: str) -> dict:
    """yt-dlp JSON 덤프 → 실패 시 oEmbed 폴백."""
    try:
        out = subprocess.run(
            ["yt-dlp", "--no-playlist", "-j", f"https://www.youtube.com/watch?v={video_id}"],
            capture_output=True, text=True, timeout=90, encoding="utf-8", errors="replace",
        )
        if out.returncode == 0 and out.stdout.strip():
            d = json.loads(out.stdout)
            return {
                "title": d.get("title") or "",
                "channel": d.get("channel") or d.get("uploader") or "",
                "duration": int(d.get("duration") or 0),
                "thumbnail": d.get("thumbnail") or "",
            }
    except Exception as e:
        print(f"[경고] yt-dlp 메타데이터 실패({e}), oEmbed로 폴백합니다.", file=sys.stderr)
    try:
        api = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
            f"https://www.youtube.com/watch?v={video_id}", safe="")
        with urllib.request.urlopen(api, timeout=30) as r:
            d = json.loads(r.read().decode("utf-8"))
        return {"title": d.get("title", ""), "channel": d.get("author_name", ""),
                "duration": 0, "thumbnail": d.get("thumbnail_url", "")}
    except Exception as e:
        raise RuntimeError(f"메타데이터 조회 실패: {e}") from e


# ── 자막 ──────────────────────────────────────────────────────────────
def _normalize_segments(raw) -> list[dict]:
    segs = []
    for s in raw:
        if isinstance(s, dict):
            text = str(s.get("text", "")).strip()
            start = float(s.get("start", 0) or 0)
        else:
            text = str(getattr(s, "text", "")).strip()
            start = float(getattr(s, "start", 0) or 0)
        text = html_lib.unescape(re.sub(r"<[^>]+>", "", text)).strip()
        if text:
            segs.append({"start": start, "text": text})
    return segs


def fetch_transcript_api(video_id: str) -> list[dict]:
    from youtube_transcript_api import YouTubeTranscriptApi  # 지연 import
    langs = ["ko", "ko-KR", "en"]
    errors = []
    # 신형 API (1.x): 인스턴스 .fetch()
    try:
        api = YouTubeTranscriptApi()
        tr = api.fetch(video_id, languages=langs)
        raw = getattr(tr, "snippets", None) or list(tr)
        segs = _normalize_segments(raw)
        if segs:
            return segs
    except Exception as e:
        errors.append(str(e))
    # 구형 API: 정적 .get_transcript()
    try:
        raw = YouTubeTranscriptApi.get_transcript(video_id, languages=langs)  # type: ignore[attr-defined]
        segs = _normalize_segments(raw)
        if segs:
            return segs
    except Exception as e:
        errors.append(str(e))
    raise RuntimeError("youtube-transcript-api 실패: " + " / ".join(errors))


def fetch_transcript_ytdlp(video_id: str) -> list[dict]:
    with tempfile.TemporaryDirectory(prefix="yt_subs_") as td:
        tmpl = str(Path(td) / "sub.%(ext)s")
        out = subprocess.run(
            ["yt-dlp", "--no-playlist", "--skip-download", "--write-auto-subs",
             "--write-subs", "--sub-langs", "ko.*,en.*", "--sub-format", "vtt/best",
             "-o", tmpl, f"https://www.youtube.com/watch?v={video_id}"],
            capture_output=True, text=True, timeout=180, encoding="utf-8", errors="replace",
        )
        vtts = sorted(Path(td).glob("*.vtt"), key=lambda p: (p.stat().st_size), reverse=True)
        if out.returncode != 0 or not vtts:
            raise RuntimeError(f"yt-dlp 자막 다운로드 실패\n{out.stderr[-800:]}")
        text = vtts[0].read_text(encoding="utf-8", errors="replace")
    return parse_vtt(text)


def parse_vtt(text: str) -> list[dict]:
    def parse_ts(t: str) -> float:
        parts = t.strip().split(":")
        try:
            if len(parts) == 3:
                return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
            if len(parts) == 2:
                return int(parts[0]) * 60 + float(parts[1])
        except Exception:
            pass
        return 0.0

    segs: list[dict] = []
    cur_time, buf, prev = None, [], ""
    def flush():
        nonlocal buf, prev
        if cur_time is not None and buf:
            s = html_lib.unescape(re.sub(r"<[^>]+>", "", " ".join(buf))).strip()
            buf = []
            # 롤링 자막 중복 제거: 이전 구의 접두사와 겹치면 뒷부분만 취한다
            if prev and s.startswith(prev) and len(s) > len(prev):
                s = s[len(prev):].strip()
            if s and s != prev:
                segs.append({"start": cur_time, "text": s})
                prev = s
            elif s:
                prev = s
        else:
            buf = []

    for line in text.splitlines():
        if "-->" in line:
            flush()
            cur_time = parse_ts(line.split("-->")[0])
        elif not line.strip() or line.startswith(("WEBVTT", "Kind:", "Language:")):
            continue
        elif cur_time is not None:
            buf.append(line.strip())
    flush()
    return segs


def fetch_transcript(video_id: str) -> list[dict]:
    try:
        return fetch_transcript_api(video_id)
    except Exception as e:
        print(f"[경고] transcript-api 실패({e}), yt-dlp 폴백을 시도합니다.", file=sys.stderr)
        return fetch_transcript_ytdlp(video_id)


def fmt_ts(sec: float) -> str:
    s = int(sec)
    return f"{s // 60:02d}:{s % 60:02d}"


def segments_to_text(segs: list[dict]) -> str:
    return "\n".join(f"[{fmt_ts(s['start'])}] {s['text']}" for s in segs)


def chunk_segments(segs: list[dict], max_chars: int = 14000) -> list[list[dict]]:
    chunks, cur, cur_len = [], [], 0
    for s in segs:
        n = len(s["text"]) + 12
        if cur and cur_len + n > max_chars:
            chunks.append(cur)
            cur, cur_len = [], 0
        cur.append(s)
        cur_len += n
    if cur:
        chunks.append(cur)
    return chunks


# ── LLM ───────────────────────────────────────────────────────────────
def _parse_json_text(text: str):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    return json.loads(text)


def _post_with_retry(url: str, **kwargs):
    """429/5xx 일시 오류는 백오프로 재시도. 실패 시 키가 든 URL 없이 상태/본문만 알린다."""
    import requests

    timeout = kwargs.pop("timeout", 240)
    last_exc = None
    for attempt in range(4):
        try:
            resp = requests.post(url, timeout=timeout, **kwargs)
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                wait = 5 * (attempt + 1) * 2
                print(f"  [재시도] AI 서버 응답 {resp.status_code}, {wait}초 후 재시도 ({attempt + 1}/3)")
                time.sleep(wait)
                continue
            if resp.status_code >= 400:
                raise RuntimeError(f"AI API 오류 HTTP {resp.status_code}: {resp.text[:300]}")
            return resp
        except requests.RequestException as e:
            last_exc = e
            if attempt < 3:
                wait = 5 * (attempt + 1) * 2
                print(f"  [재시도] 네트워크 오류, {wait}초 후 재시도 ({attempt + 1}/3)")
                time.sleep(wait)
    raise RuntimeError(f"AI API 호출 실패 (재시도 초과): {last_exc}")


def llm_call(prompt: str, provider: str, model: str | None) -> dict:
    import requests  # yt / sheet 전송과 공용 (없으면 안내)

    if provider == "openai" or (provider == "auto" and os.getenv("OPENAI_API_KEY") and not os.getenv("GEMINI_API_KEY")):
        key = os.getenv("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("OPENAI_API_KEY가 없습니다. .env 또는 환경변수를 설정하세요.")
        resp = _post_with_retry(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={
                "model": model or "gpt-4o-mini",
                "messages": [{"role": "user", "content": prompt}],
                "response_format": {"type": "json_object"},
                "temperature": 0.3,
            },
            timeout=240,
        )
        return _parse_json_text(resp.json()["choices"][0]["message"]["content"])

    # 기본: Gemini
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError(
            "GEMINI_API_KEY(또는 OPENAI_API_KEY)가 없습니다. .env 파일에 키를 넣어주세요.\n"
            "자막만 확인할 때는 --transcript-only, AI 없이 가져오기만 할 때는 --from-cards-json 을 쓰세요.")
    model = model or os.getenv("GEMINI_MODEL") or "gemini-2.5-flash"
    resp = _post_with_retry(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        params={"key": key},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3},
        },
        timeout=240,
    )
    parts = resp.json()["candidates"][0]["content"]["parts"]
    return _parse_json_text("".join(p.get("text", "") for p in parts))


SUMMARY_RULES = """규칙:
- 반드시 JSON 객체 하나만 출력 (설명 문장 금지)
- 전체 구조: {"topic":"짧은 주제명","conclusion":"영상 전체를 관통하는 한 문장 결론(70자 이내)","cards":[...]}
- cards는 정확히 {n}개. 각 카드 필드:
  {"card_type":"concept|quote|contrast|action 중 하나","chapter":"짧은 한국어 챕터명",
    "title":"헤드라인(40자 이내)","one_line":"핵심 한 문장(70자 이내)",
    "key_points":["30자 이내 항목","...","..."],
    "quote":"화자가 실제로 한 말 그대로 인용(80자 이내, 없으면 빈 문자열)",
    "before":"흔한 착각/오해(없으면 빈 문자열)","after":"실제 핵심(없으면 빈 문자열)",
    "action":"오늘 바로 적용할 것(없으면 빈 문자열)","timestamp_sec":123}
- key_points는 2~3개, 각 30자 이내. 카드마다 근거 구간 시작 초(timestamp_sec, 정수)를 자막 [mm:ss] 표기 기준으로 표기
- 마지막 카드는 action 타입으로 마무리 (내 삶에 적용할 행동 1개)
- 모든 카드의 title은 필수이며 빈 문자열 금지 (헤드라인이 없으면 카드가 깨짐)
- 기억할 만한 문장이 있으면 quote 타입 카드 1개 포함. 비교/대조가 있으면 contrast 타입 사용
- 없는 내용은 지어내지 말 것. 인용은 자막 문장을 그대로 복사할 것"""


def summarize(text: str, meta: dict, target_content_cards: int, provider: str, model: str | None) -> dict:
    prompt = f"""다음은 유튜브 영상의 자막입니다. 오래 기억할 핵심만 카드로 압축해 정리하세요.

영상 제목: {meta.get('title','')}
채널: {meta.get('channel','')}

{SUMMARY_RULES.replace("{n}", str(target_content_cards))}

자막:
{text}"""
    return llm_call(prompt, provider, model)


def summarize_long(segs: list[dict], meta: dict, target_content_cards: int,
                     provider: str, model: str | None) -> dict:
    chunks = chunk_segments(segs)
    points: list[dict] = []
    for i, ch in enumerate(chunks, 1):
        print(f"  청크 {i}/{len(chunks)} 요약 중... ({len(ch)}구절)")
        prompt = f"""긴 유튜브 자막의 {i}/{len(chunks)}번째 구간입니다. 나중에 최종 요약에 쓸 핵심 후보만 뽑아주세요.
JSON 객체 하나만 출력: {{"points":[{{"title":"40자 이내","one_line":"70자 이내","key_points":["30자 이내","30자 이내"],"timestamp_sec":123}}]}}
최대 6개, 없는 내용은 지어내지 말 것.

자막:
{segments_to_text(ch)}"""
        got = llm_call(prompt, provider, model)
        points.extend(got.get("points", []))

    merged = json.dumps(points, ensure_ascii=False)
    prompt = f"""영상 제목: {meta.get('title','')}
아래는 자막 구간별 핵심 후보입니다. 중복을 버리고 중요도 순으로 골라 최종 카드 {target_content_cards}장을 만드세요.

{SUMMARY_RULES.replace("{n}", str(target_content_cards))}

후보:
{merged}"""
    return llm_call(prompt, provider, model)


# ── 검증 / 행 변환 ────────────────────────────────────────────────────
def clip(s, n: int) -> str:
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def _norm_for_quote(s: str) -> str:
    return re.sub(r"[^0-9A-Za-z가-힣]", "", s).lower()


def build_rows(video_id: str, meta: dict, ai: dict, transcript_text: str,
               total_cards: int, status: str) -> list[dict]:
    source_url = f"https://www.youtube.com/watch?v={video_id}"
    topic = clip(ai.get("topic") or "유튜브 노트", 30)
    conclusion = clip(ai.get("conclusion") or "", 80)
    cards = ai.get("cards") or []
    content_n = max(1, total_cards - 1)  # 표지 1장 제외
    cards = cards[:content_n]
    if not cards:
        raise RuntimeError("AI 응답에 cards가 없습니다.")
    norm_transcript = _norm_for_quote(transcript_text)
    created = time.strftime("%Y-%m-%d")
    rows: list[dict] = []

    def base(no, ctype, theme):
        return {
            "id": f"{video_id}-{no:02d}", "video_id": video_id, "source_url": source_url,
            "channel": meta.get("channel", ""), "video_title": meta.get("title", ""),
            "topic": topic, "card_no": str(no), "card_type": ctype, "theme": theme,
            "chapter": "", "title": "", "one_line": "", "key_points": "", "quote": "",
            "before": "", "after": "", "action": "", "timestamp": "",
            "completed": "FALSE", "study_date": "", "my_note": "",
            "status": status, "created_at": created,
        }

    cover = base(1, "cover", "cream")
    cover["chapter"] = f"{meta.get('channel','')} · {topic}"
    cover["title"] = clip(meta.get("title") or ai.get("conclusion") or "유튜브 노트", 60)
    cover["one_line"] = conclusion
    cover["key_points"] = "\n".join(clip(c.get("title", ""), 40) for c in cards[:3] if c.get("title"))
    cover["timestamp"] = "1"
    rows.append(cover)

    for i, c in enumerate(cards):
        no = i + 2
        ctype = c.get("card_type") if c.get("card_type") in CARD_TYPES and c.get("card_type") != "cover" else "concept"
        row = base(no, ctype, THEMES[i % len(THEMES)])
        row["chapter"] = clip(c.get("chapter", ""), 30)
        row["title"] = clip(c.get("title") or c.get("chapter") or c.get("one_line") or "핵심", 40)
        row["one_line"] = clip(c.get("one_line", ""), 70)
        pts = [clip(x, 30) for x in (c.get("key_points") or [])][:3]
        row["key_points"] = "\n".join(p for p in pts if p)
        q = clip(c.get("quote", ""), 80)
        if q and _norm_for_quote(q) and _norm_for_quote(q) not in norm_transcript:
            q = ""  # 자막에 없는 인용은 버림 (환각 방지)
        row["quote"] = q
        row["before"] = clip(c.get("before", ""), 80)
        row["after"] = clip(c.get("after", ""), 80)
        row["action"] = clip(c.get("action", ""), 60)
        try:
            ts = int(float(c.get("timestamp_sec") or 0))
        except Exception:
            ts = 0
        dur = int(meta.get("duration") or 0)
        if dur and ts > dur:
            ts = dur
        row["timestamp"] = str(ts)
        rows.append(row)
    return rows


# ── 시트 전송 / CSV ───────────────────────────────────────────────────
def _post_json(api_url: str, payload: dict) -> dict:
    import requests
    resp = requests.post(
        api_url, data=json.dumps(payload, ensure_ascii=False),
        headers={"Content-Type": "text/plain;charset=utf-8"}, timeout=90)
    resp.raise_for_status()
    try:
        return resp.json()
    except Exception:
        return {"raw": resp.text[:300]}


def _get_sheet(api_url: str, sheet: str) -> list[dict]:
    import requests
    sep = "&" if "?" in api_url else "?"
    resp = requests.get(f"{api_url}{sep}sheet={urllib.parse.quote(sheet)}", timeout=60)
    resp.raise_for_status()
    data = resp.json()
    return data.get("items", []) if isinstance(data, dict) else []


def sheet_append(api_url: str, rows: list[dict]) -> dict:
    token = os.getenv("YT_SHEET_TOKEN", "")
    payload = {"action": "upsert", "sheet": "YouTubeNotes", "items": rows}
    if token:
        payload["token"] = token
    return _post_json(api_url, payload)


def sheet_update(api_url: str, sheet: str, row_id: str, fields: dict) -> dict:
    token = os.getenv("YT_SHEET_TOKEN", "")
    payload = {"action": "update", "sheet": sheet, "id": row_id, **fields}
    if token:
        payload["token"] = token
    return _post_json(api_url, payload)


def csv_append(rows: list[dict], csv_path: Path, force: bool) -> int:
    import csv
    existing_ids = set()
    if csv_path.is_file():
        with csv_path.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r.get("id"):
                    existing_ids.add(r["id"])
    todo = [r for r in rows if force or r["id"] not in existing_ids]
    if not todo:
        return 0
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not csv_path.is_file() or csv_path.stat().st_size == 0
    with csv_path.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADERS)
        if new_file:
            w.writeheader()
        w.writerows({k: r.get(k, "") for k in HEADERS} for r in todo)
    return len(todo)


# ── 메인 처리 ─────────────────────────────────────────────────────────
def process_url(url: str, opts) -> str:
    video_id = extract_video_id(url)
    api_url = opts.api_url

    if api_url and not opts.force and not opts.dry_run:
        try:
            existing = _get_sheet(api_url, "YouTubeNotes")
            if any(str(r.get("video_id")) == video_id for r in existing):
                print(f"[스킵] 이미 시트에 있는 영상입니다: {video_id} (--force로 재처리)")
                return "skipped"
        except Exception as e:
            print(f"[경고] 중복 확인 실패({e}), 계속 진행합니다.", file=sys.stderr)

    print(f"메타데이터 조회 중... ({video_id})")
    meta = get_metadata(video_id)
    print(f"  제목: {meta['title']} / 채널: {meta['channel']} / 길이: {meta['duration']}초")

    print("자막 가져오는 중...")
    segs = fetch_transcript(video_id)
    text = segments_to_text(segs)
    print(f"  자막 {len(segs)}구절, {len(text)}자")

    if opts.transcript_only:
        print(text[:4000])
        return "transcript-only"

    total = max(3, min(10, opts.cards))
    content_n = total - 1
    print(f"AI 요약 중... (표지 포함 {total}장 목표)")
    if len(text) > 24000:
        ai = summarize_long(segs, meta, content_n, opts.provider, opts.model)
    else:
        ai = summarize(text, meta, content_n, opts.provider, opts.model)

    rows = build_rows(video_id, meta, ai, text, total, "draft" if opts.draft else "published")
    print(f"  카드 {len(rows)}장 생성 완료")
    for r in rows:
        print(f"   {r['card_no']:>2}. [{r['card_type']}] {r['title']} (t={r['timestamp']}s)")

    if opts.dry_run:
        print("\n[dry-run] 시트/CSV에 쓰지 않았습니다.")
        return "dry-run"

    n_csv = csv_append(rows, opts.csv, opts.force)
    print(f"  CSV 저장: {opts.csv} (+{n_csv}행)")
    if api_url:
        res = sheet_append(api_url, rows)
        if isinstance(res, dict) and res.get("ok") is False:
            print(f"  [경고] 시트 적재 실패: {res.get('error')}")
            print("  → 기존 Apps Script에 통합본(scripts/apps_script.gs)을 붙여넣고 [배포 관리]에서 새 버전 배포가 필요합니다.")
        else:
            print(f"  시트 upsert 완료: {res}")
    else:
        print("  [안내] CSV에만 저장됨.")
    return "done"


def process_pending(opts) -> None:
    if not opts.api_url:
        raise SystemExit("--pending는 YT_SHEET_API_URL(Apps Script 웹앱 URL)이 필요합니다.")
    inbox = _get_sheet(opts.api_url, "Inbox")
    pending = [r for r in inbox if str(r.get("status", "")).strip().lower() == "pending"]
    if opts.limit:
        pending = pending[: opts.limit]
    print(f"대기열 pending {len(pending)}건")
    for r in pending:
        rid = str(r.get("request_id") or r.get("id") or "")
        url = str(r.get("url") or "")
        try:
            opts.cards = int(r.get("cards") or opts.cards)
        except Exception:
            pass
        try:
            result = process_url(url, opts)
            status = "done" if result in ("done", "skipped") else result
            sheet_update(opts.api_url, "Inbox", rid,
                         {"status": status, "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"), "error": ""})
        except Exception as e:
            print(f"[오류] {url}: {e}", file=sys.stderr)
            if rid:
                sheet_update(opts.api_url, "Inbox", rid,
                             {"status": "error", "error": clip(str(e), 200),
                              "processed_at": time.strftime("%Y-%m-%d %H:%M:%S")})


def process_from_cards_json(path: Path, opts) -> None:
    """AI가 만든 카드 JSON 파일(또는 시연 샘플)을 검증해 행으로 변환해 적재 (API 호출 없음)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    cards = data.get("cards") or data
    video_id = opts.video_id or extract_video_id(str(data.get("source_url", "")))
    meta = get_metadata(video_id)
    transcript_text = json.dumps(cards, ensure_ascii=False)
    ai = {"topic": data.get("topic", ""), "conclusion": data.get("conclusion", ""), "cards": cards}
    rows = build_rows(video_id, meta, ai, transcript_text, opts.cards, "draft" if opts.draft else "published")
    print(f"카드 {len(rows)}장 변환 완료")
    for r in rows:
        print(f" {r['card_no']:>2}. [{r['card_type']}] {r['title']}")
    if opts.dry_run:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return
    n = csv_append(rows, opts.csv, opts.force)
    print(f"CSV 저장 +{n}행 → {opts.csv}")
    if opts.api_url:
        print(sheet_append(opts.api_url, rows))


def main(argv=None) -> int:
    load_env()
    ap = argparse.ArgumentParser(description="YouTube URL → 자막 → AI 카드 요약 → 구글 시트 적재")
    ap.add_argument("url", nargs="?", help="유튜브 URL (youtu.be / watch / shorts 모두 가능)")
    ap.add_argument("--pending", action="store_true", help="폰 인박스(Inbox 탭)의 pending URL 일괄 처리")
    ap.add_argument("--limit", type=int, default=0, help="--pending 처리 최대 건수 (기본 전체)")
    ap.add_argument("--transcript-only", action="store_true", help="자막만 가져와 출력 (AI 호출 없음)")
    ap.add_argument("--from-cards-json", type=Path, default=None, help="AI 카드 JSON 파일에서 바로 적재")
    ap.add_argument("--video-id", default="", help="--from-cards-json용 video_id (없으면 JSON의 source_url에서 추출)")
    ap.add_argument("--cards", type=int, default=7, help="표지 포함 총 카드 수 (3~10, 기본 7)")
    ap.add_argument("--provider", default="auto", choices=["auto", "gemini", "openai"])
    ap.add_argument("--model", default=None)
    ap.add_argument("--api-url", default=os.getenv("YT_SHEET_API_URL", "") or DEFAULT_API_URL, help="Apps Script 웹앱 URL (기본: 기존 배포 URL, 환경변수 YT_SHEET_API_URL로 변경 가능)")
    ap.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    ap.add_argument("--dry-run", action="store_true", help="미리보기만, 어디에도 쓰지 않음")
    ap.add_argument("--draft", action="store_true", help="status=draft로 저장 (앱에 표시 안 됨)")
    ap.add_argument("--force", action="store_true", help="중복 video_id도 재처리/덮어쓰기")
    opts = ap.parse_args(argv)

    if opts.from_cards_json:
        process_from_cards_json(opts.from_cards_json, opts)
    elif opts.pending:
        process_pending(opts)
    elif opts.url:
        print(f"결과: {process_url(opts.url, opts)}")
    else:
        ap.print_help()
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
