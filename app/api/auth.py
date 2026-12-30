"""API 계층: 회원 가입, 로그인, 내 정보 엔드포인트입니다."""

import logging

from fastapi import APIRouter, HTTPException

from app.api.deps import ConnectionDep, UserDep
from app.api.schemas import LoginRequest, LoginResponse, SignupRequest, User
from app.services import auth_service

logger = logging.getLogger(__name__)
router = APIRouter(tags=["회원"])


# ---------- 회원 가입 ----------
# 요청 예: POST /signup, 본문 {"login_id": "student", "password": "student1234", "name": "김영수"}
# 응답 예: {"login_id": "student", "name": "김영수", "role": "customer"}  이미 있는 아이디면 409
@router.post("/signup")
def sign_up(request: SignupRequest, connection: ConnectionDep) -> User:
    """새 회원을 저장합니다. 가입한 회원의 역할은 모두 고객입니다."""
    logger.info("POST /signup")  # 비밀번호는 로그에 남기지 않습니다
    user = auth_service.sign_up(connection, request.login_id, request.password, request.name)
    if user is None:
        raise HTTPException(status_code=409, detail="이미 있는 아이디입니다.")
    return User.model_validate(user)


# ---------- 로그인 ----------
# 요청 예: POST /login, 본문 {"login_id": "hong", "password": "hong1234"}
# 응답 예: {"token": "무작위 글자 43자"}  비밀번호가 틀리면 401
@router.post("/login")
def login(request: LoginRequest, connection: ConnectionDep) -> LoginResponse:
    """아이디와 비밀번호를 확인하고 토큰을 발급합니다."""
    logger.info("POST /login")  # 비밀번호와 토큰은 로그에 남기지 않습니다
    token = auth_service.login(connection, request.login_id, request.password)
    if token is None:  # 아이디와 비밀번호 가운데 어느 것이 틀렸는지는 알려 주지 않습니다
        raise HTTPException(status_code=401, detail="아이디 또는 비밀번호가 틀립니다.")
    return LoginResponse(token=token)


# ---------- 내 정보 ----------
# 요청 예: GET /me, 헤더 Authorization: Bearer 토큰
# 응답 예: {"login_id": "hong", "name": "홍길동", "role": "customer"}
@router.get("/me")
def read_me(user: UserDep) -> User:
    """로그인한 회원의 정보를 돌려줍니다."""
    return User.model_validate(user)
