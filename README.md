# 🎤 말 잘하기 30일 실전 트레이닝 웹앱

보고·설득, 회의·협상, 일상·대화, 발표·스피치, 감정·갈등까지 **하루 1상황 × 30일 종합 스피치 트레이닝** 모바일 웹앱입니다.

### 핵심 기능
1. **⏱️ 60초 실전 스피치 타이머**: 오늘의 상황을 보고 입 밖으로 직접 말해 보는 출력 훈련
2. **🪜 4단계 실전 카드**: 핵심 공식 → Before/After 비교 → 모범 스크립트 → 1분 응용 퀘스트
3. **🔊 한국어 신경망 성우 음성**: 30개 모범 스크립트의 자연스러운 억양·속도 바로 듣기
4. **📊 Google Sheets(`Speaking` 탭) 실시간 연동**: 연습 완료 체크 & 나만의 한 마디 메모 자동 저장
5. **📝 `my-notes/` 폴더**: 내가 정리한 말하기 자료를 넣어두면 앱과 시트에 쉽게 추가 가능

---

## 📁 폴더 구조

```text
speaking-study/
├── my-notes/                  # 내가 따로 모은 말하기 자료 넣는 곳
├── data/
│   └── speaking_curated.json  # 30일 커리큘럼 원본 데이터
├── output/
│   └── speaking_sheets.csv    # Google Sheets (Speaking 탭) 업로드용 CSV
├── scripts/
│   ├── build_csv.py           # JSON -> CSV 변환기
│   ├── generate_audio.py      # 한국어 신경망 성우 MP3 생성기
│   └── apps_script.gs         # Meditations + Speaking 공용 다중 탭 백엔드
└── docs/
    ├── index.html             # GitHub Pages 모바일 웹앱
    ├── lessons_data.js        # 오프라인 내장 30강 데이터
    └── audio/                 # 30개 한국어 모범 음성 MP3
```

---

## ▶ YouTube 카드 노트 (기존 시트 탭 추가)

폰으로 본 유튜브 영상을 카드뉴스로 정리해 보는 기능입니다. 기존 스프레드시트에 **`YouTubeNotes` 탭**을 추가해 쓰고, 기존 Apps Script 배포 URL을 그대로 재사용합니다. (탭/인박스는 스크립트가 자동 생성)

### 흐름
폰 `youtube.html`에서 URL 추가(Inbox 탭 `pending`) → PC에서 스크립트 실행 → 자막 추출 → AI 요약(카드 JSON) → 검증 → 기존 시트 `YouTubeNotes` 탭에 행 적재 → 폰 새로고침 시 카드 표시

### 최초 1회 설정 (2~3분)
1. 기존 Apps Script 프로젝트에서 `scripts/apps_script.gs` **통합본**으로 교체 후 **[배포] → [배포 관리] → 수정(새 버전)** 배포 (새 배포 아님 → 기존 URL 유지)
2. `.env.example`을 `.env`로 복사해 `GEMINI_API_KEY`(또는 `OPENAI_API_KEY`)만 입력 (`YT_SHEET_API_URL`은 기본값=기존 URL이라 생략 가능)
3. (선택) 시트에 `YouTubeNotes` 탭을 미리 만들고 `output/youtube_sheets.csv` 가져오기 — 안 해도 스크립트가 생성함

### PC에서 실행
```powershell
# URL 하나로 바로 처리
python scripts/youtube_to_sheet.py "https://youtu.be/4OPydtgtxxM" --cards 7

# 폰 인박스 대기열 일괄 처리
python scripts/youtube_to_sheet.py --pending

# 미리보기만 / 자막만 테스트
python scripts/youtube_to_sheet.py "https://youtu.be/..." --dry-run
python scripts/youtube_to_sheet.py "https://youtu.be/..." --transcript-only
```

- 자막 원문은 시트에 저장하지 않고, 요약 카드(기본 표지 포함 7장, 최대 10장)만 저장합니다.
- 긴 영상은 구간 청크 요약 → 최종 선별(2단계)로 처리합니다.
- 시연 샘플: 블랙스완 「예기치 못한 무지의 미덕」 (`docs/youtube-demo.html`, `output/4OPydtgtxxM_cards.json`)
- 서버 확인/복구 방법: [`YOUTUBE_MANUAL.md`](./YOUTUBE_MANUAL.md) 참고, 또는 `python scripts/check_servers.py` 실행
