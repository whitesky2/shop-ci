# 4단계 main 브랜치 보호

이 단계를 마치면 CI 를 통과한 PR 만 main 에 병합됩니다.

## 01. 규칙 만들기

지금은 검사가 실패해도 병합할 수 있고, main 에 바로 push 할 수도 있습니다. GitHub 의 Rulesets 로 막습니다. 무료 요금제에서는 저장소가 Public 이어야 합니다. Private 이면 저장소의 **Settings** 맨 아래 **Danger Zone** 의 **Change visibility** 에서 먼저 바꿉니다.

- **Rulesets**: 저장소의 브랜치에 적용하는 규칙 묶음입니다
- **필수 검사**(required status check): 통과해야 PR 을 병합할 수 있는 검사입니다. job 의 이름으로 고르고, 이 저장소에서는 `check` 입니다

아래 화면은 예시 저장소에서 찍었습니다. 내 저장소 `shop-ci` 에서 같은 규칙을 설정합니다.

### ① 새 규칙 화면 열기

- [ ] 내 저장소의 **Settings** 를 열고, 왼쪽 메뉴에서 **Rulesets** 와 그 아래의 **Rulesets** 를 차례로 누르기
- [ ] **New ruleset** 을 누르고 **New branch ruleset** 고르기

<img src="images/ruleset_new.webp" width="720" alt="Settings 의 Rulesets 화면. New ruleset 을 눌러 New branch ruleset 을 고름">

### ② 이름을 적고 규칙 켜기

- [ ] **Ruleset Name** 에 `main 보호` 적기
- [ ] **Enforcement status** 를 **Active** 로 바꾸기. **Disabled** 이면 규칙이 적용되지 않습니다

<img src="images/ruleset_active.webp" width="720" alt="Ruleset Name 에 main 보호를 적고 Enforcement status 에서 Active 를 고르는 화면">

### ③ 보호할 브랜치 고르기

- [ ] **Add target** 을 누르고 **Include default branch** 고르기. 기본 브랜치인 main 에 규칙이 적용됩니다
- [ ] 고른 뒤 **Branch targeting criteria** 에 `Default` 가 보이는지 확인하기

<img src="images/ruleset_target.webp" width="720" alt="Add target 을 눌러 Include default branch 를 고르는 화면">

### ④ PR 로만 병합하게 하기

- [ ] 아래로 내려가 **Require a pull request before merging** 켜기
- [ ] **Required approvals** 는 0 으로 두기. 내가 올린 PR 은 내가 승인할 수 없기 때문입니다

처음부터 켜져 있는 **Restrict deletions**(main 삭제 막기)와 **Block force pushes**(main 의 기록을 덮어쓰는 push 막기)는 그대로 둡니다. 나머지 항목도 바꾸지 않습니다.

<img src="images/ruleset_pr.webp" width="720" alt="Require a pull request before merging 을 켜고 Required approvals 를 0 으로 둔 화면">

### ⑤ 필수 검사 고르기

- [ ] **Require status checks to pass** 켜기
- [ ] **Add checks** 를 누르고 `check` 를 찾아 고르기. `check` 가 나오지 않으면 3단계의 PR 에서 워크플로가 실행됐는지 봅니다

<img src="images/ruleset_check.webp" width="720" alt="Require status checks to pass 를 켜고 Add checks 에서 check 를 찾아 고르는 화면">

### ⑥ 저장하고 확인하기

- [ ] **Required status checks** 에 `check` 가 들어갔는지 확인하고, 맨 아래 **Create** 누르기. **Confirm access** 창이 나오면 안내대로 본인 확인을 합니다

<img src="images/ruleset_create.webp" width="720" alt="Required status checks 에 check 가 들어가 있고 맨 아래에 Create 버튼이 있는 화면">

- [ ] 왼쪽 메뉴의 **Rulesets** 를 다시 눌러, 목록에 `main 보호` 가 있는지 확인하기

<img src="images/ruleset_list.webp" width="720" alt="Rulesets 목록에 main 보호가 있는 화면">

## 02. 실패한 PR 이 막히는지 보기

3단계에서 만든 브랜치에서, 검사가 실패하도록 코드를 한 번 더 바꿉니다.

- [ ] `app/api/health.py` 의 `import logging` 바로 아래에 `import os` 를 더해 commit 하고 push 하기
- [ ] 방금 올린 commit 의 검사가 끝나면, PR 화면에서 `CI / check` 옆에 **Required** 가 보이고 **Merge pull request** 버튼을 누를 수 없는지 보기

<img src="images/pr_blocked.webp" width="720" alt="PR 화면. CI / check 가 실패해 Merge pull request 버튼을 누를 수 없음">

화면은 배송비 계산을 잘못 고친 다른 PR 의 예입니다. PR 의 제목은 다르지만 병합이 막힌 모습은 같습니다.

- [ ] 로그에서 `F401`(import 하고 쓰지 않음)을 찾고, 더한 줄을 지워 다시 push 하기
- [ ] 새로 올린 commit 의 검사가 통과하면 **Merge pull request**, **Confirm merge** 를 차례로 눌러 병합하기
- [ ] **Actions** 탭에서 워크플로가 main 에서 새로 실행됐는지, `check` 가 통과하는지 보기

## 03. main 에 바로 push 해 보기

`shop-ci` 폴더에서 PR 을 병합한 뒤의 main 을 받고, 바뀐 파일이 없는 빈 commit 을 main 에 바로 올려 봅니다.

```bash
git switch main
git pull
git commit --allow-empty -m "main 에 바로 push 해 보기"
git push
```

- [ ] `GH013: Repository rule violations found` 와 함께 거절되는지 보기. 저장소의 규칙을 어겼다는 뜻입니다
- [ ] `git reset --soft HEAD~1` 로 방금 만든 commit 지우기. 지우지 않으면 다음에 만드는 브랜치에도 이 commit 이 들어갑니다

## 04. 앞으로 코드를 올리는 순서

이제 `shop-ci` 의 main 은 PR 로만 바뀝니다. 새 브랜치에서 작업하고, PR 의 검사가 통과하면 병합합니다. `내작업` 저장소에는 이 규칙이 없으므로 전처럼 main 에 바로 push 합니다.
