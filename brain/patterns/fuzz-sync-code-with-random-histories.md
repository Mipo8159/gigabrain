---
name: fuzz-sync-code-with-random-histories
description: "Code that merges or syncs data from several devices or tabs gets a seeded random simulation of interleavings (virtual time, slow/lost replies, typing mid-save), kept as a permanent test. Hand-written cases passed while 1 history in 4 lost text."
metadata:
  type: feedback
---

**In short:** for save, sync or merge code, write a small simulator that replays
thousands of random histories with a fixed seed, and state which end states you
accept. Keep it as a test, and prove the fix by running it against the old code.

**Why:** 2027-01-01, a course's progress store (last-writer-wins database,
two devices, offline queue). 13 hand-written unit tests and 14 browser tests
passed, and two review rounds had each fixed three loss cases. A reviewer then
wrote a seeded simulator (2–3 devices, an extra tab, slow, failed and lost
replies, late snapshots, tabs closing, virtual time, about 1,000 histories a
second): 691 of 3,000 histories lost typed text. Patching each case cut it to
32; the real fix was structural: one writer at a time through the database's
short lease, then a fresh read, then the write. Result 0 of 8,000. The same
store was then checked on the real database with a throwaway page, which
showed the lease and the fresh read really exist there (the simulator had
only assumed them).

**How to apply:**
- Write the accepted end states first (every typed piece present, every tick
  kept, counters may drift after a lost reply), then the simulator.
- Fixed seeds, printable traces for one seed, under a minute per run.
- Run it against the old code too: the new test must fail there.
- Prefer the store's own single-writer or compare-and-set primitive over
  merging around races; read its docs for one before patching.
- Check the primitive on the real service with a throwaway, private page or
  script before relying on it; tell Giga it exists and can be deleted.

**Signal:** "two devices", "offline", "sync", "merge", "last writer wins", a
store with no transactions.
**Next time:** simulator first, fixes second.

Related: [[outward-claims-carry-their-proof]].
