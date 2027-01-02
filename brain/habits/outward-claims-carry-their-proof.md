---
name: outward-claims-carry-their-proof
description: "Every fact in text that leaves the session (ticket, DM, PR body, comment) is measured, cited, or labelled a guess before Giga sees it. 2026-10-22/23: three work sessions in a row had first drafts with unverified claims that Giga's 'are you sure?' caught."
metadata:
  type: feedback
---

**In short:** before handing Giga anything another person will read, list its
factual claims and give each a source: a command you ran, a file:line, a fetched
page, or the word "guess". Unsourced claims get measured or cut.

**Why:** "please be precise with your reasoning, I do not want to look like a fool
creating a ticket which does not match reality" (Giga, 2026-10-22). Hits since:
- 2026-10-22/23, three work sessions: a deprecation comment missed a second caller;
  an IP-allowlist verdict at "~90%" was rebuilt 4 times; a ticket draft said "~30
  consumers" (27 counted), "a major source of advisories" (39 → 31 measured), cited
  another team's ticket by its title (it was about something else), and claimed a
  lockfile refresh reaches consumers (false).
- 2026-10-28: "100% positive axios calls stay the same?" was an inference; a 3-minute
  probe settled it. When the question is certainty, measure the inference rather than
  defend it.
- 2026-10-26 (re-used conclusion): an earlier session's "assuming all rows share one
  integration" was quoted as fact; a second channel got the message too.
- 2026-10-27 (shortening): the short rewrite of a teammate's ticket merged sources
- 2026-11-28/29: a permission ask was called "confident" several times from reasoning alone;
  the first real deploy failed on a read nobody had modelled. Giga: "you always answered that you
  were 100% confident … now I am stuck". Rule since: never say "confident", "final" or "100%"
  without naming the proof that ran, how it could still fail, and what was not checked. A
  rerun against the real system (logs, trail, simulator) beats a second review of the reasoning.
  and invented who flagged what.
- 2026-10-27 (a test proves only its claim): a "secrets are redacted" test asserted
  the one attribute the change touched; a reviewer found the secret in a second one.
