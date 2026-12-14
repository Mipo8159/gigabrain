---
name: take-over-a-live-iac-stack-from-another-pipeline
description: "Moving an existing, live IaC stack (SAM/CloudFormation) to a new CI pipeline: prove the first deploy's change set offline, leave unverifiable secret parameters out so the stack keeps its live values, guard against creating the stack, and derive the permission ask call by call."
metadata:
  type: project
---

**Rule:** when a new pipeline takes over a stack another pipeline deployed, the first
deploy must change only what the move changes, and every request to the platform team
must be backed by a call that deploy actually makes.

**Why:** 2026-11-17, work repo (service moved into a monorepo, same stacks):
- Secret parameters came from the old CI's hidden variables; SSM copies existed but nobody
  on the team could decrypt them to compare. A NoEcho parameter shows `****` in a changeset,
  so a wrong value would ship invisibly. Leaving them out keeps the live value
  (`sam deploy` sends UsePreviousValue for every parameter not passed).
- Those parameters defaulted to `''`, so the same omission on a NEW stack would deploy empty
  secrets: the script refuses unless the stack already exists.
- Translating old and new templates with SAM's own translator, offline, showed 78/78
  resources and only 20 functions changed (2/2 planted faults caught). That turned a 10-item
  permission wishlist into 5 asks plus 3 SSM reads, and found the one real gap (a second
  template transform the role didn't allow).

**How to apply:**
1. Diff the translated templates (`samtranslator` from the SAM CLI's own python, fake code
   URIs) before writing any infra ask; plant one table and one API change to prove the diff.
2. List every call: your scripts, `sam deploy` (package + changeset), CloudFormation on
   execute. Check the stack's own `RoleARN` (None = CFN acts with the deployer role).
3. Leave out parameters you cannot verify; guard on stack existence; record it as a
   deliberate deviation in the PR.
4. Compare the deploy command for every other project before/after with fake `aws`/`sam`
   on PATH in a throwaway copy (byte-identical argv = no regression).
5. After prod: archive the old repo and stop its CI project (old CI can still rerun deploys).
6. Before the merge that hands prod over, prepare a rollback that does not depend on git:
   with change-detection CI, reverting the merge removes the project folder, so nothing is
   detected and nothing deploys. Save the stack's current template (`get-template`, stage
   Original) and write the `update-stack` command with `UsePreviousValue` for every
   parameter; whoever has write access runs it.
7. Hand-made changes to a live resource (a schedule edited in the console) survive the
   takeover only while the template does not change that property: CloudFormation diffs
   against the previous template, not live state. List them and tell the stack owner.
8. Before freezing the old repo, list its open PRs and search the tracker for in-flight
   cross-team work naming the service: another team's change still aimed at the old repo
   (a key-rotation PR) is lost after the freeze unless it is ported or retargeted.

**More evidence:** 2026-12-01, same move, before the prod merge: revert-the-merge was the
assumed rollback until the change detection was traced; a platform-team ticket rotating a
shared signing key had its PR open only in the old repo, found while checking merge
readiness, not earlier.

**Signal:** "the pipeline takes over the existing stacks", "in place, no blue/green", an OPS
or platform permission ask, secrets living in the old CI's settings.
**Next time:** run steps 1–2 before drafting the ask; the ask lists only calls in the matrix;
run steps 6–8 before asking for the prod merge.

**More evidence (2026-12-14, first deploy that removes resources):** the takeover deploy
deleted two unused functions and their log groups. CloudFormation finished the update,
then sat in `UPDATE_COMPLETE_CLEANUP_IN_PROGRESS` while it deleted them. The shared deploy
script read every status other than `*_COMPLETE` as failure, so the job went red on a
deploy that had succeeded. No earlier deploy had removed anything, so the script had never
seen that state. Fix: loop while the status matches `*_CLEANUP_IN_PROGRESS`, with the
same attempt cap, then judge. Proven red-first with a fake `aws` (a status sequence read
from a counter file) and a no-op `sleep` on PATH, then on the prod deploy log.
**Next time:** if the first changeset has any Remove, check that the deploy script treats
the cleanup phase as still running before you approve.
