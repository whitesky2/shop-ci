"""데이터 접근 계층: 쇼핑몰의 SQLite DB 에 연결합니다.

shop.db 에는 테이블 네 개가 들어 있습니다.
- users: 회원 5명. user_number, login_id, password_hash, name, role(customer 또는 admin)
- sessions: 발급한 로그인 토큰. token, user_number, created_at
- products: 상품 60개. product_number, name, category, image_file, stock(재고)
- orders: 주문. order_number, user_number, product_number, quantity, status(주문 또는 취소), created_at
"""

import sqlite3

from app.core.config import SERVICE_DIR

DB_PATH = SERVICE_DIR / "shop.db"


def open_connection() -> sqlite3.Connection:
    """DB 연결을 열어 돌려줍니다. 읽은 행은 딕셔너리로 나옵니다."""
    # FastAPI 는 def 함수를 여러 스레드에서 실행하므로, 연 스레드가 아니어도 연결을 쓰게 합니다
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    connection.row_factory = lambda cursor, row: {column[0]: value for column, value in zip(cursor.description, row)}
    return connection
