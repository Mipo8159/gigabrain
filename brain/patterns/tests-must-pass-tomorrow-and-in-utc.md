---
name: tests-must-pass-tomorrow-and-in-utc
description: "Tests and recorded fixtures for time-windowed code go red on another day or in another time zone; run the suite in 3 zones and with the clock moved forward before calling it green."
metadata:
  type: feedback
---

**Rule:** code with a rolling window, a schedule or "today" is green only after the suite passes in several time
zones **and** with the clock moved forward. A same-day run on the dev machine proves neither.

**Why:** two hits in one exporter within two days. 2026-11-19: tests with hard-coded local times passed on the
laptop and failed in CI, which runs in UTC. 2026-11-20: a recorded format sample held a date from the real clock;
the background reviewer saw it would go red the next day.

**How to apply:** inject the clock and write test times relative to it. Then run
`for z in UTC America/New_York Asia/Tbilisi; do TZ=$z npm test; done`, and the contract test with the clock
at +1 day and about +1 year.
**Signal:** a fixture or assertion containing a literal date near today; "last N days" in the code.
**Next time:** put both runs in the done-line of any windowed or scheduled feature.

Related: [[a-test-must-be-able-to-fail]], [[incremental-export-cursor-only-advances-on-complete-runs]]
