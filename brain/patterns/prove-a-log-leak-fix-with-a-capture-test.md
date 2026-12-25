---
name: prove-a-log-leak-fix-with-a-capture-test
description: "To prove code stops logging secrets: stub every console method, plant fake markers in every non-ID string field, serialize captured args the way console does (util.inspect, not JSON.stringify), assert the IDs still appear, and mutation-check each log site."
metadata:
  type: reference
---

**Rule:** a "logs IDs only" fix is proven by a capture test that fails on main for each
log site separately, not by grepping the diff.

- Stub `log/info/warn/error/debug`; serialize captured args with
  `util.inspect(arg, { depth: null })`. `JSON.stringify` turns a nested `Error` into `{}`,
  so an error-path case can never go green and a secret inside an error slips past.
- Put fake markers (a fake password, a fake JWT) in **every** non-ID string field,
  including ones the type doesn't declare, plus wrong-typed ID fields (object or array
  in place of a string).
- Assert the IDs **are** logged, per line. Otherwise deleting the log line passes.
- Add malformed-input cases (`undefined`, `{}`, partial) so the new log line can't throw.
- Mutation-check: undo one part of the fix at a time (one site, the type guard, one
  field); each must fail at least one test. Then revert.

**Why:** 2026-12-21, a log-leak fix. A Fable reviewer found the `JSON.stringify`
serializer made one case unreachable; an independent verifier found two mutations
that still passed (IDs dropped from the catch line, a missing status field). Both
were closed before the PR; final 10 cases, each mutation red.

**How to apply:** write this test before touching the logger; show "N red on main,
each site caught alone" in the PR body.

**Signal:** a ticket says a service logs secrets, payloads or tokens.

**Next time:** start from this checklist; run the mutation pass before calling it done.
