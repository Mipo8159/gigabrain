#!/usr/bin/env python3
"""UserPromptSubmit hook: cheap, deterministic coaching cues for every prompt.

No model call, no network: regex heuristics only, so it adds ~0 latency. Its
stdout is added to Claude's context for this turn. Claude decides whether a
cue is real and, if so, ends the reply with one 💡 line.

It also appends anonymous signal flags (never prompt text) to
inbox/signals.jsonl. /retro and /curate turn those into scorecard trends
and update brain/coaching.md, which this hook injects as the *current focus*,
together with the roadmap's `Now:` milestone (me/roadmap.md). So the coaching
changes as Giga does.

Test: echo '{"prompt":"add an endpoint","cwd":"/x"}' | python3 coach.py
"""
import datetime
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
FOCUS = ROOT / "brain" / "coaching.md"
ROADMAP = ROOT / "me" / "roadmap.md"
SIGNALS = ROOT / "inbox" / "signals.jsonl"
SEEN = ROOT / "inbox" / ".coach-sessions"   # sessions that already got the focus once
CUES_SEEN = ROOT / "inbox" / ".coach-cues.json"   # {session: [cue kinds already shown in full]}
GATE_STATE = ROOT / "inbox" / ".coach-gate.json"   # {session: 1 | 2 (blocks so far) | "opened"} for the opener block
PROFILE = ROOT / "kit" / "machine.local.json"   # per-machine profile (gitignored)

BUILD = re.compile(r"\b(add|create|implement|build|make|fix|update|refactor|change|extend|remove|migrate|write)\b", re.I)
DONE = re.compile(r"done when|should (return|respond|show|fail|pass)|expect|verify|prove|test|curl|criteria|so that|must (return|fail|pass)", re.I)
BROKEN = re.compile(r"dis+ap+e+a?r|not (being )?reflected|isn'?t (showing|working|updating)|does ?n[o']?t (show|load|work|appear|save|update)|not (showing|loading|saving)|stopped working|not working|doesn'?t work|broken|fails?|failing|error|exception|stack ?trace|help me fix|still not|why is this", re.I)
EXPECTED = re.compile(r"expected|should (be|have|return)|instead of|used to|since (yesterday|the)|i suspect|hypothes|yesterday|it was (all )?fine|worked (before|until)", re.I)
RESEARCH = re.compile(r"best (way|practice|approach)|which (library|lib|tool|framework|version)|\bvs\.?\s|\bversus\b|latest (version|release)|up to date|still maintained|production ready|alternatives? (to|for)", re.I)
STATUS = re.compile(r"^(so )?(is )?(it|everything|all)( good| set| done| working| works| fine)?( to go| now| up)?\s*\?$|works now\?|all good( to go)?\?|everything (is )?set( up)?\?|that'?s it\?|is it done\?", re.I)
SHORT_COMMAND = re.compile(r"\b(fix|do|run|adjust|implement|change|update|make)\b( it| this| that| them)?\W*$", re.I)
LIST_ITEM = re.compile(r"(^|\n)\s*(\d+[.)]|[-*])\s+\S")
ALSO = re.compile(r"\b(also|another|additionally|as well)\b", re.I)
WRAPUP = re.compile(r"(that'?s (it|all)|done for (today|now|the day)|wrap(ping)? up|good ?night|bye|see you|let'?s stop|i'?m done|calling it)", re.I)
ASKING = re.compile(r"^\s*(show me|explain|teach me|tell me|what|where|why|how|which|is|are|was|were|will|would|so)\b", re.I)
REQUEST = re.compile(r"\b(help me|can you|could you|could we|please|i need|i want|let'?s)\b", re.I)
TERMINAL_PASTE = re.compile(r"drwx|^\S*otal \d+|\$ \w+", re.M)
VISUAL = re.compile(r"\bvisuali[sz]e|\bdiagram|\bdraw (it|this|me)|\bgrasp\b|help me (understand|see)|"
                    r"(need|want) to understand|understand (it |this |that )?better|explain (it )?visually|picture (it|this)", re.I)
