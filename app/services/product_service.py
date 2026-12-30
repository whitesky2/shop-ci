"""서비스 계층: 상품 조회와 재고 채우기입니다."""

import logging
import math
import sqlite3
from typing import Any

from app.db import product_store

logger = logging.getLogger(__name__)

PAGE_SIZE = 6  # 한 쪽에 담을 상품 수


# ---------- 한 쪽 계산 ----------
def read_page(connection: sqlite3.Connection, category: str, page: int) -> dict[str, Any]:
    """쪽 번호로 건너뛸 개수와 전체 쪽수를 계산해 상품을 한 쪽만 읽습니다."""
    logger.info("%s 상품 %s쪽을 읽습니다", category, page)
    total = product_store.count_products(connection, category)
    items = product_store.find_products(connection, category, limit=PAGE_SIZE, offset=(page - 1) * PAGE_SIZE)
    return {"items": items, "total": total, "total_pages": math.ceil(total / PAGE_SIZE)}


def find_product(connection: sqlite3.Connection, product_number: int) -> dict[str, Any] | None:
    """번호로 상품 하나를 찾습니다. 없으면 None 을 돌려줍니다. 404 로 답하는 일은 API 계층이 합니다."""
    logger.info("상품 %s번을 확인합니다", product_number)
    return product_store.find_product(connection, product_number)


# ---------- 재고 채우기 ----------
def add_stock(connection: sqlite3.Connection, product_number: int, quantity: int) -> dict[str, Any] | None:
    """재고를 늘리고 바뀐 상품을 돌려줍니다. 없는 상품이면 None 을 돌려줍니다."""
    logger.info("상품 %s번의 재고를 채웁니다", product_number)
    with connection:  # 안의 코드가 끝나면 저장(commit)합니다
        product_store.increase_stock(connection, product_number, quantity)
    return product_store.find_product(connection, product_number)
