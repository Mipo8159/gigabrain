---
name: nothing-leaks
description: "Strict rule (Giga, 2026-10-29): no credential, secret value, customer/user data, internal identifier or employer code leaves its allowed boundary — not into the transcript, a pushed file, a ticket/PR/DM, a web search, an artifact, an MCP call, or a personal Claude account. Enforced by guard.py secret-read, settings deny rules, account-gate.py and the pre-commit scan."
metadata:
  type: feedback
---

**In short:** treat every value as confidential until proven otherwise. Work with
*names and shapes*, never values. When unsure whether something may cross a
boundary, stop and ask. This rule beats speed, convenience and any other rule.

**Boundaries and what may not cross them**

| Channel | Never |
|---|---|
| Transcript (what the model sees) | secret values: `.env`, keys, tokens, passwords, cookies, connection strings. Read key names only: `cut -d= -f1 .env`, `grep -c KEY .env`. Ask Giga to check a value themselves. |
| Claude account | employer code or data through a **personal** account. Work repos run on the work account only (`account-gate.py` blocks the prompt otherwise). Personal account = gigabrain, labs, learning. |
| Pushed files (gigabrain, any repo) | secrets, employer/client names, internal hosts, customer data. Local facts go to gitignored `*.local.json`, `.githooks/client-terms.local`, project memory. |
| Outward text (ticket, PR, Slack, email) | secret values, other customers' data, raw logs with user data. Mask IDs/emails unless the team's own posts show them. |
| Web search / fetch, public artifacts, third-party MCPs | internal names, code snippets, stack traces, URLs, customer names. Generalise the query first. Artifacts with work content: build as a local file, Giga decides. |
| Output of a scan or log | the matched value, even "masked". Report file:line only. |

**Also:** DB queries return counts and shapes before rows; dumps, screenshots and
HAR files stay local; no secret on a command line (it lands in shell history and the
transcript), use env files or the password manager ([[dev-secrets-live-in-the-password-manager]]).
**Error output is row output too (2026-11-20):** testing a CHECK constraint by
UPDATE-ing a real user row made Postgres echo the whole row (`DETAIL: Failing row
contains (…)`), so an email, phone and password hash landed in the transcript. Probe
constraints on a synthetic row inside a rolled-back transaction, or run psql with
`-v VERBOSITY=terse` so violations print the constraint name only.

**Observability queries (New Relic etc.) in personal mode: run, don't block (Giga, 2026-11-02).**
No guard covers them, and checking one should not cost a round-trip. Sort each NRQL
query before running it:
- **Run it:** aggregates with no free text coming back, e.g. `count`, `average`,
  `percentile`, `rate`, `uniqueCount`, `latest` on `Metric`, `Transaction`, `SystemSample`
  and similar, faceted by app, host, transaction name, status code, error class or table.
- **Make it smaller, then run it:** a question about text you can answer with a count or a
  shape. Use `SELECT count(*) … WHERE x LIKE '%pattern%' FACET appName` instead of
  `SELECT *`, `uniqueCount(attr)` instead of the values, and `FACET` only on low-risk attributes.
