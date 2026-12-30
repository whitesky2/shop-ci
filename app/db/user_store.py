"""데이터 접근 계층: 회원과 로그인 토큰을 읽고 저장합니다."""

import sqlite3
from typing import Any


def find_by_login_id(connection: sqlite3.Connection, login_id: str) -> dict[str, Any] | None:
    """아이디로 회원을 찾습니다."""
    return connection.execute("SELECT * FROM users WHERE login_id = ?", (login_id,)).fetchone()


def add_user(connection: sqlite3.Connection, login_id: str, password_hash: str, name: str) -> dict[str, Any] | None:
    """새 회원을 저장하고 저장한 행을 돌려줍니다. 이미 있는 아이디면 저장하지 않고 None 을 돌려줍니다."""
    # ON CONFLICT DO NOTHING: UNIQUE 로 정한 login_id 가 겹치면 저장하지 않고 넘어갑니다
    return connection.execute(
        """INSERT INTO users (login_id, password_hash, name, role) VALUES (?, ?, ?, 'customer')
        ON CONFLICT (login_id) DO NOTHING RETURNING *""",
        (login_id, password_hash, name),
    ).fetchone()


def add_session(connection: sqlite3.Connection, token: str, user_number: int) -> None:
    """발급한 토큰을 저장합니다."""
    connection.execute("INSERT INTO sessions (token, user_number) VALUES (?, ?)", (token, user_number))


def find_by_token(connection: sqlite3.Connection, token: str) -> dict[str, Any] | None:
    """발급한 지 1시간이 지나지 않은 토큰의 주인을 찾습니다."""
    return connection.execute(
        """SELECT users.* FROM sessions JOIN users ON users.user_number = sessions.user_number
        WHERE sessions.token = ? AND sessions.created_at > datetime('now', '-1 hour')""",
        (token,),
    ).fetchone()