TRIVIAL = re.compile(r"^(y|yes|no|ok|okay|exit|continue|go|thanks|thank you|nice|perfect|allright|alright)\W*$", re.I)
# Rung gate (habit rung-gate-before-work, asked by Giga 2026-11-08): a work-starting prompt is graded
# on the AI-engineering ladder and upgraded *before* anything runs. Regexes only estimate; Claude grades.
WORK = re.compile(r"\b(investigate|analy[sz]e|review|audit|check|compare|research|look into|find out|debug|"
                  r"trace|diagnose|test|verify|deploy|plan|design|migrate|clean ?up|upgrade|bump)\b", re.I)
SKIP_GATE = re.compile(r"\bskip (the )?gate\b|\bno gate\b", re.I)
SUBJECTIVE = re.compile(r"(you )?feel confident|you('re| are) (confident|sure)|make sure|looks? (good|right|fine)|"
                        r"you think|until (it|everything) works|properly|correctly|as needed|if needed", re.I)
CHECKABLE = re.compile(r"\d|threshold|baseline|p9\d|\btests? (pass|green|red)|\bcurl\b|exit 0|\bquery\b|nrql|"
                       r"rerun|re-run|\bassert|returns? \d{3}|≤|<=|>=|within", re.I)
ENVIRON = re.compile(r"\b(staging|prod|production|local(ly)?|dev|sandbox|baseline|compared? (to|with)|vs\.?|"
                     r"last (week|day|deploy)|before (the )?deploy)\b", re.I)
BOUNDARY = re.compile(r"read[- ]only|don'?t|do not|never|ask (me )?(first|before)|no (commits?|push(es)?|deploys?)|"
                      r"(decision|go/no-go|call) is mine|i (decide|control)", re.I)
EVIDENCE = re.compile(r"\bproof\b|\bevidence\b|show (me )?(the )?(query|queries|output|command|diff)|"
                      r"rerun|re-run|screenshot|\bnrql\b|with (the )?(query|command)", re.I)
SPLIT = re.compile(r"sub-?agents?|\bagents?\b|parallel|worktree|background|fan[- ]out|\bsplit\b", re.I)
SHAPE = re.compile(r"\btable\b|\bcolumns?\b|\bformat\b|\bjson\b|return (only|exactly|one|a)|one line per|per (item|service|repo)", re.I)


def rung_gate(p):
    """(estimated rung, missing rubric items) for a work-starting prompt. Heuristic; Claude grades for real."""
    done = bool(DONE.search(p))
    subjective = bool(SUBJECTIVE.search(p))
    checkable = bool(CHECKABLE.search(p)) and not subjective
    has = {"checkable done-line": done and checkable, "baseline / environment": bool(ENVIRON.search(p)),
           "boundary + decision owner": bool(BOUNDARY.search(p)), "rerunnable evidence": bool(EVIDENCE.search(p)),
           "split across agents": bool(SPLIT.search(p)), "fixed output shape": bool(SHAPE.search(p))}
    rung = 0
    if done:
        rung = 1
        if has["checkable done-line"] and has["baseline / environment"]:
            rung = 2
            if has["split across agents"] and has["boundary + decision owner"] and has["rerunnable evidence"]:
                rung = 3
    missing = [k for k, v in has.items() if not v]
    if subjective:
        missing.insert(0, "done-line is a feeling (\"feel confident\" / \"make sure\"), not a check")
    if not done:
        missing.insert(0, "no done-line")
    return rung, missing




def git_root(cwd):
    d = pathlib.Path(cwd or ".")
    for q in [d, *d.parents]:
        if (q / ".git").exists():
            return q
    return None


def worktree_hint(cwd):
    root = git_root(cwd)
    if root:
        return f"in a 2nd terminal: `cd {root} && claude -w <task-name>`"
    subs = [c.name for c in pathlib.Path(cwd or ".").iterdir() if (c / ".git").exists()] if cwd and os.path.isdir(cwd) else []
    if subs:
        return f"this folder isn't a git repo; for the single-repo part: `cd {subs[0]} && claude -w <task-name>` (repos here: {', '.join(subs)})"
    return "worktrees need a git repo (`git init` first)"


# Sub-bullets of coaching.md that steer behaviour. The dated evidence bullets stay in
# the file for /curate; injecting them cost ~1.6k tokens per firing (2026-10-17).
KEEP = ("Ask for", "Next", "Claude:", "Giga:", "Open:")


