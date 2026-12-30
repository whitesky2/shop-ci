# 1단계 서비스 테스트

코드 파일: `tests/` 폴더

이 단계를 마치면 서버를 켜지 않고, API 키도 없이 쇼핑몰 서비스의 엔드포인트를 테스트할 수 있습니다.

## 01. 서버 없이 요청 보내기

```python
def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

**TestClient** 는 서버를 켜지 않고 앱에 요청을 보내는 FastAPI 의 도구입니다. `requests.http` 로 보내던 요청을 테스트 코드로 보냅니다. `client` 는 이 도구를 준비해 주는 fixture 입니다.

| 하는 일 | 코드 |
|---|---|
| 조회하기 | `client.get("/products/1")` |
| 본문을 담아 보내기 | `client.post("/orders", json={"product_number": 1, "quantity": 1})` |
| 로그인한 회원으로 보내기 | 위 코드의 인자에 `headers=hong` 더하기 |
| 상태 코드와 응답 본문 보기 | `response.status_code`, `response.json()` |

주문 요청 하나를 보내면 엔드포인트, 서비스, DB 가 함께 실행됩니다. 이렇게 여러 기능을 연결해 함께 실행하고 결과를 확인하는 테스트를 **통합 테스트** 라고 합니다. 실습 01 의 배송비 테스트처럼 작은 기능 하나만 따로 실행해 확인하는 테스트는 **단위 테스트** 입니다.

## 02. 테스트할 때 바꾸는 것

| 서비스를 실행할 때 | 테스트할 때 | `conftest.py` 의 함수 |
|---|---|---|
| `shop.db` | 임시 폴더에 복사한 DB | `shop_db` |
| Jev 와 Solar | 가짜 분류기와, 정해 둔 답을 하는 Mock 모델 | `get_mock_graph` |
| 서버를 켜고 요청 보내기 | 서버 없이 요청을 보내는 `TestClient` | `client` |

실제 DB 와 모델을 쓰면 테스트가 재고를 바꾸고 비용도 듭니다. 모델의 답도 실행할 때마다 달라질 수 있습니다.

`conftest.py` 는 여러 테스트 파일이 함께 쓰는 fixture 를 두는 파일입니다. pytest 가 자동으로 읽으므로 import 하지 않습니다.

```python
app.dependency_overrides[get_graph] = get_mock_graph
```

엔드포인트는 상담 그래프를 `Depends(get_graph)` 로 받습니다. 테스트에서는 이 의존성을 Mock 모델이 든 그래프로 바꿉니다. 서비스 코드는 고치지 않습니다.

fixture 도 다른 fixture 를 인자로 받을 수 있습니다. 테스트가 `client` 를 받으면 pytest 는 `shop_db` 로 임시 DB 를 준비한 뒤 `client` 를 만듭니다.

## 03. 예시 실행하기

- [ ] `tests/test_products.py` 를 읽고 `uv run pytest tests/test_products.py` 를 실행해 `4 passed` 보기
- [ ] `tests/conftest.py` 의 예시 1~3 을 위 표와 짝지어 읽기
- [ ] `tests/test_orders.py` 와 `tests/test_chat.py` 의 예시를 읽고, 상태 코드와 함께 무엇을 더 확인하는지 찾기
- [ ] `uv run pytest` 를 실행해 `5 passed, 11 errors` 보기. `fixture 'hong' not found` 는 `hong` 을 아직 fixture 로 만들지 않아서 납니다

## 04. 직접 하기

- [v] TODO 1: `tests/conftest.py` 의 `hong` 을 fixture 로 만들기. 로그인해 받은 토큰을 헤더에 담습니다
- [v] 다시 실행해 `15 passed, 1 error` 보기. 남은 하나는 TODO 2 입니다
- [v] TODO 2: `tests/test_chat.py` 에서 질문 유형마다 고객이 보는 안내를 parametrize 로 테스트하기
- [ ] 다시 실행해 `18 passed` 보기
- [ ] 한 번 더 실행해 결과가 같은지 보기. 주문 테스트는 `shop.db` 대신 임시 DB 의 재고를 바꿉니다

## 05. 올리기 전에 검사하기

코드를 올리기 전에 내 컴퓨터에서 실행하는 명령입니다.

```bash
uv run ruff check --fix
uv run ruff format
uv run mypy app
uv run pytest
```

내 컴퓨터에서는 고치고, CI 에서는 고치지 않고 확인만 합니다. `--check` 를 붙이면 파일을 바꾸지 않고, 포맷이 규칙과 다른 파일이 있으면 실패합니다.

| 검사 | 내 컴퓨터 | CI |
|---|---|---|
| 린트와 포맷 | `uv run ruff check --fix` 와 `uv run ruff format` | `uv run ruff check` 와 `uv run ruff format --check` |
| 타입 검사 | `uv run mypy app` | `uv run mypy app` |
| 테스트 | `uv run pytest` | `uv run pytest` |

- [ ] 네 명령을 차례로 실행해 모두 통과하는지 보기
