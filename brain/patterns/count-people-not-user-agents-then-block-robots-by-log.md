---
name: count-people-not-user-agents-then-block-robots-by-log
description: "Counting real visitors from a web log and blocking useless robots safely: count browsers that ran scripts, take robot names from the log, keep exceptions on the original request line, and add to existing access rules instead of replacing them."
metadata:
  type: reference
---

**In short:** a user-agent list finds only the robots that say so. Count people as browsers
that also ran the page's JavaScript, and build block rules from strings found in the log.

**Why:** 2026-12-28, a small web shop. By name, a third of evening page requests were robots;
over a full day, requiring a script or background call, only a quarter came from confirmed
people. The first block rules passed 80 tests on invented robot names, while two real robots
wrote their names without the expected "/" and would have passed through.

**How to apply:**
- Report three groups: confirmed people, declared robots, unconfirmed. Never fold the third
  into either. One day is not an average.
- Look at "no user agent" before blocking it: half were idle browser connections (408), many
  from the shop's own country.
- Apache: a site-wide `<Location>` with `Require` replaces older denies. Use `AuthMerging And`
  and test private files before and after. `SetEnvIf` runs again after an internal rewrite, so
  match exceptions (payment return, API, certificate renewal) on `%{THE_REQUEST}`.
- Take the payment return address from the code's routes, not from memory.
- Free CDN "bot fight" switches may allow no exceptions for payment or API calls: read the
  docs before turning one on.

**Signal:** "how many people visit us", "block the bad bots", hosting sized by visitors.
**Next time:** run the script-based count first, then preview what each rule would have
caught in yesterday's log before switching it on.
Related: [[a-test-must-be-able-to-fail]], [[outward-claims-carry-their-proof]]
