---
name: side-effect-jobs-must-not-fail-after-send
description: "Queue jobs that send something irreversible (push, email, SMS) must not fail after the send succeeded, because the queue retries and the user gets duplicates. Also: enqueue only after the DB transaction commits, and swallow enqueue errors."
metadata:
  type: project
---

**In short:** a notification job runs after the commit, never fails the business action,
and nothing may throw after the send, or a retry re-sends to everyone.

The shape that works for "notify the user when X happens" with a job queue (e.g. BullMQ):
1. **Enqueue after the transaction commits**, not inside it (inside means a push for a
   rollback). Check no *outer* transaction wraps it.
2. **Enqueue failure must not fail the business action.** Wrap it, log it, move on:
   an approve shouldn't 500 because Redis blinked.
3. **One jobId per business event** (`<event>-<entityId>`) so a double click can't queue twice
   while the first is pending. The entity's own state check (e.g. "only PENDING can be
   reviewed", else 409) is the real duplicate guard.
4. **After the send, nothing may throw.** Bookkeeping that runs after a successful send
   (delivery counters, audit rows) catches its own errors. Otherwise the job fails and
   the retry re-sends to every device that already got the message.
   Per-recipient provider errors come back *inside* the batch response, so they don't trigger
   a retry. Only whole-batch failures should.
5. Counter updates on rows that another system reads by `updatedAt` need `silent: true` (or
   the equivalent), or the counter write silently changes that system's "fresh rows" filter.

**Evidence:** 2026-10-02, review-result push notifications. The background reviewer caught #4
(`Promise.all` of counter UPDATEs after `sendEach`). #5 came from a sibling batch job that
selects tokens by `updatedAt` within a month.

**Same root cause, different shape (2026-11-20):** a scheduler invoked async with a short
timeout POSTs to an app that keeps working after the client drops. A timeout marks the run
failed, the platform retries twice, and the app redoes jobs that already finished. Jobs that
set the "sent" flag after the send, with no lock, can email twice when a retry overlaps a
run still in progress. A response missing the expected count fields is "failed" too, so
every run is triggered 3×. See [[break-down-timeouts-before-raising-them]].

**Same root cause, unclear result (2026-12-25):** a paid-order callback books a courier and
an ERP order. A timeout or 5xx does not say whether the partner acted. Save an "attempted"
marker *before* each send. If the marker exists without a saved result, never resend:
leave the order pending and log it for a person. A clear refusal may be retried. The
original code booked two couriers when a customer refreshed the page.