def compact(focus):
    """coaching.md minus its evidence: each focus title, plus its Ask for / Next / Claude / Giga lines."""
    out = []
    for line in focus.splitlines():
        if line.startswith("- **"):
            m = re.match(r"- \*\*(.+?)\*\*\s*(\([^)]*\))?", line)
            head = f"- **{m.group(1).rstrip('.')}**" + (f" {m.group(2)}" if m and m.group(2) else "") if m else line[:80]
            ask = line.find("Ask for:")
            out.append(head + (" " + line[ask:] if ask >= 0 else ""))
        elif line.lstrip().startswith("- ") and line.lstrip()[2:].startswith(KEEP):
            out.append(line)
    out.append("(Evidence per focus: brain/coaching.md.)")
    return "\n".join(out)


def milestone():
    """The roadmap's `**Now:**` line, or ''."""
    try:
        for line in ROADMAP.read_text().splitlines():
            if line.startswith("**Now:**"):
                return line[len("**Now:**"):].strip()
    except OSError:
        pass
    return ""


def profile():
    """kit/machine.local.json as a dict; anything missing or malformed means defaults."""
    try:
        v = json.loads(PROFILE.read_text())
    except (OSError, ValueError):
        return {}
    return v if isinstance(v, dict) else {}


def milestone_on():
    c = profile().get("coach")
    return not (isinstance(c, dict) and c.get("milestone") is False)


def block_opener_on():
    c = profile().get("coach")
    return not (isinstance(c, dict) and c.get("block_opener") is False)


# Opener block (habit rung-gate-before-work; Giga chose it 2026-12-15 after a review of a
# hook-side auto-rewriter: that would do the rewriting *for* him, and 0 of 472 gated prompts
# reached rung 3). Only the first work-starting prompt of a session, rung 0 and >= 150 chars.
# The block suggests his prompt with only the missing parts as ___ blanks (no model call: zero
# latency, nothing leaves the session); he fills them in. A resubmit that still has no done-line
# or leaves a ___ is blocked once more, listing only what's still missing. The third submit
# always passes, and so does "skip gate". Claude's full, repo-aware rewrite stays in the soft gate.
OPENER_MIN_LEN = 150
MAX_BLOCKS = 1   # 2026-12-16: one nudge per session, then anything passes (Giga: no rewrite loops)
ASKS = re.compile(r"\?|^\s*(summari[sz]e|recap|help me understand|walk me through)\b", re.I)
# A fill-in blank: a short ___ run inside a line of text. 2026-12-16: separator lines (a ____ row in a
# pasted log, a markdown ___ rule) and long runs are not blanks.
_BLANK_RUN = re.compile(r"(?<!_)_{3,8}(?!_)")


class _Blank:
    @staticmethod
    def search(p):
        return any(_BLANK_RUN.search(line) and line.strip("_-=*#|+ \t") for line in p.splitlines())


BLANK = _Blank()


def suggestion(p):
    """Giga's prompt plus a ___ blank for each rung-2 part it lacks (done-line, env/baseline, boundary)."""
    # A block needs rung 0 (no done-line) or a ___ left: a vague done-line is rung 1 and never
    # reaches here, so making it checkable is left to Claude's soft gate.
    parts = []
    if not BLANK.search(p) and not DONE.search(p):   # his own ___ is already the slot to fill
        parts.append("Done when ___ (a check a script could run: a number, a test, a query)")
    if not ENVIRON.search(p):
        parts.append("on ___ (staging / prod / local), compared to ___ (baseline)")
    if not BOUNDARY.search(p):
        parts.append("ask before ___ (deploy, push, delete…)")
    return p.rstrip(" .") + ". " + "; ".join(parts) + "." if parts else p


