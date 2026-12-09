# harness-permission-experiment

하네스 일곱 기능 과제 — **도구의 불편을 개선 가설로 바꿔 실험하기**

Claude Code로 커밋 메시지 2인 팀 하네스를 돌릴 때, 허용 규칙이 없으면 git 읽기·초안 쓰기·서브에이전트 호출마다 승인이 필요해 작업이 멈추거나 막힌다.
이 저장소는 "작업에 필요한 행동 다섯 가지만 허용 규칙에 넣으면 승인 필요 횟수가 줄고 해결률은 떨어지지 않는다"는 가설을 **허용 규칙 하나만 바꾼 비교 실험**으로 확인한다.

- 하네스 기능: **권한·보안**
- 보고서: [experiment-01.md](experiment-01.md)

## 폴더

| 경로 | 내용 |
|---|---|
| `experiment-01.md` | 보고서 (불편과 가설 → 근거 → 설계·사전 판정식 → 실행 기록 → 결과와 판정 → 돌아보기 → 다음 실험) |
| `fixture/` | 매번 똑같은 시험 저장소를 만드는 스크립트와, 실험 대상 하네스(에이전트 2개 + 스킬) |
| `traces/` | 회차별 실행 기록. `trace.jsonl`(Claude Code stream-json 원본), 초안·리뷰 리포트, 종료 코드, 실행 후 git 상태 |
| `scripts/run.sh` | 한 회차 실행 (`A` = 허용 규칙 없음, `B` = 허용 규칙 있음) |
| `scripts/analyze.py` | traces를 읽어 측정 표와 사전 판정식 결과 출력 |

## 다시 돌려 보기

```bash
for n in 1 2 3; do scripts/run.sh A $n; scripts/run.sh B $n; done
python3 scripts/analyze.py
```

Claude Code CLI가 설치되고 로그인돼 있어야 한다. 실행은 임시 폴더(`/tmp/harness-exp/`)의 fixture 저장소 안에서 하며, 이 저장소의 파일은 바꾸지 않는다.
