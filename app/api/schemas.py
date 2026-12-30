"""API 계층의 요청 스키마와 응답 스키마입니다."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

Category = Literal["의자", "소파", "조명", "화분"]  # Literal: 적어 둔 값만 받습니다. 다른 값은 422 로 답합니다


class SignupRequest(BaseModel):
    """회원 가입할 때 보내는 요청 본문입니다. 역할은 받지 않습니다. 받으면 누구나 관리자로 가입할 수 있기 때문입니다."""

    login_id: str = Field(pattern=r"^[a-z0-9]{3,20}$")  # 영문 소문자와 숫자 3~20자
    password: str = Field(min_length=8, max_length=50)
    name: str = Field(max_length=20, pattern=r"\S")  # \S: 공백이 아닌 글자가 하나는 있어야 합니다


class LoginRequest(BaseModel):
    """로그인할 때 보내는 요청 본문입니다."""

    login_id: str = Field(min_length=1, max_length=20)
    password: str = Field(min_length=1, max_length=50)


class LoginResponse(BaseModel):
    """로그인에 성공했을 때의 응답 본문입니다."""

    token: str


class User(BaseModel):
    """로그인한 회원입니다. 비밀번호 해시는 응답에 담지 않습니다."""

    login_id: str
    name: str
    role: Literal["customer", "admin"]


class Product(BaseModel):
    """상품 하나입니다."""

    product_number: int
    name: str
    category: str
    stock: int
    image_url: str


def to_product(row: dict[str, Any]) -> Product:
    """DB 의 상품 한 행을 응답 스키마로 바꿉니다. 사진 파일 이름은 사진을 받을 주소로 바꿉니다."""
    return Product(**row, image_url=f"/images/{row['image_file']}")


class ProductPage(BaseModel):
    """상품 목록 한 쪽입니다."""

    items: list[Product]
    page: int
    total: int
    total_pages: int


class OrderCreate(BaseModel):
    """주문할 때 보내는 요청 본문입니다. 주문하는 회원은 토큰으로 확인하므로 본문에 받지 않습니다."""

    product_number: int
    quantity: int = Field(ge=1, le=10)  # 한 번에 1개부터 10개까지


class Order(BaseModel):
    """주문 한 건입니다."""

    order_number: int
    product_name: str
    quantity: int
    status: str  # 주문 또는 취소
    created_at: str


class CancelResponse(BaseModel):
    """주문을 취소했을 때의 응답 본문입니다."""

    order_number: int
    status: str


class StockAdd(BaseModel):
    """관리자가 재고를 채울 때 보내는 요청 본문입니다."""

    quantity: int = Field(ge=1, le=100)


class ChatRequest(BaseModel):
    """상담 질문을 담은 요청 본문입니다."""

    # 앞뒤 공백을 지운 뒤 검사합니다. 공백만 있는 질문도 빈 질문이 됩니다
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=200)
    # 대화를 구분하는 이름. 같은 이름으로 보내면 앞 대화에 이어서 답합니다
    conversation_id: str = Field(min_length=1, max_length=40)


class ChatResponse(BaseModel):
    """상담 답을 담은 응답 본문입니다."""

    answer: str
    question_type: str
