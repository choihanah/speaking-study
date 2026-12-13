# ▶ YouTube 카드 노트 사용설명서

나중에 문제가 생겼을 때 이 문서만 보고 확인·복구할 수 있게 정리한 문서입니다.

## 0. 시스템 구성 한눈에 보기

서버는 3개로 나뉩니다. 하나가 죽어도 나머지는 살아있습니다.

| # | 서버 | 역할 | 꺼져도 되는 때 |
|---|---|---|---|
| 1 | **GitHub Pages** | 폰에 `youtube.html` 페이지를 보여줌 | ❌ 꺼지면 페이지 자체가 안 열림 |
| 2 | **구글 Apps Script + 구글 시트** | 카드 데이터 저장/전달 (기존 시트의 `YouTubeNotes` 탭) | ⚠️ 꺼지면 마지막 샘플 카드만 보임 |
| 3 | **본인 PC** | 자막→AI 요약→시트 적재 스크립트 실행 | ✅ 평소엔 꺼져 있어도 됨 (작업할 때만 켬) |

흐름: 폰(인박스 등록) → PC 스크립트 실행 → 구글 시트 저장 → 폰 새로고침 시 카드 표시

## 1. 한 번에 점검하기 (가장 쉬움)

PC에서 아래 명령어 하나로 3개 서버 상태를 확인할 수 있습니다.

```powershell
cd C:\Users\hanah\.gemini\antigravity\scratch\speaking-study
python scripts\check_servers.py
```

결과 예시:
```
[OK]   GitHub Pages (youtube.html): 응답 200 — 폰에서 페이지가 열립니다
[OK]   Apps Script GET YouTubeNotes: ok=true, 8행
[OK]   .env API 키: 있음 (길이 53자, AIza****1234)
[INFO] 로컬 미리보기 서버(8765): 꺼져 있음 (개발용, 폰 사용과 무관)
```

`FAIL`이 나오면 아래 해당 항목의 절을 보고 조치하세요.

## 2. GitHub Pages 점검 / 살리기

**확인법**
- 브라우저에서 https://choihanah.github.io/speaking-study/youtube.html 접속
- 열리면 정상. `404`면 배포 중이거나 배포 실패입니다.

**살리기**
1. 잠시 기다렸다가 다시 접속 (배포에 1~2분 걸림)
2. 그래도 안 되면 https://github.com/choihanah/speaking-study > **Actions** 탭에서 최근 배포 상태 확인
3. 여전히 실패면 PC에서 빈 커밋을 푸시해 재배포 트리거:
   ```powershell
   git commit --allow-empty -m "redeploy pages"
   git push origin main
   ```

## 3. 구글 Apps Script / 시트 점검 / 살리기

**확인법**
1. 구글 시트를 열고 `YouTubeNotes` 탭이 있는지, 카드 행이 쌓였는지 확인
2. 브라우저에서 아래 주소 접속 (Apps Script 웹앱 URL 뒤에 `?sheet=YouTubeNotes` 붙이기):
   ```
   https://script.google.com/macros/s/.../exec?sheet=YouTubeNotes
   ```
   `{"ok":true,...}`가 나오면 정상. `ok:false`면 error 문구를 읽고 아래 조치.

**살리기**
1. 시트 메뉴 **확장 프로그램 → Apps Script** 편집기 열기
2. 코드가 최신 통합본(`scripts/apps_script.gs`)인지 확인 (다르면 전체 교체)
3. **배포 → 배포 관리 → 수정(연필 아이콘) → 새 버전**으로 배포
   - 실행 사용자: 나(Me) / 액세스 권한: 모든 사용자(Anyone) 확인
4. ⚠️ **새 배포를 만들면 URL이 바뀌므로**, 배포 관리에서 기존 버전을 새 버전으로 교체하세요 (URL 유지)

**자주 있는 증상**
- 페이지에서 샘플 카드만 보이고 새로 넣은 카드가 안 보임 → 이 서버 문제이거나 시트에 카드가 아직 없음. 위 방법으로 `ok` 확인 후, PC에서 `--pending` 실행 여부 확인
- `YouTubeNotes` 탭 자체가 없음 → 정상일 수 있음 (PC 스크립트가 첫 적재 시 자동 생성). 단, Apps Script 통합본 배포 후에만 자동 생성됩니다.

## 4. PC 스크립트 점검 / 다시 실행하기

