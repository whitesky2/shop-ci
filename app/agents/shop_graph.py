"""에이전트 계층: 질문 유형마다 다른 노드로 가는 상담 그래프입니다.

상품 추천:   질문 분류 → 상품 찾기 → 답 쓰기
주문 문의:   질문 분류 → 주문 찾기 → 답 쓰기
상담원 연결: 질문 분류 → 상담원 연결
"""

import logging
import sqlite3
from dataclasses import dataclass
from typing import Annotated, Any, TypedDict

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.runnables import Runnable
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.graph.state import CompiledStateGraph
from langgraph.runtime import Runtime

from app.agents.prompts import ANSWER_PROMPT, CLASSIFY_QUESTIONS, STAFF_MESSAGE
from app.db import order_store, product_store

logger = logging.getLogger(__name__)

Graph = CompiledStateGraph[Any, Any, Any, Any]  # compile 한 그래프의 타입
CATEGORIES = ("의자", "소파", "조명", "화분")
RECENT = 6  # 모델에 보내는 최근 메시지 수


# ---------- 설명: State 와 실행 컨텍스트 ----------
# State: 노드들이 함께 읽고 고치는 값입니다. 체크포인터가 대화마다 저장합니다
# 실행 컨텍스트: 그래프를 실행할 때 코드가 넘겨주는 값입니다. 저장되지 않고, 노드는 runtime.context 로 읽습니다
# DB 연결은 저장할 수 없고 요청마다 달라지므로 State 가 아니라 실행 컨텍스트에 담습니다
class State(TypedDict):
    """대화 메시지, 질문 유형, 상품 분류, DB 에서 찾은 내용입니다."""

    messages: Annotated[list, add_messages]  # 새 메시지를 앞 메시지 뒤에 붙입니다
    question_type: str
    category: str | None
    found: str


@dataclass
class ShopContext:
    """노드에 넘겨줄 DB 연결과 로그인한 회원의 번호입니다."""

    connection: sqlite3.Connection
    user_number: int


# ---------- 설명: async def 노드와 def 노드 ----------
# 모델을 호출하는 노드는 async def 로 만들고 await 로 기다립니다. 기다리는 동안 서버가 다른 요청을 처리합니다
# SQLite 를 읽는 노드는 def 로 만듭니다. LangGraph 가 다른 스레드에서 실행해 Event Loop 를 멈추지 않습니다


# ---------- DB 를 읽는 노드 ----------
def find_products(state: State, runtime: Runtime[ShopContext]) -> dict[str, Any]:
    """질문에 맞는 분류의 상품을 찾습니다. 분류를 모르면 네 분류를 모두 찾습니다."""
    logger.info("상품 찾기 노드: %s", state["category"] or "모든 분류")
    categories = [state["category"]] if state["category"] else CATEGORIES
    rows = [
        row
        for category in categories
        for row in product_store.find_products(runtime.context.connection, category, limit=20, offset=0)
    ]
    return {"found": "\n".join(f"{row['product_number']}번 {row['name']}: 재고 {row['stock']}개" for row in rows)}


def find_orders(state: State, runtime: Runtime[ShopContext]) -> dict[str, Any]:
    """로그인한 회원의 주문만 찾습니다."""
    logger.info("주문 찾기 노드")
    rows = order_store.find_orders(runtime.context.connection, runtime.context.user_number)
    lines = [f"{row['created_at']} {row['product_name']} {row['quantity']}개 {row['status']}" for row in rows]
    return {"found": "\n".join(lines) or "주문 내역이 없습니다."}


def connect_staff(state: State) -> dict[str, Any]:
    """모델을 호출하지 않고 상담원 연결 안내를 답으로 돌려줍니다."""
    logger.info("상담원 연결 노드")
    return {"messages": [AIMessage(STAFF_MESSAGE)]}


# ---------- 그래프 만들기 ----------
def read_question_type(state: State) -> str:
    """조건부 Edge 가 다음 노드를 고를 때 볼 질문 유형을 돌려줍니다."""
    return state["question_type"]


def build_graph(classifier: Runnable, llm: BaseChatModel, checkpointer: BaseCheckpointSaver | None = None) -> Graph:
    """분류기, 답 모델, 체크포인터를 받아 상담 그래프를 만듭니다."""
    logger.info("상담 그래프를 만듭니다")

    async def classify_question(state: State) -> dict[str, Any]:
        """최근 대화를 읽고 질문 유형과 상품 분류를 고릅니다."""
        result = await classifier.ainvoke({"state": state["messages"][-RECENT:], "questions": CLASSIFY_QUESTIONS})
        question_type = result.choices["question_type"].choice
        category = result.choices["category"].choice
        logger.info("질문 분류 노드: %s", question_type)
        # category 가 "모름" 이면 None 을 저장합니다
        return {"question_type": question_type, "category": category if category in CATEGORIES else None}

    async def write_answer(state: State) -> dict[str, Any]:
        """찾은 내용에 근거해 답을 씁니다."""
        logger.info("답 쓰기 노드")
        answer = await llm.ainvoke(
            [SystemMessage(ANSWER_PROMPT.format(found=state["found"])), *state["messages"][-RECENT:]]
        )
        return {"messages": [answer]}

    builder = StateGraph(State, context_schema=ShopContext)
    builder.add_node("classify_question", classify_question)
    builder.add_node("find_products", find_products)
    builder.add_node("find_orders", find_orders)
    builder.add_node("connect_staff", connect_staff)
    builder.add_node("write_answer", write_answer)

    builder.add_edge(START, "classify_question")
    builder.add_conditional_edges(  # 질문 유형에 따라 다음 노드를 고릅니다
        "classify_question",
        read_question_type,
        {"상품 추천": "find_products", "주문 문의": "find_orders", "상담원 연결": "connect_staff"},
    )
    builder.add_edge("find_products", "write_answer")
    builder.add_edge("find_orders", "write_answer")
    builder.add_edge("write_answer", END)
    builder.add_edge("connect_staff", END)
    return builder.compile(checkpointer=checkpointer)
