"""API 계층의 의존성입니다. 요청마다 DB 연결을 열고, 로그인한 회원을 확인합니다."""

import sqlite3
from collections.abc import Iterator
from typing import Annotated, Any

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.db.connection import open_connection
from app.services import auth_service


# ---------- DB 연결은 요청마다 ----------
def get_connection() -> Iterator[sqlite3.Connection]:
    """요청마다 DB 연결을 열고, 요청이 끝나면 닫습니다."""
    connection = open_connection()
    try:
        yield connection
    finally:
        connection.close()


# ConnectionDep: 엔드포인트 함수의 인자에 형식으로 적으면, FastAPI 가 get_connection 을 실행해 DB 연결을 넣어 줍니다
ConnectionDep = Annotated[sqlite3.Connection, Depends(get_connection)]


# ---------- 설명: 토큰 ----------
# 토큰: 로그인하면 서버가 발급하는 긴 문자열입니다. 요청마다 비밀번호 대신 보내고, 1시간 뒤 만료됩니다
# HTTPBearer: 요청 헤더 "Authorization: Bearer 토큰" 에서 토큰을 꺼냅니다. /docs 에는 Authorize 버튼이 생깁니다
# auto_error=False: 토큰이 없으면 None 을 넘겨줍니다. 401 응답은 아래 get_user 가 보냅니다
bearer = HTTPBearer(auto_error=False)


# ---------- 로그인한 회원 확인 ----------
def get_user(
    connection: ConnectionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> dict[str, Any]:
    """토큰으로 회원을 찾습니다. 토큰이 없거나 맞지 않으면 401 로 답합니다."""
    user = auth_service.find_user(connection, credentials.credentials) if credentials else None
    if user is None:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")
    return user


# UserDep: 인자의 형식으로 적은 엔드포인트는 로그인한 회원만 쓸 수 있습니다
UserDep = Annotated[dict[str, Any], Depends(get_user)]


# ---------- 설명: 401 과 403 ----------
# 401: 누가 보낸 요청인지 확인할 수 없을 때의 상태 코드입니다
# 403: 누구인지는 확인했지만 그 일을 할 권한이 없을 때의 상태 코드입니다


# ---------- 관리자 확인 ----------
def require_admin(user: UserDep) -> None:
    """회원의 역할이 admin 이 아니면 403 으로 답합니다."""
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="관리자만 쓸 수 있습니다.")
