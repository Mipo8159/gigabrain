---
name: extend-a-deploy-role-diff-features-and-rollback
description: "Adding a new service to an existing CI deploy role: copy the siblings' pattern, then diff the new template's features against theirs and give the role read access to the artifacts the current deploy came from, or a failed first deploy can't roll back"
metadata:
  type: feedback
---

**In short:** a deploy role built for one family of services, extended to a new one
by copying its patterns, misses whatever only the new service uses. When the stack has
no CloudFormation service role, CloudFormation acts *as the deploy role*, rollback
included.

**Why:** 2026-11-17, a role extension for the first non-sibling service in a monorepo.
Copying the siblings' grants passed every name check. Two independent reviews then
found three gaps no sibling deploy had ever exercised:
- the template used a transform no sibling used (needs its own CreateChangeSet grant);
- one function set reserved concurrency (Put/DeleteFunctionConcurrency), which no sibling did;
- the artifact prefix changed with the move. Lambda reads code from S3 with the caller's
  credentials, so a failed first deploy rolls back by reading the *old* prefix. Without read
  access there, the stack ends in UPDATE_ROLLBACK_FAILED. The siblings were all fresh stacks
  that had never rolled back to another prefix, so precedent couldn't show this.

**How to apply:**
- List the new template's resource properties and transforms; grep the siblings' templates
  for each one. Every property found in 0 siblings is a permission nobody has tested.
- Walk the rollback as well as the deploy: what does undoing each changed resource read?
- Grant the old artifact location read-only, in its own statement, with a removal note.
- Prove it offline: resolve the policy for each stage, match the real names, include
  negative cases and planted faults (one per dimension: resources *and* actions).

**Second case, 2026-11-19 (same root cause, generated list):** for the next service the
permission list was *generated*: translate the template locally, take each resource type's
create/update/delete/read handler permissions from the AWS resource schemas bundled with
cfn-lint, keep only actions the role already grants siblings ("precedent filter"), check
every (action, ARN) per stage. A sibling control showed 0 missing, so the method doesn't
invent needs. A background reviewer still found a gap: the precedent filter dropped
`iam:ListRolePolicies` / `ListAttachedRolePolicies`, which only the IAM role **delete**
handler needs. Siblings had never deleted a role, so "granted nowhere" meant "never
exercised", not "not needed". A failed first deploy would have ended in UPDATE_ROLLBACK_FAILED.
- Precedent proves create/update only. Check delete handlers separately, without the filter.
- Write the delete path as a positive assertion plus a planted fault in the checker.

**Signal:** "same way it deploys the X stacks today", a first migrated service of a new kind,
or an artifact path/prefix that changes with the move.
**Next time:** run the property diff and the rollback walk before writing the ask, not after review; when generating the list, exempt every delete handler from the precedent filter.

**Third case, 2026-11-28→30 (same root cause, reads of unchanged resources):** a role
extension written from "what the first deploy changes" (only functions) failed at execute:
CloudFormation reads every `!GetAtt` target even when it doesn't change (a role's `.Arn`, a
table's `.StreamArn`), so `iam:GetRole` was refused and the stack rolled back. The schema-based
fix that followed was wrong both ways: it granted role *writes* (the owners had already removed
those for a sibling, because the role is PR-assumable), and the audit's own skip regex hid two
read actions the table read handler lists. A precedent table (what siblings are granted, per
resource kind) showed the ask was mostly "same pattern, new name".
- **Prove against reality, not schemas.** CloudTrail keeps 90 days: look up the failed deploy's
  session name and a past *successful* deploy of the same stack (any deployer, filter
  `invokedBy=cloudformation.amazonaws.com`). That's the list of calls CloudFormation really makes.
  Run each (action, real ARN) through `iam simulate-custom-policy` on the rendered policy, with
  context keys for conditions. Against master it reproduced the failure; against the PR, all
  allowed.
- **Refused ≠ fatal.** Some handler reads (Lambda code-signing, recursion and runtime-management
  config) are refused on every sibling deploy, and those deploys still complete; check a
  sibling's trail before "fixing" a refusal.
- **A changeset `Modify` may make no calls.** Resources marked only `Dynamic /
  ResourceAttribute` (re-evaluated because they reference a changed function) got zero API calls
  on a past identical changeset. Permissions for them are only needed on a `Static
  DirectModification`, so check the changeset before each execute.
- Compare the deployed stage templates (`get-template --template-stage Processed`): identical
  apart from names → the untested stage will produce the same changeset.

**Signal:** "is this PR enough?", a deploy role failing at execute, or an audit that says "0 gaps".
**Next time:** before sending a role ask, run the CloudTrail + simulator check on the last
successful deploy of that stack, and read the audit's exclusion list line by line.

Related: [[prove-a-permission-revoke-by-diffing-effective-access]], [[map-each-step-to-playbook-and-precedent-first]], [[a-test-must-be-able-to-fail]].