def opener_gate(sid, p, flags):
    """Block number (1 or 2) when this prompt should be blocked, else 0. Updates GATE_STATE and signal flags
    (opener, blocked, skipped, self_rewrite_rung: no text) that the status-line score reads."""
    if not sid or os.environ.get("GIGABRAIN_NO_SIGNALS"):
        return 0
    try:
        state = json.loads(GATE_STATE.read_text()) if GATE_STATE.exists() else {}
    except (OSError, ValueError):
        state = {}
    if not isinstance(state, dict):
        state = {}
    was = state.get(sid)
    after_block = isinstance(was, int) and not isinstance(was, bool) and 1 <= was <= MAX_BLOCKS
    if was == "opened" or (not flags.get("work") and not after_block):
        return 0
    skip = bool(SKIP_GATE.search(p))
    if skip:
        flags["skipped"] = True
    if after_block and not flags.get("work"):
        # 2026-12-15 (review): a bare "skip gate" or a question after a block ends the gate, so
        # a later, unrelated prompt is never taken for the resubmit and blocked as "2 of 2".
        block = 0
    elif after_block:                              # the resubmit after a block
        if "rung" in flags:
            flags["self_rewrite_rung"] = flags["rung"]
        again = (not skip and was < MAX_BLOCKS and block_opener_on()
                 and (flags.get("rung") == 0 or bool(BLANK.search(p))))
        block = was + 1 if again else 0
    elif ASKS.search(p) or ASKING.match(p):
        # 2026-12-16: a question is never blocked and doesn't use up the opener (Giga: "make simple questions possible").
        return 0
    else:                                          # the session's first work prompt
        flags["opener"] = True
        block = 1 if (not skip and flags.get("rung") == 0 and len(p) >= OPENER_MIN_LEN and block_opener_on()) else 0
    state.pop(sid, None)
    state[sid] = block if block else "opened"      # newest last, so the trim below keeps it
    # Two sessions writing in the same instant can lose one entry (a third block at worst); prompts
    # are typed by a human, so no lock (review 2026-12-15: not reproducible with 64 parallel writers).
    try:
        tmp = GATE_STATE.with_name(f"{GATE_STATE.name}.{os.getpid()}")
        tmp.write_text(json.dumps(dict(list(state.items())[-200:])))
        os.replace(tmp, GATE_STATE)
    except OSError:
        return 0   # can't remember the block, so don't block: it could never let a resubmit through
    if block:
        flags["blocked"] = block
    return block


def block_reason(p, n):
    _, missing = rung_gate(p)
    rung3 = ("rerunnable evidence", "split across agents", "fixed output shape")   # beyond this block's target
    missing = [m for m in missing if m not in rung3]
    if BLANK.search(p):
        missing.insert(0, "a ___ blank is still empty")
    return ("[gigabrain coach] Opener gate: this session's first work prompt is rung 0 as typed. "
            "One nudge only: whatever you send next runs.\n"
            f"Missing: {'; '.join(missing[:4])}.\n"
            "Suggested version: copy it, fill the ___ blanks, resubmit (or resend as is):\n\n"
            + suggestion(p))


