---
name: size-a-known-limit-before-accepting-it
description: "Before a plan or PR calls an edge case a 'known limit', count it in prod (aggregate only) and split by recency. A guessed-rare case was 24%; the recency split (old data) and the ticket's scope then decided, not the raw number. 2026-12-13/14."
metadata:
  type: feedback
---

**Rule:** an edge case gets a number before it gets a label. Count it with
an aggregate query, then split the count by recency and by shape (real values
vs junk). Word the limit from those numbers; let the ticket's scope decide
whether to fix it.

**Why:** 2026-12-13/14, work repo, a UI fix that only covers values in one
format. The plan said "accept the other formats as a known limit" on a guess.
Prod counts: 24% of rows were outside the format, which nearly sent Claude
into a cross-repo widening. A shape + recency query then showed most were
free text and old data (52 new in 90 days). Giga: "try not to go out of
given scope". The PR shipped as scoped, with the limit stated in numbers.

**How to apply:** for each "known limit" line: one COUNT, one recency split
(last 90 days), one shape split. A big total with a small recent number is a
wording problem, not a scope change. Propose widening as a follow-up, never
inside the ticket, unless the recent number is large too.

**Signal:** "known limit", "edge case", "rare", "accept for now" in a plan.
**Next time:** run the three counts before writing the line, and lead with
the recent number.
Related: [[sql-handed-to-a-human-to-run]], [[outward-claims-carry-their-proof]].
