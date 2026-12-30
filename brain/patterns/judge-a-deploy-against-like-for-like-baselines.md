---
name: judge-a-deploy-against-like-for-like-baselines
description: "Before calling a post-deploy metric a regression, compare like with like: the same workload slot on several earlier days, route/query-matched, against services that did not change; then prove the cause with a local dose-response benchmark and a CPU profile."
metadata:
  type: feedback
---

**In short:** a plain "before vs after the deploy" average lies when the
traffic mix changed (weekday before, weekend after; one nightly batch
dominating the quiet window). Compare like with like, use a control group,
and only then name a cause. Prove the cause by changing just that input.

**Why:** 2026-11-08, work repo, six services after a shared telemetry-library
bump on staging. The naive split flagged SQL +40–60%, outbound p95 ×3–4,
server p50 ×2, client 404s ×2. All four were artefacts:
- SQL: weekend traffic was almost only a nightly batch. In 6-hour bins and on
  the same nightly job across 8 nights, values sat inside the earlier range.
- Outbound p95: the "calls" were the telemetry exporter's own uploads to a
  shared collector (metric count ≈ 26k, real spans ≈ 22). An unchanged
  service on the old version slowed the same way.
- 404s: a poller, flat all week; last week's weekend was just quieter.
- A theory (query comments breaking statement caches) died on one count query:
  0 such comments, same instrumentation version both sides.
The one real effect (+0.8 ms p50 on a 2 ms auth service, both nights) was
proven locally: same app and dependency trees, logs per request 0/6/12/17.
0 logs = identical; cost grew per log line (~34 µs). A CPU profile named the
function. A prototype fix was checked by the package's tests plus a 600k-input
fuzz that compared old and new output (0 diffs), then re-benchmarked
(recovered half, so the rest is the feature itself).

**How to apply:**
1. Baselines: the same weekday and hour window on 2–3 earlier weeks. Raw
   events expire first (spans ~8 days), so use the derived metrics for
   older windows ([[measure-a-tracing-fix-with-a-span-baseline]]).
2. Before you name a cause, every flag gets a **control**: services that did
   not change, on the same database or load balancer. If they moved too, it's
   the environment.
3. Match the work: per route, per query type, the same scheduled job on each
   night. A recurring batch is the cleanest A/B you will get.
4. Check what a thing actually is before you reason about it: exporter
   traffic vs user calls, EC2 host vs task (use the container id), an old v1
   container that shares a name.
5. List what else the deploy changed (a branch rebased on main brings other
   commits). Check what prod already runs, so you know the real delta for
   prod.
6. Cause: a local benchmark that varies only the suspected input
   (dose-response), then a CPU profile. Verify a performance fix for
   equivalence (tests + old/new fuzz) before measuring the gain.
7. Compute epoch cut-offs, don't type them (one was a year off and put every
   span in "after").

**Load-day example (2026-11-09):** one route doubled (p50 17→32 ms) on a weekday when staging traffic was 3–20× the week before. Every child span under it (DB selects, outbound GETs, TCP connects) was +20–45%, and an unchanged service on the old version was +37% the same day: environment, not the change. Facet the child spans before blaming the parent.

**Repeat (2026-11-12):** a rerunnable impact script used only "1 week ago" as its baseline, and its one FAIL (log volume −40%) came from that week being high: 2 and 3 weeks back matched the "after" window. The epoch cut-off was typed in local time again and landed a year off. Build the 2–3-week comparison into the script, not the follow-up, and compute epochs with `TZ=UTC date`.

**Repeat (2026-12-02):** two closing checks after an in-place stack takeover.
(1) I told Giga to wait 24 h for a "daily job" before closing the ticket; the
template showed that rule `State: DISABLED`, so the wait guarded nothing. Read a
soak gate's schedule and state in the deployed config before asking anyone to
wait on it. (2) A function's error lines after the deploy were judged without
reading rows: aggregate counts per message bucket (401, 403, 404, network, code
errors, failed invocations) on the same log group before and after. Same 2 lines
per call, all auth-failure class, on both sides = pre-existing, not a regression.

