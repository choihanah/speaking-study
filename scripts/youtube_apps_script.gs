/**
 * YouTube 카드 노트 <-> Google Sheets (새 스프레드시트 전용) 백엔드
 * ※ 현재 권장 방식은 기존 시트 탭 추가 + scripts/apps_script.gs 통합본입니다. 이 파일은 독립 배포가 필요할 때만 사용하세요.
 *
 * [설치 방법]
 * 1. 구글 드라이브에서 새 스프레드시트 "YouTube Card Notes"를 만듭니다.
 *    (기존 Speaking/Meditations 시트와 분리하는 게 목적입니다)
 * 2. 첫 행 헤더는 output/youtube_sheets.csv 첫 줄을 붙여넣습니다.
 *    - 탭 이름: YouTubeNotes
 *    - 인박스 탭 이름: Inbox (스크립트가 없으면 자동 생성)
 * 3. 스프레드시트 URL에서 ID(…/d/<ID>/edit)를 복사해 아래 SPREADSHEET_ID에 넣습니다.
 * 4. [확장 프로그램] -> [Apps Script]에 이 파일 전체를 붙여넣고 저장합니다.
 * 5. [배포] -> [새 배포] -> 유형 [웹 앱]
 *    - 실행 사용자: 나(Me) / 액세스 권한: 모든 사용자(Anyone)
 * 6. 발급 URL(…/exec)을 youtube.html 설정(⚙)과
 *    PC 스크립트 .env의 YT_SHEET_API_URL에 입력합니다.
 *
 * [API]
 * GET  ?sheet=YouTubeNotes        → {ok,count,items:[…]}  (published + draft 전부, 클라이언트가 필터)
 * POST {action:"queue", url, cards} → Inbox 탭에 pending 행 추가 (폰 인박스 폼용)
 * POST {action:"upsert", sheet:"YouTubeNotes", items:[{id,…}]} → id 기준 삽입/수정 (PC 스크립트용)
 * POST {action:"update", sheet, id, completed, study_date, …} → 해당 행 필드 수정 (진도/상태)
 * POST (action 없음) {id, completed, study_date, my_note} → 레거시 진도 업데이트
 *
 * 선택 보안: 스크립트 속성 API_TOKEN을 설정하면 모든 POST에 token 필드가 일치해야 합니다.
 */

const SPREADSHEET_ID = '여기에_새_스프레드시트_ID_입력';
const YT_SHEET_NAME = 'YouTubeNotes';
const INBOX_SHEET_NAME = 'Inbox';

const YOUTUBE_HEADERS = [
  'id', 'video_id', 'source_url', 'channel', 'video_title', 'topic',
  'card_no', 'card_type', 'theme', 'chapter', 'title', 'one_line',
  'key_points', 'quote', 'before', 'after', 'action', 'timestamp',
  'completed', 'study_date', 'my_note', 'status', 'created_at',
];
const INBOX_HEADERS = [
  'request_id', 'url', 'video_id', 'cards', 'status', 'error', 'created_at', 'processed_at',
];

function spreadsheet_() {
  return SpreadsheetApp.openById(SPREADSHEET_ID);
}

function ensureSheet_(name, headers) {
  const ss = spreadsheet_();
  let sheet = ss.getSheetByName(name);
  if (!sheet) {
    sheet = ss.insertSheet(name);
    sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
    return sheet;
  }
  if (sheet.getLastRow() === 0) {
    sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
  }
  return sheet;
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

function checkToken_(payload) {
  const expected = PropertiesService.getScriptProperties().getProperty('API_TOKEN');
  if (expected && String(payload.token || '') !== expected) {
    throw new Error('token이 일치하지 않습니다.');
  }
}

function readHeaders_(sheet) {
  const lastCol = Math.max(sheet.getLastColumn(), 1);
  return sheet.getRange(1, 1, 1, lastCol).getValues()[0].map((h) => String(h).trim());
}

function findRowById_(sheet, headers, id) {
  const colId = headers.indexOf('id') >= 0 ? headers.indexOf('id') + 1 : headers.indexOf('request_id') + 1;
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
    if (!Object.prototype.hasOwnProperty.call(payload, h)) return;
    const v = h === 'completed' ? normalizeBoolean_(payload[h]) : String(payload[h] || '');
    sheet.getRange(row, idx + 1).setValue(v);
    updated[h] = v;
  });
  // 레거시 호환: completed만 오면 study_date 자동 처리
  if (Object.prototype.hasOwnProperty.call(payload, 'completed') &&
      !Object.prototype.hasOwnProperty.call(payload, 'study_date') &&
      headers.indexOf('study_date') >= 0) {
    const done = normalizeBoolean_(payload.completed);
    const d = done ? Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd') : '';
    sheet.getRange(row, headers.indexOf('study_date') + 1).setValue(d);
    updated.study_date = d;
  }
  return { row: row, updated: updated };
}

