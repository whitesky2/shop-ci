"""서비스 계층: 회원 가입, 로그인, 회원 확인입니다."""

import hashlib
import logging
import secrets
import sqlite3
from typing import Any

from app.db import user_store

logger = logging.getLogger(__name__)


# ---------- 설명: 비밀번호 해시 ----------
# 해시: 원래 값으로 되돌릴 수 없게 바꾼 값입니다. DB 에는 비밀번호 대신 해시를 저장합니다
# salt: 해시를 만들 때 섞는 무작위 값입니다. 비밀번호가 같은 회원끼리도 해시가 달라집니다
# scrypt: 일부러 메모리와 시간을 많이 쓰는 해시 함수입니다. 비밀번호를 하나씩 넣어 보는 공격을 느리게 합니다


# ---------- 비밀번호 해시 만들기와 확인 ----------
def hash_password(password: str, salt: bytes) -> str:
    """비밀번호를 해시해 "salt$해시" 형식으로 돌려줍니다."""
    return f"{salt.hex()}${hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1).hex()}"


def verify_password(password: str, saved: str) -> bool:
    """입력한 비밀번호를 저장할 때와 같은 salt 로 해시해, 저장된 값과 비교합니다."""
    salt = bytes.fromhex(saved.split("$")[0])
    return secrets.compare_digest(hash_password(password, salt), saved)


# ---------- 회원 가입 ----------
def sign_up(connection: sqlite3.Connection, login_id: str, password: str, name: str) -> dict[str, Any] | None:
    """비밀번호를 해시로 바꿔 새 회원을 저장합니다. 이미 있는 아이디면 None 을 돌려줍니다."""
    logger.info("새 회원을 저장합니다")
    password_hash = hash_password(password, salt=secrets.token_bytes(16))  # 회원마다 다른 salt 16바이트
    with connection:
        return user_store.add_user(connection, login_id, password_hash, name)


# ---------- 로그인 ----------
def login(connection: sqlite3.Connection, login_id: str, password: str) -> str | None:
    """아이디와 비밀번호가 맞으면 토큰을 만들어 저장하고 돌려줍니다. 틀리면 None 을 돌려줍니다."""
    logger.info("비밀번호를 확인합니다")
    user = user_store.find_by_login_id(connection, login_id)
    if user is None or not verify_password(password, user["password_hash"]):
        return None
    token = secrets.token_urlsafe(32)  # 남이 짐작할 수 없는 무작위 글자 43자
    with connection:
        user_store.add_session(connection, token, user["user_number"])
    return token


# ---------- 토큰으로 회원 찾기 ----------
def find_user(connection: sqlite3.Connection, token: str) -> dict[str, Any] | None:
    """토큰의 주인인 회원을 찾습니다. 발급한 지 1시간이 지난 토큰은 None 입니다."""
    return user_store.find_by_token(connection, token)