**Repeat (2026-12-02, later):** closing check on Lambda log aggregates after a
runtime upgrade (Node 24). (1) A "failed invocations" filter (`Runtime.%Error%`)
showed 4 vs 0. It was matching a stack-frame name the new runtime prints inside
already-caught, logged errors. The old runtime printed a different frame, so the
same errors never matched before. Facet the matched token before calling a hit a
failure, and count the runtime's own failure lines (`Invoke Error`, `errorType`,
timeouts). (2) The p95 I reported included cold starts. That hid a 2× warm-path
slowdown on a second small GET, which I found a turn after saying "healthy".
Report warm p95 (exclude `Init Duration` lines) next to the cold-inclusive figure.
(3) 2-hour p95 windows with n≈20 paged on normal variance. Watches use a
cumulative since-deploy window against the same span last week.

2026-12-07, same trap in a log count: a regex `/401/` found 5–45 "auth errors" per check after a
switch; every one was digits inside a request ID or URL. Count status with an anchored
pattern (`status\D{0,6}401\b|Unauthorized`) and print the context of a few hits, redacted,
before reporting. Also: epoch start times from `datetime(...).timestamp()` use the local
zone; use `calendar.timegm` for UTC.

**Repeat (2026-12-08):** soak sign-off of a Lambda service on a new runtime. ERROR
lines per function equalled its cold-start count exactly: a runtime deprecation warning
printed once per cold start. Prove it without reading rows: count the lines against
`Init Duration` and facet the warning code alone (`aparse` the `DEP0…` token). A failed
worker run during the soak came from the other environment (its run title named it):
read a failed run's environment before counting it against prod.
2026-12-08: "0 timeouts" was reported for a whole day while 863 executions hit the limit. Newer
Lambda runtimes don't log `Task timed out`; the only mark is `Status: timeout` on the REPORT
line. Count timeouts from REPORT (`Status: timeout`, or `@duration >= limit`), and sanity-check
any zero against the duration max/p99 before reporting it.

**Signal:** "check the metrics after the deploy", a % change on a quiet
staging, a shared library bump, "is it stable / ready for prod".
**Next time:** set the baseline windows, controls and pass bands before the
first query, and write them in the reply.

Related: [[line-up-incident-times-with-deploy-history]], [[outward-claims-carry-their-proof]]

**Repeat (2026-12-14, low-traffic service, timed watch):** (1) The first watch script
alerted on `Runtime.%` lines. A 14-day baseline showed every such line on the public
function was an expected 401 from probe curls, so it would have fired on our own smoke
test. Stopped it, excluded 401, re-armed. Baseline each alert filter's matches before
arming it, not only the metric. (2) After 4 h, n = 1 real request (our own test). Compared
it with the same clock window last week (3) and the weekday mix (2–23 a day), then
reported "healthy, can't tell yet" instead of "confirmed". Gave the follow-up ticket a
not-before date, so a full weekday of real traffic passes first.

**Frontend deploy (2026-12-15):** a static web app deployed to prod, and the health tool only knew backend services. Real-user browser data answered it instead: page views, page-load p95/p50, JS errors and XHR 5xx per browser app id, 30 min before vs after vs the same slot last week. The p95 went 3.2 → 8.1 s. A 10-min timeseries put it all in the deploy-minute bucket (13.6 s, new bundle fetched uncached), back to 2.4–4.8 s after. p50 stayed flat, and an undeployed browser app had p95 10 s in the same window. With ~30 page views per bucket, one slow page sets the p95. So for a frontend: timeseries the p95, read p50 beside it, add an undeployed app as control, and match JS error classes against the day before. Low traffic proves "nothing broke loudly", not "the feature works". Say so, and point at the staging or click-through proof instead.

**Repeat (2026-12-21):** a teammate reported "function X fails every day with 401 since the move". Two aggregate counts settled it in minutes: the old stack's twin function logged the same 401 pattern before the move, and the gateway logs showed every caller was external with no token: the gateway's own live test (which expects 401 from every service root) plus internet scanners. The "failure" was the auth check working, counted as an error only because the handler rethrows. Before acting on someone else's "since the change", check the pre-change twin and facet the callers (source, user agent family, token present).

**2026-12-31 (a window that hid the spike):** a deploy with no service-code change. The watch's
5-minute windows showed p99 at 41-45 ms during the container swap (normal: 8-15 ms). One-minute
buckets showed a single minute at about 3.3 s. The previous deploy of the same service, a week
earlier, had the same one-minute spike, so it belongs to the rollout and not to the change.
Rules: read the rollout itself in 1-minute buckets, facet by container to separate old from new,
and take the **previous deploy of the same service** as the baseline for the swap minutes (last
week's same clock time only covers the minutes after it). A spike that repeats on every deploy is
its own finding: report it separately from the verdict on the change.
