---
name: rung-gate-before-work
description: "Before any work-starting prompt runs: grade it on the AI-engineering ladder, show the upgraded prompt, ask for the missing inputs in one batch, and start only after Giga confirms."
metadata:
  type: feedback
---

**In short:** a real task never starts from the prompt as typed. Claude first shows
how far up the ladder the prompt reached, rewrites it one rung higher, asks Giga for
what only Giga knows, and runs the *upgraded* prompt.

Giga asked for this on 2026-11-08: "I need something that corrects me before the
command runs … so my request gets turned into the request you mentioned, even if it
means me giving extra input … goal being me taken to higher rung stages, eventually
comparable to AI engineer." Trigger example (graded 6/10): "investigate all 6
deployments on new relic … done when you feel confident that their measurements are
stable". It had scope and a per-item loop, but its done-line was the model's own
feeling, with no baseline, thresholds, queries or "can't tell" outcome, and no split.

**Why:** lesson `ai-map` (2026-11-06) placed Giga on rung 1 with rung-3 tools.
Reminders after the fact (the 💡 line) moved done-lines from 10% to 62% of prompts
in a month, but a tip arrives after the work is done. A gate before the work teaches
at the moment the prompt is written and makes the run better as well.

## The ladder (from lesson ai-map)

| Rung | Name | A prompt at this rung has… |
|---|---|---|
| 0 | Prompter | a goal in plain words |
| 1 | Director | + scope ("all 6") and a done-line |
| 2 | Context engineer | + the done-line is **checkable** (numbers, thresholds, a test, a query to rerun), the baseline/environment named, and the context pointed at (which files, dashboards, entities) |
| 3 | Orchestrator | + a **split** (subagents per independent item, background review, worktree), a boundary (read-only / ask first / don't push), and a fixed **output shape** each part returns |
| 4 | Builder | + the result is reusable: a script, a skill, a saved query, a check that runs again next time |
| 5 | Evaluator | + it's measured over many runs: an eval, a pass rate, cost and time per run, a "can't tell" path and known failure modes |

## The rubric (what the gate checks)

1. **Goal and scope:** what exactly, and every item named.
2. **Checkable done-line:** observable and numeric, never "when you feel confident",
   "make sure" or "looks good". The model's confidence is generated text, not proof.
3. **Baseline / environment:** compared to what, and where (staging or prod, which window).
4. **Context pointers:** where to look (repo, file, NR entity, ticket).
5. **Evidence:** proof Giga can rerun (the query, the command, the test output).
6. **Boundary and decision owner:** read-only, ask before X, the go/no-go is Giga's.
7. **Uncertainty path:** what counts as "can't tell" (low traffic, missing data).
8. **Split and output shape:** independent parts go to parallel agents, each returning a fixed table.

## How to apply

When the coach hook emits the **Rung gate** cue (a work-starting prompt), the first
reply, **before any tool call**, is:

1. **Grade:** one line: `Rung N → N+1` plus the 1–3 rubric items that are missing.
2. **Upgraded prompt:** the prompt rewritten at the next rung, as a quote block, with
   Claude's proposed defaults filled in and marked *(proposed)*.
3. **One question batch** (AskUserQuestion) for what only Giga can decide: thresholds,
   baseline, boundary, environment. Put the proposed default first as "(Recommended)".
   Never ask what the repo or docs can answer.
4. **Run the upgraded prompt** once confirmed, then quietly loop to done (habit
   `working-style-interview-then-autonomous-loop`). The gate *is* that one interview,
   not an extra round.

**When the ask is already met by the code, say that first (2026-11-20).** Giga asked
for type filtering on an endpoint that already took `?courseType=`. Claude ran the full
gate with a 3-question batch; Giga rejected the dialog and moved to another task.
Better: one line ("it already filters: `?courseType=CHANNEL`"), then at most one
question about what's actually missing.

**When the ask is a plan or advice, the plan is the deliverable (2026-12-20).** Giga
asked for stack and hosting advice for a new site ("first and foremost … I need a solid
plan"). Claude gave the advice, then a 4-question batch asking Giga to pick a stack,
hosting, payments and a done-line. Giga answered all four with "solid plan first".
Better: write the plan file at once with the recommendation chosen and the undecided
items listed as an "Open decisions" section, then ask only what blocks the *next* step.
**Signal:** "plan", "advise me", "before we build". **Next time:** the gate's upgraded
prompt names the plan file as the output; the question batch shrinks to 0–1 items.

Skip the gate, and just say `rung N ✓` in one line, when the prompt already meets
the next rung. Skip it entirely for questions, quick follow-ups inside a running task,
or when Giga writes `skip gate`.

Track progress: `/retro` notes the rung of the session's first work prompt in the
scorecard row ("rung 1→2 after gate"). The focus in `brain/coaching.md` retires
when 3 sessions in a row open at rung 3 or higher with no gate needed.

## The opener block (hook, since 2026-12-15)

Giga asked for "a hook that rewrites my request, and work starts only after I approve
it". A Fable review scored that 4/10: about 80% of it is this gate already, and the
new part, a model rewriting inside the hook, does the practice *for* him. After five
weeks of Claude rewriting, 0 of 472 gated prompts were rung 3. A hook also can't swap
the prompt (pattern [[userpromptsubmit-block-not-rewrite]]). What was built instead:

- `coach.py` blocks **the first work prompt of a session** when it is rung 0 and at least
  150 chars. The block shows his prompt plus `___` blanks for only what's missing
  (done-line, env + baseline, boundary). It is built from a template, with no model call.
- He fills the blanks, or not: **one nudge per session, then whatever he sends runs**
  (cut from two blocks on 2026-12-16: "I do not want this hook to make my life
  miserable in rewriting the scripts over and over"). A **question is never blocked**
  (a `?`, or opens with what/why/how/explain/summarize/help me understand) and doesn't
  use up the nudge. `skip gate` always passes; a `____` separator in a paste is not a blank.
- Who does what: **the hook gives the structure, Giga gives the content** (thresholds and
  baselines only he knows), **and Claude gives the repo context** (the soft gate above).
- Measured daily in the status line: `rung typed→yours` on blocked openers, `r2+ %`,
  and `open/blk/skip`. The signal flags are `opener`, `blocked`, `skipped` and
  `self_rewrite_rung`. They never hold text.

**Signal:** Giga asks for automation of a skill he is trying to learn.
**Next time:** automate the structure and the measurement, and leave the content to him.
Cap the friction before he feels it: one nudge, an always-open way past, questions free.


**When the message is cut off (2026-12-25):** a prompt ended at "the main goal is". Claude
answered with a graded rewrite and a 4-question batch, and Giga rejected it and simply sent
the full goal. **Signal:** the prompt stops mid-sentence. **Next time:** ask one plain line
("your message cut off at …, what is the goal?") and hold the gate until the rest arrives.