function doGet(e) {
  try {
    const requested = String((e && e.parameter && e.parameter.sheet) || YT_SHEET_NAME).trim();
    const sheet = spreadsheet_().getSheetByName(requested);
    if (!sheet || sheet.getLastRow() < 2) {
      return jsonResponse_({ ok: true, count: 0, items: [] });
    }
    const values = sheet.getRange(1, 1, sheet.getLastRow(), sheet.getLastColumn()).getValues();
    const headers = values[0].map((h) => String(h).trim());
    const items = [];
    for (let r = 1; r < values.length; r++) {
      const obj = {};
      headers.forEach((h, c) => {
        if (!h) return;
        const cell = values[r][c];
        if (h === 'completed') obj[h] = normalizeBoolean_(cell);
        else if (h === 'study_date') obj[h] = formatDateValue_(cell);
        else obj[h] = cell === null || cell === undefined ? '' : String(cell);
      });
      if (obj.id || obj.request_id) items.push(obj);
    }
    return jsonResponse_({ ok: true, count: items.length, items: items });
  } catch (err) {
    return jsonResponse_({ ok: false, error: String(err && err.message ? err.message : err) });
  }
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(15000);
    if (!e || !e.postData || !e.postData.contents) {
      return jsonResponse_({ ok: false, error: '요청 본문이 비어 있습니다.' });
    }
    const payload = JSON.parse(e.postData.contents);
    checkToken_(payload);
    const action = String(payload.action || 'update').trim();

    if (action === 'queue') {
      const sheet = ensureSheet_(INBOX_SHEET_NAME, INBOX_HEADERS);
      const url = String(payload.url || '').trim();
      if (!url) return jsonResponse_({ ok: false, error: 'url이 누락되었습니다.' });
      const m = url.match(/(?:v=|youtu\.be\/|shorts\/|live\/|embed\/)([A-Za-z0-9_-]{11})/);
      const now = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss');
      const requestId = 'REQ-' + Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyyMMddHHmmss') +
        '-' + Math.floor(Math.random() * 100000);
      sheet.appendRow([requestId, url, m ? m[1] : '', String(payload.cards || 7),
        'pending', '', now, '']);
      return jsonResponse_({ ok: true, request_id: requestId, status: 'pending' });
    }

    if (action === 'upsert') {
      const sheetName = String(payload.sheet || YT_SHEET_NAME).trim();
      const expected = sheetName === INBOX_SHEET_NAME ? INBOX_HEADERS : YOUTUBE_HEADERS;
      const sheet = ensureSheet_(sheetName, expected);
      const headers = readHeaders_(sheet);
      const items = Array.isArray(payload.items) ? payload.items : [];
      let count = 0;
      items.forEach((it) => { upsertObject_(sheet, headers, it); count++; });
      SpreadsheetApp.flush();
      return jsonResponse_({ ok: true, count: count });
    }

    // update (레거시 진도 포함)
    const sheetName = String(payload.sheet || YT_SHEET_NAME).trim();
    const sheet = spreadsheet_().getSheetByName(sheetName);
    if (!sheet) return jsonResponse_({ ok: false, error: '시트를 찾을 수 없습니다: ' + sheetName });
    const headers = readHeaders_(sheet);
    const targetId = String(payload.id || payload.request_id || '').trim();
    if (!targetId) return jsonResponse_({ ok: false, error: 'id가 누락되었습니다.' });
    const res = updateFields_(sheet, headers, targetId, payload);
    SpreadsheetApp.flush();
    return jsonResponse_({ ok: true, row: res.row, updated: res.updated });
  } catch (err) {
    return jsonResponse_({ ok: false, error: String(err && err.message ? err.message : err) });
  } finally {
    try { lock.releaseLock(); } catch (_) {}
  }
}
