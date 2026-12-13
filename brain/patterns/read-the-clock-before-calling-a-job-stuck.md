---
name: read-the-clock-before-calling-a-job-stuck
description: "Before diagnosing an async pipeline (queue poll, transcode, webhook) as stuck or failed, compare when you looked with the pipeline's poll interval and the item's timestamps; a check made inside one poll cycle reads 'not done' and invites a false root cause."
metadata:
  type: feedback
---

**Rule:** a status of "not done yet" means nothing until more than one poll
cycle has passed since the item was created. Read the clock first.

**Why:** 2026-12-13, a media-conversion check ran about a minute after the
upload, saw `converted = false`, and a "the update failed silently" theory was
built on it (with a code read to match). The job polled every 60 s; the row
flipped to true 66 s after creation. The theory was wrong and had to be retracted.

**How to apply:** for any async state, print `created_at`, `updated_at` and
`now()` next to the flag, and know the poll interval. Diagnose only if
`now - created > interval × 2` (or the job store shows a failure). Otherwise
wait one cycle and re-read.

**Signal:** "it's still processing", a false/pending flag right after an
upload, a job queue with nothing visible.

**Next time:** the first query selects the timestamps too, and the reply says
"too early to call" when the window hasn't passed.
