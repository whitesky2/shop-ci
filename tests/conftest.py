"""여러 테스트 파일이 함께 쓰는 fixture 를 두는 파일입니다. pytest 가 자동으로 읽으므로 import 하지 않습니다.

배우는 것: 임시 DB, Mock 모델, 요청을 보내는 client 를 fixture 로 준비하기
직접 하기: 로그인한 회원의 헤더를 fixture 로 만들기(TODO 1)

테스트는 키 없이 실행됩니다. 진짜 모델 대신 Mock 모델을 쓰고, shop.db 대신 임시 폴더에 복사한 DB 를 씁니다.
"""

import shutil
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from langchain_core.language_models import FakeListChatModel
from langchain_core.runnables import RunnableLambda
from langchain_typesafe import ChoiceAnswer, ClassifierResponse

from app.agents.shop_graph import Graph, build_graph
from app.core.deps import get_graph
from app.db import connection
from app.main import app

SAMPLE_DB = connection.DB_PATH  # 원본 shop.db. 복사할 때 읽기만 합니다


# ---------- 예시 1: 임시 DB ----------
# monkeypatch: 테스트하는 동안만 값을 바꾸고, 테스트가 끝나면 되돌리는 pytest 의 fixture 입니다
@pytest.fixture
def shop_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[sqlite3.Connection]:
    """shop.db 를 임시 폴더에 복사하고 서비스가 그 DB 를 쓰게 합니다. 1번 상품의 재고는 4개로 정해 둡니다."""
    copied = tmp_path / "shop.db"
    shutil.copy(SAMPLE_DB, copied)
    monkeypatch.setattr(connection, "DB_PATH", copied)  # connection.py 의 DB_PATH 를 복사한 DB 의 경로로 바꿉니다
    opened = connection.open_connection()
    with opened:
        opened.execute("UPDATE products SET stock = 4 WHERE product_number = 1")
    yield opened
    opened.close()


# ---------- 예시 2: Mock 모델을 넣은 상담 그래프 ----------
def make_choice(choice: str) -> ChoiceAnswer:
    """Jev 가 선택지 하나를 골랐을 때와 같은 형식의 답을 만듭니다."""
    return ChoiceAnswer(type="choice", choice=choice, probabilities={choice: 1.0}, confidence=1.0)


def pick_question_type(request: Any) -> ClassifierResponse:
    """질문에 든 낱말로 질문 유형을 고르는 가짜 분류기입니다. 어제 쓴 가짜 분류기처럼 Jev 와 같은 형식으로 답합니다."""
    question = request["state"][-1].text
    question_type = "주문 문의" if "주문" in question else "상담원 연결" if "상담원" in question else "상품 추천"
    return ClassifierResponse(
        model="mock", answers={"question_type": make_choice(question_type), "category": make_choice("의자")}
    )


def get_mock_graph() -> Graph:
    """get_graph 대신 쓸 함수입니다. 체크포인터를 넘기지 않으므로 테스트의 대화는 저장되지 않습니다."""
    return build_graph(RunnableLambda(pick_question_type), FakeListChatModel(responses=["정해 둔 답입니다."]))


# ---------- 예시 3: 요청을 보내는 client ----------
# TestClient: 서버를 켜지 않고 앱에 요청을 보내는 도구입니다. with 로 열면 앱이 켜질 때의 준비도 실행합니다
# dependency_overrides: 의존성 함수를 테스트용 함수로 바꾸는 FastAPI 의 딕셔너리입니다
@pytest.fixture
def client(shop_db: sqlite3.Connection) -> Iterator[TestClient]:
    """임시 DB 와 Mock 모델을 쓰는 서비스에 요청을 보냅니다. fixture 도 다른 fixture 를 인자로 받을 수 있습니다."""
    # get_classifier 와 get_llm 을 실행하지 않으므로 키가 필요 없습니다
    app.dependency_overrides[get_graph] = get_mock_graph
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


# ---------- 직접 하기: 로그인한 회원의 헤더 ----------
# TODO 1: hong 을 fixture 로 만들고, 로그인해 받은 토큰을 헤더에 담아 돌려줍니다
# 요청: client.post("/login", json={"login_id": "hong", "password": "hong1234"}). 응답 본문은 .json() 으로 읽습니다
# 응답 본문의 예: {"token": "받은 토큰"}
# 돌려주는 값의 형식: {"Authorization": "Bearer 토큰"}
@pytest.fixture
def hong(client: TestClient) -> dict[str, str]:
    """hong 으로 로그인해 요청에 넣을 헤더를 만듭니다."""
    response = client.post("/login", json={"login_id": "hong", "password": "hong1234"})
    return {"Authorization": f"Bearer {response.json()['token']}"}
