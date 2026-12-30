"""API 계층: 서비스가 켜져 있는지 알려 주는 엔드포인트입니다."""

import logging

from fastapi import APIRouter

logger = logging.getLogger(__name__)
router = APIRouter(tags=["health"])


# ---------- 설명: 상태 확인 엔드포인트 ----------
# 상태 확인 엔드포인트: 배포한 서비스가 켜져 있는지 밖에서 확인할 때 호출합니다


# ---------- 상태 확인 ----------
# 요청 예: GET /health
# 응답 예: {"status": "ok"}
@router.get("/health")
def health() -> dict[str, str]:
    """서비스가 켜져 있으면 {"status": "ok"} 를 돌려줍니다. 모델과 데이터는 쓰지 않습니다."""
    logger.info("GET /health")
    return {"status": "ok"}