평소에는 "서버를 켜는" 개념이 없습니다. 필요할 때 명령어를 실행하면 됩니다.

**확인법 (단계별)**
```powershell
cd C:\Users\hanah\.gemini\antigravity\scratch\speaking-study

# 1) 파이썬 확인
python --version

# 2) 자막만 가져오기 (AI 호출 없음, 무료)
python scripts\youtube_to_sheet.py "https://youtu.be/영상ID" --transcript-only

# 3) AI 요약 미리보기 (시트에 쓰지 않음)
python scripts\youtube_to_sheet.py "https://youtu.be/영상ID" --dry-run
```

**증상별 조치**

| 증상 | 원인 / 조치 |
|---|---|
| `GEMINI_API_KEY가 없습니다` | `.env` 파일 위치/내용 확인. 폴더 루트의 `.env`에 `GEMINI_API_KEY=발급받은키` 한 줄이 있어야 함 |
| `401/403` 에러 | 키가 잘못됐거나 만료됨 → AI Studio에서 새 키 발급 후 `.env` 교체 |
| `429` 에러 | 무료 하루 한도 초과 → 내일 다시 하거나, `.env`에 `GEMINI_MODEL=`을 다른 Flash 모델로 변경 |
| `모델을 찾을 수 없음(404)` | `.env`에 `GEMINI_MODEL=사용 중인 모델명`으로 최신 모델 지정 |
| 자막을 가져올 수 없음 | 그 영상에 자막이 없는 경우. 다른 영상 시도 (스크립트 문제 아님) |
| 시트 적재 실패 (`ok:false`) | Apps Script 통합본 배포가 안 됨 → 3절 참조 |
| `yt-dlp` 버전 경고 | 무시 가능. 반복되면 `pip install -U yt-dlp youtube-transcript-api` |

## 5. 로컬 미리보기 서버 (개발용, 선택)

`http://127.0.0.1:8765/...`로 PC에서 페이지를 미리 볼 때 쓰는 임시 서버입니다. **폰 사용과는 무관합니다** (폰은 GitHub Pages를 봅니다).

**켜기** (PowerShell 새 창에서)
```powershell
cd C:\Users\hanah\.gemini\antigravity\scratch\speaking-study\docs
python -m http.server 8765 --bind 127.0.0.1
```

**끄기**
- 켜둔 창에서 `Ctrl + C`
- 또는 포트로 찾기:
  ```powershell
  Get-NetTCPConnection -LocalPort 8765 -State Listen
  Stop-Process -Id <위에서 나온 PID>
  ```

## 6. 폰에서 안 보일 때 체크 순서

1. 페이지 자체가 안 열림 → **2절 GitHub Pages**
2. 페이지는 열리는데 샘플(예기치 못한 무지의 미덕)만 보임 → **3절 Apps Script/시트**
3. 새로 넣은 카드만 안 보임 → PC에서 `--pending` 실행했는지 확인, 시트에서 해당 행의 `status`가 `published`인지 확인 (비어있거나 `published`여야 표시됨)
4. 완료 체크가 저장 안 됨 → 새로고침이 필요할 수 있음. 그래도 안 되면 Apps Script 연결 상태(3절) 확인

## 7. 일상 작업 요약

**영상 추가하기**
1. 폰: 유튜브 앱 → 공유 → 링크 복사 → `youtube.html` → `＋ 새 영상 추가` → 대기열에 추가
2. PC: `python scripts\youtube_to_sheet.py --pending`
3. 폰: 페이지 새로고침 → 새 카드 확인

**바로 처리하기 (PC에서 링크 입력)**
```powershell
python scripts\youtube_to_sheet.py "https://youtu.be/영상ID" --cards 7
```

## 8. 주요 주소/파일

| 항목 | 위치 |
|---|---|
| 폰 접속 주소 | https://choihanah.github.io/speaking-study/youtube.html |
| 말하기 앱 홈 | https://choihanah.github.io/speaking-study/ |
| 소스 폴더 | `C:\Users\hanah\.gemini\antigravity\scratch\speaking-study` |
| 자동화 스크립트 | `scripts\youtube_to_sheet.py` |
| 상태 점검 스크립트 | `scripts\check_servers.py` |
| Apps Script 통합본 | `scripts\apps_script.gs` |
| API 키 설정 | `.env` (루트 폴더, GitHub에 안 올라감) |
| 카드 데이터 | 구글 시트 `YouTubeNotes` 탭 |
