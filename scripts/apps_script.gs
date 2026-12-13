/**
 * [통합본] 명상록/말하기 + 유튜브 카드 노트 공용 백엔드 (기존 스프레드시트 탭 추가 방식)
 * - 기존 Speaking/Meditations GET·진도 POST 동작은 그대로 유지합니다.
 * - 추가: POST action=queue (폰 인박스) / upsert (PC 스크립트 카드 적재) / update (범용 수정)
 * - YouTubeNotes·Inbox 탭이 없으면 upsert/queue 시 자동 생성됩니다.
 * - 기존 프로젝트에 이 파일로 교체 후 [배포 관리]에서 새 버전을 배포하면 URL이 유지됩니다.
 *
 * 《명상록》 4중 학습 모바일 웹앱 <-> Google Sheets 양방향 동기화 백엔드
 *
 * [설치 방법]
 * 1. Google Sheets에서 `output/meditations_sheets.csv`를 가져오기(Import) 합니다.
 * 2. 상단 메뉴 [확장 프로그램] -> [Apps Script]를 엽니다.
 * 3. 이 파일의 전체 내용을 붙여넣고 저장(Ctrl+S)합니다.
 * 4. 우측 상단 [배포] -> [새 배포] -> 유형: [웹 앱] 선택
 *    - 실행 사용자: 나(Me)
 *    - 액세스 권한: 모든 사용자(Anyone)
 * 5. 생성된 웹 앱 URL(`https://script.google.com/macros/s/.../exec`)을 복사하여
 *    모바일 웹앱의 [설정(⚙)]에 붙여넣습니다.
 */

// 특정 시트 이름을 고정하려면 아래에 입력 (비워두면 첫 번째 시트를 자동 사용)
const PREFERRED_SHEET_NAME = 'Meditations';
// 독립형 Apps Script(script.google.com)에서도 바로 동작하도록 시트 ID를 지정합니다.
const SPREADSHEET_ID = '1hLd_d12UsHTAFII-IBweNUwGUdZSLd9RWtGGzumJ570';

const EXPECTED_HEADERS = [
  'id',
  'en_text',
  'ko_trans',
  'hanja_breakdown',
  'eng_etymology',
  'system_analogy',
  'completed',
  'study_date',
  'my_note',
];

function getTargetSheet_(requestedName) {
  const ss = SPREADSHEET_ID
    ? SpreadsheetApp.openById(SPREADSHEET_ID)
    : SpreadsheetApp.getActiveSpreadsheet();
  const targetName = String(requestedName || PREFERRED_SHEET_NAME || '').trim();
  if (targetName) {
    const named = ss.getSheetByName(targetName);
    if (named) return named;
  }
  // 유튜브 탭이 아직 없으면 첫 시트로 폴백하지 않음 (엉뚱한 시트 반환 방지)
  if (targetName === 'YouTubeNotes' || targetName === 'Inbox') return null;
  return ss.getSheets()[0];
}

function jsonResponse_(payload) {
  return ContentService.createTextOutput(JSON.stringify(payload)).setMimeType(
    ContentService.MimeType.JSON
  );
}

function normalizeBoolean_(val) {
  if (val === true) return true;
  if (val === false || val === '' || val === null || val === undefined) return false;
  const s = String(val).trim().toUpperCase();
  return s === 'TRUE' || s === '1' || s === 'YES' || s === 'Y';
}

function formatDateValue_(val) {
  if (!val) return '';
  if (val instanceof Date && !isNaN(val.getTime())) {
    return Utilities.formatDate(val, Session.getScriptTimeZone() || 'Asia/Seoul', 'yyyy-MM-dd');
  }
  return String(val).trim();
}

function todayKst_() {
  return Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd');
}

const YOUTUBE_HEADERS = [
  'id', 'video_id', 'source_url', 'channel', 'video_title', 'topic',
  'card_no', 'card_type', 'theme', 'chapter', 'title', 'one_line',
  'key_points', 'quote', 'before', 'after', 'action', 'timestamp',
  'completed', 'study_date', 'my_note', 'status', 'created_at',
];
const INBOX_HEADERS = [
  'request_id', 'url', 'video_id', 'cards', 'status', 'error', 'created_at', 'processed_at',
];

