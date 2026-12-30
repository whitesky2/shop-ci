"""API 계층: 상품 엔드포인트입니다. 로그인하지 않아도 볼 수 있습니다."""

import logging
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app.api.deps import ConnectionDep
from app.api.schemas import Category, Product, ProductPage, to_product
from app.services import product_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/products", tags=["상품"])


# ---------- 한 분류의 상품 목록 ----------
# 요청 예: GET /products?category=의자&page=2
@router.get("")
def read_products(
    category: Category,
    connection: ConnectionDep,
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
) -> ProductPage:
    """한 분류의 상품을 한 쪽만 돌려줍니다."""
    logger.info("GET /products 분류 %s, %s쪽", category, page)
    result = product_service.read_page(connection, category, page)
    return ProductPage(
        items=[to_product(row) for row in result["items"]],
        page=page,
        total=result["total"],
        total_pages=result["total_pages"],
    )


# ---------- 번호로 상품 하나 찾기 ----------
# 요청 예: GET /products/1
@router.get("/{product_number}")
def read_product(product_number: int, connection: ConnectionDep) -> Product:
    """상품 하나를 돌려줍니다. 없는 번호면 404 로 답합니다."""
    logger.info("GET /products/%s", product_number)
    row = product_service.find_product(connection, product_number)
    if row is None:
        raise HTTPException(status_code=404, detail=f"{product_number}번 상품을 찾을 수 없습니다.")
    return to_product(row)
