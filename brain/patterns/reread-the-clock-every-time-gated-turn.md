---
name: reread-the-clock-every-time-gated-turn
description: "A clock reading is stale by the next turn: before saying 'not yet / already ran / in N hours', run date -u in that turn. 2026-12-09: a 'can't check until 04:05' answer reused a reading from hours earlier; the run had already happened."
metadata:
  type: feedback
---

**In short:** any answer that depends on "now" (a scheduled run has or hasn't
fired, how long until a window, whether a soak is over) gets a fresh `date -u`
in the same turn. A reading from an earlier turn is not "now".

**Why:** 2026-12-09, a nightly job check: the first turn read the clock
(before the run) and said "can't check until 04:05". The next prompt arrived
hours later; Claude repeated the "not yet" framing and built a question batch
on it. A `date -u` printed by a later query showed 08:16Z, so the run had long
happened. Sessions idle for hours between prompts; the transcript gives no
hint of the gap.

**How to apply:** put `date -u` in the first command of any turn whose answer
is time-gated, and state the time in the answer in both UTC and Giga's local
time. Pair it with the tool-reported timezone (CloudWatch prints local offsets).

**Signal:** words like "after", "tonight", "tomorrow", "until", "already ran",
or a cron schedule in the question.
**Next time:** `date -u; date` before the first sentence about timing.

Related: [[outward-claims-carry-their-proof]], [[job-history-from-aggregated-metrics]].
