"""상담 API 의 테스트입니다. 답은 conftest.py 의 Mock 모델이 합니다.

배우는 것: 질문 유형과 SSE 이벤트의 순서 확인하기
직접 하기: 질문 유형마다 고객이 보는 안내 테스트하기(TODO 2)
"""

import json
from typing import Any

import pytest
from fastapi.testclient import TestClient


# ---------- 예시 1: 질문 유형 ----------
# ids: 테스트 결과에 보일 이름입니다. 한글 입력은 결과에서 읽기 어려워 이름을 따로 적습니다
@pytest.mark.parametrize(
    ("question", "question_type"),
    [("의자를 추천해 줘", "상품 추천"), ("내 주문을 보여 줘", "주문 문의"), ("상담원을 연결해 줘", "상담원 연결")],
    ids=["recommend", "order", "staff"],
)
def test_question_type(client: TestClient, hong: dict[str, str], question: str, question_type: str) -> None:
    """질문 유형마다 200 으로 답하고, 그 유형으로 분류했는지 봅니다."""
    response = client.post("/chat", json={"question": question, "conversation_id": "test"}, headers=hong)
    assert response.status_code == 200
    assert response.json()["question_type"] == question_type


# ---------- 예시 2: SSE 이벤트의 순서 ----------
def read_events(client: TestClient, headers: dict[str, str], question: str) -> list[tuple[str, dict[str, Any]]]:
    """실시간 상담에 질문을 보내고, 받은 이벤트를 (이벤트 이름, 내용) 의 리스트로 돌려줍니다."""
    text = client.post("/chat/stream", json={"question": question, "conversation_id": "test"}, headers=headers).text
    names = [line.removeprefix("event: ") for line in text.splitlines() if line.startswith("event: ")]
    contents = [json.loads(line.removeprefix("data: ")) for line in text.splitlines() if line.startswith("data: ")]
    return list(zip(names, contents, strict=True))


def test_stream_order(client: TestClient, hong: dict[str, str]) -> None:
    """status 두 개, token 여러 개, done 하나가 차례로 옵니다."""
    names = [name for name, _ in read_events(client, hong, "의자를 추천해 줘")]
    assert names[:2] == ["status", "status"]
    assert set(names[2:-1]) == {"token"}
    assert names[-1] == "done"


# ---------- 직접 하기: 질문 유형마다 고객이 보는 안내 ----------
# TODO 2: 함수 위에 parametrize 를 적어, 예시 1 의 질문 셋을 보낼 때 차례로 오는 안내를 테스트합니다
# 인자 이름은 question(질문), status_texts(안내 문구의 리스트) 입니다. 결과에 보일 이름은 예시 1 처럼 ids 에 적습니다
# 상품 추천: ["상품을 찾고 있습니다", "답을 쓰고 있습니다"]
# 주문 문의: ["주문을 확인하고 있습니다", "답을 쓰고 있습니다"]
# 상담원 연결: ["상담원에게 연결하고 있습니다"]
@pytest.mark.parametrize(
    ("question", "status_texts"),
    [
        ("의자 추천해줘", ["상품을 찾고 있습니다", "답을 쓰고 있습니다"]),
        ("내 주문을 알려줘", ["주문을 확인하고 있습니다", "답을 쓰고 있습니다"]),
        ("상담원 연결해줘", ["상담원에게 연결하고 있습니다"]),
    ],
    ids=["recommend", "order", "staff"],  # 각 파라미터마다 pytest 결과에 보일 이름 부여
)
def test_status_texts(client: TestClient, hong: dict[str, str], question: str, status_texts: list[str]) -> None:
    """고객이 답을 기다리는 동안 보는 안내를 확인합니다."""
    events = read_events(client, hong, question)
    assert [content["text"] for name, content in events if name == "status"] == status_texts