function openSpreadsheet_() {
  return SPREADSHEET_ID
    ? SpreadsheetApp.openById(SPREADSHEET_ID)
    : SpreadsheetApp.getActiveSpreadsheet();
}

function ensureSheet_(name, headers) {
  const ss = openSpreadsheet_();
  let sheet = ss.getSheetByName(name);
  if (!sheet) {
    sheet = ss.insertSheet(name);
    sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
    return sheet;
  }
  // 기존 탭이 있어도 1행 헤더가 없으면(빈 탭 등) 헤더를 채운다.
  // 1행에 이미 데이터가 있으면 덮어쓰지 않고 행을 삽입해 헤더 행을 위에 만든다.
  const firstRow = sheet.getRange(1, 1, 1, headers.length).getValues()[0].map((h) => String(h).trim());
  if (firstRow[0] !== headers[0]) {
    if (firstRow.some((v) => v !== '')) sheet.insertRowBefore(1);
    sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
  }
  SpreadsheetApp.flush();
  return sheet;
}

function readHeaders_(sheet) {
  const lastCol = Math.max(sheet.getLastColumn(), 1);
  return sheet.getRange(1, 1, 1, lastCol).getValues()[0].map((h) => String(h).trim());
}

function findRowById_(sheet, headers, id) {
  const idIdx = headers.indexOf('id') >= 0 ? headers.indexOf('id') : headers.indexOf('request_id');
  const colId = idIdx + 1;
  const lastRow = sheet.getLastRow();
  if (colId < 1 || lastRow < 2) return -1;
  const vals = sheet.getRange(2, colId, lastRow - 1, 1).getValues();
  for (let i = 0; i < vals.length; i++) {
    if (String(vals[i][0]).trim() === String(id).trim()) return i + 2;
  }
  return -1;
}

function upsertObject_(sheet, headers, obj) {
  const id = String(obj.id || obj.request_id || '').trim();
  if (!id) throw new Error('id가 없는 행입니다.');
  const row = findRowById_(sheet, headers, id);
  const values = headers.map((h) => {
    if (h === 'completed' && obj[h] !== undefined) return normalizeBoolean_(obj[h]);
    return obj[h] === undefined || obj[h] === null ? '' : String(obj[h]);
  });
  if (row === -1) {
    sheet.appendRow(values);
    return sheet.getLastRow();
  }
  sheet.getRange(row, 1, 1, headers.length).setValues([values]);
  return row;
}

function updateFields_(sheet, headers, id, payload) {
  const row = findRowById_(sheet, headers, id);
  if (row === -1) throw new Error('해당 id를 찾을 수 없습니다: ' + id);
  const updated = {};
  headers.forEach((h, idx) => {
    if (h === 'id' || h === 'request_id') return;
    // 'action'은 명령어(action:"update")와 카드 컬럼이 겹치므로 명령 모드에서는 건드리지 않는다
    if (h === 'action' && payload.action === 'update') return;
    if (!Object.prototype.hasOwnProperty.call(payload, h)) return;
    const v = h === 'completed' ? normalizeBoolean_(payload[h]) : String(payload[h] || '');
    sheet.getRange(row, idx + 1).setValue(v);
    updated[h] = v;
  });
  if (Object.prototype.hasOwnProperty.call(payload, 'completed') &&
      !Object.prototype.hasOwnProperty.call(payload, 'study_date') &&
      headers.indexOf('study_date') >= 0) {
    const done = normalizeBoolean_(payload.completed);
    const d = done ? todayKst_() : '';
    sheet.getRange(row, headers.indexOf('study_date') + 1).setValue(d);
    updated.study_date = d;
  }
  return { row: row, updated: updated };
}


