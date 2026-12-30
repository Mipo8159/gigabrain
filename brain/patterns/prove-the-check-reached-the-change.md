---
name: prove-the-check-reached-the-change
description: "When 'it doesn't work on staging' follows a deploy, first prove the manual check could reach the changed code: right environment, the event that actually triggers it, and no silent filter or early return in between. Don't infer the environment from a hostname."
metadata:
  type: feedback
---

**In short:** before suspecting your change, prove the check went through it.
Most "deployed it, nothing happens" reports in event-driven services are a
check that never reached the new code.

**Why:** 2026-10-21/22, a work repo. A chat-SDK upgrade was on staging, and a
test run "didn't show up in chat". The code was fine. Three things stood
between the check and the change:
1. Claude guessed the app hostname was production from its TLD. It was staging;
   the user corrected it. That cost one round.
2. The consumer only posts when a run *finishes*. Creating a run sends nothing.
3. A filter in the consumer drops every generic "run finished" rule in an
   integration when any "automated/manual run finished" rule exists in it. So
   all the generic rules on the settings page were active but silently ignored.
   No log line, because the code returned before calling the vendor.
After one rule was switched to "Manual" and the run was finished, the message
arrived, and the upgrade was proven on the first real try.

**How to apply:**
- Read the consumer or handler top to bottom and list every `return` before
  the outbound call. Each one is a silent drop to rule out against the live
  config (screenshots of the settings page are enough).
- Name the triggering event exactly ("status → finished", not "a run").
- Ask which host is which environment, or check a note. Never infer it from a TLD.
- Only then reach for logs or code changes.

**Signal:** "I deployed it on staging but it isn't working" with no error text,
in a service that consumes events and fans out notifications.
**Next time:** answer with the early-return list and the exact trigger first,
then ask for the one fact that tells them apart (did it finish? which rule?).

Related: [[read-the-gate-before-guessing]], [[prove-integration-without-real-target]].

**Second case, e2e on a shared staging (2026-11-04):** an e2e regression was about to
be run "on our branches", but a check of each repo's last successful staging
deployment (`gh api repos/<o>/<r>/deployments` + statuses) showed other teams had
redeployed 5 of the 6 services since. A green run would have tested their branches.
Before any e2e or manual check on a shared env, list *service → deployed ref* and
compare it to the PR heads.

**Third case, "merged" is not "live" (2026-12-07):** after a proxy-routing PR merged,
Claude said staging "already has our line". The deployment statuses showed another
team's branch had been live on that shared staging since that morning, so staging
traffic still went to the old backend (a probe confirmed it, 3/3). Merge history says
what *will* deploy; only the env's last successful deployment says what *is* live.

**Fourth case, an empty-vs-empty compare (2026-12-07):** a secret "matched" between
the old and new function because the old one had no env vars at all: both sides were
empty. A comparison only proves something when both sides are non-empty; print each
side's length (never the value) next to the verdict.
**Next time:** any equality check reports `len(a)`, `len(b)` and fails when either is 0.
**Same root, API-field variant (2026-12-07, a work repo):** "field X isn't coming in
the GET response" took four rounds. The field was deployed and filled, but the report
could have come from three other places: (1) an environment without it: the commit
was on the staging branch but in no production release tag (`git tag --contains <sha>`);
(2) a sibling array in the same response that never had the field; (3) a client
truthiness check (`if (x.viewsCount)`) that hides `0` exactly like a missing field.
**Signal:** "X is not coming / not returned" relayed second-hand.
**Next time:** ask for one raw response plus its environment before reading code,
and list those three causes in the first reply.

**Fifth case, a refusal hidden behind "unknown error" (2026-12-24):** a staging
check expected a 422, but the web app showed only a generic error, which any
failure would show. The trace spans had neither the refused nor the accepted
request, and a search on the log message text found nothing either. The access
log's own `url` and `status` fields showed one 422 and one 201 at the right
minute. The 201 also revealed that only one of two "should still work" cases
had been run.
**Next time:** for a "should be refused" check, confirm the status code in the
access log (find the field names with `keyset()` first), and count the requests
against the checklist. A missing span proves nothing until a request known to
have succeeded shows up in the same data.

**Zero hits needs a line you know is there (2026-12-30/31, a work repo):** a
leak fix was checked on staging by counting token lines: 0. The query could
never have found one. Staging's console output was not sent to the monitoring
tool at all (production's was), and the leak was in console output. The ticket's
own acceptance check had the same hole. What settled it was a count-only script
on the raw log store that first had to find the new summary line (1), and only
then counted tokens (0). Two UI recipes before that could not have reached the
code either: a bad token stops the wizard one step earlier.
**Next time:** a "0 bad lines" check ships with a "≥ 1 good line" check from the
same source, and prints NOT PROVEN when the good line is missing.
