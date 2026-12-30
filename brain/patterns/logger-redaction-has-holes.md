---
name: logger-redaction-has-holes
description: "A redacting logger is a safety net, not a fix for logging whole HTTP errors: it never sees console.error, and it misses unprefixed tokens, custom headers, JSON bodies and raw cookies. Log a short summary of the error, and prove it by sending a fake token through the real handler."
metadata:
  type: feedback
---

**In short:** never pass a whole HTTP client error to a log call. Log name,
message, code, status, host + path (no login, query or fragment) and stack.

**Why:** 2026-12-30, a work repo already on a redacting logger. Login tokens
still reached production logs, because the error handler also called
`console.error(error)`, which no logger library touches. Fake values sent
through the real logger showed what it hides and what it misses:

| Shape in the error | Hidden by the logger? |
|---|---|
| `Basic …` / `Bearer …` header | yes |
| token with no prefix, in the raw request header string | no |
| custom token header, token in the query string | no |
| secret inside a JSON request body (a string by then) | no |
| response cookie in the raw header list | no |

**How to apply:**
- Grep for `console.error` as well as `logger.*(…, error)`.
- For each raw-error line, ask which shapes can reach it, and test with fake
  values. "The logger redacts" is a guess until then, and so is "it leaks".
- Keep the host: with a base URL set separately, the error's `url` is only a
  path, and nobody can tell which customer's server failed.
- Leave the provider's response body out; some echo the credential back.
- **Cheapest live trigger:** one request with a fake token. The auth service
  refuses it, and that wrapped error takes the same path. No account, no
  browser, no real secret, and it shows the old code's leak too.

**Signal:** a ticket about secrets in logs, or a diff that logs a caught error.
**Next time:** run the fake-value table against the real logger before
arguing about which log lines matter.

Related: [[prove-the-check-reached-the-change]], [[secrets-land-in-readme]]