def cues(p, cwd=""):
    """([(kind, full text, short text)], flags). A cue already shown in full this session repeats as its short text."""
    out, flags = [], {}
    add = lambda kind, full, short=None: out.append((kind, full, short or full))
    question = bool(ASKING.match(p)) or (p.rstrip().endswith("?") and not REQUEST.search(p))
    building = bool(BUILD.search(p)) and not question and not TERMINAL_PASTE.search(p)
    flags["build"] = building
    broken = bool(BROKEN.search(p))
    if building and not broken and not DONE.search(p):
        flags["no_done"] = True
        if len(p) > 200:
            # Firm coaching (agreed 2026-10-05): a substantial build without a done-line gets asked, not guessed.
            add("no_done_firm", "Substantial build with no done-criterion. Firm coaching: put 'done when / env / access' into "
                       "your one up-front question batch (offer your proposed proof as the recommended option) before "
                       "building. One question, no lecture.",
                "No done-criterion again: name your proof in the one question batch before building.")
        else:
            add("no_done", "Build/change request with no done-criterion. Before starting, state how you will prove it's done; "
                       "tip: add 'Done when: <observable result>'.",
                "No done-criterion again: state how you will prove it's done before starting.")
    if broken and not EXPECTED.search(p):
        flags["debug_no_hypothesis"] = True
        add("debug_no_hypothesis", "Bug report without expected/actual/hypothesis. Follow debug-protocol (reproduce first); "
                   "tip: 'Expected X, got Y, changed since Z, I suspect W'.",
            "Bug report again without expected/actual: reproduce first (debug-protocol).")
    working = (building or bool(WORK.search(p))) and not question and not TERMINAL_PASTE.search(p) and len(p) >= 40
    flags["work"] = working
    if working and not SKIP_GATE.search(p):
        rung, missing = rung_gate(p)
        flags["rung"] = rung
        if missing:
            flags["gate"] = True
            add("gate", f"RUNG GATE (habit rung-gate-before-work): estimated rung {rung}; missing: {'; '.join(missing[:4])}. "
                       "BEFORE any tool call: (1) one line 'Rung N → N+1' naming the gaps; (2) the prompt rewritten one "
                       "rung higher as a quote block, your defaults marked (proposed); (3) ONE AskUserQuestion batch for "
                       "what only Giga can decide (thresholds, baseline, boundary, env), proposed default first. Run the "
                       "upgraded prompt only after Giga confirms; this is the single up-front interview, not an extra round. "
                       "If the estimate is wrong and the prompt already meets the next rung, say 'rung N ✓' and proceed.",
                f"RUNG GATE: estimated rung {rung}; missing: {'; '.join(missing[:4])}. Before any tool call: a 'Rung N → N+1' "
                "line, the prompt rewritten one rung higher, ONE AskUserQuestion batch; then run it.")
    items = len(LIST_ITEM.findall(p)) + len(ALSO.findall(p))
    if building and items >= 3:
        flags["multi_task"] = True
        add("multi_task", f"~{items} separable parts. Use subagents for independent research/review yourself; for an "
                   f"independent code change suggest a parallel session, {worktree_hint(cwd)}. Say which, in one line, before starting.",
            f"~{items} separable parts again: say the subagent/worktree split in one line before starting.")
    if RESEARCH.search(p) and (not building or "?" in p):
        flags["research"] = True
        add("research", "Research/comparison question. Delegate to the `researcher` agent (live, cited sources) "
                   "instead of answering from training memory.",
            "Research question again: delegate to `researcher` (live, cited).")
    if VISUAL.search(p):
        # 2026-10-29: Giga is a visual learner and asked for diagrams on these words. "Load", not "offer"
        # (an "offer /X" cue turned a skill into a reminder: scope-skills-with-local-plugins).
        flags["visual"] = True
        add("visual", "Giga wants to grasp this visually. Load the `visual-explainer` skill (or `teach` for a whole "
                   "subject) and answer diagram-first: one simple diagram of the mechanism, then 3-6 numbered steps; "
                   "a small stepper/animation when order or flow matters. Habit: visual-learner-diagram-first.",
            "Visual again: load `visual-explainer` (or `teach`), diagram first, then 3-6 steps.")
    if building and len(p) > 600:
        flags["big_spec"] = True
        add("big_spec", "Large spec. Propose a short plan (or suggest plan mode) and get one OK before writing code.")
    if STATUS.search(p.strip()):
        flags["asks_status"] = True
        add("asks_status", "Giga is asking whether it's done/working. Answer with PROOF (command + output, test result), not "
                   "assurance; tip: next time put 'Done when: …' in the original request.")
    elif len(p) < 25 and SHORT_COMMAND.search(p) and not TRIVIAL.match(p.strip()):
        flags["vague"] = True
        add("vague", "Very short prompt. If scope is ambiguous, ask ONE batched question rather than guessing.")
    if WRAPUP.search(p) and len(p) < 80 and not p.rstrip().endswith("?"):
        flags["wrapup"] = True
        add("wrapup", "Giga seems to be wrapping up. If /retro hasn't run yet, load the `retro` skill now and run it "
                   "(commit and push are pre-approved; it finds missed sessions itself). Don't just offer it.")
    return out, flags


MACHINE_PREFIXES = ("Another Claude session sent a message", "[SYSTEM NOTIFICATION", "<task-notification",
                    "<system-reminder", "[Subagent hand-back]", "[Request interrupted")
# The hook sees agent messages as "<agent-message from=...>" with no header (2026-10-13: a mid-run
# SendMessage without the hand-back tag still logged a signal row).
MACHINE_MARKERS = ("<agent-message", "[Subagent hand-back]", "<task-notification", "Another Claude session sent a message",
                   "[SYSTEM NOTIFICATION")


