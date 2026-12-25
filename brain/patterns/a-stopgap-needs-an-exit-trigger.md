---
name: a-stopgap-needs-an-exit-trigger
description: "When a manual or interim path is chosen because the real one costs more, write down its running cost, the event that ends it, and which parts survive, on the day it is chosen. A warning without a trigger gets built on for weeks."
metadata:
  type: feedback
---

**Rule:** "good enough for now" is a decision with an end date. The day it is chosen, write three lines
into the plan: what it costs to run (whose minutes, how often), the **exit trigger** (an observable event
or a date), and which parts the real solution will reuse.

**Why:** 2026-10-04 → 11-20, client project: the paid API tier was refused, so files were imported by hand.
Claude said on day one that the workaround would cost more than the tier "within months" and advised showing
the client the daily manual work. Nobody wrote a trigger. About six weeks went into polishing the hand-run
half (click-to-run client, Excel copies, checkpoints, freeze fixes) before Giga dropped it for the reasons
named at the start: manual work, and a fragile client PC. The extract and ledger half was kept, because it
sat behind a port and only the output changed.

**How to apply:**
- Put the seam where the stopgap ends: everything before it is built to last, everything after it stays cheap.
- Good triggers: "the client skips an import twice", "a third support round on the client's PC", "week 3".
- At each new feature request for the stopgap half, check the trigger first and say it out loud: "this is
  round N on the part we plan to throw away; still worth it?"

**Signal:** "for now", "at first", "until they upgrade", "manually is acceptable".
**Next time:** ask for the exit trigger in the same question batch that picks the stopgap.

Related: [[giga-wants-argued-recommendations]], [[size-a-known-limit-before-accepting-it]], [[double-click-client-for-every-os]]
