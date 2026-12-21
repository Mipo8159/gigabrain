---
name: new-writer-turns-check-then-write-into-a-race
description: "When a feature adds a second writer to a value (background job, order flow, parallel requests), every existing check-then-write on that value — absolute-value forms, count-then-insert caps, check-before-await throttles — becomes a race. Audit them in the same change."
metadata:
  type: feedback
---

**Rule:** when a change adds a new writer to a value, list every *other* place that
reads then writes that value, and make each one atomic in the same change: a row lock,
an advisory lock, a compare-and-set (`expected` value → 409), or reserve-before-await.

**Why:** in a shop feature (2026-12-21, side project) phone orders started moving
product stock. A reviewer then found three races, none in the new code's own lock path,
which was correct:
- The admin product form saved stock as an absolute value. An order confirmed in
  another tab meanwhile was silently undone, so the item was oversold. Fix: send stock
  only when it was edited, together with the value it was loaded from; the API returns
  409 if the row moved.
- A per-IP limiter ran `check()` before an `await` and `record()` after it, so 20
  parallel requests all passed a limit of 5. Fix: reserve the slot inside the check and
  release it on failure.
- A "max 3 open per phone" cap counted, then inserted, under READ COMMITTED. Fix: a
  `pg_advisory_xact_lock` on the key as the first statement.

**How to apply:** grep for the column or field the new writer touches. For each write
path ask: "if the new writer runs between my read and my write, what is lost?" Plain
`update(id, dto)` from a form is the usual suspect.

**Signal:** "stock / balance / quota / counter is now also changed by X"; a limiter or
cap check followed by an `await`.

**Next time:** put "existing writers of <field> audited" in the done-line, and give each
one a concurrent test that can fail ([[a-test-must-be-able-to-fail]]).
