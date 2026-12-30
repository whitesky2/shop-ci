# 18일차 실습 02 쇼핑몰 CI 파이프라인

어제 실습 02 의 쇼핑몰 서비스를 완성한 코드입니다. 오늘은 여기에 테스트를 붙이고, 코드를 올릴 때마다 GitHub Actions 가 린트, 타입 검사, 테스트를 실행하게 합니다. 4단계를 마치면 검사를 하나라도 통과하지 못한 PR 은 main 에 병합되지 않습니다.

<img src="docs/images/ci_flow.webp" width="720" alt="브랜치에 push 하면 PR 에서 러너가 저장소 받기, uv 설치, 의존성 설치, ruff, mypy, pytest 를 차례로 실행하고, 모두 통과하면 main 에 병합하고 하나라도 실패하면 병합이 막히는 그림">

## 01. 오늘 더하는 파일

| 파일 | 하는 일 | TODO |
|---|---|---|
| `tests/conftest.py` | 여러 테스트 파일이 함께 쓰는 fixture. 임시 DB, Mock 모델을 넣은 상담 그래프, 로그인 | TODO 1 |
| `tests/test_products.py` | 상품과 상태 확인 API 의 테스트 | - |
| `tests/test_chat.py` | 상담 API 의 테스트. 질문 유형과 SSE 이벤트의 순서 | TODO 2 |
| `tests/test_orders.py` | 주문 API 의 테스트. 막아야 할 주문과 재고의 경계값 | TODO 5 |
| `.github/workflows/ci.yml` | GitHub Actions 가 읽을 워크플로 | TODO 3, 4 |
| `.pre-commit-config.yaml` | commit 하기 직전에 린트와 포맷을 실행하는 설정 | TODO 6 |

`app/` 과 `front/` 는 어제 완성한 코드와 똑같이 동작하고, `shop.db` 도 어제와 같습니다. 엔드포인트의 명세는 `docs/api-spec.html` 에 있습니다.

## 02. 새 폴더에서 시작하기

이 실습은 쇼핑몰만 올리는 새 저장소 `shop-ci` 에서 합니다. GitHub 는 저장소 맨 위의 `.github/workflows` 폴더에 있는 워크플로만 실행하므로, 이 폴더의 내용이 저장소 맨 위에 오게 합니다.

- [ ] 터미널에서 `내작업` 폴더로 옮긴 뒤, `day18_02_shop_ci` 폴더와 패키지 파일 셋을 새 폴더 `shop-ci` 로 복사하기

  ```bash
  cd ~/sesac/sesac-step3-practice/내작업
  cp -r day18_CI/day18_02_shop_ci ../../shop-ci
  cp ../pyproject.toml ../../shop-ci
  cp ../uv.lock ../../shop-ci
  cp ../.python-version ../../shop-ci
  ```

- [ ] VS Code 의 **File > Open Folder** 로 `shop-ci` 폴더를 열고 새 터미널 열기. 1~5단계의 명령은 모두 이 폴더에서 실행합니다

`shop-ci` 는 실습 저장소 `sesac-step3-practice` 와 나란히 만들어집니다. `내작업` 안에 만들면 두 저장소가 겹칩니다.

```text
sesac/
├── sesac-step3-practice/
│   └── 내작업/
└── shop-ci/
    ├── .github/workflows/ci.yml
    ├── .pre-commit-config.yaml
    ├── .python-version
    ├── pyproject.toml
    ├── uv.lock
    ├── app/
    └── tests/
```

처음 `uv run` 을 실행하면 `shop-ci/.venv` 에 패키지를 설치하느라 시간이 걸립니다.

## 03. 실습 순서

| 단계 | 하는 일 | 교재 | TODO |
|---|---|---|---|
| 1 | 키 없이 실행되는 서비스 테스트 만들기 | [1단계](docs/1_service_test.md) | 1~2 |
| 2 | 워크플로를 채우고 새 GitHub 저장소에 올려 Actions 에서 결과 보기 | [2단계](docs/2_workflow.md) | 3~4 |
| 3 | PR 을 열고, 일부러 잘못 고친 코드의 실패 로그를 읽어 바로잡기 | [3단계](docs/3_pull_request.md) | 5 |
| 4 | main 을 보호해 검사를 통과한 PR 만 병합하기 | [4단계](docs/4_rulesets.md) | - |
| 5 | commit 할 때마다 린트와 포맷이 자동으로 실행되게 하기 | [5단계](docs/5_pre_commit.md) | 6 |

## 04. 확인할 것

- [ ] `shop-ci` 폴더에서 `uv run ruff check`, `uv run ruff format --check`, `uv run mypy app`, `uv run pytest` 가 모두 통과합니다
- [ ] GitHub 의 PR 화면에서 `CI / check` 가 통과한 뒤 main 에 병합했습니다
- [ ] main 에 바로 push 하면 거절됩니다
- [ ] commit 할 때 `ruff check` 와 `ruff format` 이 자동으로 실행됩니다

## 데이터 출처

상품과 사진은 어제와 같은 [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html)(Amazon.com 제공, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/))입니다. 상품 이름은 짧은 한국어로 고쳤고, 재고와 회원, 주문은 연습용 샘플 데이터입니다.
