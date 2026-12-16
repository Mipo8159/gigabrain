---
name: one-generated-value-two-mint-sites
description: "When a generated value (an id, a uuid, a default) is minted both by a DB default and by app code, the tests usually exercise only one site; drop the DB default in a test block to prove the app mint, and list every switch point of its format."
metadata:
  type: project
---

**In short:** a value minted in two places has two behaviours and two switch
points. Test each site with the other one removed, and name every file that
fixes its format.

**Why:** 2026-12-17, a work repo. A migration added a uuid column with a DB
default (and a backfill), and the app also minted the value in an ORM insert
hook. Every route test passed with the hook deleted, because the DB default
quietly filled the gap; only a test block that ran `ALTER … DROP DEFAULT`
first made the hook's absence fail (4–6 tests red). The review then found
that the uuid *version* lived in 3 places (the migration's SQL expression,
the hook, and the test regex), so a version decision applied to one site
would recreate the very mix it was meant to remove (an earlier draft had
exactly that: v1 default, v4 app).

**How to apply:**
- For each mint site, write one test where the other site is disabled
  (drop the default; or insert raw SQL without the app).
- In the PR body, list every switch point of the format in one line, so a
  later change touches all of them.
- Prefer one site if the platform allows it; keep two only for a reason
  (e.g. old code still inserting during the rollout).

**Signal:** a migration adds a column with a generated DEFAULT, and the diff
also sets that column in app code.

**Next time:** before calling the tests done, delete one mint site and see
whether anything goes red.