def main():
    if os.environ.get("GIGABRAIN_HARVEST"):
        return
    # Headless runs (`claude -p`, plugin evals, probes) are not Giga typing: no cues,
    # no signal rows. 2026-10-12: probe sessions polluted signals.jsonl; they run
    # with ENTRYPOINT=sdk-cli and SESSION_ATTENDED=0, interactive ones with cli / 1.
    if (os.environ.get("CLAUDE_CODE_SESSION_ATTENDED") == "0"
            or os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk")):
        return
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        return
    p = (data.get("prompt") or "").strip()
    if not p or p.startswith("/") or p.startswith("!"):
        return
    # Subagent hand-backs and harness notifications arrive as "prompts" too. They
    # are not Giga's words: no cues, and no signal rows (2026-10-03: 20 of 29 rows
    # that day were agent reports, all flagged build/multi_task/big_spec).
    # 2026-10-12: hand-backs arrive wrapped (a reminder header first), so a prefix
    # check missed them; look for the markers anywhere near the start.
    head = p[:400]
    if p.startswith(MACHINE_PREFIXES) or any(m in head for m in MACHINE_MARKERS):
        return
    out, flags = cues(p, data.get("cwd", ""))
    sid = data.get("session_id", "")
    block = opener_gate(sid, p, flags)

    try:
        if os.environ.get("GIGABRAIN_NO_SIGNALS"):
            raise OSError("test run")
        SIGNALS.parent.mkdir(exist_ok=True)
        with SIGNALS.open("a") as f:
            f.write(json.dumps({"t": datetime.datetime.now().isoformat(timespec="seconds"),
                                "project": pathlib.Path(data.get("cwd", "")).name,
                                "len": len(p), **flags}) + "\n")
    except OSError:
        pass
    if block:
        print(json.dumps({"decision": "block", "reason": block_reason(p, block)}))
        return

    focus = compact(FOCUS.read_text().strip()) if FOCUS.exists() else ""
    first = False
    if sid and not os.environ.get("GIGABRAIN_NO_SIGNALS"):
        try:
            seen = SEEN.read_text().split() if SEEN.exists() else []
            if sid not in seen:
                first = True
                SEEN.write_text("\n".join((seen + [sid])[-200:]) + "\n")
        except OSError:
            pass
    if not first:
        focus = ""   # 2026-10-19: once per session; 26% of prompts re-injected ~330 tok of focus
    if not out and not focus:
        return
    # 2026-11-19: a replay of 30 days of work-repo prompts injected ~1.5k tok/session, mostly the same
    # gate/footer text repeated. A cue kind shown in full once per session repeats as its short form.
    shown = set()
    state = {}
    if sid and not os.environ.get("GIGABRAIN_NO_SIGNALS"):
        try:
            state = json.loads(CUES_SEEN.read_text()) if CUES_SEEN.exists() else {}
        except (OSError, ValueError):
            state = {}
        if not isinstance(state, dict):
            state = {}
        v = state.get(sid, [])
        shown = set(v) if isinstance(v, list) else set()
    lines = ["[gigabrain coach] Hidden context, don't quote it."]
    if out:
        lines.append("Cues for this prompt:")
        lines += [f"- {short if kind in shown else full}" for kind, full, short in out]
    footer = "_footer" not in shown
    if sid and not os.environ.get("GIGABRAIN_NO_SIGNALS"):
        state.pop(sid, None)
        state[sid] = sorted(shown | {k for k, _, _ in out} | {"_footer"})
        try:
            tmp = CUES_SEEN.with_name(f"{CUES_SEEN.name}.{os.getpid()}")
            tmp.write_text(json.dumps(dict(list(state.items())[-200:])))
            os.replace(tmp, CUES_SEEN)   # atomic: a parallel session never reads a half-written file
        except OSError:
            pass
    if focus:
        lines.append("Giga's current coaching focus (from brain/coaching.md):")
        lines.append(focus)
        now = milestone() if milestone_on() else ""
        if now:
            lines.append(f"Roadmap milestone (me/roadmap.md): {now} If this session can advance it, say so in one line; "
                         "don't hijack an unrelated task.")
    if footer:
        lines.append("Act on real cues (plan, agent, worktree, proof) as part of the work. If one would have "
                     "materially improved the prompt or workflow, end the reply with exactly one line: "
                     "'💡 <tip with a short example>'. Skip it when the prompt was already good. Never lecture.")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
