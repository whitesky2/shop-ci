# 5단계 프리 커밋

코드 파일: `.pre-commit-config.yaml`

이 단계를 마치면 commit 할 때마다 린트와 포맷이 자동으로 실행됩니다.

## 01. 프리 커밋과 CI

CI 의 결과는 push 한 뒤에 나옵니다. **프리 커밋**(pre-commit)은 commit 하기 직전에 내 컴퓨터에서 검사를 자동으로 실행하는 방법입니다. 빠뜨린 띄어쓰기나 쓰지 않는 import 같은 작은 실수를 GitHub 에 올리기 전에 고칩니다. 이때 실행하는 명령 하나하나를 **훅**(hook)이라고 합니다.

| | 프리 커밋 | CI |
|---|---|---|
| 실행하는 곳 | 내 컴퓨터 | GitHub 의 러너 |
| 실행하는 때 | commit 하기 직전 | PR 을 열거나 push 한 뒤 |
| 이 저장소의 검사 | 이번 commit 에 들어가는 파일의 린트와 포맷. 고칠 수 있으면 고침 | 서비스 전체의 린트와 포맷, 타입 검사, 테스트. 확인만 함 |
| 건너뛰기 | `git commit --no-verify` 로 건너뛸 수 있음 | 필수 검사로 정했으므로 통과해야 병합할 수 있음 |

프리 커밋은 컴퓨터마다 설치해야 하고 건너뛸 수도 있습니다. 그래서 프리 커밋을 쓰더라도 CI 는 필요합니다.

## 02. 설치하기

- [ ] 터미널의 `shop-ci` 폴더에서 최신 main 을 받고 새 브랜치 만들기

  ```bash
  git switch main
  git pull
  git switch -c day18-pre-commit
  ```

- [ ] `.pre-commit-config.yaml` 의 주석을 읽고 TODO 6 채우기
- [ ] 프리 커밋을 설치하고 내 저장소에 적용하기. `pre-commit installed at .git/hooks/pre-commit` 이 나오면 됩니다

  ```bash
  uv tool install pre-commit
  uvx pre-commit install
  ```

- [ ] 설정 파일을 commit 하기. 이번 commit 에는 검사할 파이썬 파일이 없으므로 두 훅에 `Skipped` 가 나옵니다

  ```bash
  git add .
  git commit -m "프리 커밋 설정 더하기"
  ```

## 03. 검사에 실패해 commit 이 중단되는 것 보기

- [ ] `tests/test_products.py` 의 맨 아래에 다음 테스트를 그대로 붙여 넣고 저장하기. 일부러 띄어쓰기를 빠뜨린 코드입니다

```python
def test_second_page(client:TestClient)->None:
    """상품 목록의 둘째 쪽을 요청하면 둘째 쪽이 옵니다."""
    response=client.get("/products",params={"category":"의자","page":2})
    assert response.json()["page"]==2
```

- [ ] commit 하기

  ```bash
  git add .
  git commit -m "상품 목록의 쪽 번호 테스트 더하기"
  ```

  ```text
  ruff check...............................................................Passed
  ruff format..............................................................Failed
  - hook id: ruff-format
  - files were modified by this hook

  1 file reformatted
  ```

`Failed` 가 나오면 commit 은 만들어지지 않습니다. 파일은 `ruff format` 이 이미 고쳤습니다.

- [ ] 파일을 열어 띄어쓰기와 빈 줄이 맞춰진 것을 보고, 같은 두 명령을 다시 실행하기. 두 훅이 `Passed` 이고 commit 이 만들어집니다
- [ ] `git push -u origin day18-pre-commit` 으로 올리고, PR 을 열어 `CI / check` 가 통과하면 병합하기