- 2026-11-04 (recall): a suite run "we did" in another session had never happened.
- 2026-11-26 (time claims + Giga's own draft): a support reply said an auth failure was
  "since yesterday" (the request-trace store keeps 1 day); the job log showed every poll
  failing for the full 14-day retention, with no success in ~2 years. The same draft called
  encrypted credentials "compared with the hash". Both were in Giga's draft that Claude was
  asked to extend, and both got posted. A "since X" claim needs the oldest failing record,
  the last success, and the store's retention named; and the claims pass covers the words
  Giga brings, not only Claude's.
- 2026-12-27 (a number the user relays to a client): a monthly hosting cost was quoted and
  re-quoted ($40 → $55 → $70 → $95...), each revision better-measured than the last. Giga:
  "you're giving me way too much untrue information… my reputation is ruining with the client."
  The churn itself was the harm, not any single figure. Rule: a cost/size estimate someone will
  pass on is withheld until a full measurement window exists, then given once as a **range with
  its window named** ("~$70–95/mo, on one busy day; confirm after a full day"), never a point
  estimate you will revise. Serial accuracy reads as unreliability.
- 2026-12-21 (work to pick up): while suggesting backlog tickets, two claims went out
  before any check: "both unassigned" for two tickets, and three findings offered as
  "yours to grab" whose own description said another team owned them. A third,
  "doable today", flipped to 2-3 days once the code showed a second service consuming
  the field being removed. Before suggesting a ticket to pick: read its owner line, its
  live assignee and status, and grep the code for consumers of what the fix changes.
- 2026-11-05/06 (state words): "completed and rolled back" when only the tracker row
  was gone (a teammate's project creation broke next day); "merged" for a PR whose
  `gh` state was `CLOSED`.
- 2026-11-10 (ticket text as proof): an onboarding lesson marked "tables owned by the
  new stack" as done from a commit message + the ticket's own words; Giga's "are you
  confident … not hallucination?" downgraded it to "likely". Same session: "you already
  have something done" was hearsay; the PRs showed a teammate did that work.
- 2026-11-17 (standup line): "is this absolutely precise? show me codewise" before
  a daily-meeting statement; the rewrite said "local branch" and "probably SSM", and
  a later "where have you seen this?" found the cited permissions belonged to another
  resource in the same file (see [[fact-check-generated-knowledge]]).
- 2026-11-19 (handoff as fact): a session-start handoff said "DevOps must create
  parameter X"; Claude repeated it, and Giga's "don't we already have it?" found a
  deeper note (and the infra code) saying it existed for months. The same session's
  channel draft said a red check was "red on purpose" and that DevOps was "handling"
  a PR with no assignee and no DevOps review; Giga's "100% guaranteed?" cut both.
- 2026-11-24 (expected-red, again): a status table called two red CI checks
  "red for the expected reason"; Giga: "check the PR instead of guessing". The job logs
  confirmed it (access denied, the guard stopped before anything deployed) and showed a
  difference the guess had missed (one stack had no ID yet, so it may not exist).
  Same day, a precedent Giga remembered ("an infra ticket archived the old repos after
  the merge") was proven in 3 calls: the archived repos' `updatedAt` clustered on one
  morning, and a tracker search near that date found the ticket. It also showed the old
  repos were never frozen in between (one got a merge two months later).
Each correction cost a round and some trust; measuring was cheap every time.
- 2027-01-02 (Claude's own working time): a handover said the build "took a few hours". The
  transcript showed 19 minutes of work and one 23 h wait, with a cause nobody had looked up.
  Durations and causes in a handover come from timestamps and logs too.

**How to apply:**
- Draft, then make a claims table: claim → how it's known (ran / read / cited / inferred).
- "Inferred" claims either get a quick check or are worded as a guess ("probably",
  "I haven't checked").
- A precedent is only a precedent after opening the ticket or PR itself, not its title.
  Also check *who* did it, *how* (pipeline vs a person, merged vs run from a branch) and
  whether the rule it rests on is on the main branch or only on your own. 2026-11-24: an
  infra ask said "the earlier service did the same" about pre-created placeholder stacks;
  the PRs showed its own CI made them from unmerged branches, and the "stack must exist"
  rule came from our open branch, not main (where CI creates new stacks). The ask was
  still right (the role has no delete-stack, so a failed first create would need the
  infra team anyway), but two sentences overstated the precedent. A rerunnable 10-check
  script settled it; 2 of its first FAILs were the script's own scoping bugs, found by
  inspecting before concluding.
- Counts come from a command, never from memory ("~30").
- A past finding quoted as fact is re-checked or carries its "assuming …" along.
- A ticket's description is a claim about the world, not proof of it. Label it
  "per ticket" until checked; for "already done" work, name who did it and the PR.
- Shortening merges sources: run the claims pass again on the *final* text (for each
  "X did/flagged/said Y", name where it came from), and show the draft in chat before
  writing into someone else's ticket.
- Any "nothing leaks / nothing else changes" claim: assert the negative over the
  whole output (scan *every* exported field; red on old code, green on the fix), and
  read the library line that writes each field instead of trusting an option's name.
- Before restating what "we did" in another session, grep that transcript or its
  memory note for the run's output; no output, no claim. Rows with no real check get
  cut, not padded.
- End-state words (*rolled back*, *merged*, *deployed*, *reverted*) need the state
  itself checked: the rows, `state == MERGED`, a successful deploy run.
- When a reviewer or later check overturns something Giga already has, say so plainly
  at the top, before the fix.
- Open every PR or commit you cite as history and check it touched *the same thing*: a PR
  cited as part of a role's history had changed a sibling role (2026-11-17, caught before
  push). Precedent tables built by script (author, approver, days) beat remembered ones.

- Tag claims in answers Giga will act on: `✔ checked` (command / file:line),
  `📝 memory/handoff, not rechecked`, `? inference`. A claim that triggers an action
  (ask another team, rerun CI, post, merge) is checked before it is said; if it
  can't be checked here, say so and hand over the command.
- Handoff and memory notes are claims too: check them against code before repeating.
  So is a status line in Giga's own prompt (2026-11-20: "step 2 is sent" was repeated as fact;
  ticket search + git showed nothing was filed). Check "sent / merged / deployed" before building on it.
  When a fact turns out wrong, grep every memory note for it and fix all copies.
  2026-12-08: a tracker link typed from memory used the wrong site host ("not opening"), and a
  ticket's asks were described from notes twice, both wrong (it had 3 asks, so "it can close now"
  was false). Links and IDs come from a tool result (`webUrl`), and what a ticket asks comes from
  reading the ticket, before saying either.
  2026-12-15: "there's no task for X" (a teammate's comment) was answered with "make X its own
  epic" plus a draft reply, before any tracker search; Giga's "any other tickets?" found the epic
  already filed and assigned to that teammate. Before proposing a new ticket or agreeing one is
  missing, run a text search across all projects and statuses for the thing's name.
- "Is this 100% guaranteed?" splits into what is proven *now* (the error text from the
  system itself, on the current head) and what only a future run can prove; word the
  message so it claims only the first.

- "Ready to push" is a claim about the exact tree, now: rerun the proofs on it, not the
  numbers from before. 2026-11-19: a later `pnpm install` had quietly re-resolved shared
  deps for two other packages (lock vs main +55/-191, after "+52/-0" was reported). After
  any package-manager install, diff the lockfile against the base branch and the pushed
  head; a change in another package's entry is drift.

- A red check is "expected" only with its failing log line quoted
  (`gh api --allow-escape-sequences repos/O/R/actions/jobs/<id>/logs`, strip ANSI).
  A precedent the user remembers gets the same check; for "when was X archived/changed",
  cluster the artifacts' timestamps first, then search the tracker on that date.

- Before drafting a new ticket, search the tracker by symptom (text ~ "<the log line or
  file>"), not only your own notes. 2026-11-30: a note said "to file" for a leak someone
  else had filed 18 days earlier at top priority.

- A ticket that copies a sibling's precedent ("do what was done for service X") inherits
  the precedent's facts as guesses. 2026-12-02: the first two drafts of a follow-up
  migration ticket held ~10 wrong claims taken from memory of the precedent (disabled CI
  jobs described as the deploy path, a log/auth convention the precedent never adopted, a
  test file presented as a straight copy). An independent claim-verify pass on the main
  branch, done before filing, found 14 right, 3 partly right, 0 wrong. Verify against the
  precedent's code on main, not your memory of its PR.
- A ticket's plan stands alone (Giga, 2026-12-02): describe this work in full, and don't
  cross-reference other tickets' plans. Keep only the parent epic and one fact link.

**Signal:** the text is going to a ticket, a DM, a PR, a channel, or a manager; or
Giga asks "are you sure?" or "be precise".
**Next time:** run the claims pass before the first draft is shown, not after the challenge.

- 2026-12-04 (team-channel post): the draft was checked claim by claim only on Giga's 4th
  certainty ask. That pass found an "every run fails at the limit" claim backed only by avg/max
  (min was 0.64 s, so the wording became "every run fails"), "sent" that was really "queued",
  and a fact that changed the ask (the job had queued 0-7 emails a week even before breaking).
  Rule: "every / none / never / since X" claims need a min + count or a zero count, not an
  average; write the claim-by-claim check script before showing the first draft, not after.
  **Signal:** a message for a channel or ticket is being drafted. **Next time:** table of
  sentence | number | rerunnable query, shown with draft v1.

- 2026-12-11 (a zero outside its window): "0 cold starts since the deploy" came from a
  metrics query that started 12 s after the cold start it was meant to count. A zero
  count is proof only when the window demonstrably covers the event: start it before
  the deploy timestamp and say the window in the claim.

Related: [[giga-wants-argued-recommendations]], [[fact-check-generated-knowledge]], [[a-test-must-be-able-to-fail]].

- Length rule (moved from CORE 2026-11-19): read 2–3 of the team's own first; missed 4× before it moved into CORE.
- 2026-12-07 (count the effect, not the flag): "users marked as emailed" (12)
  was a proxy, so the post said "at most 12". A one-row count of the emails
  actually queued (76, last one 5 days before the break) became the headline.
  When a flag stands in for an outcome, word it as an upper bound and query the
  outcome table before posting.
- 2026-12-09 (handoff note vs the ticket's own gate): a draft DM said cleanup was
  "clear to go" because a memory note said "check passes → tell DevOps to delete".
  The ticket Giga had filed said "only after the first weekly run". Reading the
  ticket for another question caught it before sending. A go-ahead quotes the
  ticket's written condition, not the note's summary of it.

**PR review comments match the team's weight (2026-12-15):** a review of a teammate's PR came back with technically true but meticulous findings. Giga: "I do not want to post anything that is meticulous", then "compare to the comments I have been receiving from the team's reviewers". Before drafting comments for Giga to post, read 2–3 recent reviews by the team's regular reviewers. Keep only findings at their weight (bugs, broken contracts, missing tests for a changed path). Offer the rest as a private list, not as comments.
- 2026-12-21: a PR body said a leaked token "is still current" because 10 of its log lines
  were dated after the key rotation. A reviewer agent caught it: a log line's date is when
  the carrying message was re-sent, not when the token was issued. Checked instead with
  counts on which signing key the gateway actually accepted since the rotation (0). A date
  on a record proves when the record was written, nothing about the thing inside it.

- 2026-12-28 (cost figure for a client, the shape that ended the churn): three numbers, not
  one: fixed price, normal month with measured traffic, and all listed problems in one month.
  Name what cannot be capped, and the volume needed to repeat the last scare ("$1,300 needs
  19x today's traffic"). Two setups' fixed prices were still read as "calm day and busy day",
  so say that size and traffic are separate things. A script recomputes the totals.
