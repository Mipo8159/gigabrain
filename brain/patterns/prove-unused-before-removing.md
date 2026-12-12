---
name: prove-unused-before-removing
description: "Before deleting an endpoint/function as unused: count calls over a window longer than log retention (metrics store, not logs), query each name directly with a known-busy control, and explain spikes before calling them traffic."
metadata:
  type: feedback
---

**In short:** "unused" is a claim about a time window, so prove it with a source that
actually covers that window. Count from the metrics store (e.g. CloudWatch keeps Lambda
`Invocations` ~15 months), not from logs. Query every name directly, old and new,
and add one function you know is busy as a control. Look at the shape of any calls
before counting them as traffic.

**Why:** 2026-12-11/12, a reviewer asked to delete Lambdas that looked unused before a
stack move. Three traps came up in one session:
- The log platform kept all logs for only ~30 days, and Lambda metrics weren't exported
  to it. Giga asked for 3 months; only the cloud provider's own metrics had them.
- The first metrics script started with `list-metrics`, which returns only metrics
  with data in the **last 2 weeks**. A function called 6 weeks ago would have
  vanished from the list and been read as "never called". The fix was a second script
  that queried each name directly (from saved stack exports), with a busy function
  as the control. The control returned its known 722 calls, which proved a 0 was real.
- One "used" function's 1,100 calls were a single 8-hour curl burst from one address,
  every call erroring. That was a scan, not a caller. Bucketing the 90 days into
  30-day blocks showed 0 / 0 / burst.

**How to apply:**
- Pick the window first (Giga's default: 90 days), then a store that retains it.
- Query old and new names separately; renamed or replaced functions keep separate metrics.
- One known-busy control in the same query. If it shows 0 too, the query is wrong.
- Break counts into blocks or days; a one-day spike needs an explanation before it counts.
- A "never called" result also needs the reverse check: no code calls it (all repos),
  and the replacement path exists (who does that job now?).
- Removing it then goes red-first: a test that fails if the removed function/route comes
  back, and the expected changeset rendered offline before anyone deploys.

**Signal:** "is X still used?", "remove the unused ones", a reviewer asking to delete
instead of migrate, or a usage number from logs alone.
**Next time:** name the window and the store in the first query, with a control row.
Related: [[removal-inventory-is-one-sweep-not-a-drip]], [[legacy-deploy-tool-transforms-config]].
