"""API 계층: 상담 엔드포인트입니다. 로그인한 회원의 질문만 상담 그래프에 보냅니다."""

import json
import logging
from collections.abc import AsyncIterable

from fastapi import APIRouter
from fastapi.sse import EventSourceResponse, ServerSentEvent

from app.api.deps import ConnectionDep, UserDep
from app.api.schemas import ChatRequest, ChatResponse
from app.core.deps import GraphDep
from app.services import chat_service

logger = logging.getLogger(__name__)
router = APIRouter(tags=["상담"])


# ---------- 답을 한 번에 보내기 ----------
# 요청 예: POST /chat, 본문 {"question": "재고가 있는 의자를 추천해 줘", "conversation_id": "first"}
# 로그인하지 않은 요청은 401, 빈 질문은 422 입니다. 둘 다 이 함수가 실행되지 않아 모델을 호출하지 않습니다
@router.post("/chat")
async def chat(request: ChatRequest, user: UserDep, connection: ConnectionDep, graph: GraphDep) -> ChatResponse:
    """답을 다 만든 뒤 한 번에 보냅니다."""
    logger.info("POST /chat 질문을 받았습니다")
    answer, question_type = await chat_service.answer(
        graph, connection, user["user_number"], request.conversation_id, request.question
    )
    return ChatResponse(answer=answer, question_type=question_type)


# ---------- 설명: SSE 로 보내기 ----------
# EventSourceResponse: 응답을 열어 두고 이벤트를 차례로 보내는 응답입니다. 데코레이터의 response_class 에 적습니다
# ServerSentEvent: 이벤트 한 건입니다. event 에 이름을, raw_data 에 내용을 넣고 yield 로 보냅니다
# json.dumps(값, ensure_ascii=False): 딕셔너리를 JSON 글로 바꿉니다. 한글은 그대로 둡니다


# ---------- 답을 실시간으로 보내기 ----------
# 요청 예: POST /chat/stream, 본문은 POST /chat 과 같습니다
# 응답 예: event: status
#          data: {"text": "상품을 찾고 있습니다"}
#
#          event: status
#          data: {"text": "답을 쓰고 있습니다"}
#
#          event: token
#          data: {"text": "3번"}
#
#          event: done
#          data: {"question_type": "상품 추천"}
# 로그인하지 않은 요청은 401, 빈 질문은 422 입니다. 둘 다 이벤트를 보내기 전에 답합니다
@router.post("/chat/stream", response_class=EventSourceResponse)
async def chat_stream(
    request: ChatRequest, user: UserDep, connection: ConnectionDep, graph: GraphDep
) -> AsyncIterable[ServerSentEvent]:
    """답을 만드는 대로 이벤트로 보냅니다."""
    logger.info("POST /chat/stream 질문을 받았습니다")
    async for name, data in chat_service.stream(
        graph, connection, user["user_number"], request.conversation_id, request.question
    ):
        yield ServerSentEvent(event=name, raw_data=json.dumps(data, ensure_ascii=False))
