---
name: commit-message
description: "스테이지된 변경을 바탕으로 Conventional Commits 형식의 커밋 메시지를 2인 팀(author·reviewer)으로 생성. '커밋 메시지', 'commit message', '커밋 메시지 만들어줘' 같은 자연어 요청 시 반드시 사용. 쓰지 않는 경우: 사용자가 메시지를 이미 정해 'git commit -m'으로 바로 커밋할 때, 이미 만든 커밋의 메시지를 고칠 때(amend·rebase), 스테이지되지 않은 변경만 있을 때(먼저 git add 안내), PR 제목·릴리스 노트·CHANGELOG를 쓸 때."
allowed-tools: Bash Read Write
---

# Commit Message Skill
2인 팀을 순서로 호출해 Conventional Commits 형식의 커밋 메시지를 생성한다.
이 스킬이 리더(오케스트레이터)다. 리더는 직접 메시지를 쓰지 않고, 순서·판정 분기·에러 개입만 맡는다.

## Workflow
1. Precondition 체크.
   `git diff --cached --quiet`를 실행한다.
   exit code 1(변경 있음)이면 통과, exit code 0(변경 없음)이면 "먼저 `git add`" 안내 후 종료.
   그 밖의 exit code(저장소 아님 등)는 에러 메시지를 보여 주고 종료.
2. author 호출.
   `commit-msg-author` 에이전트를 Agent 도구로 호출.
   출력은 `_workspace/commit-draft.md`.
3. reviewer 호출.
   `commit-msg-reviewer` 에이전트를 Agent 도구로 호출.
   출력은 `_workspace/review-report.md`.
4. 판정 분기.
   - PASS. `_workspace/commit-draft.md` 내용을 사용자에게 제시하고 완료.
   - FIX. reviewer `수정 지시`를 프롬프트에 넣어 author를 재호출하고 "지시된 부분만 고쳐라"라고 명시한다. 그다음 3단계로.
   - REDO. reviewer `수정 지시`를 프롬프트에 넣어 author를 재호출하고 "처음부터 다시 써라"라고 명시한다. 그다음 3단계로.
5. 루프 종료.
   PASS 또는 재호출(FIX·REDO 합산) 2회 초과 시 종료.
   초과 시 "자동 승인 한계 도달 – 수동 검토 권장" 경고와 마지막 판정·사유와 함께 마지막 draft 반환.

## 에러 핸들링
팀원 한 명의 실패로 전체가 무너지지 않게 리더가 감지 → 확인 → 개입 순서로 처리한다.

| 단계 | 리더가 하는 일 |
|---|---|
| 1. 감지 | 팀원 호출이 끝날 때마다 출력 파일이 생겼는지, 마지막 줄이 `중단:`인지 확인한다 |
| 2. 확인 | `중단:` 사유를 읽는다. 사유가 없으면 출력 파일 상태(없음·비어 있음)를 사유로 삼는다 |
| 3. 개입 | 아래 표대로 처리한다 |

| 상황 | 개입 |
|---|---|
| author가 초안을 만들지 못함 (일시적 실패) | 같은 프롬프트로 1회만 다시 호출. 또 실패하면 사유를 보여 주고 종료 |
| author `중단: 스테이지된 변경 없음` | 다시 호출하지 않는다. "먼저 `git add`" 안내 후 종료 |
| reviewer가 리포트를 만들지 못함 | 1회만 다시 호출. 또 실패하면 초안을 "검토 안 됨" 표시와 함께 반환 |
| 판정 값이 PASS/FIX/REDO가 아님 | REDO로 간주한다 (불확실하면 통과시키지 않는다) |
| 재호출 한도 초과 | 5단계 경고와 함께 마지막 draft 반환 (부분 결과로 진행) |

에러 대응으로 다시 부른 호출은 5단계의 재호출 횟수에 넣지 않는다.