/**
 * GET 요청: 시트의 모든 학습 구절 행을 JSON 배열로 반환합니다.
 * 응답 형식: { ok: true, count: N, items: [ { id, en_text, ... }, ... ] }
 */
function doGet(e) {
  try {
    const requestedSheet = e && e.parameter && e.parameter.sheet ? String(e.parameter.sheet).trim() : '';
    const sheet = getTargetSheet_(requestedSheet);
    if (!sheet) {
      return jsonResponse_({ ok: true, count: 0, items: [] });
    }
    const lastRow = sheet.getLastRow();
    const lastCol = sheet.getLastColumn();

    if (lastRow < 2 || lastCol < 1) {
      return jsonResponse_({ ok: true, count: 0, items: [] });
    }

    const values = sheet.getRange(1, 1, lastRow, lastCol).getValues();
    const headers = values[0].map((h) => String(h).trim());

    const items = [];
    for (let r = 1; r < values.length; r++) {
      const row = values[r];
      const obj = {};
      for (let c = 0; c < headers.length; c++) {
        const key = headers[c];
        if (!key) continue;
        const cell = row[c];
        if (key === 'completed') {
          obj[key] = normalizeBoolean_(cell);
        } else if (key === 'study_date') {
          obj[key] = formatDateValue_(cell);
        } else {
          obj[key] = cell === null || cell === undefined ? '' : String(cell);
        }
      }
      if ((obj.id && String(obj.id).trim() !== '') || (obj.request_id && String(obj.request_id).trim() !== '')) {
        items.push(obj);
      }
    }

    return jsonResponse_({
      ok: true,
      count: items.length,
      items: items,
    });
  } catch (err) {
    return jsonResponse_({
      ok: false,
      error: String(err && err.message ? err.message : err),
    });
  }
}

/**
 * POST 요청: 특정 id의 completed, study_date, my_note 값을 시트에 업데이트합니다.
 * CORS 프리플라이트를 피하기 위해 클라이언트에서 Content-Type: text/plain 으로 JSON 문자열을 전송해도 정상 파싱됩니다.
 *
 * 요청 본문 예시:
 * {
 *   "id": "Book 2-1",
 *   "completed": true,
 *   "study_date": "2026-12-08",
 *   "my_note": "타인의 무지를 시스템 예외로 처리하자."
 * }
 */
