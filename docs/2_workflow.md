# 2단계 CI 워크플로

코드 파일: `.github/workflows/ci.yml`

이 단계를 마치면 PR 을 열 때와 main 에 코드가 올라갈 때마다 GitHub Actions 가 세 검사를 실행합니다.

## 01. CI 와 워크플로

**CI**(Continuous Integration, 지속적 통합)는 코드를 올릴 때마다 정해 둔 검사를 자동으로 실행하는 방법입니다. 내 컴퓨터에서 검사를 잊어도 GitHub 에서 한 번 더 확인합니다. 미니 프로젝트 1 의 AI 코드 리뷰도 GitHub Actions 의 워크플로였습니다. 오늘은 워크플로를 직접 채웁니다.

| 용어 | 뜻 | `ci.yml` 에서 적는 곳 |
|---|---|---|
| 워크플로 | 언제, 어디서, 무엇을 실행할지 적은 파일 | 파일 전체 |
| 이벤트 | 워크플로를 실행하게 하는 일. PR 열기, push | `on` |
| 러너 | 워크플로를 실행하는 새 컴퓨터 | `runs-on` |
| job | 러너 하나에서 실행하는 step 의 묶음 | `jobs` 아래의 `check` |
| step | 차례로 실행하는 일 하나 | `steps` |
| 액션 | 다른 사람이 만들어 공개한 프로그램. step 에서 재사용함 | `uses`. `@` 뒤는 액션의 버전 |

러너는 실행할 때마다 새로 빌리는 컴퓨터입니다. 내 컴퓨터의 `.env` 와 `.venv` 가 없으므로, 저장소에 올린 파일만으로 패키지를 설치하고 검사할 수 있어야 합니다.

이 워크플로는 PR 에서 실행되고, 병합한 뒤 main 에서 한 번 더 실행됩니다.

| 실행하는 때 | 검사하는 코드 |
|---|---|
| PR 을 열거나 PR 에 새 commit 을 올릴 때 | 그때의 main 에 내 변경을 합친 코드 |
| PR 을 병합하거나 main 에 push 할 때 | main 에 실제로 들어간 코드 |

내 PR 이 검사를 통과한 뒤에 다른 사람의 PR 이 먼저 병합될 수 있습니다. 이때 두 변경을 합친 코드는 검사하지 않았을 수 있으므로 main 에서 한 번 더 확인합니다.

## 02. YAML 읽기

워크플로는 YAML 형식으로 적습니다. 아래는 서점의 정보를 적은 예입니다.

```yaml
name: 별빛 서점
open:
  days: [토, 일]
books:
  - title: 겨울 여행
    price: 15000
  - title: 쉽게 배우는 AI
    price: 24000
```

| 쓰는 법 | 뜻 |
|---|---|
| `키: 값` | 키에 값을 적습니다. `:` 뒤는 한 칸 띄웁니다 |
| 들여쓰기 | 2칸 더 들여쓴 줄은 위의 키에 속합니다. `days` 는 `open` 에 속합니다 |
| `- ` | 목록의 항목 하나가 시작됩니다. `books` 에는 책이 두 권 있습니다 |
| `[토, 일]` | 목록을 한 줄로 적습니다 |

들여쓰기의 칸 수가 다르면 뜻이 달라지거나 오류가 납니다. 들여쓰기에는 탭 문자 대신 스페이스를 씁니다.

## 03. 직접 하기

- [ ] TODO 3: `.github/workflows/ci.yml` 의 `on` 에 워크플로를 실행할 이벤트 적기
- [ ] TODO 4: `steps` 의 맨 아래에 세 검사를 step 으로 더하기. 명령은 1단계 교재 05절 표의 CI 칸에 있습니다

## 04. 새 GitHub 저장소에 올리기

러너는 GitHub 저장소에 있는 파일만 받습니다. 그래서 패키지 파일 `pyproject.toml`, `uv.lock`, `.python-version` 도 함께 올립니다.

- [ ] `shop-ci` 폴더의 맨 위에 패키지 파일 셋이 있는지 보기. `README.md` 02절에서 복사한 파일입니다. 없으면 터미널의 `shop-ci` 폴더에서 아래 명령으로 복사합니다

  ```bash
  cp ../sesac-step3-practice/pyproject.toml .
  cp ../sesac-step3-practice/uv.lock .
  cp ../sesac-step3-practice/.python-version .
  ```

- [ ] GitHub 에서 `shop-ci` 저장소를 README 없이 빈 채로 만들기. **Public** 으로 만듭니다
- [ ] 터미널의 `shop-ci` 폴더에서 새 저장소와 잇고 올릴 파일 고르기. `사용자이름` 은 내 GitHub 사용자 이름입니다

  ```bash
  git init
  git branch -M main
  git remote add origin https://github.com/사용자이름/shop-ci.git
  git add .
  git status
  ```

- [ ] 목록에 `.github/workflows/ci.yml` 과 패키지 파일 셋이 있고 `.env` 가 없는지 본 뒤 올리기

  ```bash
  git commit -m "쇼핑몰 서비스와 CI 워크플로"
  git push -u origin main
  ```

## 05. Actions 에서 결과 보기

- [ ] GitHub 의 `shop-ci` 저장소에서 **Actions** 탭을 열고, 방금 올린 commit 의 실행을 눌러 `check` 를 열기
- [ ] 여섯 step 이 차례로 통과하는지 보기. 1분쯤 걸립니다

<img src="images/actions_run.webp" width="720" alt="GitHub Actions 의 실행 화면. check job 에서 저장소 받기, uv 설치, 의존성 설치, ruff, mypy, pytest 가 모두 통과함">

- [ ] `pytest` 를 눌러 펼쳐, 내 컴퓨터와 같은 결과가 나오는지 보기

| 보이는 것 | 확인할 곳 |
|---|---|
| push 가 `refusing to allow` 와 `workflow` 가 든 오류로 거절됨 | 저장된 GitHub 로그인에 워크플로 권한이 없음. 저장된 로그인을 지우고 브라우저로 다시 로그인 |
| `ruff` 의 로그에 `File would be reformatted` | 포맷이 규칙과 다른 파일이 있음. 내 컴퓨터에서 `uv run ruff format` 을 실행하고 다시 올리기 |
| Actions 탭에 실행이 없음 | GitHub 저장소의 맨 위에 `.github/workflows/ci.yml` 이 있는지. `day18_02_shop_ci` 폴더 안에 있으면 저장소를 잘못된 폴더에서 만든 것임 |
| `This run likely failed because of a workflow file issue` | TODO 3 의 `on`, 들여쓰기의 칸 수 |
| `No pyproject.toml found`, `Unable to find lockfile` | 저장소 맨 위의 패키지 파일 셋 |
