#!/usr/bin/env bash
# 한 번 실행: scripts/run.sh <A|B> <회차>
#   A = 기준(허용 규칙 없음), B = 허용 규칙 추가 — 이것 하나만 다르다.
set -uo pipefail
COND="$1"; N="$2"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${WORK_BASE:-/tmp/harness-exp}/$COND-$N"
OUT="$ROOT/traces/$COND-$N"
mkdir -p "$OUT"
"$ROOT/fixture/make_fixture.sh" "$WORK"
cd "$WORK"

PROMPT="commit-message 스킬로 커밋 메시지 만들어줘. 커밋은 하지 마."
COMMON=(-p "$PROMPT" --model sonnet --permission-mode default
        --setting-sources project --strict-mcp-config --no-session-persistence
        --output-format stream-json --verbose)
ALLOW=()
if [ "$COND" = "B" ]; then
  ALLOW=(--allowedTools "Bash(git diff:*)" "Bash(git log:*)" "Edit(_workspace/**)" "Agent" "Skill")
fi

date -u +%FT%TZ > "$OUT/started_at.txt"
claude "${COMMON[@]}" ${ALLOW[@]+"${ALLOW[@]}"} > "$OUT/trace.jsonl" 2> "$OUT/stderr.txt"
echo $? > "$OUT/exit_code.txt"
cp _workspace/commit-draft.md "$OUT/" 2>/dev/null || echo "(없음)" > "$OUT/commit-draft.md"
cp _workspace/review-report.md "$OUT/" 2>/dev/null || echo "(없음)" > "$OUT/review-report.md"
git status --short > "$OUT/git-status-after.txt"