function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(15000);

    if (!e || !e.postData || !e.postData.contents) {
      return jsonResponse_({ ok: false, error: '요청 본문(postData)이 비어 있습니다.' });
    }

    const payload = JSON.parse(e.postData.contents);
    const action_ = String(payload.action || '').trim();
    if (action_ === 'queue') {
      const inboxSheet = ensureSheet_('Inbox', INBOX_HEADERS);
      const url = String(payload.url || '').trim();
      if (!url) return jsonResponse_({ ok: false, error: 'url이 누락되었습니다.' });
      const m = url.match(/(?:v=|youtu\.be\/|shorts\/|live\/|embed\/|)([A-Za-z0-9_-]{11})/);
      const now = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss');
      const requestId = 'REQ-' + Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyyMMddHHmmss') +
        '-' + Math.floor(Math.random() * 100000);
      inboxSheet.appendRow([requestId, url, m ? m[1] : '', String(payload.cards || 7), 'pending', '', now, '']);
      SpreadsheetApp.flush();
      return jsonResponse_({ ok: true, request_id: requestId, status: 'pending' });
    }
    if (action_ === 'upsert') {
      const sheetName = String(payload.sheet || 'YouTubeNotes').trim();
      const expected = sheetName === 'Inbox' ? INBOX_HEADERS : YOUTUBE_HEADERS;
      const targetSheet = ensureSheet_(sheetName, expected);
      const headers = readHeaders_(targetSheet);
      const items = Array.isArray(payload.items) ? payload.items : [];
      let count = 0;
      items.forEach((it) => { upsertObject_(targetSheet, headers, it); count++; });
      SpreadsheetApp.flush();
      return jsonResponse_({ ok: true, count: count });
    }
    if (action_ === 'update') {
      const sheetName = String(payload.sheet || 'YouTubeNotes').trim();
      const targetSheet = getTargetSheet_(sheetName);
      if (!targetSheet) return jsonResponse_({ ok: false, error: '시트를 찾을 수 없습니다: ' + sheetName });
      const headers = readHeaders_(targetSheet);
      const targetId = String(payload.id || payload.request_id || '').trim();
      if (!targetId) return jsonResponse_({ ok: false, error: 'id가 누락되었습니다.' });
      const res = updateFields_(targetSheet, headers, targetId, payload);
      SpreadsheetApp.flush();
      return jsonResponse_({ ok: true, row: res.row, updated: res.updated });
    }

    const targetId = String(payload.id || '').trim();
    if (!targetId) {
      return jsonResponse_({ ok: false, error: '필수 필드 id가 누락되었습니다.' });
    }

    const requestedSheet = String(
      payload.sheet || (e && e.parameter && e.parameter.sheet) || ''
    ).trim();
    const sheet = getTargetSheet_(requestedSheet);
    const lastRow = sheet.getLastRow();
    const lastCol = sheet.getLastColumn();

    if (lastRow < 2) {
      return jsonResponse_({ ok: false, error: '시트에 데이터가 없습니다.' });
    }

    const headers = sheet
      .getRange(1, 1, 1, lastCol)
      .getValues()[0]
      .map((h) => String(h).trim());

    const colId = headers.indexOf('id') + 1;
    const colCompleted = headers.indexOf('completed') + 1;
    const colStudyDate = headers.indexOf('study_date') + 1;
    const colMyNote = headers.indexOf('my_note') + 1;

    if (colId === 0) {
      return jsonResponse_({ ok: false, error: '시트 헤더에 id 컬럼이 없습니다.' });
    }

    // id 컬럼 전체를 한 번에 읽어 행 인덱스 탐색
    const idValues = sheet.getRange(2, colId, lastRow - 1, 1).getValues();
    let targetRow = -1;
    for (let i = 0; i < idValues.length; i++) {
      if (String(idValues[i][0]).trim() === targetId) {
        targetRow = i + 2;
        break;
      }
    }

    if (targetRow === -1) {
      return jsonResponse_({ ok: false, error: '해당 id를 시트에서 찾을 수 없습니다: ' + targetId });
    }

    const updated = { id: targetId };

    if (Object.prototype.hasOwnProperty.call(payload, 'completed') && colCompleted > 0) {
      const isDone = normalizeBoolean_(payload.completed);
      sheet.getRange(targetRow, colCompleted).setValue(isDone);
      updated.completed = isDone;

      // study_date가 명시되지 않았으면 완료 시 오늘 날짜, 해제 시 빈칸으로 자동 처리
      if (!Object.prototype.hasOwnProperty.call(payload, 'study_date') && colStudyDate > 0) {
        const autoDate = isDone ? todayKst_() : '';
        sheet.getRange(targetRow, colStudyDate).setValue(autoDate);
        updated.study_date = autoDate;
      }
    }

    if (Object.prototype.hasOwnProperty.call(payload, 'study_date') && colStudyDate > 0) {
      const dateStr = String(payload.study_date || '').trim();
      sheet.getRange(targetRow, colStudyDate).setValue(dateStr);
      updated.study_date = dateStr;
    }

    if (Object.prototype.hasOwnProperty.call(payload, 'my_note') && colMyNote > 0) {
      const noteStr = String(payload.my_note || '');
      sheet.getRange(targetRow, colMyNote).setValue(noteStr);
      updated.my_note = noteStr;
    }

    SpreadsheetApp.flush();

    return jsonResponse_({
      ok: true,
      row: targetRow,
      updated: updated,
    });
  } catch (err) {
    return jsonResponse_({
      ok: false,
      error: String(err && err.message ? err.message : err),
    });
  } finally {
    try {
      lock.releaseLock();
    } catch (_) {}
  }
}
