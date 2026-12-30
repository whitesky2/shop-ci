"""API 계층: 주문 엔드포인트입니다. 로그인한 회원만 쓸 수 있습니다."""

import logging

from fastapi import APIRouter, HTTPException

from app.api.deps import ConnectionDep, UserDep
from app.api.schemas import CancelResponse, Order, OrderCreate
from app.services import order_service, product_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/orders", tags=["주문"])


# ---------- 내 주문 목록 ----------
# 요청 예: GET /orders
@router.get("")
def read_orders(user: UserDep, connection: ConnectionDep) -> list[Order]:
    """로그인한 회원의 주문만 돌려줍니다."""
    logger.info("GET /orders")
    rows = order_service.read_orders(connection, user["user_number"])
    return [Order.model_validate(row) for row in rows]


# ---------- 주문하기 ----------
# 요청 예: POST /orders, 본문 {"product_number": 1, "quantity": 2}
# 409: 재고 부족처럼 지금 상태로는 요청을 처리할 수 없을 때의 상태 코드입니다
@router.post("")
def create_order(request: OrderCreate, user: UserDep, connection: ConnectionDep) -> Order:
    """상품을 주문합니다. 없는 상품이면 404, 재고가 모자라면 409 로 답합니다."""
    logger.info("POST /orders 상품 %s번 %s개", request.product_number, request.quantity)
    if product_service.find_product(connection, request.product_number) is None:
        raise HTTPException(status_code=404, detail=f"{request.product_number}번 상품을 찾을 수 없습니다.")
    order = order_service.place_order(connection, user["user_number"], request.product_number, request.quantity)
    if order is None:
        raise HTTPException(status_code=409, detail="재고가 모자랍니다.")
    return Order.model_validate(order)


# ---------- 주문 취소하기 ----------
# 요청 예: POST /orders/5/cancel
# 응답 예: {"order_number": 5, "status": "취소"}
@router.post("/{order_number}/cancel")
def cancel_order(order_number: int, user: UserDep, connection: ConnectionDep) -> CancelResponse:
    """내 주문을 취소합니다. 취소할 수 없는 주문이면 404 로 답합니다."""
    logger.info("POST /orders/%s/cancel", order_number)
    if not order_service.cancel_order(connection, user["user_number"], order_number):
        raise HTTPException(status_code=404, detail="취소할 수 있는 주문을 찾을 수 없습니다.")
    return CancelResponse(order_number=order_number, status="취소")
