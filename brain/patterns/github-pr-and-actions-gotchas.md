---
name: github-pr-and-actions-gotchas
description: "GitHub PR and Actions gotchas: a deleted bot comment can't be restored (re-run its workflow); 'had a problem deploying' rows are deletable deployment records; 'deleted a comment' events are permanent; in a monorepo, approve staging deploys from the PR's own file list, not the queued deploys; a run waiting on an approval only offers Cancel."
metadata:
  type: reference
---

**In short:** what can and can't be cleaned up on a GitHub PR page, checked
through the API on 2026-10-23.

| PR clutter | Fixable? | How |
|---|---|---|
| A deleted bot comment (e.g. an AI review) | Not restorable (no API or UI undelete) | Re-run that bot's latest workflow run on the head SHA: `gh run rerun <id>`. It posts a fresh comment, though the wording may differ. |
| "had a problem deploying … Error" rows | Yes | They are deployment records, often from deploy runs cancelled by the next push (run conclusion `cancelled`). `gh api -X DELETE repos/<o>/<r>/deployments/<id>` removes the row. It only works on non-active deployments. Keep the one that succeeded. |
| "X deleted a comment from Y" | No | It's an audit event. Neither the API nor admins can remove it. The only way out is a new PR, which loses the history, so leave it. |

**Why:** a user asked to "undo" a deleted bot comment and clear the error
rows. The comment couldn't come back, and the leftover audit line couldn't be
removed. Saying so up front saves rounds spent looking for an undelete.

**How to apply:** list first, change second:
`gh api 'repos/<o>/<r>/deployments?ref=<branch>'` with each deployment's
statuses, plus `gh run list --branch <branch>`. Show the delete/keep table,
then get one confirmation. Auto mode may still block these writes after the
user says yes. If it does, hand over `! <cmd>` lines (see
[[claude-permissions-are-wide-open]]).

**Signal:** a PR screenshot full of red "Error" deploy rows, or "I deleted the
bot's comment by accident".
**Next time:** answer which items are fixable and which aren't in the first
reply, then do the fixable ones after one confirmation.

## Monorepo PRs queue deploys they don't need (2026-11-02, merged from monorepo-pr-deploys-follow-ci-not-the-diff)

**Rule:** for "which waiting deploy should go to staging?", answer from the PR's own
file list (`gh pr view N --json files`, grouped by app dir), not from the queued
deploys. A deploy of an untouched app tests nothing and overwrites a teammate's PR on
shared staging. CI's affected-project detection fans out to every project when its
diff (event base SHA → merge commit) contains root files (workflows, workspace
config), often because the base is stale. Read the detect job's log
(`gh api --allow-escape-sequences repos/O/R/actions/jobs/<id>/logs`, strip ANSI) for
"Changed files" / "Affected projects", name why the extra one appeared (a guess unless
proven), and say a rebase or new push re-runs detection. Approving stays the human's click.

**No "Re-run" button (2026-11-04):** a run with any job waiting on an environment
approval counts as in progress, so GitHub shows only "Cancel workflow". Path: Cancel
workflow → open the job → Re-run jobs ▾ → Re-run this job. A reusable deploy job that
comes back *skipped* with every upstream green: trigger it via `workflow_dispatch`
on the branch instead of burning rounds.

**What's live on a monorepo env (2026-11-09):** every app deploys into the same
environment, so the newest deployment record there is usually *another* app's. For
"is my build still live?", list the env's deployments created after yours, open each
one's run (`statuses[].log_url`) and check its job names (`deploy-staging (<app>)`):
only a later success of *your* app's job replaces you. Approved-later records can sort
below yours by `created_at`, so page past the first screen.

**Syncing a PR resets its "deployed" badge (2026-11-09):** GitHub ties "This branch was
successfully deployed" to the head commit. Merging main into a PR that reviewers already saw
deployed + tested creates a new head with a *waiting* deploy, so the PR looks untested even
though staging still runs the tested build. Before syncing a staging-verified PR, say so and
offer: skip it, or sync then redeploy that one commit. `gh pr checks --watch` never exits
while a gated deploy check waits; poll and ignore `deploy-staging` instead.

**Signal:** two or more "Deploy / <app> (staging) … Waiting" checks plus "which one?",
or "where is rerun?". **Next time:** PR files + detect log before answering; give the
cancel-then-rerun path in the first answer.

## The PR diff limit counts raw patch lines, not +/- (2026-11-18)

