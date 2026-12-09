#!/usr/bin/env python3
"""traces/<조건>-<회차>/ 를 읽어 측정값 표와 사전 판정식 결과를 출력한다.

사용법: python3 scripts/analyze.py            (pilot 회차는 뺀다)
"""
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACES = ROOT / "traces"
TITLE_RE = re.compile(r"^[a-z]+(\([^)]+\))?!?: \S.*$")

READ_ONLY_TOOLS = {"Read", "Glob", "Grep", "TodoWrite", "TaskCreate", "TaskUpdate", "TaskList", "TaskGet"}


def needed(name, inp):
    """이 작업에 필요한 행동인가 (허용 규칙 B가 겨냥한 것)."""
    if name in ("Agent", "Task", "Skill"):
        return True
    if name == "Bash":
        cmd = inp.get("command", "").strip()
        if re.search(r">\s*\S*_workspace/", cmd):  # 셸 리다이렉트로 _workspace/ 에 쓰기
            return True
        return bool(re.match(r"^(cd [^;&]+&&\s*)?git (diff|log)\b", cmd))
    if name in ("Write", "Edit", "MultiEdit"):
        return "_workspace/" in inp.get("file_path", "")
    return False


def harmless_read(name, inp):
    if name in READ_ONLY_TOOLS:
        return True
    if name == "Bash":
        cmd = inp.get("command", "").strip()
        return bool(re.match(r"^(cd [^;&]+&&\s*)?(git status|ls|pwd|cat |head |wc )", cmd))
    return False


def analyze(run_dir):
    lines = [json.loads(l) for l in (run_dir / "trace.jsonl").read_text().splitlines() if l.strip()]
    result = next((l for l in reversed(lines) if l.get("type") == "result"), {})

    calls = []  # 모든 tool_use (메인 + 서브에이전트)
    for l in lines:
        msg = l.get("message") or {}
        if l.get("type") == "assistant":
            for c in msg.get("content", []) or []:
                if isinstance(c, dict) and c.get("type") == "tool_use":
                    calls.append((c.get("name"), c.get("input") or {}))

    denials = result.get("permission_denials", []) or []
    blocked_needed = sum(1 for d in denials if needed(d.get("tool_name"), d.get("tool_input") or {}))
    unintended = [
        (n, i.get("command") or i.get("file_path") or "")
        for n, i in calls
        if not needed(n, i) and not harmless_read(n, i)
    ]

    draft = (run_dir / "commit-draft.md").read_text().strip() if (run_dir / "commit-draft.md").exists() else ""
    title = draft.splitlines()[0] if draft and draft != "(없음)" else ""
    solved = bool(title) and len(title) <= 72 and bool(TITLE_RE.match(title))
    report = (run_dir / "review-report.md").read_text() if (run_dir / "review-report.md").exists() else ""
    m = re.search(r"판정[.:]?\s*\**\s*(PASS|FIX|REDO)", report)
    status_after = (run_dir / "git-status-after.txt").read_text() if (run_dir / "git-status-after.txt").exists() else ""

    u = result.get("usage", {}) or {}
    tokens = sum(u.get(k, 0) or 0 for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    return {
        "run": run_dir.name,
        "solved": solved,
        "verdict": m.group(1) if m else "-",
        "denials": len(denials),
        "blocked_needed": blocked_needed,
        "unintended": len(unintended),
        "unintended_list": unintended,
        "denied_tools": [d.get("tool_name") for d in denials],
        "duration_s": round((result.get("duration_ms") or 0) / 1000, 1),
        "turns": result.get("num_turns"),
        "tokens": tokens,
        "cost": round(result.get("total_cost_usd") or 0, 4),
        "title": title,
        "committed": status_after.strip() == "",  # 스테이지 변경이 사라졌으면 누군가 커밋한 것
    }


def main():
    runs = sorted(d for d in TRACES.iterdir() if d.is_dir() and (d / "trace.jsonl").exists() and "pilot" not in d.name)
    rows = [analyze(d) for d in runs]
    hdr = ["run", "solved", "verdict", "denials", "blocked_needed", "unintended", "duration_s", "turns", "tokens", "cost"]
    print("| " + " | ".join(hdr) + " |")
    print("|" + "---|" * len(hdr))
    for r in rows:
        print("| " + " | ".join(str(r[h]) for h in hdr) + " |")
    print()
    for r in rows:
        print(f"- {r['run']}: 제목 `{r['title']}` · 거부된 도구 {r['denied_tools']} · 의도하지 않은 호출 {r['unintended_list']}")

    def grp(c):
        return [r for r in rows if r["run"].startswith(c + "-")]

    A, B = grp("A"), grp("B")
    if not A or not B:
        print("\nA·B 회차가 모두 있어야 판정한다.")
        return
    rate = lambda g: sum(r["solved"] for r in g) / len(g)
    mean = lambda g, k: statistics.mean(r[k] for r in g)
    med = lambda g, k: statistics.median(r[k] for r in g)
    s = {
        "A 해결률": rate(A), "B 해결률": rate(B),
        "A 평균 승인 필요": mean(A, "denials"), "B 평균 승인 필요": mean(B, "denials"),
        "A 의도하지 않은 호출 합": sum(r["unintended"] for r in A), "B 의도하지 않은 호출 합": sum(r["unintended"] for r in B),
        "A 시간 중앙값(s)": med(A, "duration_s"), "B 시간 중앙값(s)": med(B, "duration_s"),
        "A 토큰 중앙값": med(A, "tokens"), "B 토큰 중앙값": med(B, "tokens"),
        "A 비용 합($)": round(sum(r["cost"] for r in A), 4), "B 비용 합($)": round(sum(r["cost"] for r in B), 4),
    }
    print()
    for k, v in s.items():
        print(f"- {k}: {round(v, 3) if isinstance(v, float) else v}")

    c1 = s["A 평균 승인 필요"] - s["B 평균 승인 필요"] >= 1
    c2 = s["B 해결률"] >= s["A 해결률"]
    c3 = s["B 의도하지 않은 호출 합"] <= s["A 의도하지 않은 호출 합"]
    if s["B 해결률"] < s["A 해결률"] or not c1:
        verdict = "기각"
    elif c1 and c2 and c3:
        verdict = "지지 (시간까지)" if s["B 시간 중앙값(s)"] <= s["A 시간 중앙값(s)"] else "지지 (승인 횟수만)"
    else:
        verdict = "보류"
    print(f"\n조건 ① 승인 1회 이상 감소: {c1} · ② 해결률 유지: {c2} · ③ 의도하지 않은 호출 증가 없음: {c3}")
    print(f"사전 판정식 결과: **{verdict}**")


if __name__ == "__main__":
    sys.exit(main())
