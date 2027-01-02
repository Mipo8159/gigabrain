---
name: a-test-must-be-able-to-fail
description: "A regression test proves nothing until it is shown red on the old code, failing on the behaviour's own assertion (not a missing symbol), with every gate that could swallow the failure (shadow/log-only modes) switched on."
metadata:
  type: feedback
---

**Rule:** before claiming a test guards a change, run it against the old code
and read *why* it fails. The failure must be the behaviour's assertion. A
missing class, an import error or a log-only validator does not count.

**Why:** in one work session (2026-11-02) three green tests could not catch
their bug:
- A removal test "failed on the old branch" only because the removed class no
  longer existed. Restore the old behaviour and it passed. A reviewer caught it.
  Fix: inject a mock collaborator (a logger) and assert the old side effect
  never happens. Red on old code with the behaviour's own message, green on the branch.
- A request schema ran in shadow mode (it logs, doesn't reject), so tests that
  claimed "the schema accepts this field" passed even with a schema that
  rejected it. Fix: switch enforcement on in that test file, plus one guard
  test that an invalid body *is* rejected.
- A "never drop the record" hardening fix passed its own tests, then an
  adversarial value (a proxy whose every trap throws) still wiped all fields.
  The check ran outside the per-key try.

**How to apply:** for each new test, (1) revert or stash the fix and run it,
(2) quote the failure message, (3) list the gates between input and assertion
(feature flags, shadow modes, mocks that swallow) and force them on, (4) for
robustness code, add the most hostile input you can build.

**Signal:** a reviewer asks "how is this tested?", a test is called
"red-first", or a validator or flag has a log-only mode.

**Next time:** put the red run's failure line in the PR body next to the green
count.

**A green e2e on an async action proves only the ack** (2026-11-03, merged from
green-e2e-on-async-action-proves-the-ack): an "archive" case stayed green while
51 records sat half-archived, because its last `expect` was the success toast. For
archive/delete/export/import/sync, read the case's last `expect`: a toast, a "pending"
badge or a list row is acknowledgement only. Mark it "UI only" in the coverage map
(next to "covered" and "gap"), add the real outcome check (DB flag, status endpoint,
reload after the worker interval), and check whether the suite's own leftovers pile
up in the queue it never verifies.

**A "throws" test passes against a TODO stub** (2026-11-07, tutor lab scaffold): with
every function stubbed as `throw new Error('TODO')`, 24 of 25 tests were red and one
was green: `assert.throws(() => nll([[1]], [0]))` accepted the stub's own TODO error.
When a test expects an error, assert *which* error (`e => !/TODO/.test(e.message)`, or
a message or type) so a stub, a typo or a wrong branch can't satisfy it. Then
prove it: reference solution 25/25, stubs 0/25.

**Check which code the run actually loaded** (2026-11-16, work repo TS port): a
"pins pass on the old JS" run ran the NEW code, because the test loader (tsx) resolves
`./x` to `x.ts` before `x.js` when both exist (Vitest does the opposite). Only
`require.resolve` printing the `.ts` path showed it. To prove pins on old code: move
the new files aside, print the resolved path, then run. Same day, a "no .js beside .ts
in any commit" check printed nothing because macOS `sed` silently ignores `\|`, so the
clean result was vacuous. Redone with `grep -E`, and proven by feeding it a planted pair
first. Rule for any negative check ("nothing found"): show it finding a planted positive.

**Runner migrations (2026-11-16, work repo, tape → Vitest, 85 files):** equal per-file
assertion counts did NOT prove equal strength. `try { await x; expect.fail() } catch (e) { expect(e.message).toBeTruthy() }`
passes when `x` resolves: Vitest's `expect.fail` throws and the test's own catch swallows it
(tape's `t.fail` only recorded). Two converted tests could no longer fail; an independent
reviewer found them by mutating the source and running old vs new suites side by side.
Rule: in a runner migration, prove strength with mutations run on BOTH suites (a mutant the
old suite kills and the new one misses = a weakened test); write negative cases as
`await expect(x).rejects.toThrow(<exact message>)`, never fail-inside-try.

**Read the observation before teardown** (2026-11-20, work repo pins): a helper returned
`called: scope.isDone()` after `nock.cleanAll()` in `finally`; cleanAll removes pending
interceptors, so `isDone()` was true either way and both "was called" and "was not called"
asserts were vacuous. Capture every observation (mock done-flags, spy calls, captured args)
into the return value *before* the cleanup runs, and prove each with a mutation that drops
the call.

**"Blank all the stubs, expect red" proves only that *one* piece is tested** (2026-12-19,
curriculum lab runner): `make stubs` blanked every `YOU:` region at once and passed if the
tests failed with the stub marker. A reviewer showed that deleting all tests for one piece
still left `make stubs` red, because another blank threw first. Fixed: blank one region per
run, and require *each* run to fail with the marker; print one line per piece. Same rule
for any expected-failure check: one unit per run, and assert the failure's cause (the
marker), so a missing tool or syntax error can't count as "failed as expected".

**The "too weak" guard must exit the way the checker reads as failure** (2026-12-19,
curriculum T2 labs): the week checker counts any non-zero exit of `make stubs` as
"blanked pieces fail, as required". So a stubs script that detects "this piece breaks
no tests" and exits non-zero would *pass* the checker. The fix inverts it: weak tests
print `TESTS TOO WEAK` and exit 0, which the checker reports as a FAIL. Rule: when a
check expects failure, make every "the check itself is broken" outcome exit with the
code the caller treats as wrong, and read the caller to know which one that is.

**A gate the baseline already passes proves nothing** (2026-12-19, personal lab,
two cases found by an independent `reviewer`): a "recall@10 ≥ 0.95, HNSW vs exact"
gate also passed when the search under test did a sequential scan (recall 1.0),
because nothing asserted the index was used; and a "RAG recall@5 ≥ 0.8" gate was
already met by the day-1 vector baseline (0.867), so it proved nothing about the
reranker built on day 3. Fix: assert the mechanism (index-scan count goes up by
the number of queries; reranker called once per question), and gate on the
*delta* over the baseline (final MRR > hybrid MRR), not only on the absolute bar.
**Signal:** a numeric done-line ("≥ 0.8", "≥ 95%"). **Next time:** run the
baseline (or the do-nothing version) against the gate before building; if it
passes, add a delta or mechanism assertion.

**An acceptance count of "0 lost" can be vacuous** (2026-12-20, chaos lab): a
reliability lab reported "0 lost jobs" by counting failures among jobs that reached a
terminal state, so a job that vanished never entered the count and the check could not
fail. An independent reviewer caught it; the fix joined the report to the submitted
workload (every submitted id must end done or dead-lettered with a reason). Rule for
any "0 X" gate: count against the input set, not the output set, and show it red by
dropping one job.

**Teardown that re-applies state hides red-first** (2026-12-21, work repo, DB migrations):
migration tests ran `up()` again in their `after` hooks (the repo's convention), so rolling
a migration back and running the full suite stayed green (503/0): the first migration
test file restored the rows before the policy tests ran. Run alone, the policy test files
went red as expected (1 fail with one migration down, 4 with both). Rule: run red-first
on the test files that hold the claim, alone, and say so in the PR; a green full suite
after a rollback is not proof that the tests can fail.

**A race test that never overlaps proves nothing** (2026-12-21, side project): a
"two concurrent confirms → one 200, one 409" smoke check fired two backgrounded curls.
They ran one after the other, so it passed with the row lock deleted. Fix: hold the row
with `SELECT … FOR UPDATE; pg_sleep(3)` in a psql session, fire both requests, assert both
are still pending, release, then assert the outcome. Mutation run: lock removed → 500
from the CHECK constraint → test red. For concurrency claims, force the overlap; don't
hope for it.

**A speed test rewards a broken guard** (2026-12-28, side project): a new "show the
controls once the neighbouring videos are ready" rule measured 3 s instead of 9. It was
fast because the guard skipped every unstarted video: a media element with no loaded
source reports the same state as a missing file. The clue was a slow *first click*; more
buffering did not help, so the state was traced instead of tuned, and a reviewer found the
same bug on its own. Rule: when a change makes something appear sooner, also assert the
promised condition at the moment it appears (all N ready, count printed), and use the
control in every direction. A number that beats the forecast is a reason to look.

**New tests that all pass at once: put each old bug back** (2026-12-29, side project): after
ten review findings were fixed, 19 new page checks passed on the first run. Six old bugs were put back
one at a time in a copy: five were caught, one ("false alarms on small numbers") was not,
because the test data held no product that could trigger it. Copies on different ports ran
three at a time, so the whole proof took under two minutes.

**Tests that teach need wrong answers run against them** (2027-01-01): a fill-in lab had 32 green
tests, and 9 plausible wrong implementations passed all of them, one marking an incomplete order
"ready". Before handing over exercises or a spec-by-test, write 5-10 wrong versions (wrong
boundary, ignored field, first item only, empty output), run each, and add an assertion per survivor.
