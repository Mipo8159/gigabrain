---
name: ab-arms-share-one-grader
description: "When an eval compares tools or skills head to head (A vs B vs both), every arm must be graded by the same rule and no arm's prompt may restate the grader's check; 2026-12-15 an uneven grader flipped a routing decision."
metadata:
  type: feedback
---

**Rule:** in an A/B/combined eval that decides which tool gets a job, grade
every arm with one rule, score errors as 0, and keep the grader's own check out
of any arm's prompt. Otherwise the result measures the grader, not the tool.

**Why:** 2026-12-15, a team plugin's skills against gigabrain's agents on
planted-defect cases. The shared judge graded one agent strictly (a VERDICT
line was also required) and the others leniently. That made "the team skill
wins" a grading artefact. With equal grading the route changed to "both
together". A background reviewer caught it, not a test. In the same run, the
combined arm's prompt asked for the exact requirement-to-ticket mapping the
judge checked, which inflated its win. Dropping errored runs from the means
would also have favoured a flaky arm.

**How to apply:**
- Use a neutral arm name or label for grading, and record extra signals (verdict lines) separately.
- Errors count as 0, budget skips are counted apart from errors, and spend says what it leaves out (judge calls).
- A case counts as won only when every run passed, so run-to-run noise can't trigger "run both".
- If an arm's prompt must carry the checked behaviour, write that next to the result as a caveat.
- `claude -p --allowedTools A B "prompt"`: the flag is variadic and swallows the prompt. Use `--allowedTools=A,B`.

**Signal:** "which skill is better", "should we compose them", an eval harness reused for a new comparison.
**Next time:** before the first paid run, print how each arm is graded and diff the arm prompts against the judge questions.
