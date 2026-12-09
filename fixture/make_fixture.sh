#!/usr/bin/env bash
# 실험용 고정 저장소(fixture)를 만든다. 몇 번을 실행해도 같은 커밋·같은 스테이지 변경이 나온다.
# 사용법: fixture/make_fixture.sh <만들 폴더>
set -euo pipefail
DEST="$1"
HERE="$(cd "$(dirname "$0")" && pwd)"
rm -rf "$DEST"; mkdir -p "$DEST"; cd "$DEST"
export GIT_AUTHOR_NAME="fixture" GIT_AUTHOR_EMAIL="fixture@example.com"
export GIT_COMMITTER_NAME="fixture" GIT_COMMITTER_EMAIL="fixture@example.com"
export GIT_AUTHOR_DATE="2026-12-01T10:00:00+09:00" GIT_COMMITTER_DATE="2026-12-01T10:00:00+09:00"
git init -q -b main
git config commit.gpgsign false

# 하네스(2인 팀 + 스킬) — my-first-harness 커밋 ef478ca 와 같은 내용
cp -R "$HERE/harness/.claude" .claude
cp "$HERE/harness/CLAUDE.md" CLAUDE.md
find . -name '._*' -delete
mkdir -p _workspace && touch _workspace/.gitkeep
printf '_workspace/*\n!_workspace/.gitkeep\n' > .gitignore

# 작은 할 일 관리 프로그램
cat > todo.py <<'PY'
import json
import sys

DB = "todos.json"


def load():
    try:
        with open(DB) as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save(todos):
    with open(DB, "w") as f:
        json.dump(todos, f)


def add(title):
    todos = load()
    todos.append({"title": title, "done": False})
    save(todos)


if __name__ == "__main__":
    add(" ".join(sys.argv[1:]))
PY
git add -A && git commit -q -m "chore: add commit message harness"
git commit -q --allow-empty -m "feat(todo): add todo storage"
git commit -q --allow-empty -m "docs: describe todo usage"

# 스테이지할 변경: 완료 처리 기능 + 빈 제목 거부
cat > todo.py <<'PY'
import json
import sys

DB = "todos.json"


def load():
    try:
        with open(DB) as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save(todos):
    with open(DB, "w") as f:
        json.dump(todos, f)


def add(title):
    if not title.strip():
        raise ValueError("title must not be empty")
    todos = load()
    todos.append({"title": title, "done": False})
    save(todos)


def complete(index):
    todos = load()
    todos[index]["done"] = True
    save(todos)


if __name__ == "__main__":
    if sys.argv[1] == "done":
        complete(int(sys.argv[2]))
    else:
        add(" ".join(sys.argv[1:]))
PY
git add todo.py