GitHub refuses `gh pr diff` (HTTP 406, `PullRequest.diff too_large`) above 20,000 lines,
and AI review bots that read the PR through it then post nothing. The count is the raw
patch: file headers (~6 lines per new file), hunk headers and context, not the
`additions + deletions` the API reports. A large move PR was trimmed to 19,894 +/-
and still got 406 at 21,183 raw lines; Claude had promised the trim would be enough
before measuring the real number. The bot later passed on a plain rerun (it found
another way to read the change), so a 406 run is worth one rerun before any split.

**Signal:** "Claude/AI review failed or posted nothing" on a PR with ~15k+ changed lines.
**Next time:** measure `git diff origin/main...HEAD | wc -l` and try `gh pr diff <n>`
before proposing cuts; rerun the bot once; the fallback is a stacked PR for whole
file groups (e.g. new tests), never compacting code to fit.

**Stacked PRs: descriptions go stale, and body edits need a loose compare (2026-11-24):**
a PR body that describes another PR's state ("its PR opens after this is deployed", "not
open yet") is false the moment that PR opens; a night review found it in 2 of 4 bodies.
When you open, merge or retarget one PR of a stack, grep the siblings' bodies for its
number/branch and state words, and fix them in the same step. To verify `gh pr edit
--body-file`, compare ignoring trailing whitespace (`gh` drops the final newline) and
expect a tracker integration to append reference links at the bottom; a strict `cmp`
reports a false mismatch. Updating a stack's bottom branch: merge the base into it, then
the bottom into the next, and prove each diff vs its base is unchanged before pushing.

