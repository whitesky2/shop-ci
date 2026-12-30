# 3단계 PR 에서 검사하기

코드 파일: `tests/test_orders.py`

이 단계를 마치면 CI 의 실패 로그를 읽고, 같은 실패를 내 컴퓨터에서 다시 만들어 고칠 수 있습니다.

## 01. 브랜치에서 테스트 더하기

터미널의 `shop-ci` 폴더에서 새 브랜치를 만듭니다.

```bash
git switch -c day18-cancel-test
```

- [ ] TODO 5: `shop-ci` 폴더에서 Codex 를 열고, 아래 요청문으로 주문 취소 테스트 더하기

  ```text
  tests/test_orders.py 의 맨 아래에 주문 취소 테스트를 하나 더해 줘.
  hong 으로 1번 상품을 1개 주문하고, 그 주문을 취소하면 200 이고 재고가 4개로 돌아오는지 확인해 줘.
  취소하는 API 는 docs/api-spec.md 에 있고, 임시 DB 와 로그인은 tests/conftest.py 의 fixture 를 써 줘.
  app 폴더의 코드는 고치지 마.
  ```

- [ ] 더해진 테스트를 읽기. 상태 코드뿐 아니라 재고도 확인하는지 봅니다
- [ ] `shop-ci` 폴더에서 1단계 교재 05절의 네 명령을 실행해 모두 통과하는지 보기. Codex 가 쓴 코드의 포맷도 `ruff format` 이 맞춥니다

## 02. PR 열기

```bash
git add .
git commit -m "주문 취소 테스트 더하기"
git push -u origin day18-cancel-test
```

- [ ] GitHub 의 `shop-ci` 저장소에서 **Compare & pull request** 를 누르고 **Create pull request** 를 눌러 PR 열기
- [ ] PR 화면 아래에서 `CI / check` 가 통과하는지 보기. `CI` 는 워크플로의 이름, `check` 는 job 의 이름입니다. 아직 병합하지 않습니다. 병합은 4단계에서 합니다

## 03. CI 를 일부러 실패시키고 고치기

같은 브랜치에 잘못된 변경을 올려 CI 가 찾아내는지 봅니다. **하나씩** 올리고 고칩니다.

| 순서 | 파일 | 바꿀 내용 | 실패하는 step |
|---|---|---|---|
| 1 | `app/db/product_store.py` | `decrease_stock` 의 SQL 에서 `stock >= ?` 를 `stock > ?` 로 바꾸기 | `pytest` |
| 2 | `app/services/order_service.py` | `cancel_order` 에서 `if canceled is None:` 과 그 아래 `return False` 지우기 | `mypy` |

하나마다 아래 순서로 합니다.

- [ ] 바꾼 뒤 `git commit -am "바꾼 내용"`, `git push` 로 올리기. 메시지는 "재고 확인 조건 바꾸기" 처럼 바꾼 내용을 적습니다
- [ ] PR 화면에서 실패한 `CI / check` 를 누르고, 실패한 step 의 로그 읽기

<img src="images/actions_fail.webp" width="720" alt="GitHub Actions 의 실패 로그. pytest step 의 끝에 FAILED tests/test_orders.py::test_order_stock[4-200-0] - assert 409 == 200 이 보임">

- [ ] 실패한 step 의 명령을 `shop-ci` 폴더에서 실행해, 내 컴퓨터에서도 같은 실패가 나오는지 보기
- [ ] 코드를 고쳐 다시 통과하는지 본 뒤 commit 하고 push 하기. PR 이 다시 통과합니다

로그는 끝에서부터 읽습니다.

| step | 로그에서 볼 줄 | 뜻 |
|---|---|---|
| `pytest` | `FAILED tests/test_orders.py::test_order_stock[4-200-0] - assert 409 == 200` | 재고가 4개일 때 4개를 주문하면 200 이어야 하는데 409 가 옴. 대괄호 안은 주문 수량 4, 기대하는 상태 코드 200, 기대하는 남은 재고 0 |
| `mypy` | `app/services/order_service.py:42: error: Value of type "dict[str, Any] \| None" is not indexable` | 42번째 줄에서 None 일 수 있는 값을 확인하지 않고 씀 |

두 번째 변경은 내 컴퓨터에서 `uv run pytest` 를 실행하면 19개가 모두 통과합니다. 없는 주문을 취소하는 테스트가 없기 때문입니다. 타입 검사가 테스트하지 않은 경우를 찾아 줍니다.
