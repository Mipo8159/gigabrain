---
name: in-place-value-migrations-race-deploys
description: "A migration that rescales stored values (×10, unit change) can't tell old rows from new ones; it races the deploy and is not idempotent. Prefer no migration when the data isn't on prod."
metadata:
  type: project
---

**In short:** rescaling existing values races the deploy. Skip it for young
data; otherwise guard it.

**Situation (2026-10-02):** an API field changed unit (the client sends euros,
the DB stores coins, ×10). A data migration multiplied existing rows by 10 and
cascaded to derived rows. It passed up/down/up on a throwaway Postgres; the
`reviewer` still found it unsafe:

- **Deploy-order race.** New code before the migration: new rows already in the
  new unit get multiplied again. Migration before new code: old pods keep
  writing the old unit. If the pipeline doesn't run migrations, this is real.
- **Not safe to rerun.** Derived rows still "match" their source after both are
  scaled, so a second manual run scales again. Only the migrations table
  protects you.
- **down() with integer division** rounds small values to 0 and can break a
  `> 0` check. The rollback fails exactly when you need it.
- **Range drift.** The old maximum × factor silently exceeds the new validated maximum.

**Rule:** before writing a value-rescaling migration, ask "is this data on
prod, and how old is it?" If it's days old and test-only, skip the migration
and let the old rows be wrong. If it must exist: limit it by a timestamp or
marker, check the maximum after scaling, round (don't truncate) in down(), and
run it in the same step as the cutover.

**Second case, column drops (2026-10-29):** a removal PR deleted the code
that read a column and dropped the column in the same deploy. The pipeline runs
migrations as a separate task *before* the rolling update, so for a few minutes
old tasks still issue explicit SELECTs/writes on a column that's gone. The
textbook fix is two deploys (code first, drop later). Giga accepted one deploy
per repo at a quiet hour instead. Either way, say the window out loud in the
release order and check how the pipeline orders migrations vs tasks before
promising "safe".

**Tests won't show this** (it's a rollout property), hence a background
`reviewer` pass on any data or money diff.

**Update (2026-10-30):** once Giga said a PR counts as done only after a
staging check that can come a day later, the same-deploy drop was no longer
acceptable, and the set was split: phase 1 stops reading and writing, phase 2
is stacked draft PRs (base = the phase 1 branch) that only drop, merged after
phase 1 is on prod. The same rule applies to GraphQL: removing a field makes
older cached frontend bundles fail the whole query, so keep it as an
`@deprecated` stub returning a constant until the drop PR.

**Third case: the pipeline never migrates** (2026-10-30, merged from
schema-first-when-pipeline-never-migrates). Even an additive column with a default
breaks the *new* code, because the ORM model selects every mapped column, so every
SELECT on that table fails until the migration runs. For any migration in the diff,
check whether CI/CD runs it. If not, ship in two steps (migrate the env, then push),
and make the deploy order the first line of the handover: the migration, the env,
who runs it (an env write is ask-first), and any post-deploy data step.
Second hit, same repo (2026-11-13/14): a nullable FK column on a lookup table that the main feed queries include.
The entry existed, but the first handover still buried the order; the background reviewer raised it as the only
blocker. The next day the dev server, pointed at a remote unmigrated DB, 500'd on exactly those reads (see
[[check-dev-server-datasource-before-writes]]).

**Fourth case: an additive column is not response-neutral** (2026-12-17, a work
repo). A "schema-only" PR added a column, but several read paths returned whole
ORM rows, so the new field showed up on 5+ responses with no code change (8 route
tests passed on the old code). The same rows fed an update path that merged the
fetched row into a strictly validated model, so once GET returned the field,
every PUT would have failed 422 until the merge dropped it. Before calling a
migration PR "schema-only", grep for read paths that return or re-save whole
rows, and say in the PR body which responses change.
Third hit (2026-11-20, a new NOT NULL column on the users entity): the background reviewer flagged that
every users query, login included, fails until the env is migrated. This time the handover led with the
order (migrate → grant → push), so the entry is working; keep it as the first line.
