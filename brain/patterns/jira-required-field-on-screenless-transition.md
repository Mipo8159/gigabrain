---
name: jira-required-field-on-screenless-transition
description: "A Jira transition that needs a field but has no screen rejects fields passed with it; set the field with an issue edit first (by option id), then transition."
metadata:
  type: feedback
---

A workflow can require a field (e.g. an "issue origin" select) on Done while the Done transition has **no screen**. Passing the field with the transition then fails. The transition only takes fields that are on its screen. Set the field with a normal issue edit first, by option id, and then run the bare transition.

**Why:** 2026-12-14 the field was found by trial. On 2026-12-15 a transition-with-fields call was rejected, and listing transitions showed `hasScreen: false` on Done. An edit followed by the transition worked on the first try.

**How to apply:** before closing a ticket, list its transitions. If the target has `hasScreen: false` and the project has a required field, edit that field first. Record the option ids in project memory so you never guess them. A required value that classifies the work (origin, root cause) is a team metric. Pick it from precedent and tell the person which one you picked, so they can change it.

**Signal:** "move X to Done" in a project whose Done step has failed or needed a hidden field before.
**Next time:** run list transitions, then edit the field by id, then transition. Three calls, no failed attempt.
