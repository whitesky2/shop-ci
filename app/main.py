"""쇼핑몰 API 서비스의 시작 파일입니다.

계층: 하는 일이 같은 코드끼리 폴더로 나눈 것입니다. 코드를 고칠 때 볼 곳이 분명해집니다.
- API 계층(app/api/): 요청을 받아 로그인과 형식을 확인하고, 결과를 상태 코드와 응답으로 바꿉니다
- 서비스 계층(app/services/): 회원 가입, 쪽수 계산, 주문 같은 업무 규칙을 처리합니다
- 에이전트 계층(app/agents/): 상담 그래프가 질문 유형에 맞는 노드를 지나며 답을 만듭니다
- 데이터 접근 계층(app/db/): SQL 을 실행합니다. SQL 은 이 폴더에만 있습니다

실행: 이 폴더(app/ 이 보이는 곳)에서 uv run uvicorn app.main:app --reload
      --reload: 코드를 고쳐 저장하면 서버를 다시 시작합니다
자동 문서: http://127.0.0.1:8000/docs
"""

import logging

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import admin, auth, chat, health, orders, products
from app.core.config import SERVICE_DIR

# 로그: 서버가 실행하면서 남기는 기록입니다. 모듈 이름을 함께 남겨 어느 계층의 코드가 실행됐는지 봅니다
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s", datefmt="%H:%M:%S")

app = FastAPI(title="온라인 쇼핑몰")
app.include_router(health.router)  # GET /health
app.include_router(auth.router)  # POST /signup, POST /login, GET /me
app.include_router(products.router)  # GET /products
app.include_router(orders.router)  # GET /orders, POST /orders, POST /orders/{order_number}/cancel
app.include_router(admin.router)  # POST /admin/products/{product_number}/stock
app.include_router(chat.router)  # POST /chat, POST /chat/stream

app.mount("/images", StaticFiles(directory=SERVICE_DIR / "images"))  # 상품 사진