**2026-12-11, a review fix collided with two things the push didn't check:**
- The PR body recorded the opposite decision ("library stays on 8, upgrade gets its own
  ticket"). The reviewer's ask reversed it, and the line was found only after the checks
  ran. Before pushing a review fix, grep the body for the package or term you changed.
- Another team had opened a PR stacked on this branch, which nobody here knew about. It
  showed up only in the CI fetch log after the push, and the new commit conflicted with
  it in `package.json`. Run `gh pr list --base <your-branch>` before pushing to a long-lived
  PR branch, and warn that PR's owner when you touch the same files.

**2026-12-01, two more monorepo approval traps:**
- A lockfile-only change marks *every* workspace project as affected, so one push queued a changeset job for all 16 stacks. Approving an environment approves every job waiting on it in that run, not one stack: you can't approve only the stack you meant.
- Jobs listed as "pending" are not necessarily waiting for approval: a concurrency cap (3 at a time) shows the rest as pending too. Check the job's own steps (`gh api …/actions/jobs/<id>`) before saying "waiting for approval"; here the changeset jobs needed no approval at all, only the later execute jobs did.

**2026-12-01, a ruleset blocks a "clean" PR:** `mergeStateStatus: CLEAN` and `reviewDecision: APPROVED`, yet the merge box said "blocked due to rule violation errors". The branch ruleset had `require_extra_approval_for_unattributed_changes: true`, and 3 commits (one by another person) had landed after the approval. Read `gh api repos/<o>/<r>/rules/branches/<branch>` before the merge, and ask for the re-approval up front when commits landed after the last review.

**2026-12-14, "approved but still BLOCKED", seen from a non-admin account:** `branches/<b>/protection` returned 404. That means "you may not read it", not "there is none". `gh api repos/<o>/<r>/branches/<b>` (no admin needed) showed `protected: true` plus the classic required check, which the ruleset endpoint does not list. Every visible rule was met (1 approval, required check green, 0 behind, no unresolved-thread rule). The only pending item was a non-required deploy job waiting for environment approval. A merged PR in the same repo, in the same state a week earlier, was merged by its author. So read all three sources (ruleset, `branches/<b>`, a merged look-alike PR) before naming a cause, and say "unconfirmed, needs admin" when the hidden part could be it.

**2026-12-08, CI widened the deploy set and a local run didn't show it:** a monorepo's affected-script read the base revision's params file with `git show <base>:<file>`. CI checks out with `filter: blob:none` and `persist-credentials: false`, so a blob that changed on the branch is not local and can't be fetched lazily. The script fell back to "every entry", and two more services got changesets. The same command run locally (full clone) listed one service, so the local check "proved" the wrong thing. Earlier runs passed only because the file was unchanged, so the base blob matched HEAD's and was already present. Read the `detect` job log after the first push that changes such a file (look for the fallback WARNING); the local query is not proof. Then check the last merge that hit the same fallback: its extra changesets were empty, so the widening was harmless.

**One environment approval releases every job waiting on it (2026-12-10):** GitHub approves
deployments per environment, not per job (`pending_deployments` lists environments only). In a
monorepo run where three services' `deploy-staging` jobs all wait on `staging`, approving the one
you want deploys all three, and the extra two can overwrite another team's open-PR build on
shared staging. Before saying "approve", read each waiting job's changeset: if a sibling's isn't
empty, find who deployed that env last (the cicd runs' successful `deploy-staging (<app>)` jobs)
and clear it with them first.

**Read a workflow's `if:` gates before telling someone to dispatch it (2026-12-10):** a manual run
came back green with every deploy job *skipped* because its gate variable (`vars.X == 'true'`) had
been deleted to freeze the repo, and a `choice` input defaulted to `none`. One wasted run plus a
round trip. Before "click Run workflow": `git show origin/<branch>:.github/workflows/<f>.yml`, list
each job's `if:`, check `gh variable list` has the variables and name the exact input values.
Also count the approvals: a changeset job that uses the environment waits for its own approval
before the execute job's.
- Back-to-back pushes to a PR cancel the earlier runs (concurrency cancel) before their test job uploads the coverage/scan inputs, so an external quality gate keeps showing the old analysis. Batch fixes into one push and wait for the scan before reading the gate (2026-12-14).

- "What is live on a shared environment" is the deployment with the newest *success status*, not the newest deployment record. A deployment created yesterday and left waiting at its gate becomes live the minute someone approves it, and it then sits *below* newer records in the list. One wrong "ours is live" report came from reading creation order; a teammate's day-old deployment had been approved an hour after ours and replaced it. Read each deployment's latest status time (`deployments/<id>/statuses`), sort by that, and re-check right before any test that depends on it (2026-12-23).

- Any push dismisses existing approvals in some repos, including a plain "merge main into the branch" to clear a conflict. Claude promised an approval would survive a conflict-fix push because the reviewer had approved after the previous update; it was dismissed anyway, and the branch protection that decides this returned 404 to a non-admin. Never promise an approval survives a push. Before pushing to an approved PR, tell Giga it may need a re-approval, and draft the ask so it goes out with the push (2026-12-23).

**"How do these PRs stand?" needs two checks the PR page doesn't show (2026-12-24):**
- *Collisions with sibling PRs.* `MERGEABLE` only compares a PR with its base. Trial-merging
  four "clean" PRs with the other open PRs in their repos found two that clash with a
  teammate's open work (9 files in one, the CI config in the other). Whoever merges second
  has to resolve it. For each open PR: `git fetch origin pull/<n>/head`, then
  `git merge-tree --write-tree <mine> <theirs>` (exit 1 = conflict; no worktree touched).
  Also run theirs against the base, so an already stale PR isn't blamed on yours.
- *A red e2e job.* Compare the failing test names with the latest scheduled run on the
  default branch. All 35 failures on the PR were also failing there, so the red wasn't the
  PR's. Compare names, not counts, and check which checks are required.
**Signal:** "check these PRs", "does any need updating?", "is this red ours?".
**Next time:** run both before answering, and name who has to agree the merge order.

## "Blocked" with every required check green, and a deploy that never starts (2026-12-30)

- **Unresolved review comments can block a merge the API can't explain.** `mergeStateStatus` was
  `BLOCKED` with the approval and the only required check green, and the ruleset said thread
  resolution was not required. The merge box said "All comments must be resolved". Claude had
  called that open thread "not blocking". Look at `reviewThreads { isResolved }` and the merge
  box text before saying what blocks a merge.
- **A merged deploy can sit behind an older run.** With one concurrency group per branch, an older
  `main` run still waiting on an environment approval keeps the new run `pending`. Check
  `gh run list --branch main --status waiting` *before* the merge. If the old run's production
  jobs are done, cancelling it is the clean way out. Approving releases only one matrix batch
  (`max-parallel`) at a time and can redeploy old code.
- **Fixing a shared workflow has two steps:** merge, then move the tag the callers pin. Afterwards
  use "Re-run all jobs", and confirm the new commit in the run's `referenced_workflows`.

**Signal:** "approved and green but blocked", or a merge whose deploy shows `pending`.
**Next time:** read the threads and the waiting runs first, then answer.
