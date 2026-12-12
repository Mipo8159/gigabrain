---
name: legacy-deploy-tool-transforms-config
description: "Moving a service off a legacy deploy CLI: the CLI may rewrite env values on the way in (unescape, quote, split), so the stored secret only works after that rewrite. Parity must cover the deploy path, not just the code."
metadata:
  type: feedback
---

**Rule:** when a service leaves a legacy deploy tool, treat what that tool does to config
values as part of the contract. Read its env/arg parser before the first live switch, and
port any transform into the new service (or its deploy step).

**Why:** 2026-12-02/03, work repo (scheduled lambdas moved from a legacy CLI to SAM):
- Code parity was perfect: old repo, new source and bundle gave identical traces locally.
- The first live switch got 401 on every call. Same parameter store path, same value.
- The legacy CLI's `-e KEY=VALUE` parser ran `.replace(/\\(.)/g, "$1")` on every value. The
  stored secret held 10 backslash escapes (74 chars); the CLI turned it into the 64-char
  token the API accepts. SAM passed it raw.
- Ruled out by checks that printed only yes/no or counts: the values matched in neither
  form, a 4-of-74 longest-prefix match, "without backslashes: found in old bundle, length 64".
- Fix: the same one-line unescape in the service's config, red-first test, then a 7 h
  staging soak with 0 auth errors. No secret store change, no ops ticket. The first guess
  ("different passwords, needs ops") was wrong; the user's push-back ("the old one worked,
  why is it necessary here?") led to the real cause.

**How to apply:**
- Before the first live switch, grep the legacy tool for its env parser and list every
  transform (escapes, quoting, `,` splitting, base64, trimming).
- Compare the new runtime value with the old deployed artifact offline (download the old
  bundle, check `transform(newValue) in bundle`), printing yes/no only.
- Guard such checks against empty input: a missing function or empty value makes
  `"" in file` true. One false "yes" came from a function that didn't exist yet.

**Also on the new side (2026-12-08):** SAM's `--parameter-overrides` parser stops an unquoted
`Key=Value` at the first whitespace or `"` and drops the rest without an error (`samcli/cli/types.py`).
A token stored as `Bearer x` or a line-wrapped base64 key would deploy truncated, pass `MinLength`,
and show only as `*****`. When a deploy script feeds parameter-store values into overrides, refuse
values with whitespace or `"` (name the key, never the value) and pin it with a planted-value test.

**And the reverse (2026-12-12):** an override naming a parameter the template doesn't declare is
dropped silently too (SAM CLI 1.172.1 `deploy_context.merge_parameters` iterates only the
template's own parameters). Removing a template parameter while the pipeline config still passes
it deploys fine and still fetches the secret for nothing, and no test notices. When removing
a parameter, change the template and the pipeline entry in one commit, and keep a test that
fails if passed args aren't a subset of declared parameters (it failed first on the leftover pair).

**Signal:** a migration where secrets/config came in through a deploy CLI flag (`-e`, `--env`)
and now come through IaC parameters; a 401/403 after a switch with "the same" secret.
**Next time:** read the legacy parser in the same step as the parity tests.

Related: [[move-scheduled-jobs-gap-not-overlap]], [[prove-the-check-reached-the-change]].
