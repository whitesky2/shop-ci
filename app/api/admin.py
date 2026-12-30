"""API 계층: 관리자 엔드포인트입니다. 관리자 계정만 쓸 수 있습니다."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import ConnectionDep, require_admin
from app.api.schemas import Product, StockAdd, to_product
from app.services import product_service

logger = logging.getLogger(__name__)
# 이 묶음의 모든 주소에서 관리자인지 확인합니다
router = APIRouter(prefix="/admin", tags=["관리자"], dependencies=[Depends(require_admin)])


# ---------- 재고 채우기 ----------
# 요청 예: POST /admin/products/5/stock, 본문 {"quantity": 10}
@router.post("/products/{product_number}/stock")
def add_stock(product_number: int, request: StockAdd, connection: ConnectionDep) -> Product:
    """상품의 재고를 늘리고 바뀐 상품을 돌려줍니다. 없는 상품이면 404 로 답합니다."""
    logger.info("POST /admin/products/%s/stock %s개", product_number, request.quantity)
    row = product_service.add_stock(connection, product_number, request.quantity)
    if row is None:
        raise HTTPException(status_code=404, detail=f"{product_number}번 상품을 찾을 수 없습니다.")
    return to_product(row)
