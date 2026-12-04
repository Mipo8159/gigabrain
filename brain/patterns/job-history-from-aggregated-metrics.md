---
name: job-history-from-aggregated-metrics
description: "\"Did this scheduled job ever work, and when did it break?\" Per-event APM data and logs expire in days to weeks; aggregated metric timeslices keep ~13 months. Query those by week, then hour, and count child segments (DB writes, mail inserts) as proof of side effects."
metadata:
  type: feedback
---

**In short:** for a job's history, query the APM's aggregated metrics (by week,
then by hour around the step), not events or logs. Count the job's child
segments to prove what it actually did, and read a sudden step on a flat input
rate as an event, not growth.

**Why:** 2026-12-03/04, a scheduled email job that had failed for 5 weeks.
Transaction events reached back 8 days and logs 30, so "did it ever work?"
looked unanswerable. The metric timeslices went back to the agent's start
(3 months). They showed 1–2 s runs, then a jump from 0.5 s to 112 s within one
hour. That overturned the old "table grew past a threshold" story: the insert
rate stayed flat. Counting DB-write and mail-insert segments inside the job's
own scope then showed that it had marked about 2,000 rows a week but queued only
0–7 emails a week, which changed the ask from "fix it" to "is it still used?".

**How to apply:**
1. Find the job's metric name (facet by metric name LIKE the route). Then pull
   count, sum/count and max per week over the full retention.
2. Narrow the step by hour. Compare the job's input rate (insert segment count)
   across the step: flat input plus a sudden step means an event or plan flip,
   not growth.
3. Prove the side effects by counting child segments in the job's own scope
   (writes, outbound calls), before and after.
4. "Every run" claims need min + count, or per-event status codes over the
   window events still cover. Averages hide the exceptions.
5. Check staging with the same query: same code healthy there = data or env.

**Signal:** "was it working before / when did it start / is it still used?" about a cron or worker job.
**Next time:** weekly metric query first; events and logs only for the recent window.

Related: [[outward-claims-carry-their-proof]], [[line-up-incident-times-with-deploy-history]].
