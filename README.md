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
