---
name: own-tooling-fails-silently
description: "Giga's own small tools (hooks, checkers, stdlib CLIs, localhost servers, exporters) fail silently more than they crash: in 6 reviews between 2026-10-03 and 10-17 the real findings were unchecked exit codes, missing timeouts, fail-open paths, partial-run state and over-counting. Self-check those before handover, and review them even under 100 lines."
metadata:
  type: feedback
---

**In short:** when writing a small tool for Giga, assume its worst bug is
the one that prints nothing. Before handover, check this list yourself. Send
the tool to `reviewer` even when the diff is under the ~100-line threshold.

**Why:** these are library-ledger rows `silent-failures` (1.0), `python`
(0.8), `tests` (0.7) and `security` (0.9). They were promoted by /curate on
2026-10-17. Every real finding below came from the reviewer, and no test had
caught any of them:
- 2026-10-03: kit/guard hooks had fail-open paths and swallowed errors.
- 2026-10-05: a cron exporter advanced its cursor on a partial run (silent data loss).
- 2026-10-12: the exam checker didn't check `diff`'s exit code, so exit 2 passed.
- 2026-10-15: a localhost server lost a finished exam result on idle shutdown,
  and one malformed log row broke every page.
- 2026-10-17: usage-report over-counted tokens 2–3x, and bin/proof had no
  subprocess timeout or stdin and crashed on binary output.
- 2026-10-18: a generated `apply-blocked.py` ignored an unknown `--help` and
  applied every step for real, including `~/.claude/settings.json` (restored
  from backups). The same night a workflow agent reported a REPORT.md it had
  never written to disk. 2026-10-19: the finalize script's `git add -A` committed
  the apply script's `*.bak-*` backups (now gitignored).

- 2026-11-19: a model-run eval reported 12/12 "fail" across both arms; every
  run's check log said `node: command not found` (node came from a version
  manager that headless runs don't load). ~$4 bought nothing. Same day, a hook
  was "dry-run" with a guessed env var it never read, so 3 test rows landed in
  the real signal log (found and removed).

**How to apply** (self-check before handover):
- Before reading any eval verdict, open one run's check log. If an arm fails
  identically on every run, or a baseline that passed before now fails, suspect
  setup (PATH, auth, missing tool) and stop there instead of paying for more runs.
- Never guess a dry-run flag on a stateful tool. Read how it picks its state
  paths, or copy it into a temp root with its own state dirs and run it there.
- Check every subprocess's exit code, give it a timeout and `stdin`, and
  decode its output with `errors="replace"`.
- On error, a hook or guard fails *closed* or says so loudly. It never passes quietly.
- State (cursor, ledger, result file) moves only after a complete run. Writes
  are atomic (temp file + rename) and appends are locked.
- One bad input row is skipped and counted. It doesn't break the whole run.
- Counts are deduped by their real key (see [[reading-claude-transcripts]]).
- A script that changes files refuses unknown flags (argparse) and treats
  `--help` as read-only; for Giga-run apply scripts, prefer dry-run by default.
- A script that writes backups inside a repo gitignores them first.
- Before reporting a file as written (yours or a subagent's), `ls` it.
- Capture a CLI's error by its code, not its first line: AWS CLI errors start with a blank
  line, so `2>&1 | head -1` turned every failed call into an empty "result" (2026-11-17,
  40/40 blank decisions). Print the first error once.
- One planted fault per dimension the check claims: a policy check that matched resources
  passed a fault that removed an *action* (2026-11-17); adding an action check caught it.
- Tests cover the failure paths, proven by a mutation run (break the code and
  watch the test fail).

**2026-11-16 (a migration gate):** a "lockfile backed by package.json" row could never PASS
(zsh match bug) and nobody noticed for weeks; two rows silently skipped `test/` once tests
became TypeScript; a replay borrowed current deps. All found only by planting faults and by
reading a green row that should have been impossible. Re-run the planted-fault self-test
after every gate edit.

**2026-11-19 (a precedent check):** the planted-fault self-test ran on a baseline that was
already red, so every fault looked "caught". Check that the baseline passes each row
before planting faults, and judge each fault by its own row. Run a new checker on the
commit that drew the misses it exists for: the first version passed them.

**2026-11-20 (a lockfile diff script):** a per-importer diff of a pnpm 12 lockfile printed
"0 importers changed, 0 packages removed" next to a 4,329-line deletion: the file holds two
YAML documents and the script parsed the first (a 15-package side document). Rule: before
trusting a checker's "nothing changed", hold it against a cheap independent count (diffstat,
`wc -l`, a package count); a summary that contradicts it is a bug in the checker. After the
fix, re-run it on the earlier claims it made (here the previous step's: still true).

**2026-12-20 (a week checker, second PATH miss):** a curriculum checker reported 8/8 weeks
FAIL on the lesson check, including lessons that had passed before. Cause: it called a node
script from a subprocess, and node came from a version manager the subprocess never loaded.
It was missed at build time because the smoke test ran with `--skip-lesson`, skipping the very
step that broke. Rules: a checker that shells out sets PATH for its tools itself; smoke-test
it with **every** check on, against one known-good item, before parallel sessions rely on it;
a check that fails identically on every item is a checker bug until proven otherwise.

**Signal:** "write a hook / script / checker / small server" in gigabrain or a lab.

Related: [[test-guards-against-innocent-lookalikes]], [[incremental-export-cursor-only-advances-on-complete-runs]],
[[localhost-server-for-browser-pages]], [[shared-kit-and-checker-before-fan-out]].
- A probe that reports absence ("not found (expected)") must tell absent from
  "the call failed": preflight the tool once (an identity call) and abort, and
  match the not-found error text. 2026-11-17: a broken CLI install made a
  read-only check print reassuring "not found" lines for every resource.
- Skip lists and allow lists key on stable attributes (subject, path), never a
  commit hash: a history rewrite (author-email fix) changed the hash and a
  replay gate turned red on the commit it was meant to skip.

**2026-12-31 (a health check that could not see errors):** a deploy-watch script counted 5xx by
an old telemetry field name. The service had since upgraded its telemetry library, which renamed
the status-code field, so the check read 0.00% whatever happened. Its self-test passed, because
it only forced the latency alert. The clue was a value too clean to be true: 0 errors of *any*
kind in 109k requests. Rules: before a watch, count how many rows carry the field you filter on
(coverage near 100%, else "blind", not "healthy"); the self-test needs one planted fault per
alert type; after a telemetry upgrade, re-check every script that reads its field names.
