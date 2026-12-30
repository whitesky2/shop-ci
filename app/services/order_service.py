"""서비스 계층: 주문 규칙입니다. 재고와 주문을 함께 바꿉니다."""

import logging
import sqlite3
from typing import Any

from app.db import order_store, product_store

logger = logging.getLogger(__name__)


# ---------- 설명: 트랜잭션 ----------
# 트랜잭션: 여러 저장을 하나로 묶어, 모두 저장하거나 모두 취소하는 것입니다
# with connection: 안의 코드가 끝나면 모두 저장(commit)하고, 도중에 오류가 나면 모두 취소(rollback)합니다
# 묶지 않으면 재고만 줄고 주문은 저장되지 않은 상태가 남을 수 있습니다


# ---------- 주문하기 ----------
def place_order(
    connection: sqlite3.Connection, user_number: int, product_number: int, quantity: int
) -> dict[str, Any] | None:
    """재고를 줄이고 주문을 저장한 뒤 주문을 돌려줍니다. 재고가 모자라면 아무것도 저장하지 않고 None 을 돌려줍니다."""
    logger.info("상품 %s번 %s개를 주문합니다", product_number, quantity)
    with connection:
        if not product_store.decrease_stock(connection, product_number, quantity):
            return None
        return order_store.add_order(connection, user_number, product_number, quantity)


# ---------- 내 주문 읽기 ----------
def read_orders(connection: sqlite3.Connection, user_number: int) -> list[dict[str, Any]]:
    """회원 한 명의 주문을 최근 것부터 돌려줍니다."""
    return order_store.find_orders(connection, user_number)


# ---------- 주문 취소하기 ----------
def cancel_order(connection: sqlite3.Connection, user_number: int, order_number: int) -> bool:
    """주문을 취소하고 재고를 되돌린 뒤 True 를 돌려줍니다. 취소할 수 없는 주문이면 False 를 돌려줍니다."""
    logger.info("주문 %s번을 취소합니다", order_number)
    with connection:
        canceled = order_store.cancel_order(connection, user_number, order_number)
        if canceled is None:
            return False
        product_store.increase_stock(connection, canceled["product_number"], canceled["quantity"])
        return True
