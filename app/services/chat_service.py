"""서비스 계층: 상담입니다. 상담 그래프에 질문을 보내고 답을 받습니다.

answer: 답을 다 만든 뒤 한 번에 돌려줍니다(POST /chat)
stream: 답을 만드는 대로 이벤트로 돌려줍니다(POST /chat/stream)
"""

import logging
import sqlite3
from collections.abc import AsyncIterator
from typing import Any

from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig

from app.agents.shop_graph import Graph, ShopContext

logger = logging.getLogger(__name__)

FIND_NODES = ("find_products", "find_orders")  # DB 에서 찾는 노드. 끝나면 답 쓰기를 시작합니다
ANSWER_NODES = ("write_answer", "connect_staff")  # 고객에게 보낼 답을 만드는 노드
STATUS_TEXT = {  # 질문 분류가 끝났을 때, 질문 유형마다 보여 줄 안내
    "상품 추천": "상품을 찾고 있습니다",
    "주문 문의": "주문을 확인하고 있습니다",
    "상담원 연결": "상담원에게 연결하고 있습니다",
}


def make_config(user_number: int, conversation_id: str) -> RunnableConfig:
    """대화를 구분할 thread_id 를 정합니다. 회원 번호를 앞에 붙여 다른 회원의 대화와 구분합니다."""
    return {"configurable": {"thread_id": f"{user_number}-{conversation_id}"}}


# ---------- 답을 한 번에 돌려주기 ----------
async def answer(
    graph: Graph, connection: sqlite3.Connection, user_number: int, conversation_id: str, question: str
) -> tuple[str, str]:
    """그래프를 끝까지 실행하고 답과 질문 유형을 돌려줍니다."""
    logger.info("상담 그래프에 질문을 보냅니다")
    result = await graph.ainvoke(
        {"messages": [HumanMessage(question)]},
        make_config(user_number, conversation_id),
        context=ShopContext(connection=connection, user_number=user_number),
    )
    return result["messages"][-1].text, result["question_type"]


# ---------- 설명: 그래프의 스트림 모드 ----------
# astream: 그래프를 실행하면서 나오는 값을 차례로 돌려주는 함수입니다. async for 로 하나씩 받습니다
# "updates":  노드가 끝날 때마다 {노드 이름: 노드가 돌려준 값} 이 옵니다
# "messages": 노드가 글을 만들 때마다 (메시지, 정보) 가 옵니다. 정보의 langgraph_node 에 노드 이름이 있습니다
# 둘을 함께 쓰면 (모드 이름, 값) 이 옵니다


# ---------- 답을 만드는 대로 돌려주기 ----------
# 돌려주는 값의 예: ("status", {"text": "상품을 찾고 있습니다"}) → ("status", {"text": "답을 쓰고 있습니다"}) → ("token", {"text": "3번"}) → ... → ("done", {"question_type": "상품 추천"})
async def stream(
    graph: Graph, connection: sqlite3.Connection, user_number: int, conversation_id: str, question: str
) -> AsyncIterator[tuple[str, dict[str, Any]]]:
    """그래프를 실행하며 (이벤트 이름, 내용) 을 차례로 돌려줍니다."""
    logger.info("상담 그래프의 스트림을 시작합니다")
    question_type = ""
    events: AsyncIterator[Any] = graph.astream(
        {"messages": [HumanMessage(question)]},
        make_config(user_number, conversation_id),
        context=ShopContext(connection=connection, user_number=user_number),
        stream_mode=["messages", "updates"],
    )
    async for mode, value in events:
        if mode == "updates":
            node = list(value)[0]  # 방금 끝난 노드의 이름
            if node == "classify_question":  # 질문 유형이 정해져, 다음에 할 일을 알 수 있습니다
                question_type = value[node]["question_type"]
                yield "status", {"text": STATUS_TEXT[question_type]}
            # 상품이나 주문을 찾는 노드가 끝났으면, 다음은 답을 쓰는 노드입니다
            if node in FIND_NODES:
                yield "status", {"text": "답을 쓰고 있습니다"}
        if mode == "messages":
            message, info = value
            # 답을 쓰는 노드의 글만 보냅니다. 질문 유형을 고르는 노드의 글은 보내지 않습니다
            if info["langgraph_node"] in ANSWER_NODES and message.text:
                yield "token", {"text": message.text}
    yield "done", {"question_type": question_type}
