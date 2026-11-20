---
name: rollback-proof-scripts-bind-every-query
description: "A throwaway proof script that wraps real services in one outer transaction and rolls back leaves no residue, but only if every query joins that transaction; a repository that ignores it blocks on the script's own row lock (hang) or reads stale data (false FAIL)."
metadata:
  type: reference
---

**In short:** to prove DB-writing service code without a running API and without
leaving data behind, call the real services inside one outer transaction and roll it
back at the end. First list which repositories actually take the ambient transaction
(CLS or similar). Bind the rest to it in the script, or keep them out of the asserts.

Evidence (2026-11-20, an ORM backend whose API couldn't boot because SSO had expired):
the script updated fixture rows in the outer transaction, then called a repository
that never reads the CLS transaction. Its UPDATE waited on the script's own row lock,
and the run hung until the 300 s timeout. `pg_stat_activity` showed it at once: one
session `idle in transaction`, one waiting on `Lock/transactionid`. A second
repository read a balance outside the transaction and saw 0, which gave a false FAIL.
With both bound to the outer transaction: 13/13 passed, 0 rows left.

**Why:** service code that works in production (each call commits on its own) can
still deadlock against itself inside a test harness that holds locks open. That's a
harness artifact, not a product bug. Mixing the two up wastes a debug loop or hides a
real failure.

**How to apply:**
- Nested `withTransaction` → savepoints on the outer transaction, so inner rollbacks
  stay testable.
- Any repository without the ambient transaction: wrap its model methods to inject
  `transaction: current`, or assert by raw SQL inside the transaction instead.
- Finish with a residue check outside the transaction (`count(*)` on the touched tables = baseline).
- Run with `timeout`; on a hang, query `pg_stat_activity` before guessing.

**Signal:** a proof script with real services + an outer rollback, or a "hung" run that holds DB rows.
**Next time:** grep the repositories under test for the transaction source before
writing fixtures, then check `pg_stat_activity` on the first hang.
