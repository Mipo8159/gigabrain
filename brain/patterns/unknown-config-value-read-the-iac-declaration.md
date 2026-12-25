---
name: unknown-config-value-read-the-iac-declaration
description: "Before listing a deployed config value as 'not checked, needs cloud access', grep the infrastructure repo: non-secret parameters are often declared there with their per-environment values. Report it as 'declared', not 'live'."
metadata:
  type: feedback
---

**In short:** a review said a fix "could break production if parameter X does not match
value Y" and listed X as unreadable without cloud access. One grep of the infrastructure
repo later showed X declared in code with its value for each environment. The risk closed
in a minute, a day late.

**Why:** "needs someone with access" hands the reader a chore and leaves the main risk open.
Parameter-store entries, bucket names and base URLs that are not secrets usually live in
the infrastructure-as-code repo as plain values.

**How to apply:** when a check depends on a deployed value, grep the IaC repo for the
parameter's name before writing "not checked". Quote file:line. Say "as declared" and name
how it could still be wrong (a manual change to the live value). Secrets stay unread.

**Signal:** a "not checked" or "needs DevOps" line about a URL, name or flag, not a secret.

**Next time:** grep the parameter name in the IaC repo first; only then ask for access.
