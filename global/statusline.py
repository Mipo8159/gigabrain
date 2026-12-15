#!/usr/bin/env python3
"""Claude Code statusline: model · context % · session cost · 5h limit · branch · roadmap step · coach score.

Installed by bin/install.sh as settings.statusLine. Claude Code pipes a JSON
blob on stdin (fields: code.claude.com/docs/en/statusline) after each assistant
message; one line goes to stdout. Context turns yellow at 50% and red at 75%:
that is the moment to /compact or start a fresh session seeded with a summary
(coaching focus "One goal per session").

Test: echo '{"model":{"display_name":"Opus"},"context_window":{"used_percentage":62},
"cost":{"total_cost_usd":1.234},"workspace":{"current_dir":"/tmp"}}' | python3 statusline.py
"""
import datetime
import json
import os
import pathlib
import re
import subprocess
import sys

ROADMAP = pathlib.Path(__file__).resolve().parents[1] / "me" / "roadmap.md"
SIGNALS = pathlib.Path(__file__).resolve().parents[1] / "inbox" / "signals.jsonl"   # written by hooks/coach.py
TAIL = 256 * 1024   # ~3k rows, weeks of prompts; the line runs after every message, so never read it all
DIM, YEL, RED, RST = "\033[2m", "\033[33m", "\033[31m", "\033[0m"


def color(pct, text):
    return f"{RED if pct >= 75 else YEL if pct >= 50 else ''}{text}{RST}"


def branch(cwd):
    try:
        b = subprocess.run(["git", "-C", cwd, "branch", "--show-current"], capture_output=True,
                           text=True, timeout=1).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""
    if "/.claude/worktrees/" in cwd:
        b = f"wt:{b}"
    return b


def now_step():
    try:
        m = re.search(r"^\*\*Now:\*\*\s*([^.]+)", ROADMAP.read_text(), re.M)
    except OSError:
        return ""
    return m.group(1).strip()[:40] if m else ""


def get(o, *keys):
    """Nested lookup that tolerates null, strings and missing keys (runs after every message)."""
    for k in keys:
        o = o.get(k) if isinstance(o, dict) else None
    return o


def num(x):
    return x if isinstance(x, (int, float)) else None


def avg(xs):
    return f"{sum(xs) / len(xs):.1f}" if xs else "–"


def day_score(rows):
    """(text, has_data) for one day's signal rows. Rung typed → your rewrite is measured on blocked
    openers only (same prompts before/after); r2+ counts graded work prompts minus blocked repeats."""
    blocked = [r for r in rows if r.get("blocked") == 1 and isinstance(r.get("rung"), int)]
    finals = [r["self_rewrite_rung"] for r in rows if isinstance(r.get("self_rewrite_rung"), int) and not r.get("blocked")]
    graded = [r["rung"] for r in rows if isinstance(r.get("rung"), int) and not r.get("blocked")]
    openers = sum(1 for r in rows if r.get("opener"))
    skips = sum(1 for r in rows if r.get("skipped"))
    bits = []
    if blocked or finals:
        bits.append(f"rung {avg([r['rung'] for r in blocked])}→{avg(finals)}")
    if graded:
        bits.append(f"r2+ {100 * sum(1 for g in graded if g >= 2) / len(graded):.0f}%")
    bits.append(f"{openers} open/{len(blocked)} blk/{skips} skip")
    return ", ".join(bits), bool(graded or openers)


def coach_score(path=SIGNALS, today=None):
    """'coach yday: … · today: …' from the tail of signals.jsonl, or '' when there is nothing to show."""
    today = today or datetime.date.today()
    days = {today.isoformat(): [], (today - datetime.timedelta(days=1)).isoformat(): []}
    try:
        with open(path, "rb") as f:
            f.seek(max(0, os.fstat(f.fileno()).st_size - TAIL))
            lines = f.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return ""
    for line in lines:
        try:
            r = json.loads(line)
        except ValueError:
            continue   # also the first, cut-off line of the tail
        t = r.get("t") if isinstance(r, dict) else None
        if isinstance(t, str) and t[:10] in days:
            days[t[:10]].append(r)
    y, y_any = day_score(days[(today - datetime.timedelta(days=1)).isoformat()])
    n, n_any = day_score(days[today.isoformat()])
    if not (y_any or n_any):
        return ""
    return f"coach yday: {y if y_any else '–'} · today: {n if n_any else '–'}"


def main():
    try:
        d = json.load(sys.stdin)
    except ValueError:
        d = {}
    parts = [str(get(d, "model", "display_name") or "?")]
    ctx = num(get(d, "context_window", "used_percentage"))
    if ctx is not None:
        parts.append(color(ctx, f"ctx {ctx:.0f}%"))
    cost = num(get(d, "cost", "total_cost_usd"))
    if cost is not None:
        parts.append(f"${cost:.2f}")
    five = num(get(d, "rate_limits", "five_hour", "used_percentage"))
    if five is not None:
        parts.append(color(five, f"5h {five:.0f}%"))
    cwd = str(get(d, "workspace", "current_dir") or get(d, "cwd") or "")
    b = branch(cwd) if cwd else ""
    if b:
        parts.append(b)
    step = now_step()
    if step:
        parts.append(f"{DIM}now: {step}{RST}")
    score = coach_score()
    if score:
        parts.append(f"{DIM}{score}{RST}")
    print(" · ".join(parts))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # never break the status bar; show the model-less fallback
        print("?")
