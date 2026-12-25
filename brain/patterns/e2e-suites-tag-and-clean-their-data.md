---
name: e2e-suites-tag-and-clean-their-data
description: "An e2e or smoke suite that writes to a shared or local database must tag every row it creates and delete it at the end; otherwise rows pile up and later cannot be told apart from real ones."
metadata:
  type: project
---

**In short:** every row a test creates carries one recognisable marker, and the suite
removes its rows on exit, also when it fails.

**Why:** 2026-12-25, a smoke suite had "cleaned up" by cancelling its orders. Four days of
runs left 208 of them in the local shop's admin. They could be removed safely only because the
suite used fixed customer names. Four more, from hand-driven browser tests, had no marker and
needed a question to the owner.

**How to apply:** one marker for the whole suite (name prefix or note field); a `trap ... EXIT`
that deletes by marker; the same marker for hand-driven browser tests. To clean up an old
pile: back up, list what matches *and what does not*, delete only the matches, ask about the rest.

**Signal:** a suite that ends with "cancelled" or "deactivated" rows; a request to "remove the test data".
**Next time:** add the marker and the cleanup trap when writing the first test that saves something.
