---
name: move-scheduled-jobs-gap-not-overlap
description: "Moving cron/EventBridge jobs to a new stack: ship the new schedules disabled with State (SAM ignores an If on Enabled), keep a gap not an overlap, and find everything outside the stack that targets or toggles the old rules"
metadata:
  type: feedback
---

**Rule:** when scheduled jobs move to a new stack, the old and new schedules must never
both run. The new ones deploy disabled and are switched on per stage after the old ones
are off. Before switching, list everything outside the old stack that uses the old rules.

**Why:** 2026-11-19, work repo (scheduled lambdas moving from a legacy deploy tool to SAM):
- Translating the template locally showed that a SAM `Schedule` event with
  `Enabled: !If [...]` comes out **ENABLED** whatever the condition. The first deploy would
  have run every job twice. `State: !If [cond, ENABLED, DISABLED]` translates correctly.
- The jobs weren't safe to run concurrently (a non-atomic lock, "sent" marked after the
  side effect), so the cutover is a short gap, not an overlap.
- Read-only live reads found a second target on one old rule, owned by another team: turning
  the rule off would silently stop their job.
- The platform team's maintenance script turns rules off and back on *by name*. Left
  unchanged, ending maintenance would re-enable the old rules next to the new ones.
- Old rules had explicit names, so the same names collide on create: new names get a suffix.

**How to apply:**
- Translate the template locally and assert each rule's State for each condition value.
- Use one parameter with a staged value (none / staging / all) when one merge deploys every stage.
- Read live: each old rule's targets, plus a repo-wide grep for the rule names (scripts, alarms).
- Ask the owners in the first ops request: other targets get their own trigger, togglers learn the new names.

- A by-hand switch of rule state is drift: the next deploy of that stack resets it. 2026-12-03:
  staging was switched by hand for testing while the template still said `none`; the merge
  run would have turned staging's new rules off with the old ones already off (no jobs at
  all). Fix: set the parameter to match what runs (`all`) in the same PR, so the merge is the
  prod switch; disable the old prod rules right before the merge.
- When the merge is the switch, check the deploy branch's run queue is empty *before* turning
  the old rules off: a waiting older run held the slot and stretched a 1-minute gap to 14
  (2026-12-07, see [[merge-can-be-a-deploy-pin-the-abort-line-first]] step 6).
- A test switch by hand (old off, new on, count runs, roll back) is cheap and reversible:
  it found an auth bug in 8 minutes that no local test could.
- Asking the owners is not enough: make "every other target has its own trigger, verified live"
  a precondition of turning the old rule off. 2026-12-07/08: the second target was named in the
  ops request two weeks earlier, the request sat in To Do, the old rule was turned off anyway,
  and the other team's daily job silently missed a run. Fix landed the next day as a tiny
  standalone rule stack (the repo's existing pattern), not as a target on the new stack: a
  hand-added target on an IaC-managed rule can vanish on the next deploy.

**Signal:** a migration of a service that has cron, schedules or periodic rules.
**Next time:** run the translate assertion and the targets/name grep before writing the template.

Related: [[extend-a-deploy-role-diff-features-and-rollback]], [[take-over-a-live-iac-stack-from-another-pipeline]].
