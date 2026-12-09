#!/usr/bin/env python3
"""
전체 목차(도서) -> 상세 목차(파트별 10장) 트리 구조의
캔바(Canva) 카드뉴스형 쇼츠 학습 데이터를 생성합니다.

- 1번 코스: 《유시민의 글쓰기 특강》 (PART 1~2: 각 10장 = 총 20장)
- 2번 코스: 《기자의 글쓰기 원칙편》 (PART 1~2: 각 10장 = 총 20장)
- 3번 코스: 《실전 스피치 30일》 (PART 1~3: 각 10장 = 총 30장)
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
CURATED_JSON = ROOT_DIR / "data" / "speaking_curated.json"
LESSONS_JS = ROOT_DIR / "docs" / "lessons_data.js"

# 1번 코스: 유시민의 글쓰기 특강 (PART 1 · 10장 + PART 2 · 10장)
YOO_LESSONS = [
    # ── PART 1. 논리와 주제의 철칙 (제1~4장, 10장) ──
    {
        "id": "YOO-01",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p1",
        "deck_title": "PART 1 · 논리와 주제의 철칙",
        "deck_sub": "제1~4장 · 주제·논증·반론·개요·팩트",
        "chapter": "제1장 · 글쓰기의 철칙",
        "category": "유시민 특강",
        "theme": "cream",
        "title": "한 문장으로 주제를 못 박아라",
        "sentence_structure": "결론(주제) 1문장 → 핵심 근거 2개",
        "grammar_fix": {
            "before": "회의가 좀 긴 것 같기도 하고 개선이 필요하지 않을까 생각합니다.",
            "after": "주간 회의를 30분으로 줄여야 합니다. 안건을 전날 공유하면 충분합니다.",
        },
        "logic_flow": [
            "결론부터 한 문장으로 선언하기",
            "'왜 그런가?' 객관적 이유 붙이기",
            "배경 설명과 사족 과감히 덜어내기",
        ],
        "script": "주간 회의를 30분으로 줄여야 합니다. 안건을 전날 공유하면 충분합니다.",
        "quest": "오늘 전할 핵심 말을 배경 설명 없이 결론 1문장으로 말해 보세요.",
    },
    {
        "id": "YOO-02",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p1",
        "deck_title": "PART 1 · 논리와 주제의 철칙",
        "deck_sub": "제1~4장 · 주제·논증·반론·개요·팩트",
        "chapter": "제1장 · 글쓰기의 철칙",
        "category": "유시민 특강",
        "theme": "sage",
        "title": "내 자랑이 아니라 청자의 이해가 목적이다",
        "sentence_structure": "상대가 아는 일상어 + 핵심 의미 1줄",
        "grammar_fix": {
            "before": "프로세스의 리던던시를 제거해 오퍼레이션 효율을 극대화했습니다.",
            "after": "중복 확인 단계를 없애 업무 처리 시간을 절반으로 줄였습니다.",
        },
        "logic_flow": [
            "어려운 전문어·외래어 걷어내기",
            "청자가 단번에 이해할 쉬운 말 선택",
            "오해의 여지가 없는 명료한 문장 완성",
        ],
        "script": "중복 확인 단계를 없애 업무 처리 시간을 절반으로 줄였습니다.",
        "quest": "자주 쓰는 업무 용어 하나를 초등학생도 이해할 쉬운 말로 바꿔 보세요.",
    },
    {
        "id": "YOO-03",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p1",
        "deck_title": "PART 1 · 논리와 주제의 철칙",
        "deck_sub": "제1~4장 · 주제·논증·반론·개요·팩트",
        "chapter": "제2장 · 논증의 미학",
        "category": "유시민 특강",
        "theme": "sand",
        "title": "취향 고백이 아니라 논증으로 설득하라",
        "sentence_structure": "보편적 기준(데이터) → 인과 → 주장",
        "grammar_fix": {
            "before": "제 생각에는 A안이 훨씬 깔끔하고 좋아 보여서 이걸로 가야 합니다.",
            "after": "고객 이탈 데이터를 보면 결제 단축이 시급해 A안이 타당합니다.",
        },
        "logic_flow": [
            "'좋다/싫다' 주관적 감상 지우기",
            "모두가 동의할 수치·기준을 전제로 세우기",
            "전제에서 자연스럽게 결론 도출하기",
        ],
        "script": "고객 이탈 데이터를 보면 결제 단축이 시급해 A안이 타당합니다.",
        "quest": "'제 생각에는~'을 빼고 객관적 근거로 시작하는 문장을 말해 보세요.",
    },
    {
        "id": "YOO-04",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p1",
        "deck_title": "PART 1 · 논리와 주제의 철칙",
        "deck_sub": "제1~4장 · 주제·논증·반론·개요·팩트",
        "chapter": "제2장 · 논증의 미학",
        "category": "유시민 특강",
        "theme": "lavender",
        "title": "반론을 먼저 짚으면 설득력이 2배 된다",
        "sentence_structure": "예상 반론 인정 → 수치·해법 방어 → 결론",
        "grammar_fix": {
            "before": "이 툴은 무조건 도입해야 합니다. 단점은 거의 없을 겁니다.",
            "after": "초기 비용이 부담될 수 있지만, 주 5시간 절약돼 3개월이면 회수합니다.",
        },
        "logic_flow": [
            "상대의 가장 센 반론을 내가 먼저 꺼내기",
            "우려를 인정한 뒤 구체적 해법 제시",
            "리스크까지 검토한 최선의 안으로 마무리",
        ],
        "script": "초기 비용이 부담될 수 있지만, 주 5시간 절약돼 3개월이면 회수합니다.",
        "quest": "내 제안에 대한 가장 날카로운 반론 1개를 먼저 말하고 방어해 보세요.",
    },
    {
        "id": "YOO-05",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p1",
        "deck_title": "PART 1 · 논리와 주제의 철칙",
        "deck_sub": "제1~4장 · 주제·논증·반론·개요·팩트",
        "chapter": "제2장 · 논증의 미학",
        "category": "유시민 특강",
        "theme": "cream",
        "title": "단순 설명과 설득(논증)을 구분하라",
        "sentence_structure": "현상 요약(설명) + 방향 제안(논증)",
        "grammar_fix": {
            "before": "지난달 매출이 10% 줄었고 경쟁사도 신제품을 냈습니다.",
            "after": "지난달 매출이 10% 줄었습니다. 재구매 고객 혜택부터 강화해야 합니다.",
        },
        "logic_flow": [
            "사실 나열(설명)에서 멈추지 않기",
            "사실이 가리키는 핵심 원인 1개 짚기",
            "행동을 이끄는 명확한 주장으로 닫기",
        ],
        "script": "지난달 매출이 10% 줄었습니다. 재구매 고객 혜택부터 강화해야 합니다.",
        "quest": "단순 현황 보고 뒤에 '따라서 ~해야 합니다' 한 문장을 붙여 보세요.",
    },
    {
        "id": "YOO-06",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p1",
        "deck_title": "PART 1 · 논리와 주제의 철칙",
        "deck_sub": "제1~4장 · 주제·논증·반론·개요·팩트",
        "chapter": "제3장 · 글쓰기 전략",
        "category": "유시민 특강",
        "theme": "sage",
        "title": "첫 문장이 안 풀리면 주제가 흐린 것이다",
        "sentence_structure": "시선 끄는 핵심 첫 문장 → 전체 방향 예고",
        "grammar_fix": {
            "before": "오늘 제가 발표할 내용은 여러 가지 측면에서 중요한데요...",
            "after": "하루 10분 기록만으로 보고 시간이 절반으로 줄어듭니다.",
        },
        "logic_flow": [
            "상투적 인사·서론 과감히 생략하기",
            "청자가 얻을 핵심 변화를 첫 줄에 배치",
            "첫 문장이 곧 글 전체의 나침반 되게 하기",
        ],
        "script": "하루 10분 기록만으로 보고 시간이 절반으로 줄어듭니다.",
        "quest": "발표나 글의 첫 문장을 상투적 인사 없이 핵심 메시지로 열어 보세요.",
    },
    {
        "id": "YOO-07",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p1",
        "deck_title": "PART 1 · 논리와 주제의 철칙",
        "deck_sub": "제1~4장 · 주제·논증·반론·개요·팩트",
        "chapter": "제3장 · 글쓰기 전략",
        "category": "유시민 특강",
        "theme": "sand",
        "title": "말하기 전에 3줄 설계도(개요)를 선언하라",
        "sentence_structure": "핵심은 3가지 → 첫째 · 둘째 · 셋째",
        "grammar_fix": {
            "before": "어제 미팅 얘기부터 하자면 분위기는 좋았고 일정이랑 예산도 나왔는데요...",
            "after": "미팅 핵심은 두 가지입니다. 첫째 출시 단축, 둘째 예산 동결입니다.",
        },
        "logic_flow": [
            "전체 목차(숫자)를 먼저 선언해 지도 주기",
            "한 덩어리에 하나의 소주제만 담기",
            "주제와 무관한 아까운 사족은 과감히 삭제",
        ],
        "script": "미팅 핵심은 두 가지입니다. 첫째 출시 단축, 둘째 예산 동결입니다.",
        "quest": "최근 회의나 일을 '핵심은 두 가지입니다'로 시작해 15초 요약해 보세요.",
    },
    {
        "id": "YOO-08",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p1",
        "deck_title": "PART 1 · 논리와 주제의 철칙",
        "deck_sub": "제1~4장 · 주제·논증·반론·개요·팩트",
        "chapter": "제4장 · 자료와 해석",
        "category": "유시민 특강",
        "theme": "lavender",
        "title": "팩트(Fact) 위에 나만의 해석을 얹어라",
        "sentence_structure": "객관적 사실(Fact) + 내가 보는 의미(해석)",
        "grammar_fix": {
            "before": "요즘 사람들이 책을 안 읽고 쇼츠만 본다는데 큰일인 것 같습니다.",
            "after": "성인 독서량이 연 3.9권으로 줄었습니다. 저는 이를 짧은 지식 소비로의 이동으로 봅니다.",
        },
        "logic_flow": [
            "검증 가능한 사실·수치를 담백하게 제시",
            "사실과 내 의견의 경계를 분명히 나누기",
            "'이것이 뜻하는 바는 ~이다' 관점으로 닫기",
        ],
        "script": "성인 독서량이 연 3.9권으로 줄었습니다. 저는 이를 짧은 지식 소비로의 이동으로 봅니다.",
        "quest": "오늘 본 뉴스 1개를 [사실 1줄 + 내 해석 1줄]로 나눠 말해 보세요.",
    },
    {
        "id": "YOO-09",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p1",
        "deck_title": "PART 1 · 논리와 주제의 철칙",
        "deck_sub": "제1~4장 · 주제·논증·반론·개요·팩트",
        "chapter": "제4장 · 자료와 해석",
        "category": "유시민 특강",
        "theme": "cream",
        "title": "출처 없는 통념은 논증을 무너뜨린다",
        "sentence_structure": "[출처·시점 명시] + [핵심 수치]",
        "grammar_fix": {
            "before": "다들 그렇게 말하던데 요즘 경기가 너무 안 좋아서 매출이 빠졌대요.",
            "after": "통계청 3분기 소비동향을 보면 외식 지출이 전년 대비 6% 감소했습니다.",
        },
        "logic_flow": [
            "'다들 그렇대' 막연한 통념 경계하기",
            "신뢰할 수 있는 기관·시점·수치 확인",
            "탄탄한 자료 위에 내 논리 세우기",
        ],
        "script": "통계청 3분기 소비동향을 보면 외식 지출이 전년 대비 6% 감소했습니다.",
        "quest": "최근 인용한 정보에 '어디 출처, 언제 기준'을 붙여 다시 말해 보세요.",
    },
    {
        "id": "YOO-10",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p1",
        "deck_title": "PART 1 · 논리와 주제의 철칙",
        "deck_sub": "제1~4장 · 주제·논증·반론·개요·팩트",
        "chapter": "제4장 · 자료와 해석",
        "category": "유시민 특강",
        "theme": "sage",
        "title": "요약으로 끝내지 말고 결론을 붙여라",
        "sentence_structure": "책·기사 1줄 요약 → 그래서 내 결론",
        "grammar_fix": {
            "before": "이 책은 습관이 중요하다는 내용이고 작은 행동부터 하라는 이야기예요.",
            "after": "이 책은 작은 습관의 복리를 말합니다. 그래서 저는 매일 5분 요약부터 시작합니다.",
        },
        "logic_flow": [
            "남의 말·책 내용을 한 문장으로 압축",
            "'그래서 우리에게 무슨 의미인가?' 질문",
            "나의 결론이나 실행 다짐으로 매듭짓기",
        ],
        "script": "이 책은 작은 습관의 복리를 말합니다. 그래서 저는 매일 5분 요약부터 시작합니다.",
        "quest": "최근 읽은 글 하나를 요약한 뒤 '그래서 내 결론은 ~이다'를 붙여 보세요.",
    },

    # ── PART 2. 단문·비문교정과 퇴고의 기술 (제5~10장, 10장) ──
    {
        "id": "YOO-11",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p2",
        "deck_title": "PART 2 · 단문·비문교정과 퇴고",
        "deck_sub": "제5~10장 · 어휘·단문·번역투·호응·퇴고",
        "chapter": "제5장 · 읽기 없는 쓰기는 없다",
        "category": "유시민 특강",
        "theme": "sand",
        "title": "뭉뚱그린 어휘를 정확한 단어로 바꿔라",
        "sentence_structure": "모호한 표현 삭제 → 구체적 동사·명사",
        "grammar_fix": {
            "before": "그 팀장님은 뭔가 사람들을 잘 챙겨주는 그런 스타일이에요.",
            "after": "그 팀장님은 의견을 끝까지 경청하고 책임을 먼저 지는 리더입니다.",
        },
        "logic_flow": [
            "'뭔가·약간·그런 느낌' 습관어 찾아내기",
            "실제 행동을 보여주는 정확한 동사 선택",
            "딱 맞는 한 단어로 설명 길이 절반 축소",
        ],
        "script": "그 팀장님은 의견을 끝까지 경청하고 책임을 먼저 지는 리더입니다.",
        "quest": "'뭔가 좋다' 대신 구체적 행동 동사 2개로 상대를 묘사해 보세요.",
    },
    {
        "id": "YOO-12",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p2",
        "deck_title": "PART 2 · 단문·비문교정과 퇴고",
        "deck_sub": "제5~10장 · 어휘·단문·번역투·호응·퇴고",
        "chapter": "제6장 · 쓰기의 기술 ①",
        "category": "유시민 특강",
        "theme": "cream",
        "title": "한 문장에 한 생각만! 단문으로 끊어라",
        "sentence_structure": "40~50자 단문 1 . 단문 2 . 단문 3 .",
        "grammar_fix": {
            "before": "어제 통화했는데 일정이 급하다고 하셔서 우선순위를 바꿔야 할 것 같습니다.",
            "after": "어제 통화했습니다. 일정이 급하다고 합니다. 우선순위를 다시 잡아야 합니다.",
        },
        "logic_flow": [
            "'~했는데, ~해서' 연결어미 2회 이상 경고",
            "생각 단위마다 마침표(.) 찍고 새로 시작",
            "문장이 짧아지면 비문의 80%가 자동 소멸",
        ],
        "script": "어제 통화했습니다. 일정이 급하다고 합니다. 우선순위를 다시 잡아야 합니다.",
        "quest": "오늘 일을 연결어미 없이 마침표 3개로 끊어 말해 보세요.",
    },
    {
        "id": "YOO-13",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p2",
        "deck_title": "PART 2 · 단문·비문교정과 퇴고",
        "deck_sub": "제5~10장 · 어휘·단문·번역투·호응·퇴고",
        "chapter": "제6장 · 쓰기의 기술 ②",
        "category": "유시민 특강",
        "theme": "sage",
        "title": "불필요한 접속사를 과감히 지워라",
        "sentence_structure": "문장 A . (접속사 없이) 문장 B .",
        "grammar_fix": {
            "before": "비가 많이 왔습니다. 그래서 길이 막혔고, 그리고 결국 지각했습니다.",
            "after": "폭우로 길이 막혔습니다. 결국 회의에 10분 늦었습니다.",
        },
        "logic_flow": [
            "'그리고·그래서·왜냐하면' 지우기 테스트",
            "앞뒤 논리가 맞으면 접속사 없이도 연결",
            "글의 군더더기가 빠져 속도감과 힘 상승",
        ],
        "script": "폭우로 길이 막혔습니다. 결국 회의에 10분 늦었습니다.",
        "quest": "방금 쓴 메시지에서 '그리고, 그래서'를 지우고 읽어 보세요.",
    },
    {
        "id": "YOO-14",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p2",
        "deck_title": "PART 2 · 단문·비문교정과 퇴고",
        "deck_sub": "제5~10장 · 어휘·단문·번역투·호응·퇴고",
        "chapter": "제6장 · 쓰기의 기술 ③",
        "category": "유시민 특강",
        "theme": "lavender",
        "title": "과장된 수식어를 빼고 명사·동사로 세워라",
        "sentence_structure": "형용사·부사 삭제 → 사실(명사) + 동사",
        "grammar_fix": {
            "before": "정말 엄청나게 획기적인 신기능이 출시되어 매우 크게 만족합니다.",
            "after": "새 기능이 출시됐습니다. 고객 재방문율이 2주 만에 18% 올랐습니다.",
        },
        "logic_flow": [
            "'정말·매우·엄청난' 감정 부사 들어내기",
            "수식어 자리에 구체적 수치·사실 투입",
            "명사와 동사만으로 단단한 신뢰감 구축",
        ],
        "script": "새 기능이 출시됐습니다. 고객 재방문율이 2주 만에 18% 올랐습니다.",
        "quest": "'정말 너무 힘들다'를 부사 없이 사실과 동사로만 바꿔 보세요.",
    },
    {
        "id": "YOO-15",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p2",
        "deck_title": "PART 2 · 단문·비문교정과 퇴고",
        "deck_sub": "제5~10장 · 어휘·단문·번역투·호응·퇴고",
        "chapter": "제6장 · 쓰기의 기술 ④",
        "category": "유시민 특강",
        "theme": "cream",
        "title": "번역투와 이중 피동형을 능동형으로 고쳐라",
        "sentence_structure": "[행위자 주어] + [능동형 우리말 동사]",
        "grammar_fix": {
            "before": "본 사안의 검토에 있어서 추가 논의가 필요할 것으로 판단되어집니다.",
            "after": "이 사안은 추가 논의가 필요하다고 판단합니다.",
        },
        "logic_flow": [
            "'~에 있어서, ~의 경우' 번역투 찾아 제거",
            "'되어지다·보여지다' 이중 피동을 능동으로",
            "주어가 직접 행동하는 살아 있는 문장 완성",
        ],
        "script": "이 사안은 추가 논의가 필요하다고 판단합니다.",
        "quest": "'검토되어질 예정입니다'를 능동형 우리말로 고쳐 말해 보세요.",
    },
    {
        "id": "YOO-16",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p2",
        "deck_title": "PART 2 · 단문·비문교정과 퇴고",
        "deck_sub": "제5~10장 · 어휘·단문·번역투·호응·퇴고",
        "chapter": "제6장 · 쓰기의 기술 ⑤",
        "category": "유시민 특강",
        "theme": "sand",
        "title": "주어와 서술어의 짝(호응)을 끝까지 맞춰라",
        "sentence_structure": "[주어 ~은/는] ↔ [맨 끝 술어] 1:1 점검",
        "grammar_fix": {
            "before": "가장 중요한 것은 팀원끼리 자주 소통해야 한다고 생각합니다.",
            "after": "가장 중요한 것은 팀원 간의 잦은 소통입니다.",
        },
        "logic_flow": [
            "중간 수식어를 가리고 주어+술어만 붙이기",
            "'중요한 것은 ~생각합니다' 호응 오류 포착",
            "주어와 끝말의 짝을 정확히 일치시키기",
        ],
        "script": "가장 중요한 것은 팀원 간의 잦은 소통입니다.",
        "quest": "길게 쓴 문장의 주어와 맨 끝 서술어만 붙여 말이 되는지 확인해 보세요.",
    },
    {
        "id": "YOO-17",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p2",
        "deck_title": "PART 2 · 단문·비문교정과 퇴고",
        "deck_sub": "제5~10장 · 어휘·단문·번역투·호응·퇴고",
        "chapter": "제7장 · 맞춤법과 띄어쓰기",
        "category": "유시민 특강",
        "theme": "sage",
        "title": "띄어쓰기는 글의 호흡, 멈춤은 말의 힘이다",
        "sentence_structure": "의미 단위 끊기 ⏸ (0.5초) → 핵심어 강조",
        "grammar_fix": {
            "before": "우리가집중할것은비용이아니라고객유지율입니다 (쉼 없는 발화)",
            "after": "우리가 집중할 것은 비용이 아닙니다. ⏸ 바로 '고객 유지율'입니다.",
        },
        "logic_flow": [
            "의미 단위로 시각적·청각적 호흡 나누기",
            "핵심 단어 직전에 0.5초 잠깐 멈추기",
            "목소리를 높이지 않고도 집중도 극대화",
        ],
        "script": "우리가 집중할 것은 비용이 아닙니다. 바로 고객 유지율입니다.",
        "quest": "핵심 단어 앞에서 0.5초 멈췄다가 또박또박 말해 보세요.",
    },
    {
        "id": "YOO-18",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p2",
        "deck_title": "PART 2 · 단문·비문교정과 퇴고",
        "deck_sub": "제5~10장 · 어휘·단문·번역투·호응·퇴고",
        "chapter": "제8장 · 시험 글쓰기와 보고",
        "category": "유시민 특강",
        "theme": "lavender",
        "title": "질문의 의도에 10초 안에 직답하라",
        "sentence_structure": "질문 직답(Yes/No) → 핵심 근거 1~2개",
        "grammar_fix": {
            "before": "(출시 가능한가요?) 어제 야근도 하고 테스트도 열심히 돌리고 있어서요...",
            "after": "네, 금요일 오후 3시 출시 가능합니다. 핵심 테스트를 모두 마쳤습니다.",
        },
        "logic_flow": [
            "상대가 묻는 핵심(가능/원인/대안) 파악",
            "배경 나열 멈추고 첫 문장에 직답 꽂기",
            "제한 시간 안에 핵심 근거만 압축 전달",
        ],
        "script": "네, 금요일 오후 3시 출시 가능합니다. 핵심 테스트를 모두 마쳤습니다.",
        "quest": "질문을 받으면 '네/아니오 + 이유 1줄'로 10초 안에 답해 보세요.",
    },
    {
        "id": "YOO-19",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p2",
        "deck_title": "PART 2 · 단문·비문교정과 퇴고",
        "deck_sub": "제5~10장 · 어휘·단문·번역투·호응·퇴고",
        "chapter": "제9장 · 전략적 독서",
        "category": "유시민 특강",
        "theme": "cream",
        "title": "고전의 핵심 명제 한 줄을 무기로 삼아라",
        "sentence_structure": "고전 명제 인용 → 현재 상황 연결",
        "grammar_fix": {
            "before": "남한테 피해만 안 주면 자기 마음대로 해도 되는 거 아닌가요?",
            "after": "밀의 《자유론》처럼 타인에게 해를 끼치지 않는 한 개인의 자율은 존중돼야 합니다.",
        },
        "logic_flow": [
            "양서·고전의 핵심 명제를 한 줄로 암기",
            "대화나 글에서 비유·근거로 적재적소 활용",
            "짧은 한 문장으로 말의 깊이와 설득력 격상",
        ],
        "script": "밀의 자유론처럼 타인에게 해를 끼치지 않는 한 개인의 자율은 존중돼야 합니다.",
        "quest": "내가 좋아하는 책의 핵심 문장 하나를 한 줄로 정리해 보세요.",
    },
    {
        "id": "YOO-20",
        "book_id": "yoo",
        "book_title": "1. 유시민의 글쓰기 특강",
        "deck_id": "yoo-p2",
        "deck_title": "PART 2 · 단문·비문교정과 퇴고",
        "deck_sub": "제5~10장 · 어휘·단문·번역투·호응·퇴고",
        "chapter": "제10장 · 글쓰기 습관과 퇴고",
        "category": "유시민 특강",
        "theme": "sand",
        "title": "소리 내어 읽어보면 비문이 귀에 걸린다",
        "sentence_structure": "거친 초고 → 소리 내어 낭독 → 비문 삭제",
        "grammar_fix": {
            "before": "업무 효율성의 극대화를 도모하고자 금일 회의를 개최하게 되었습니다.",
            "after": "업무 효율을 높일 방법을 정하려고 오늘 회의를 열었습니다.",
        },
        "logic_flow": [
            "완벽주의 버리고 매일 짧게 초고 쓰기",
            "눈이 아닌 입과 귀로 소리 내어 낭독(퇴고)",
            "숨 막히는 한자어·추임새를 쉬운 말로 교정",
        ],
        "script": "업무 효율을 높일 방법을 정하려고 오늘 회의를 열었습니다.",
        "quest": "최근 보낸 이메일 한 문장을 소리 내어 읽고 어색한 단어를 고쳐 보세요.",
    },
]

# 2번 코스: 기자의 글쓰기 원칙편 (PART 1 · 10장 + PART 2 · 10장)
PARK1_LESSONS = [
    # ── PART 1. 쉬움·짧음·팩트와 설계 (1~4장, 10장) ──
    {
        "id": "PARK1-01",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p1",
        "deck_title": "PART 1 · 쉬움·짧음·팩트와 설계",
        "deck_sub": "1~4장 · 쉬움·짧음·팩트·글보따리·설계",
        "chapter": "1장 · 쉬움",
        "category": "기자의 글쓰기 원칙",
        "theme": "sage",
        "title": "글은 글자로 옮긴 말이다",
        "sentence_structure": "어려운 문어체 삭제 → 술자리 입말로 직진",
        "grammar_fix": {
            "before": "당사의 금번 정책은 심대한 우려를 표명하지 않을 수 없는 사안이다.",
            "after": "이번 정책에는 크게 걱정되는 점이 있습니다.",
        },
        "logic_flow": [
            "글을 고매한 작업으로 착각하지 않기",
            "친구에게 재미있게 들려주듯 입말로 쓰기",
            "한 번에 술술 읽히는 쉬운 단어 선택",
        ],
        "script": "이번 정책에는 크게 걱정되는 점이 있습니다.",
        "quest": "방금 쓴 딱딱한 문장을 친구에게 말하듯 입말로 바꿔 보세요.",
    },
    {
        "id": "PARK1-02",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p1",
        "deck_title": "PART 1 · 쉬움·짧음·팩트와 설계",
        "deck_sub": "1~4장 · 쉬움·짧음·팩트·글보따리·설계",
        "chapter": "1장 · 짧음",
        "category": "기자의 글쓰기 원칙",
        "theme": "cream",
        "title": "빼도 되는 단어는 반드시 빼라",
        "sentence_structure": "짧은 단어 + 짧은 문장 (군더더기 0%)",
        "grammar_fix": {
            "before": "가장 가까운 우리 집에서도 매미만 한 큰 놈이 찰나의 순간에 날아갔다.",
            "after": "우리 집에서도 매미만 한 놈이 찰나에 날아갔다.",
        },
        "logic_flow": [
            "긴 단어 대신 짧은 우리말 고르기",
            "'매미만 한 큰 놈·찰나의 순간' 중언부언 삭제",
            "빼도 뜻이 통하면 주저 없이 지우기",
        ],
        "script": "우리 집에서도 매미만 한 놈이 찰나에 날아갔다.",
        "quest": "긴 문장에서 빼도 뜻이 통하는 단어 3개를 지워 보세요.",
    },
    {
        "id": "PARK1-03",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p1",
        "deck_title": "PART 1 · 쉬움·짧음·팩트와 설계",
        "deck_sub": "1~4장 · 쉬움·짧음·팩트·글보따리·설계",
        "chapter": "1장 · 팩트",
        "category": "기자의 글쓰기 원칙",
        "theme": "sand",
        "title": "'아름답다' 말고 아름다운 이유(팩트)를 써라",
        "sentence_structure": "감정·형용사 삭제 → 구체적 장면·팩트",
        "grammar_fix": {
            "before": "오늘 바다가 굉장히 아름다웠고 사람들도 난리가 났습니다.",
            "after": "해 질 녘 붉은 물결 위로 갈매기 떼가 낮게 스쳤고, 백사장에 200명이 발을 멈췄습니다.",
        },
        "logic_flow": [
            "'굉장히·너무·난리 났다' 호들갑 지우기",
            "눈에 보이는 구체적 사실(Fact) 꺼내기",
            "독자가 스스로 감동을 느끼게 만들기",
        ],
        "script": "해 질 녘 붉은 물결 위로 갈매기 떼가 낮게 스쳤고, 백사장에 200명이 발을 멈췄습니다.",
        "quest": "'정말 맛있었다' 대신 맛을 증명하는 구체적 팩트 1줄을 써 보세요.",
    },
    {
        "id": "PARK1-04",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p1",
        "deck_title": "PART 1 · 쉬움·짧음·팩트와 설계",
        "deck_sub": "1~4장 · 쉬움·짧음·팩트·글보따리·설계",
        "chapter": "2장 · 글보따리 챙기기",
        "category": "기자의 글쓰기 원칙",
        "theme": "lavender",
        "title": "재료는 상상이 아니라 '글보따리'에서 나온다",
        "sentence_structure": "일상 관찰 → 즉시 모바일 메모 → 아카이빙",
        "grammar_fix": {
            "before": "책상에 앉아 머리를 쥐어짜며 막연한 상상으로 글을 시작한다.",
            "after": "카톡 '나에게 보내기'로 모아둔 메모 보따리에서 재료를 꺼내 조립한다.",
        },
        "logic_flow": [
            "경험·대화·기사 속 좋은 표현 즉시 기록",
            "한 파일(글보따리)에 꾸준히 아카이빙",
            "글 쓸 때 백지가 아니라 재료 창고 열기",
        ],
        "script": "카톡 나에게 보내기로 모아둔 메모 보따리에서 재료를 꺼내 조립한다.",
        "quest": "오늘 들은 인상 깊은 표현 하나를 메모장이나 카톡에 바로 적어 두세요.",
    },
    {
        "id": "PARK1-05",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p1",
        "deck_title": "PART 1 · 쉬움·짧음·팩트와 설계",
        "deck_sub": "1~4장 · 쉬움·짧음·팩트·글보따리·설계",
        "chapter": "3장 · 글쓰기 기본 원칙",
        "category": "기자의 글쓰기 원칙",
        "theme": "cream",
        "title": "글은 소비자에게 파는 '상품'이다",
        "sentence_structure": "독자(소비자) 관점 → 불량품 없는 기술 완성",
        "grammar_fix": {
            "before": "내 기분 내키는 대로 길게 써놓고 독자가 알아서 이해하길 바란다.",
            "after": "독자가 시간을 투자해 살 가치가 있도록 군더더기 없이 정교하게 깎는다.",
        },
        "logic_flow": [
            "일기가 아닌 '남에게 파는 상품'으로 인식",
            "고상한 척 버리고 '글 기술'로 완성도 확보",
            "독자가 읽고 감동할 때 비로소 생산 완료",
        ],
        "script": "독자가 시간을 투자해 살 가치가 있도록 군더더기 없이 정교하게 깎는다.",
        "quest": "내가 쓴 글이 '돈 받고 팔 만한 상품'인지 독자 눈으로 점검해 보세요.",
    },
    {
        "id": "PARK1-06",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p1",
        "deck_title": "PART 1 · 쉬움·짧음·팩트와 설계",
        "deck_sub": "1~4장 · 쉬움·짧음·팩트·글보따리·설계",
        "chapter": "3장 · 좋은 글의 7가지 특징",
        "category": "기자의 글쓰기 원칙",
        "theme": "sage",
        "title": "진부한 비유와 외래어는 '절대' 쓰지 마라",
        "sentence_structure": "상투적 비유·전문어 제거 → 생생한 일상어",
        "grammar_fix": {
            "before": "빛의 속도로 패러다임이 시프트되며 혁신의 새 장이 열렸다.",
            "after": "불과 석 달 만에 시장의 규칙이 완전히 바뀌었다.",
        },
        "logic_flow": [
            "인쇄물에서 흔히 본 진부한 비유 금지",
            "일상어로 바꿀 수 있는 외래어·전문어 배제",
            "단순하고 맑은 우리말로 힘 있게 전달",
        ],
        "script": "불과 석 달 만에 시장의 규칙이 완전히 바뀌었다.",
        "quest": "'혁신적·시너지·패러다임' 같은 상투어를 쉬운 우리말로 바꿔 보세요.",
    },
    {
        "id": "PARK1-07",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p1",
        "deck_title": "PART 1 · 쉬움·짧음·팩트와 설계",
        "deck_sub": "1~4장 · 쉬움·짧음·팩트·글보따리·설계",
        "chapter": "3장 · 첫 문장과 끝 문장",
        "category": "기자의 글쓰기 원칙",
        "theme": "sand",
        "title": "글의 힘은 첫 문장과 끝 문장에서 나온다",
        "sentence_structure": "강렬한 첫인상(첫 줄) → 여운 남는 뒷모습(끝 줄)",
        "grammar_fix": {
            "before": "오늘은 제가 지난 주말에 다녀온 여행에 대해 써보려고 합니다.",
            "after": "새벽 다섯 시, 안개 낀 부두에서 뱃고동이 먼저 나를 깨웠다.",
        },
        "logic_flow": [
            "첫 문장에 가장 많은 시간을 들여 시선 확보",
            "첫 줄이 풀리면 중간 50문장은 저절로 전개",
            "마지막 문장으로 독자의 수고에 보답하기",
        ],
        "script": "새벽 다섯 시, 안개 낀 부두에서 뱃고동이 먼저 나를 깨웠다.",
        "quest": "평범한 첫 문장을 지우고 장면이 바로 보이는 첫 문장으로 바꿔 보세요.",
    },
    {
        "id": "PARK1-08",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p1",
        "deck_title": "PART 1 · 쉬움·짧음·팩트와 설계",
        "deck_sub": "1~4장 · 쉬움·짧음·팩트·글보따리·설계",
        "chapter": "4장 · 글 디자인에서 생산까지",
        "category": "기자의 글쓰기 원칙",
        "theme": "lavender",
        "title": "설계도 없는 상품은 없다 (글 제조 8단계)",
        "sentence_structure": "방향 결정 → 재료 수집 → 설계 → 조립 → 검수",
        "grammar_fix": {
            "before": "생각나는 대로 첫 줄부터 써 내려가다 중간에 길을 잃는다.",
            "after": "주제와 팩트를 먼저 배치한 설계도를 그린 뒤 문장을 조립한다.",
        },
        "logic_flow": [
            "생산 방향(주제)과 재료(팩트) 먼저 확보",
            "문단 배치 설계도를 그린 뒤 본격 집필",
            "초고 조립 후 검수·재조립 거쳐 완성",
        ],
        "script": "주제와 팩트를 먼저 배치한 설계도를 그린 뒤 문장을 조립한다.",
        "quest": "글이나 보고서 작성 전, 문단별 핵심 키워드 3줄 설계도부터 적어 보세요.",
    },
    {
        "id": "PARK1-09",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p1",
        "deck_title": "PART 1 · 쉬움·짧음·팩트와 설계",
        "deck_sub": "1~4장 · 쉬움·짧음·팩트·글보따리·설계",
        "chapter": "4장 · 두괄식과 미괄식",
        "category": "기자의 글쓰기 원칙",
        "theme": "cream",
        "title": "정보는 두괄식, 감동은 미괄식으로 배치하라",
        "sentence_structure": "보고·기사 = 두괄식 / 에세이·스토리 = 미괄식",
        "grammar_fix": {
            "before": "긴급 장애 보고서를 구구절절 배경부터 쓰며 결론을 맨 끝에 숨긴다.",
            "after": "보고서는 결론을 첫 줄에 꽂고, 에세이는 감동의 핵심을 끝에 터뜨린다.",
        },
        "logic_flow": [
            "글의 목적(정보 전달 vs 감동) 먼저 판별",
            "비즈니스·기사는 두괄식으로 결론 즉시 제시",
            "이야기·에세이는 궁금증을 쌓아 끝에서 해소",
        ],
        "script": "보고서는 결론을 첫 줄에 꽂고, 에세이는 감동의 핵심을 끝에 터뜨린다.",
        "quest": "오늘 쓸 글이 두괄식이 맞을지 미괄식이 맞을지 5초 먼저 결정해 보세요.",
    },
    {
        "id": "PARK1-10",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p1",
        "deck_title": "PART 1 · 쉬움·짧음·팩트와 설계",
        "deck_sub": "1~4장 · 쉬움·짧음·팩트·글보따리·설계",
        "chapter": "4장 · 제목의 기술",
        "category": "기자의 글쓰기 원칙",
        "theme": "sage",
        "title": "제목은 글 전체의 압축판이자 간판이다",
        "sentence_structure": "[핵심 팩트 1개] + [독자의 호기심 유발]",
        "grammar_fix": {
            "before": "지난주 회의 결과 및 향후 추진 계획에 대한 보고",
            "after": "회의 시간 절반 줄인 A팀의 단 하나의 규칙",
        },
        "logic_flow": [
            "추상적·행정적 제목은 클릭과 시선 차단",
            "본문에서 가장 강한 팩트·숫자 하나 뽑기",
            "짧고 선명한 간판으로 본문 기대감 점화",
        ],
        "script": "회의 시간 절반 줄인 A팀의 단 하나의 규칙.",
        "quest": "내가 최근 쓴 문서 제목을 15자 이내의 매력적인 간판으로 바꿔 보세요.",
    },

    # ── PART 2. 리듬·기승전결·마무리와 퇴고 (5~10장, 10장) ──
    {
        "id": "PARK1-11",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p2",
        "deck_title": "PART 2 · 리듬·기승전결·마무리·퇴고",
        "deck_sub": "5~10장 · 리듬·기승전결·스토리·끝문장·퇴고",
        "chapter": "5장 · 한국말의 리듬",
        "category": "기자의 글쓰기 원칙",
        "theme": "sand",
        "title": "좋은 글은 시조처럼 리듬이 살아 있다",
        "sentence_structure": "3·4조 호흡 배치 + 짧은 문장과 긴 문장 교차",
        "grammar_fix": {
            "before": "바람이 불고 나뭇잎이 떨어지고 사람들은 옷깃을 여미며 바쁘게 걸어갔다.",
            "after": "찬 바람이 불었다. 낙엽이 흩날렸다. 사람들은 옷깃을 여미며 발걸음을 재촉했다.",
        },
        "logic_flow": [
            "단어 앞뒤 순서만 바꿔도 읽는 맛이 달라짐",
            "같은 길이 문장 반복 피하고 장단 리듬 조절",
            "판소리처럼 물 흐르듯 읽히는 호흡 만들기",
        ],
        "script": "찬 바람이 불었다. 낙엽이 흩날렸다. 사람들은 옷깃을 여미며 발걸음을 재촉했다.",
        "quest": "긴 문장 하나를 짧은 문장 2개 + 중간 문장 1개로 리듬감 있게 나눠 보세요.",
    },
    {
        "id": "PARK1-12",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p2",
        "deck_title": "PART 2 · 리듬·기승전결·마무리·퇴고",
        "deck_sub": "5~10장 · 리듬·기승전결·스토리·끝문장·퇴고",
        "chapter": "5장 · 낭독의 힘",
        "category": "기자의 글쓰기 원칙",
        "theme": "lavender",
        "title": "소리 내어 읽다 막히는 문장이 틀린 문장이다",
        "sentence_structure": "작은 소리로 낭독 → 혀가 꼬이는 지점 즉시 수정",
        "grammar_fix": {
            "before": "그것은 우리 모두가 함께 노력해야만 비로소 달성 가능한 목표이다.",
            "after": "우리가 함께 힘써야 이룰 수 있는 목표다.",
        },
        "logic_flow": [
            "자기가 들릴 만큼 작은 소리로 끝까지 낭독",
            "읽다 거북해 앞부터 다시 읽게 되면 오류 신호",
            "'~이다 → ~다'처럼 입에 감기는 어미로 다듬기",
        ],
        "script": "우리가 함께 힘써야 이룰 수 있는 목표다.",
        "quest": "작성한 글을 작은 소리로 읽으며 혀가 걸리는 문장 1개를 고쳐 보세요.",
    },
    {
        "id": "PARK1-13",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p2",
        "deck_title": "PART 2 · 리듬·기승전결·마무리·퇴고",
        "deck_sub": "5~10장 · 리듬·기승전결·스토리·끝문장·퇴고",
        "chapter": "5장 · 주장이 아니라 팩트",
        "category": "기자의 글쓰기 원칙",
        "theme": "cream",
        "title": "주장하지 마라, 팩트를 보여주면 독자가 판단한다",
        "sentence_structure": "훈계·주장 삭제 → 말 없는 팩트 나열",
        "grammar_fix": {
            "before": "이 식당은 사장님이 너무 성실하고 정직해서 꼭 가봐야 합니다.",
            "after": "사장님은 매일 새벽 네 시 가락시장에서 직접 고른 멸치로 30년째 육수를 낸다.",
        },
        "logic_flow": [
            "'성실하다·훌륭하다' 같은 내 판단을 빼기",
            "판단의 근거가 된 구체적 행동·시간·숫자 제시",
            "독자가 스스로 '대단하다'고 결론짓게 유도",
        ],
        "script": "사장님은 매일 새벽 네 시 가락시장에서 직접 고른 멸치로 30년째 육수를 낸다.",
        "quest": "누군가를 칭찬할 때 '착하다/성실하다' 대신 구체적 행동 1가지를 말해 보세요.",
    },
    {
        "id": "PARK1-14",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p2",
        "deck_title": "PART 2 · 리듬·기승전결·마무리·퇴고",
        "deck_sub": "5~10장 · 리듬·기승전결·스토리·끝문장·퇴고",
        "chapter": "6장 · 삐딱한 관점",
        "category": "기자의 글쓰기 원칙",
        "theme": "sage",
        "title": "남들과 반 걸음 다른 '삐딱한 관점'이 재미를 만든다",
        "sentence_structure": "흔한 통념 뒤집기 → 나만의 관찰 시선",
        "grammar_fix": {
            "before": "제주도는 바다가 예쁘고 맛집이 많아 누구나 좋아하는 여행지다.",
            "after": "제주 바다보다 먼저 눈에 들어온 건, 바람을 막아선 낮고 검은 돌담이었다.",
        },
        "logic_flow": [
            "남들이 다 하는 뻔한 시각·모방 과감히 버리기",
            "대상을 반 걸음 비켜서서 다르게 관찰하기",
            "낯선 시선 하나로 글 전체에 생동감 부여",
        ],
        "script": "제주 바다보다 먼저 눈에 들어온 건, 바람을 막아선 낮고 검은 돌담이었다.",
        "quest": "익숙한 일상 풍경 하나를 남들과 다른 시선으로 한 문장 묘사해 보세요.",
    },
    {
        "id": "PARK1-15",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p2",
        "deck_title": "PART 2 · 리듬·기승전결·마무리·퇴고",
        "deck_sub": "5~10장 · 리듬·기승전결·스토리·끝문장·퇴고",
        "chapter": "7장 · 기승전결",
        "category": "기자의 글쓰기 원칙",
        "theme": "sand",
        "title": "서론·본론·결론 대신 파도처럼 '기승전결'로 흘러라",
        "sentence_structure": "기(호기심) → 승(확장) → 전(전환·반전) → 결(완결)",
        "grammar_fix": {
            "before": "서론에서 배경을 길게 설명하고 본론을 평평하게 나열한 뒤 끝낸다.",
            "after": "장면으로 문을 열고(기), 사건을 키우다(승), 시선을 꺾어(전), 한 방에 닫는다(결).",
        },
        "logic_flow": [
            "일직선으로 평평한 글은 독자를 지루하게 함",
            "가속도를 붙이다 '전(轉)'에서 리듬과 관점 전환",
            "파도처럼 굴곡을 타며 끝까지 시선 붙잡기",
        ],
        "script": "장면으로 문을 열고, 사건을 키우다, 시선을 꺾어, 한 방에 닫는다.",
        "quest": "오늘의 에피소드 하나에 '그런데 뜻밖에도~'라는 전(轉) 한 줄을 넣어 보세요.",
    },
    {
        "id": "PARK1-16",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p2",
        "deck_title": "PART 2 · 리듬·기승전결·마무리·퇴고",
        "deck_sub": "5~10장 · 리듬·기승전결·스토리·끝문장·퇴고",
        "chapter": "8장 · 팩트를 스토리로",
        "category": "기자의 글쓰기 원칙",
        "theme": "lavender",
        "title": "원숭이 똥구멍에서 백두산까지, 팩트를 꼬리물기로 엮어라",
        "sentence_structure": "팩트 A → (연결고리) → 팩트 B → 핵심 주제 도달",
        "grammar_fix": {
            "before": "서로 관련 없는 사실들을 접속사 '그리고'로만 억지 나열한다.",
            "after": "앞 문단의 마지막 팩트가 다음 문단의 출발점이 되도록 꼬리를 문다.",
        },
        "logic_flow": [
            "내용은 팩트로 채우고 형식은 이야기로 엮기",
            "의미상의 흐름을 따라 문단이 자연스럽게 연결",
            "독자가 궁금증을 따라 끝까지 미끄러지게 배치",
        ],
        "script": "앞 문단의 마지막 팩트가 다음 문단의 출발점이 되도록 꼬리를 문다.",
        "quest": "서로 다른 두 사실을 자연스러운 공통 연결고리 하나로 이어 말해 보세요.",
    },
    {
        "id": "PARK1-17",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p2",
        "deck_title": "PART 2 · 리듬·기승전결·마무리·퇴고",
        "deck_sub": "5~10장 · 리듬·기승전결·스토리·끝문장·퇴고",
        "chapter": "8장 · 곁가지 희생",
        "category": "기자의 글쓰기 원칙",
        "theme": "cream",
        "title": "아까운 팩트라도 주제와 무관하면 과감히 빼라",
        "sentence_structure": "주제 벗어난 곁가지 삭제 → 글보따리에 별도 보관",
        "grammar_fix": {
            "before": "열심히 조사한 자료가 아까워 주제와 상관없는 일화까지 다 우겨 넣는다.",
            "after": "주제를 흐리는 곁가지는 과감히 덜어내 다음 글의 재료로 따로 보관한다.",
        },
        "logic_flow": [
            "명확한 주제를 위해 아까운 곁가지 희생하기",
            "설계도에 없는 내용은 절대 시공하지 않기",
            "버린 재료는 사라지지 않고 다음 글의 자산 됨",
        ],
        "script": "주제를 흐리는 곁가지는 과감히 덜어내 다음 글의 재료로 따로 보관한다.",
        "quest": "내 글에서 가장 아깝지만 주제와 조금 벗어난 문장 1개를 과감히 빼 보세요.",
    },
    {
        "id": "PARK1-18",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p2",
        "deck_title": "PART 2 · 리듬·기승전결·마무리·퇴고",
        "deck_sub": "5~10장 · 리듬·기승전결·스토리·끝문장·퇴고",
        "chapter": "9장 · 마지막 문장",
        "category": "기자의 글쓰기 원칙",
        "theme": "sage",
        "title": "여운은 말줄임표가 아니라 문을 쾅 닫아야 나온다",
        "sentence_structure": "모호한 암시(...) 금지 → 팩트로 단호하게 종결!",
        "grammar_fix": {
            "before": "그날의 기억은 아직도 내 마음에 깊은 여운으로 남아 있다...",
            "after": "그는 30년 만에 공장을 닫으며 열쇠를 작업대 위에 조용히 올려놓았다.",
        },
        "logic_flow": [
            "말줄임표(...)와 '여운이 남는다'는 실패 신호",
            "독자가 궁금함이 남지 않게 끝까지 친절히 완결",
            "단단한 팩트 한 문장으로 문을 쾅 닫아 여운 창출",
        ],
        "script": "그는 30년 만에 공장을 닫으며 열쇠를 작업대 위에 조용히 올려놓았다.",
        "quest": "글 끝의 '...'나 추상적 감상을 지우고, 구체적 행동 1문장으로 문을 닫아 보세요.",
    },
    {
        "id": "PARK1-19",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p2",
        "deck_title": "PART 2 · 리듬·기승전결·마무리·퇴고",
        "deck_sub": "5~10장 · 리듬·기승전결·스토리·끝문장·퇴고",
        "chapter": "10장 · 퇴고",
        "category": "기자의 글쓰기 원칙",
        "theme": "sand",
        "title": "글은 쓰는 게 아니라 고치는 것이다 — 너라면 읽겠냐?",
        "sentence_structure": "초고 작성 → 냉정한 자문('너라면 읽겠냐?') → 재조립",
        "grammar_fix": {
            "before": "초고를 한 번 쭉 쓰고 오탈자만 대충 본 뒤 그대로 발행한다.",
            "after": "초고를 독자 눈으로 다시 읽으며 재미없고 막히는 대목을 끝까지 고친다.",
        },
        "logic_flow": [
            "첫째 기준: '내가 독자라면 이 글을 읽겠는가?'",
            "재미·팩트·리듬·단순함 기준으로 5단계 점검",
            "밀다(推)와 두드리다(敲)를 고민할 때 명문 탄생",
        ],
        "script": "초고를 독자 눈으로 다시 읽으며 재미없고 막히는 대목을 끝까지 고친다.",
        "quest": "방금 쓴 글에 '내가 남이라면 이걸 끝까지 읽을까?'라고 냉정하게 물어보세요.",
    },
    {
        "id": "PARK1-20",
        "book_id": "park1",
        "book_title": "2. 기자의 글쓰기 원칙편",
        "deck_id": "park1-p2",
        "deck_title": "PART 2 · 리듬·기승전결·마무리·퇴고",
        "deck_sub": "5~10장 · 리듬·기승전결·스토리·끝문장·퇴고",
        "chapter": "10장 · 품격 있는 글",
        "category": "기자의 글쓰기 원칙",
        "theme": "lavender",
        "title": "기술이 체화되면 비로소 자기 문체가 나온다",
        "sentence_structure": "쉬움 · 짧음 · 팩트 · 리듬 → 나만의 문체 완성",
        "grammar_fix": {
            "before": "유명 작가의 문체를 흉내 내며 멋있어 보이는 표현만 억지로 끼워 넣는다.",
            "after": "쉬움·짧음·팩트·리듬의 기본 기술을 익히니 나만의 담백한 문체가 생겼다.",
        },
        "logic_flow": [
            "남의 문체를 베끼면 결국 어색한 가짜 글이 됨",
            "기초 글 기술을 반복 훈련해 몸에 익히기",
            "소재와 마음에 따라 자유롭게 변하는 문체 완성",
        ],
        "script": "쉬움, 짧음, 팩트, 리듬의 기본 기술을 익히니 나만의 담백한 문체가 생겼다.",
        "quest": "오늘 배운 원칙 중 '쉬움·짧음·팩트·리듬' 중 내가 가장 먼저 고칠 1가지를 정해 보세요.",
    },
]

THEMES = ["cream", "sage", "sand", "lavender"]


def shorten(text: str, limit: int = 58) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).strip().strip('"')
    if len(s) <= limit:
        return s
    # Try cutting at first sentence boundary if long
    m = re.match(r"^([^.!?]+[.!?])", s)
    if m and 18 <= len(m.group(1)) <= limit:
        return m.group(1).strip()
    return s[: limit - 1].rstrip() + "…"


def parse_before_after(text: str) -> dict:
    before = ""
    after = ""
    m_before = re.search(r"❌[^\n]*:\s*\n?\"?([^\n\"]+)\"?", text)
    m_after = re.search(r"✅[^\n]*:\s*\n?\"?([^\n\"]+)\"?", text)
    if m_before:
        before = m_before.group(1).strip().strip('"')
    if m_after:
        after = m_after.group(1).strip().strip('"')
    return {
        "before": shorten(before, 62),
        "after": shorten(after, 68),
    }


def enrich_speaking(item: dict, idx_zero: int) -> dict:
    deck_idx = idx_zero // 10
    deck_meta = [
        ("sp-p1", "PART 1 · 보고·설득 & 회의·협상", "Day 01~10 · 핵심 보고와 부드러운 협상"),
        ("sp-p2", "PART 2 · 일상·대화 & 발표 기본", "Day 11~20 · 호감 가는 대화와 발표 뼈대"),
        ("sp-p3", "PART 3 · 발표 심화 & 감정·갈등", "Day 21~30 · 설득력 있는 발표와 갈등 조율"),
    ][min(deck_idx, 2)]

    fw_lines = [ln.strip() for ln in str(item.get("framework", "")).splitlines() if ln.strip()]
    formula = fw_lines[0].strip("[]") if fw_lines else "결론 → 근거 → 다음 행동"
    formula = shorten(formula, 42)

    parts = [p.strip() for p in re.split(r"→|->", formula) if p.strip()]
    if len(parts) >= 3:
        logic_flow = [shorten(p, 26) for p in parts[:3]]
    elif len(parts) == 2:
        logic_flow = [shorten(parts[0], 26), shorten(parts[1], 26), "핵심 행동으로 마무리"]
    else:
        logic_flow = [
            "핵심 결론부터 첫 문장에 제시",
            "구체적 수치·사실 1개로 뒷받침",
            "다음 행동·선택지로 깔끔히 마무리",
        ]

    gf = item.get("grammar_fix")
    if isinstance(gf, dict) and gf.get("before") and gf.get("after"):
        grammar_fix = {
            "before": shorten(gf["before"], 62),
            "after": shorten(gf["after"], 68),
        }
    else:
        grammar_fix = parse_before_after(item.get("before_after", ""))

    return {
        "id": item["id"],
        "book_id": "speaking30",
        "book_title": "3. 실전 스피치 30일",
        "deck_id": deck_meta[0],
        "deck_title": deck_meta[1],
        "deck_sub": deck_meta[2],
        "chapter": f"{item['id']} · {item['category']}",
        "category": item["category"],
        "theme": THEMES[idx_zero % len(THEMES)],
        "title": shorten(item.get("situation", item.get("title", "")), 34),
        "sentence_structure": formula,
        "grammar_fix": grammar_fix,
        "logic_flow": logic_flow,
        "script": item.get("script", ""),
        "quest": item.get("quest", ""),
        # Legacy fields for CSV compatibility
        "situation": item.get("situation", item.get("title", "")),
        "framework": item.get("framework", formula),
        "before_after": item.get("before_after", f"❌ {grammar_fix['before']}\n✅ {grammar_fix['after']}"),
    }


def expand_curated(lessons: list[dict]) -> list[dict]:
    out = []
    for x in lessons:
        item = dict(x)
        item["situation"] = x["title"]
        item["framework"] = f"[{x['sentence_structure']}]"
        item["before_after"] = f"❌ {x['grammar_fix']['before']}\n✅ {x['grammar_fix']['after']}"
        out.append(item)
    return out


def main() -> int:
    existing = json.loads(CURATED_JSON.read_text(encoding="utf-8"))
    speaking_only = [
        x for x in existing
        if not str(x.get("id", "")).startswith(("YOO-", "PARK1-", "PARK2-"))
    ]
    enriched_speaking = [enrich_speaking(x, i) for i, x in enumerate(speaking_only)]

    yoo_full = expand_curated(YOO_LESSONS)
    park1_full = expand_curated(PARK1_LESSONS)

    merged = yoo_full + park1_full + enriched_speaking

    CURATED_JSON.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    LESSONS_JS.write_text(
        "window.SPEAKING_LESSONS = " + json.dumps(merged, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    print(
        f"[완료] 총 {len(merged)}장 "
        f"(유시민 특강 {len(yoo_full)}장[10×2] + 기자의 글쓰기 원칙편 {len(park1_full)}장[10×2] + 실전 스피치 {len(enriched_speaking)}장[10×3])"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
