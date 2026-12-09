#!/usr/bin/env python3
"""
1번 코스 《유시민의 글쓰기 특강》 12강을 맨 앞에 배치하고,
기존 실전 스피치 30강과 함께 4대 핵심 요소
(문장구성, 강조포인트, 비문교정, 논리전개)를 갖춘 통합 데이터를 생성합니다.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
CURATED_JSON = ROOT_DIR / "data" / "speaking_curated.json"
LESSONS_JS = ROOT_DIR / "docs" / "lessons_data.js"

YOO_LESSONS = [
    {
        "id": "YOO-01",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제1장 · 글쓰기의 철칙",
        "category": "유시민 특강",
        "title": "한 문장으로 주제를 못 박아라",
        "situation": "글을 쓰거나 보고를 시작하기 전, 내가 하려는 핵심 말을 한 문장으로 압축해야 할 때",
        "sentence_structure": {
            "formula": "[핵심 결론(주제) 1문장] → [근거 1] → [근거 2]",
            "detail": "주제가 분명하면 문장이 저절로 짧아집니다. 도입부 배경 설명을 걷어내고 '내가 말하고 싶은 단 하나의 결론'을 첫 문장에 놓으세요."
        },
        "emphasis_point": {
            "headline": "첫 10초 안에 결론(주제)을 먼저 던져라",
            "keywords": ["주제 선명성", "두괄식 결론", "청자 중심 배려"]
        },
        "grammar_fix": {
            "before": "요즘 우리 팀 업무 방식에 대해 여러 가지 의견이 나오고 있고 저도 며칠 고민해 봤는데 회의 시간이 좀 긴 것 같기도 하고 개선이 필요하지 않을까 생각합니다.",
            "after": "우리 팀 주간 회의를 30분으로 줄여야 합니다. 안건을 전날 공유하면 핵심 결정만 빠르게 끝낼 수 있기 때문입니다.",
            "reason": "주제가 흐린 만연체('~것 같기도 하고')를 단정적 주제문 + 근거 단문 2개로 압축했습니다."
        },
        "logic_flow": [
            "① 주제 선언: 무엇을 주장하는지 한 문장으로 못 박기",
            "② 근거 배치: '왜 그런가?'를 객관적 사실 2가지로 뒷받침",
            "③ 청자 배려: 내 지식 자랑이 아니라 상대가 오해 없이 이해하게 마무리"
        ],
        "script": "우리 팀 주간 회의를 30분으로 줄여야 합니다. 안건을 전날 공유하면 핵심 결정만 빠르게 끝낼 수 있기 때문입니다.",
        "quest": "오늘 누군가에게 전할 핵심 메시지 하나를 골라, 배경 설명 없이 '결론 1문장 + 이유 1문장'으로 소리 내어 말해 보세요."
    },
    {
        "id": "YOO-02",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제2장 · 논증의 미학",
        "category": "유시민 특강",
        "title": "취향 고백이 아니라 '논증'으로 설득하라",
        "situation": "회의나 제안에서 '제 생각엔 이게 좋아요' 대신 상대를 납득시키는 논리를 세울 때",
        "sentence_structure": {
            "formula": "[객관적 전제(데이터·기준)] + [인과 연결] → [타당한 결론]",
            "detail": "'좋다/싫다'는 감상일 뿐 주장이 아닙니다. '제 생각에는~'을 지우고, 보편적 기준과 수치로 문장의 주어를 바꾸세요."
        },
        "emphasis_point": {
            "headline": "'제 생각에는~'을 빼고 기준과 데이터를 주어로 세워라",
            "keywords": ["취향 ≠ 주장", "전제와 결론", "인과관계"]
        },
        "grammar_fix": {
            "before": "제 개인적인 생각으로는 A안이 훨씬 깔끔하고 좋아 보여서 이걸로 가는 게 맞을 것 같습니다.",
            "after": "최근 3개월 고객 이탈 데이터를 보면 결제 단계 축소가 시급합니다. 따라서 입력 단계를 절반 줄인 A안이 가장 타당합니다.",
            "reason": "주관적 취향 고백('좋아 보여서')을 객관적 데이터(전제) → 결론의 논증 구조로 바꿨습니다."
        },
        "logic_flow": [
            "① 기준 제시: 모두가 동의할 보편적 기준·데이터 꺼내기",
            "② 인과 연결: 그 기준에 비추어 왜 이 안이 맞는지 연결",
            "③ 주장 도출: 감정이 아닌 논리적 귀결로 결론 제시"
        ],
        "script": "최근 3개월 고객 이탈 데이터를 보면 결제 단계 축소가 시급합니다. 따라서 입력 단계를 절반 줄인 A안이 가장 타당합니다.",
        "quest": "'나는 이 아이디어가 좋다'라는 문장에서 '나는/좋다'를 빼고, 객관적 이유 1개를 붙인 논증 문장으로 바꿔 말해 보세요."
    },
    {
        "id": "YOO-03",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제2장 · 논증의 미학",
        "category": "유시민 특강",
        "title": "반론을 먼저 짚으면 설득력이 2배가 된다",
        "situation": "내 주장에 반대할 가능성이 높은 상대를 미리 무장 해제시키며 설득할 때",
        "sentence_structure": {
            "formula": "[예상 반론 인정] → [그러나/해결책 제시] → [핵심 주장 강화]",
            "detail": "상대가 꺼낼 가장 센 반론을 내가 먼저 말하면 '충분히 고민했구나'라는 신뢰가 생깁니다."
        },
        "emphasis_point": {
            "headline": "상대의 가장 강한 반론을 내가 먼저 꺼내서 방어하라",
            "keywords": ["선제적 반론", "신뢰도 상승", "방어 논리"]
        },
        "grammar_fix": {
            "before": "이 자동화 툴은 무조건 도입해야 합니다. 단점은 별로 없고 그냥 써보면 다 좋아할 겁니다.",
            "after": "초기 도입 비용이 부담된다는 우려가 있을 수 있습니다. 하지만 반복 업무가 주 5시간 줄어 3개월이면 비용을 회수합니다.",
            "reason": "일방적 우기기('무조건, 별로 없고')를 제거하고, 예상 반론(비용)을 인정한 뒤 수치로 방어했습니다."
        },
        "logic_flow": [
            "① 반론 선제 제시: '물론 ~라는 우려가 있을 수 있습니다'",
            "② 한계 인정 및 돌파: 그 우려를 상쇄하는 구체적 해법·수치 제시",
            "③ 결론 재확인: 리스크까지 검토한 최선의 안임을 못 박기"
        ],
        "script": "초기 도입 비용이 부담된다는 우려가 있을 수 있습니다. 하지만 반복 업무가 주 5시간 줄어 3개월이면 비용을 회수합니다.",
        "quest": "내가 밀고 싶은 제안 1가지에 대해 상대가 할 법한 가장 날카로운 반론을 먼저 말하고 1문장으로 방어해 보세요."
    },
    {
        "id": "YOO-04",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제3장 · 글쓰기 전략",
        "category": "유시민 특강",
        "title": "설계도(개요)를 먼저 선언하고 군더더기를 쳐내라",
        "situation": "설명이 길어지거나 글이 산으로 가는 것을 막고 싶을 때",
        "sentence_structure": {
            "formula": "[목차 선언: 크게 3가지입니다] → [첫째] → [둘째] → [셋째]",
            "detail": "첫 문장이 안 풀리면 주제가 덜 정리된 신호입니다. 쓰기·말하기 전에 3줄 설계도를 먼저 그리고, 주제와 무관한 문장은 아까워도 삭제하세요."
        },
        "emphasis_point": {
            "headline": "'오늘 드릴 말씀은 세 가지입니다'로 청자의 머릿속에 서랍을 만들어라",
            "keywords": ["개요 설계도", "첫 문장의 힘", "무관한 내용 삭제"]
        },
        "grammar_fix": {
            "before": "음, 일단 어제 미팅 얘기부터 하자면 분위기는 좋았고요, 아 맞다 커피도 맛있었는데, 어쨌든 일정 얘기랑 예산 얘기가 나왔습니다.",
            "after": "어제 미팅 핵심은 두 가지입니다. 첫째, 출시 일정을 일주일 앞당기기로 했습니다. 둘째, 마케팅 예산은 기존 범위 안에서 집행합니다.",
            "reason": "주제와 무관한 사족('커피도 맛있었는데')을 쳐내고, 번호 설계도(첫째·둘째)로 구조를 세웠습니다."
        },
        "logic_flow": [
            "① 전체 지도 예고: 몇 가지 핵심을 말할지 먼저 선언",
            "② 소주제별 배치: 한 덩어리에 하나의 논점만 담기",
            "③ 과감한 삭제: 주제와 상관없는 아까운 에피소드 쳐내기"
        ],
        "script": "어제 미팅 핵심은 두 가지입니다. 첫째, 출시 일정을 일주일 앞당기기로 했습니다. 둘째, 마케팅 예산은 기존 범위 안에서 집행합니다.",
        "quest": "최근 겪은 일이나 업무 내용을 '핵심은 두 가지입니다. 첫째 ~, 둘째 ~' 구조로 20초 안에 요약해 보세요."
    },
    {
        "id": "YOO-05",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제4장 · 자료와 해석",
        "category": "유시민 특강",
        "title": "사실(Fact)과 해석(Interpretation)을 분리하라",
        "situation": "뉴스·책·데이터를 요약하는 데 그치지 않고 나만의 통찰을 보여주고 싶을 때",
        "sentence_structure": {
            "formula": "[검증된 사실(Fact)] + [그래서 이것이 뜻하는 바(나만의 해석)]",
            "detail": "사실만 나열하면 단순 요약이고, 해석만 늘어놓으면 뇌피셜이 됩니다. '사실은 A입니다. 이것이 의미하는 바는 B입니다'로 구분하세요."
        },
        "emphasis_point": {
            "headline": "줄거리 요약으로 끝내지 말고 '그래서 내 해석은 ~이다'를 반드시 붙여라",
            "keywords": ["Fact vs 해석", "출처 신뢰성", "나만의 관점"]
        },
        "grammar_fix": {
            "before": "요즘 2030 세대가 독서를 많이 안 한다고 하고 쇼츠만 본다는데 큰일인 것 같습니다.",
            "after": "문화체육관광부 조사에 따르면 성인 연평균 독서량이 3.9권으로 줄었습니다. 저는 이를 '읽기 포기'가 아니라 '짧고 밀도 높은 지식으로의 소비 이동'으로 봅니다.",
            "reason": "막연한 통념('~한다고 하고')을 검증된 출처(Fact)로 바꾸고, 뒤에 나만의 고유한 해석을 분리해 붙였습니다."
        },
        "logic_flow": [
            "① 팩트 제시: 검증 가능한 출처·통계·사건을 담백하게 제시",
            "② 의미 질문: '이 현상이 우리에게 어떤 의미를 갖는가?'",
            "③ 관점 선언: 남들과 다른 나만의 해석 한 문장으로 마무리"
        ],
        "script": "문화체육관광부 조사에 따르면 성인 연평균 독서량이 3.9권으로 줄었습니다. 저는 이를 읽기 포기가 아니라 짧고 밀도 높은 지식으로의 소비 이동으로 봅니다.",
        "quest": "오늘 본 뉴스나 수치 하나를 떠올리고 [객관적 사실 1문장] + [내가 보는 의미 1문장]으로 말해 보세요."
    },
    {
        "id": "YOO-06",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제5장 · 읽기 없는 쓰기는 없다",
        "category": "유시민 특강",
        "title": "정확한 어휘와 1분 발췌 요약이 표현력을 만든다",
        "situation": "생각은 있는데 적확한 단어가 안 떠오르고 말이 뭉뚱그려질 때",
        "sentence_structure": {
            "formula": "[모호한 뭉뚱그림 어휘 제거] → [문맥에 딱 맞는 정확한 동사·명사 선택]",
            "detail": "독해력이 곧 표현력입니다. '거시기, 약간, 그런 느낌' 대신 정확한 개념어를 고르는 습관이 글과 말의 해상도를 바꿉니다."
        },
        "emphasis_point": {
            "headline": "비슷한 단어 사이에서 '딱 맞는 한 단어'를 고르면 설명이 반으로 줄어든다",
            "keywords": ["발췌 요약", "정확한 어휘", "독해력=표현력"]
        },
        "grammar_fix": {
            "before": "그 팀장님은 뭔가 사람들을 좀 잘 챙겨주고 분위기도 좋게 만드는 그런 스타일이에요.",
            "after": "그 팀장님은 팀원의 의견을 끝까지 경청하고, 실패 책임을 먼저 떠안는 신뢰형 리더입니다.",
            "reason": "'뭔가, 좀, 그런 스타일' 같은 모호한 표현을 구체적 행동(경청·책임)과 정확한 어휘로 교체했습니다."
        },
        "logic_flow": [
            "① 핵심 추출: 읽은 글·들은 말에서 저자의 주장 한 줄 뽑기",
            "② 어휘 정밀화: '좋다·크다·많다'를 구체적 명사·동사로 치환",
            "③ 자기 언어화: 책을 덮고 내 말로 1분 요약해 출력하기"
        ],
        "script": "그 팀장님은 팀원의 의견을 끝까지 경청하고, 실패 책임을 먼저 떠안는 신뢰형 리더입니다.",
        "quest": "방금 읽은 글이나 오늘 본 콘텐츠 하나를 30초 안에 '정확한 키워드 2개'를 넣어 요약해 보세요."
    },
    {
        "id": "YOO-07",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제6장 · 쓰기의 기술 ①",
        "category": "유시민 특강",
        "title": "한 문장에 한 생각만! 단문으로 끊어 써라",
        "situation": "문장이 길어지면서 앞뒤가 꼬이고 듣는 사람이 숨이 막힐 때",
        "sentence_structure": {
            "formula": "[40~50자 이내 단문 1] . [단문 2] . [단문 3] .",
            "detail": "'~했는데, ~여서, ~인 것 같고'처럼 연결어미로 꼬리를 물지 마세요. 마침표(.)를 찍는 순간 비문의 80%가 사라집니다."
        },
        "emphasis_point": {
            "headline": "마침표를 아끼지 마라! 문장이 짧아지면 비문이 사라진다",
            "keywords": ["1문장 1생각", "40~50자 단문", "마침표 찍기"]
        },
        "grammar_fix": {
            "before": "어제 고객사 담당자와 통화했는데 일정이 촉박하다고 하셔서 우리가 우선순위를 다시 잡아야 할 것 같고 오늘 안에 수정안을 보내야 합니다.",
            "after": "어제 고객사 담당자와 통화했습니다. 일정이 촉박하다고 합니다. 우선순위를 다시 잡고, 오늘 안에 수정안을 보내야 합니다.",
            "reason": "1개의 장문(77자)을 1문장 1생각의 단문 3개로 끊어 가독성과 전달력을 단숨에 높였습니다."
        },
        "logic_flow": [
            "① 장문 탐지: 연결어미('~는데, ~해서, ~하고')가 2번 넘으면 경고",
            "② 과감한 절단: 생각 단위마다 마침표(.) 찍고 새로 시작",
            "③ 호흡 확인: 한 숨에 읽히는 길이(40~50자)로 정렬"
        ],
        "script": "어제 고객사 담당자와 통화했습니다. 일정이 촉박하다고 합니다. 우선순위를 다시 잡고, 오늘 안에 수정안을 보내야 합니다.",
        "quest": "오늘 있었던 일을 연결어미('~해서, ~는데') 없이 오직 마침표로만 끊어 3문장으로 말해 보세요."
    },
    {
        "id": "YOO-08",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제6장 · 쓰기의 기술 ②",
        "category": "유시민 특강",
        "title": "접속사와 과장된 수식어를 덜어내라",
        "situation": "'매우, 정말, 엄청난, 그리고, 그래서'가 많아 글이 가볍고 산만해 보일 때",
        "sentence_structure": {
            "formula": "[명사(주어)] + [강한 동사(서술어)] (형용사·부사·접속사 최소화)",
            "detail": "앞뒤 문장의 논리가 맞으면 '그래서, 그리고, 왜냐하면'을 빼도 자연스럽게 이어집니다. 부사를 덜어낼수록 명사와 동사가 단단해집니다."
        },
        "emphasis_point": {
            "headline": "형용사·부사를 뺄수록 문장의 무게와 신뢰감이 커진다",
            "keywords": ["수식어 다이어트", "접속사 최소화", "명사·동사 중심"]
        },
        "grammar_fix": {
            "before": "그리고 이번에 정말 엄청나게 획기적인 신기능이 드디어 출시되었는데, 그래서 고객들이 매우 크게 만족하고 있습니다.",
            "after": "새 기능이 출시됐습니다. 고객 재방문율이 2주 만에 18% 올랐습니다.",
            "reason": "'그리고, 정말, 엄청나게, 획기적인, 그래서, 매우 크게'를 모두 덜어내고 사실과 동사만 남겼습니다."
        },
        "logic_flow": [
            "① 접속사 삭제 테스트: '그리고·그래서·그러나'를 지워도 뜻이 통하면 삭제",
            "② 감정 부사 제거: '정말·매우·엄청난' 대신 구체적 수치·사실 투입",
            "③ 뼈대 강화: 명사와 동사만으로 문장이 스스로 서게 만들기"
        ],
        "script": "새 기능이 출시됐습니다. 고객 재방문율이 2주 만에 18% 올랐습니다.",
        "quest": "'정말 너무 힘든 하루였다'를 부사('정말, 너무') 없이 구체적 사실과 동사만으로 1문장으로 바꿔 말해 보세요."
    },
    {
        "id": "YOO-09",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제6장 · 쓰기의 기술 ③",
        "category": "유시민 특강",
        "title": "번역투·피동형을 걷어내고 주어-술어를 맞춰라",
        "situation": "'~되어지다, ~에 있어서, ~의 경우' 같은 어색한 보고서체·비문을 교정할 때",
        "sentence_structure": {
            "formula": "[행위자(주어)] + [능동형 서술어] (주어-술어 1:1 호응 확인)",
            "detail": "이중 피동('되어지다, 보여지다')과 번역투('~에 있어서, ~에 다름 아니다')를 능동형 우리말로 고치고, 주어와 서술어가 짝이 맞는지 끝까지 확인하세요."
        },
        "emphasis_point": {
            "headline": "'~되어진다'를 능동형으로 바꾸고, 주어와 끝말(술어)만 따로 떼어 붙여보라",
            "keywords": ["번역투 제거", "능동형 전환", "주어-술어 호응"]
        },
        "grammar_fix": {
            "before": "이 프로젝트의 성공에 있어서 가장 중요한 것은 팀원 간의 소통이 잘 이루어져야 한다고 생각되어집니다.",
            "after": "이 프로젝트가 성공하려면 팀원끼리 잘 소통해야 합니다.",
            "reason": "주어('가장 중요한 것은')와 술어('생각되어집니다')의 호응 오류, 번역투('~에 있어서'), 이중피동('생각되어집니다')을 한 번에 교정했습니다."
        },
        "logic_flow": [
            "① 호응 점검: 주어('~은/는')와 맨 끝 술어만 붙여 말이 되는지 확인",
            "② 번역투 제거: '~에 있어서, ~의 경우, ~에 대해'를 조사로 단순화",
            "③ 능동형 전환: '진행되어지다 → 진행하다 / 판단되어진다 → 판단한다'"
        ],
        "script": "이 프로젝트가 성공하려면 팀원끼리 잘 소통해야 합니다.",
        "quest": "'검토되어질 예정입니다'와 '가장 큰 문제는 시간이 부족하다는 점입니다'를 자연스러운 능동·호응 문장으로 고쳐 말해 보세요."
    },
    {
        "id": "YOO-10",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제7장 · 맞춤법과 띄어쓰기",
        "category": "유시민 특강",
        "title": "띄어쓰기는 글의 호흡, 멈춤(Pause)은 말의 강조다",
        "situation": "핵심 단어가 상대 귀에 꽂히도록 시각적·청각적 호흡을 설계할 때",
        "sentence_structure": {
            "formula": "[의미 단위 끊기] ⏸ (0.5초 멈춤) → [핵심 키워드 또박또박 강조]",
            "detail": "글에서 띄어쓰기가 독자의 이해 속도를 돕는 호흡 장치라면, 말하기에서는 핵심 단어 앞뒤의 '0.5초 멈춤(Pause)'이 가장 강력한 강조 버튼입니다."
        },
        "emphasis_point": {
            "headline": "중요한 단어 바로 앞에서 0.5초 멈추면 목소리를 높이지 않아도 집중된다",
            "keywords": ["의미 단위 호흡", "0.5초 휴지(Pause)", "기본기 신뢰도"]
        },
        "grammar_fix": {
            "before": "우리가이번분기집중해야할것은비용절감이아니라고객유지율입니다 (쉼 없이 속사포 발화)",
            "after": "우리가 이번 분기 집중할 것은 / 비용 절감이 아닙니다. ⏸ (0.5초) 바로 '고객 유지율'입니다.",
            "reason": "의미 단위로 호흡을 끊고 핵심어('고객 유지율') 직전에 짧은 멈춤을 넣어 전달력을 극대화했습니다."
        },
        "logic_flow": [
            "① 의미 단위 분할: 주어부 / 대조부 / 핵심 결론부로 호흡 나누기",
            "② 직전 휴지(Pause): 가장 강조할 키워드 바로 앞에서 0.5초 멈춤",
            "③ 또박또박 종결: 마지막 어미를 흐리지 않고 분명하게 내려 마무리"
        ],
        "script": "우리가 이번 분기 집중할 것은 비용 절감이 아닙니다. 바로 고객 유지율입니다.",
        "quest": "방금 스크립트를 읽을 때 '바로' 앞에서 0.5초 멈췄다가 '고객 유지율'을 또박또박 말해 보세요."
    },
    {
        "id": "YOO-11",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제8장 · 시험 글쓰기와 보고",
        "category": "유시민 특강",
        "title": "질문의 의도에 10초 안에 직답하라",
        "situation": "상사·면접관·평가자의 질문을 받았을 때 동문서답 없이 점수를 따야 할 때",
        "sentence_structure": {
            "formula": "[질문에 대한 직답(Yes/No·핵심)] → [이유 2가지] → [보완 한 줄]",
            "detail": "질문자가 무엇을 묻는지 정확히 파악하고, 배경 설명부터 늘어놓지 말고 질문에 대한 직접적 답부터 10초 안에 꺼내세요."
        },
        "emphasis_point": {
            "headline": "배경 설명은 뒤로! 질문에 대한 Yes/No와 핵심 답을 첫 10초에 꽂아라",
            "keywords": ["질문 의도 파악", "10초 직답", "동문서답 금지"]
        },
        "grammar_fix": {
            "before": "(질문: 이번 주 출시 가능한가요?) 아, 개발팀이 어제 야근도 하고 테스트도 열심히 돌리고 있는데 몇 가지 확인 중이라서요...",
            "after": "(질문: 이번 주 출시 가능한가요?) 네, 금요일 오후 3시 출시 가능합니다. 핵심 기능 테스트를 마쳤고, 남은 UI 수정 1건만 오늘 완료됩니다.",
            "reason": "동문서답식 경위 나열을 지우고 질문의 의도(가능 여부)에 '네, 가능합니다'로 직답한 뒤 근거를 붙였습니다."
        },
        "logic_flow": [
            "① 의도 포착: 상대가 묻는 핵심(가능 여부/원인/대안) 1초 파악",
            "② 10초 직답: Yes/No 또는 핵심 결론을 첫 문장으로 제시",
            "③ 근거 압축: 제한 시간 안에 핵심 근거 1~2개만 깔끔히 배치"
        ],
        "script": "네, 금요일 오후 3시 출시 가능합니다. 핵심 기능 테스트를 마쳤고, 남은 UI 수정 한 건만 오늘 완료됩니다.",
        "quest": "'요즘 그 일 잘 되고 있어요?'라는 질문을 상상하고, 배경 설명 없이 첫 5초 안에 직답+근거로 답해 보세요."
    },
    {
        "id": "YOO-12",
        "track": "1. 유시민의 글쓰기 특강",
        "chapter": "제9~10장 · 전략적 독서와 퇴고",
        "category": "유시민 특강",
        "title": "소리 내어 읽어보면 비문이 귀에 걸린다 (음성 퇴고)",
        "situation": "초고를 쓰거나 중요한 발표·보고를 앞두고 문장을 최종 다듬을 때",
        "sentence_structure": {
            "formula": "[거친 초고 작성] → [소리 내어 낭독/녹음] → [숨 막히는 곳·비문 삭제]",
            "detail": "초고는 누구나 거칩니다. 진짜 실력은 고쳐 쓰기(퇴고)에서 나옵니다. 눈으로만 보지 말고 입으로 소리 내어 읽으면 어색한 문장과 추임새가 즉시 걸립니다."
        },
        "emphasis_point": {
            "headline": "눈은 비문을 속이지만, 입과 귀는 어색한 문장을 즉시 찾아낸다",
            "keywords": ["음성 퇴고", "매일 짧게 쓰기", "고전 명제 활용"]
        },
        "grammar_fix": {
            "before": "(눈으로만 확인한 초고) 본 사안의 추진에 있어 효율성의 극대화를 도모하고자 금일 회의를 개최하게 되었습니다.",
            "after": "(소리 내어 고친 퇴고본) 업무 효율을 높일 방법을 정하려고 오늘 회의를 열었습니다.",
            "reason": "소리 내어 읽었을 때 딱딱하고 숨이 막히는 한자어·관료투를 입에 자연스럽게 붙는 쉬운 우리말로 퇴고했습니다."
        },
        "logic_flow": [
            "① 초고 완성: 완벽주의를 버리고 일단 끝까지 짧게 쓰기",
            "② 음성 퇴고: 소리 내어 읽거나 녹음해 들으며 걸리는 문장 표시",
            "③ 최종 연마: 군더더기·추임새·어려운 한자어를 쉬운 우리말로 교체"
        ],
        "script": "업무 효율을 높일 방법을 정하려고 오늘 회의를 열었습니다.",
        "quest": "내가 최근에 보낸 메신저나 이메일 문장 하나를 소리 내어 읽어보고, 어색하게 걸리는 단어 2개를 쉬운 말로 고쳐 보세요."
    },
]


def parse_before_after(text: str) -> dict:
    before = ""
    after = ""
    m_before = re.search(r"❌[^\n]*:\s*\n?\"?([^\n\"]+)\"?", text)
    m_after = re.search(r"✅[^\n]*:\s*\n?\"?([^\n\"]+)\"?", text)
    if m_before:
        before = m_before.group(1).strip().strip('"')
    if m_after:
        after = m_after.group(1).strip().strip('"')
    if not before or not after:
        parts = [p.strip() for p in text.split("\n\n") if p.strip()]
        if len(parts) >= 2:
            before = before or parts[0]
            after = after or parts[1]
    return {
        "before": before,
        "after": after,
        "reason": "모호하고 길게 늘어진 표현을 핵심 결론과 구체적 행동 중심의 단문으로 교정했습니다."
    }


def enrich_speaking_lesson(item: dict) -> dict:
    # Already enriched?
    if item.get("track") == "1. 유시민의 글쓰기 특강":
        return item

    fw_lines = [ln.strip() for ln in str(item.get("framework", "")).splitlines() if ln.strip()]
    formula = fw_lines[0].strip("[]") if fw_lines else "결론 → 근거 → 다음 행동"
    bullets = [ln.lstrip("•-* ").strip() for ln in fw_lines[1:] if ln.strip()]
    detail = " ".join(bullets) if bullets else formula

    # Build logic_flow from arrow-separated formula if possible
    parts = [p.strip() for p in re.split(r"→|->", formula) if p.strip()]
    circled = ["①", "②", "③", "④"]
    if len(parts) >= 2:
        logic_flow = [f"{circled[i] if i < 4 else f'{i+1}.'} {p}" for i, p in enumerate(parts[:4])]
    else:
        logic_flow = [
            "① 핵심 결론: 상대가 가장 궁금한 답부터 먼저 제시",
            "② 구체적 근거: 추상적 느낌 대신 수치·사실 1개 연결",
            "③ 행동 마무리: 다음 액션이나 선택지를 명확히 제안",
        ]

    # Extract keywords from category + formula
    raw_kw = [item.get("category", "실전 스피치")]
    for p in parts[:2]:
        clean_p = re.sub(r"\([^)]*\)", "", p).strip()
        if clean_p and len(clean_p) <= 14:
            raw_kw.append(clean_p)

    return {
        "id": item["id"],
        "track": "2. 실전 스피치 30일",
        "chapter": f"{item['id']} · {item['category']}",
        "category": item["category"],
        "title": item["situation"],
        "situation": item["situation"],
        "sentence_structure": {
            "formula": formula,
            "detail": detail,
        },
        "emphasis_point": {
            "headline": bullets[0] if bullets else formula,
            "keywords": raw_kw[:3],
        },
        "grammar_fix": parse_before_after(item.get("before_after", "")),
        "logic_flow": logic_flow,
        "script": item.get("script", ""),
        "quest": item.get("quest", ""),
        # Keep legacy fields for full backwards compatibility
        "framework": item.get("framework", ""),
        "before_after": item.get("before_after", ""),
    }


def main() -> int:
    existing = json.loads(CURATED_JSON.read_text(encoding="utf-8"))
    # Filter out any previous YOO-* items to stay idempotent
    speaking_only = [x for x in existing if not str(x.get("id", "")).startswith("YOO-")]
    enriched_speaking = [enrich_speaking_lesson(x) for x in speaking_only]

    # Add legacy string fields to YOO_LESSONS too for CSV / Sheets compatibility
    yoo_full = []
    for y in YOO_LESSONS:
        item = dict(y)
        item["framework"] = f"[{y['sentence_structure']['formula']}]\n• {y['sentence_structure']['detail']}\n• 강조: {y['emphasis_point']['headline']}"
        item["before_after"] = f"❌ 비문/흐린 말투:\n\"{y['grammar_fix']['before']}\"\n\n✅ 교정된 문장:\n\"{y['grammar_fix']['after']}\"\n\n💡 교정 포인트: {y['grammar_fix']['reason']}"
        yoo_full.append(item)

    merged = yoo_full + enriched_speaking

    CURATED_JSON.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    LESSONS_JS.write_text(
        "window.SPEAKING_LESSONS = " + json.dumps(merged, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    print(f"[완료] 총 {len(merged)}개 카드 생성 (1번 유시민 특강 {len(yoo_full)}강 + 2번 실전 스피치 {len(enriched_speaking)}강)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