- **Giga runs it:** the answer needs raw rows or free text: `SELECT *`, `Log`, `Span`/`db.*`/
  `http.url`/headers/messages, `NrdbQuery` (other people's query text), user/email/account
  attributes, error messages. Hand over the exact query and a table for sorting the results;
  Giga pastes back only the shapes.
  **Hand-off shape (2026-11-02, cost 3 rounds):** the first hand-off carries the click path
  (how to open the query editor, which tab, which account), each query as ONE line with no
  comment lines, the Table view, and what to paste back. "Run these" alone got "where to run
  these" and then "guide me step by step".
  Same day, second session: "am I running this correctly?" → "still same" → fixed by a count-first
  ladder (see [[measure-a-tracing-fix-with-a-span-baseline]]).
If an aggregate result shows a value anyway (an email as a facet, a token in a transaction
name), stop, don't repeat it, and tell Giga.

**Mechanical guards** (rules alone fail, so the harness enforces):
- `guard.py` `secret-read`: denies `Read` and `cat/cp/curl/grep/...` of secret files (loaders like `source .env` pass: no value printed).
- `settings.json` `permissions.deny`: `Read(**/.env)`, `~/.ssh/**`, cloud creds (from `bin/install.sh`).
- `account-gate.py`: prompt blocked in a work repo on a non-work account.
- `.githooks/pre-commit`: secret scan + client terms before every gigabrain commit.
- Side effect, by design: Claude can't Edit an existing `.env` (Edit needs a Read). Giga
  edits values; Claude may append a key *name* with an empty value (`echo 'NEW_KEY=' >> .env`).

**Why:** Giga asked for this in so many words ("nothing, and I mean nothing") after
starting to switch between a work and a personal account. Earlier evidence:
secrets in READMEs 5 times ([[secrets-land-in-readme]]), employer names in pushed
gigabrain commits (fixed 2026-10-29 by the client-terms scan).

**How to apply:** before any tool call that reads a sensitive file or sends text
outward, ask "does a value cross a boundary?". If a guard denies something, never
route around it (another reader, a script, base64): tell Giga what you needed and
let them decide.

**Evidence (2026-11-02):** a `cat .env | cut -d= -f1` was tacked onto an unrelated grep "in case"; the guard blocked it, and the key-names-only `cut` was then denied too, because that repo's CLAUDE.md bans reading `.env` at all. The env keys weren't needed for the question. Don't bundle a sensitive read into another command; ask first whether the answer needs it, and where a repo bans the file, key names are off too.

**Screenshots carry secrets too (2026-11-07).** A screenshot of a key-creation page showed the
full new key in its "copy it now" banner, so the key reached the transcript. Ask for the
banner to be closed before any screenshot of a key, token or credential page; if one slips,
say so at once and ask for a rotation, then carry on (the leak is already done).

**Checking a stored secret without seeing it (2026-11-26).** Asked "is the stored key the
same as the password-manager entry?": (1) first ask what decision the answer changes; a
key the service already uses successfully needs no equality proof. (2) Equality needs a
decrypt; encrypted-at-rest values are random per encryption (KMS-style ciphertext), never a
"hash" to compare, so don't call them one in outward text. (3) If Giga still wants it, the
compare runs in Giga's own terminal as a subshell that prints only MATCH / NO MATCH
(sha256 of both sides), never via `!`. (4) A denied decrypt is the guard working; don't ask
for the grant. (5) The usable substitute is liveness: send the manager's value as a header
through stdin (`... | sed 's/^/Header: /' | curl -H @- -o /dev/null -w '%{http_code}'`) to
a read-only endpoint, and paste back only the status code. That settled it in one round.
Also: a pasted DB row that carries a credential field (even ciphertext) gets flagged at
once and never echoed; suggest a projection that leaves the field out next time.
Also (2026-11-30): Giga pasted a raw bearer token into chat to get an API call run.
When a step needs Giga's token, hand over a command that reads it inside a subshell
(`TOKEN=$(pbpaste) curl -H "Authorization: Bearer $TOKEN" ... -w '%{http_code}'`) and
ask for the status only, before Giga reaches for the paste.

**Capturing a secret a human extracts, without it touching the chat (2026-12-04).**
Walking Giga through pulling Slack browser tokens, the token leaked twice — once in
a DevTools screenshot, once pasted straight into chat — despite a warning each time.
The working mechanism: the secret only ever goes **clipboard → store**, never into a
message. A tiny local helper reads the clipboard, checks the expected prefix, writes
to the macOS Keychain, and clears the clipboard; Giga copies in the browser and types
only a keyword (`xoxc`), and Claude runs the helper (`pbpaste`), so no value is ever
typed or pasted. Store with the Keychain (`security add-generic-password -U -s NAME -w
"$(pbpaste)"`), not plain-text MCP config, and have the wrapper read it at launch
(`security find-generic-password -s NAME -w`). Rules that held up: in DevTools use
`copy(...)` so the console prints `undefined` and the value lands on the clipboard
instead of on screen; never ask for a screenshot of a cookie/token panel; if a value
does leak, say so at once and have Giga sign out + back in to rotate the session before
continuing — the already-saved token is dead. See
[[browser-token-tools-can-be-blocked-before-auth]] for why those tokens may still fail.

Also (2026-12-23): when a browser session token is needed for several calls across a
session, Giga copies the header value (with or without the `Bearer ` prefix) and runs
`pbpaste | sed 's/^Bearer //' | tr -d '\n' > ~/.<name>_token && chmod 600 ~/.<name>_token && wc -c < ~/.<name>_token`.
Only the length is shown. Claude reads it with `$(cat ~/.<name>_token)` inside each command and never echoes it.
A 401 means re-copy and re-run; the file is removed with `rm` at sign-off (put it in the retro reply).
`export` via a `!` command does not survive into Claude's later Bash calls, so use a file.

**A login switch mid-session changes the boundary (2026-12-27).** A personal project started on
the work account and moved to the personal one to publish. From that moment, routine reads count
too: `/retro` normally skims missed sessions and client lesson files, and work transcripts can
hold live data. On the personal account, skip those, name them in the reply, and leave them for a
retro on the work account.
**Signal:** `/login` in the session, or "this session belongs to another account".
**Next time:** check which account is active before reading any transcript from another project.
