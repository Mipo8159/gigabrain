---
name: e2e-check-the-tenant-switch-first
description: "Before triggering an end-to-end path on a shared test environment (a cron job, a mention, a webhook), find the per-tenant/per-project setting that gates it and read its value; defaults are often off and the trigger then silently does nothing."
metadata:
  type: feedback
---

**In short:** an e2e trigger that "did nothing" is usually a gate, not a bug. Read
the code path from trigger to effect, list every early-return condition (feature
setting, tenant flag, role), and check each one's live value *before* asking Giga
to fire the trigger.

**Why:** 2026-12-23, a security fix to an internal list endpoint. The real consumer
was a scheduled job that scans new comments for a mention. Giga posted the test
comment; 15 minutes later there were 0 calls. The job skipped the project because a
per-project setting defaulted to "disabled", and the only UI for it was an old
admin-only page that redirected back to the new app. One wasted round (comment, wait,
query, explain) plus a detour through the UI; a DB read of the setting first would
have caught it.

**How to apply:** trace trigger → effect in code; for each skip/return condition,
query its stored value (read-only). If one is off, say how to turn it on (UI path or a
one-row write Giga runs) and whether to leave it on for future tests. Only then fire
the trigger and name the expected signal (e.g. "1 call within 5 min, status 200").

**Signal:** "can we run that path / test it end to end right now?" on a shared env.

**Next time:** list the gates and their live values in the same message that asks
Giga to fire the trigger.
