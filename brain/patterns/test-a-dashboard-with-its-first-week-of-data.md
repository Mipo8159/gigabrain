---
name: test-a-dashboard-with-its-first-week-of-data
description: "Example data with a full history hides the errors people see first: averages divided by days without data, today counted as a full day, alarms on tiny numbers. Test with one source long and another only two days old."
metadata:
  type: reference
---

**Rule:** a statistics page needs a second test data set that looks like its first week:
one source with a year of history, another with two full days and a barely started today.

**Why:** 2026-12-29, a shop statistics page. All 61 page checks passed on smooth example
data. An independent reviewer then proved these, all visible from the first day:
- an average a day at about half its real value, because the unfinished today counted as a full day;
- two lines on one chart divided differently: one by all days, the other by days with data;
- totals for 2 days next to totals for 30 days, with no word about it;
- "seen, not bought" alarms where fewer than one sale could be expected;
- a refresh that failed left new headings over old numbers, or a dimmed page with no message.

**How to apply:** averages use only days that have data and leave today out; write "since
<date>" on every number that covers less than the chosen period; flag a product only when
at least about 3 sales were expected; after a failed load put the heading back to what the
numbers show. Call the refresh function by hand with unchanged, new and failing data.

**Signal:** a new dashboard, a new counter added to an old one, "per day" anywhere.
**Next time:** build the first-week data set together with the pretty example one.
See [[a-test-must-be-able-to-fail]].
