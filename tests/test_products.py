"""상품과 상태 확인 API 의 테스트입니다. 로그인하지 않고 보내는 요청입니다.

배우는 것: 서버를 켜지 않고 요청을 보내, 상태 코드와 응답 본문 확인하기
완성된 코드입니다.
"""

import pytest
from fastapi.testclient import TestClient


# ---------- 예시 1: 응답 확인하기 ----------
def test_health(client: TestClient) -> None:
    """상태 확인 요청에 200 과 정해 둔 본문이 오는지 확인합니다."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# ---------- 예시 2: 막아야 할 요청 확인하기 ----------
@pytest.mark.parametrize(
    ("path", "status_code"),
    [
        ("/products/999", 404),  # 없는 상품
        ("/products/abc", 422),  # 숫자가 아닌 상품 번호
        ("/products?category=car", 422),  # 없는 분류
    ],
)
def test_bad_requests(client: TestClient, path: str, status_code: int) -> None:
    """잘못된 요청마다 정해 둔 상태 코드로 답합니다."""
    assert client.get(path).status_code == status_code
