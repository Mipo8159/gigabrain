---
name: prove-injection-on-a-throwaway-db-clone
description: "Before claiming a suspected SQL-injection in legacy code, reproduce it on a disposable DB container with invented data: a single-quote probe that breaks the query is the proof; a custom 'sanitize' that strips some characters is not escaping."
metadata:
  type: reference
---

**In short:** a reported or suspected injection is a *plausible* finding until a probe
proves it. Reproduce on a throwaway DB (a tmpfs container) seeded with invented rows —
never the client's data — and show the mechanism, before putting the claim anywhere that
leaves the session.

**Why:** 2026-12-27, a legacy PHP shop glued `$_GET` straight into a `LIKE '%...%'`
clause. The code ran input through a custom `sanitize($x,'default')` that trims,
`strip_tags`, and swaps smart quotes — but does not escape `'`. On a private MySQL
container, keyword `it's` broke the query (SQLSTATE 42000): that unescaped-quote crash
*is* the injection signature, proof without any destructive payload. The same glue shape
recurred across many modules; the one reachable without login (site search) is the one
that matters first. A name-only "sanitize" or "clean" function is a common false comfort:
it blocks some XSS tags yet passes quotes to SQL.

**How to apply:**
- Spin a disposable DB: `docker run --rm --tmpfs /var/lib/mysql ... mysql`, seed invented
  rows (a fake "secret" table for boolean-blind tests). Drive the real code path, not a
  hand-written query, so the app's own input filter and query builder are in the loop.
- Probe with a single quote first; a syntax error proves unparameterised glue. Only then,
  if needed, a boolean question whose yes/no answer changes the result count.
- Grep the codebase for the shape, not one line: input var concatenated next to
  `WHERE|LIKE|AND|OR|IN|ORDER BY|AGAINST`. Rank by reachability (public vs admin-only).
- Record the finding in **local project memory**, with file:line and exploit depth — never
  in a shared brain file (client internals). The fix is parameterised placeholders; under a
  deploy-as-is rule, don't hot-patch without the owner's yes.

**Signal:** "is this a security hole / SQL injection?", a legacy app with a bespoke
`sanitize`/`clean` helper, DB errors mentioning `SQLSTATE`/`1064` in the logs.
**Next time:** clone-and-probe before the verdict; call it *confirmed* only after the probe.
Related: [[a-test-must-be-able-to-fail]], [[outward-claims-carry-their-proof]]
