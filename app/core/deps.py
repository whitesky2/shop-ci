"""공용: lifespan 의존성입니다. 앱이 켜질 때 설정, 모델, 체크포인터, 상담 그래프를 한 번 만들고 앱이 꺼질 때까지 함께 씁니다.

lifespan 의존성(Depends(..., scope="lifespan"))은 앱이 켜져 있는 동안 결과를 함께 쓰는 의존성입니다. 다른 lifespan 의존성만 받을 수 있어 모두 scope="lifespan" 입니다.
꺼질 때 정리할 것이 없으면 yield 대신 return 으로 돌려줍니다.
상담 그래프를 만들어 앱에 연결하는 곳이라, 공용 가운데 이 파일만 app/agents 를 import 합니다.
요청마다 필요한 DB 연결과 회원 확인은 app/api/deps.py 에 있습니다.
"""

import logging
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends
from langchain_core.language_models import BaseChatModel
from langchain_typesafe import TypeSafeClassifier
from langchain_upstage import ChatUpstage
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.agents.shop_graph import Graph, build_graph
from app.core.config import Settings

logger = logging.getLogger(__name__)


# ---------- 설명: 준비 순서 ----------
# get_settings(설정) → get_classifier(분류기), get_llm(답 모델), get_checkpointer(체크포인터) → get_graph(상담 그래프). 앞의 결과를 뒤의 함수가 인자로 받습니다


# ---------- 설정 ----------
def get_settings() -> Settings:
    """앱이 켜질 때 설정을 한 번 읽습니다."""
    logger.info("설정을 읽습니다")
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings, scope="lifespan")]


# ---------- 분류기 ----------
def get_classifier(settings: SettingsDep) -> TypeSafeClassifier:
    """앱이 켜질 때 질문 유형을 고르는 Jev 를 한 번 만듭니다."""
    logger.info("분류기 Jev 를 만듭니다")
    if settings.timely_api_key is None:
        raise RuntimeError(
            "TIMELY_API_KEY 를 찾지 못했습니다. 저장소 맨 위 .env 에 TIMELY_API_KEY=키 한 줄을 적습니다."
        )
    return TypeSafeClassifier(
        model="jev", api_key=settings.timely_api_key, base_url="https://api.timelyrouter.ai", timeout=25
    )


ClassifierDep = Annotated[TypeSafeClassifier, Depends(get_classifier, scope="lifespan")]


# ---------- 답 모델 ----------
def get_llm(settings: SettingsDep) -> BaseChatModel:
    """앱이 켜질 때 답 모델을 한 번 만들고 앱이 꺼질 때까지 씁니다."""
    logger.info("답 모델 %s 를 만듭니다", settings.answer_model)
    if settings.upstage_api_key is None:
        raise RuntimeError(
            "UPSTAGE_API_KEY 를 찾지 못했습니다. 저장소 맨 위 .env 에 UPSTAGE_API_KEY=키 한 줄을 적습니다."
        )
    return ChatUpstage(
        model=settings.answer_model,
        api_key=settings.upstage_api_key,  # .env 에서 읽은 키
        base_url="https://api.upstage.ai/v1",
        temperature=0,  # 답의 무작위성(0 이면 되도록 같은 답)
        timeout=25,  # 응답을 25초까지 기다립니다
        max_retries=1,  # 실패하면 한 번만 더 보냅니다
    )


LLMDep = Annotated[BaseChatModel, Depends(get_llm, scope="lifespan")]


# ---------- 체크포인터 ----------
async def get_checkpointer(settings: SettingsDep) -> AsyncIterator[AsyncSqliteSaver]:
    """앱이 켜질 때 대화를 저장할 파일을 열고, 꺼질 때 닫습니다."""
    logger.info("대화 기록 파일 %s 를 엽니다", settings.checkpoint_path.name)
    async with AsyncSqliteSaver.from_conn_string(str(settings.checkpoint_path)) as checkpointer:
        yield checkpointer


CheckpointerDep = Annotated[AsyncSqliteSaver, Depends(get_checkpointer, scope="lifespan")]


# ---------- 상담 그래프 ----------
def get_graph(classifier: ClassifierDep, llm: LLMDep, checkpointer: CheckpointerDep) -> Graph:
    """앱이 켜질 때 상담 그래프를 한 번 만듭니다."""
    return build_graph(classifier, llm, checkpointer)


# GraphDep: 엔드포인트 함수의 인자에 형식으로 적으면, FastAPI 가 앱이 켜질 때 만들어 둔 그래프를 넣어 줍니다
GraphDep = Annotated[Graph, Depends(get_graph, scope="lifespan")]
