---
name: move-stateful-resources-between-cfn-stacks
description: "Moving a live table/queue from one CloudFormation stack to another: Retain → remove from old stack → IMPORT change set into the new one; stack refactor refused it, the import needs tag permissions, and the create-flag must be staged per environment"
metadata:
  type: feedback
---

**Rule:** to hand a live DynamoDB table or SQS queue from an old CloudFormation stack to a
new one, use three deploys: (1) old stack adds `DeletionPolicy` + `UpdateReplacePolicy:
Retain`; (2) old stack drops the resources (CloudFormation reports DELETE_SKIPPED, the data
stays); (3) an IMPORT change set adds them to the new stack with no other change.

**Why:** 2026-12-09/10, work repo (a service moving from a legacy deploy tool to SAM), done on
staging then prod with 0 data loss and 0 service errors. Stack refactor, the newer
one-call route, failed on a precedent with "Modify not permitted". The import also tags
the resources, so it needs `sqs:TagQueue`, `sqs:SetQueueAttributes` and
`dynamodb:TagResource`; a team role without those can't run step 3 (the ops team ran it).

**How to apply:**
- Build steps 1–2 from the *live* old template (`get-template`), not the repo, and assert
  nothing still references the removed logical IDs (DependsOn included).
- Step 3's template must equal the new stack's current one plus the two resources; an
  import allows no other change, so roll back the same way (flag off → DELETE_SKIPPED →
  import into the old stack).
- The new stack's "create these resources" flag is a cutover switch: `true` before the
  import fails (name exists), `false` after it drops them. When one merge deploys every
  stage, set it per stage until every stage is imported (same idea as the staged
  parameter in [[move-scheduled-jobs-gap-not-overlap]]).
- Proof per stage: owner of each resource = new stack, drift IN_SYNC, the next deploy's
  change set is empty, then one real job end to end.

**Signal:** "move the table/queue to the new stack", a `Create…Resources` condition, a
legacy stack that still owns data.
**Next time:** write the three templates and the per-stage flag plan before the first
deploy, and ask the ops team for the import in the same request as the tag permissions.

**Stages drift when only one gets the last change (2026-12-10):** a template change (a removed
IAM policy line) reached prod through the old pipeline but staging's last deploy predated it.
The new deploy role could read that Lambda role but not `PutRolePolicy` it, so one template could
not pass both stages: keep the line → prod fails, drop it → staging fails. Fix: run the old,
privileged pipeline once on the lagging stage, then take over. Proof that the catch-up run is
safe: its changeset rows were identical to the run that already applied on the other stage.
**Next time:** before a new pipeline takes over a stack, compare each stage's last deployed commit
with the template it will deploy, and list every IAM change the new role can't make.
