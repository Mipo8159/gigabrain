---
name: answer-shape-short-first-map-for-how
description: "Lead with the short actionable answer; answer 'how does X work / are we using X' with one map table plus an honest gap list"
metadata:
  type: feedback
---

**In short:** give the short answer first, and answer "how does X work"
questions with one table plus an honest list of gaps.

1. **"What do I do" questions: short first.** At most 5 steps or 10 lines, then
   offer the long version in one line instead of writing it. For setup help, numbered
   blocks Giga can paste one at a time, each ending in a "reply done" checkpoint.
2. **"How does X work", "are we using X": a map.** One table (the thing, what it
   does, its status), then an honest gap list: unused, unproven, should have been
   used. Honest status words: "tested by piping JSON, not yet fired live" beats "the
   hook protects you".
3. **Unfamiliar infrastructure: one sustained analogy beats jargon** (2026-10-20, VPN
   and port forwarding as a building: street address, guard, tunnel, numbered
   windows; Giga reasoned with it straight away), closed with a who-reaches-what table.
4. **A message for a third party carries only what they alone can answer** (a draft
   to a client's IT went from 8 questions to 3).
5. **A "done" report is short-first too:** first line = what changed in everyday
   words, then one line of proof, then where it stands; jargon and tables after
   (2026-10-22: "I don't understand what is going on here, simplify").
6. **Long background runs:** every update opens with the running verdict and its
   count ("19/26 done: 0 regressions"); harness repairs collapse into one line ("3
   fixes to my scripts, no repo touched") unless they change confidence (2026-10-28:
   repair news read as scope creep, "I never asked to fix anything").
7. **Guided UI hand-offs by screenshot:** one action per step, one path; alternatives
   only in a fallback line ("if empty, send me what it shows") (2026-11-02: two
   offered paths → "what to run where? I got confused").

8. **Several deliverables for several places: number them by destination.**
   "1. Paste in THIS session", "2. Paste in a NEW session (run X first)", each with
   its block right under the heading. Track letters (A/B) and "this/other session"
   read as ambiguous (2026-12-16: "too ambiguous for me, could you give them as 1.
   and 2."). After a multi-agent flow, re-ground before the next ask: a 5-line
   "where things stand" picture (who did what, what is done, what waits on you, in
   order) before any table. The same session ended in "I do not understand what is
   going on here", the second time this exact phrase came back (first 2026-10-22,
   item 5), so it is the shape of the turn, not one long answer.

**Why:** Giga checks their mental model before acting. A wall of prose gets sent
back (2026-10-01, 10-19 "simple steps" asked twice). A map without gaps hides the
difference between "only instructed" and "actually enforced or proven".

**Plain words before mechanism names (2026-11-10):** "cancel the stuck staging
run so the queue frees up" took three follow-ups ("why staging? didn't I ask
for prod?", "what do staging and prod have in common?"). What landed: one
concrete picture first ("one merge starts ONE run that holds both the prod and
the staging jobs; the run only ends when both end; only one run at a time"),
then the fix. When a CI/infra term (queue, concurrency group, environment gate)
is about to carry the explanation, say the picture in everyday words first.

**Signal:** a long first answer forming, a report about to open with a table or
internal names, Giga asking "where are we?".

Related: [[giga-wants-argued-recommendations]], [[visual-learner-diagram-first]].

**Read "show me X" against recent work first.** When X names both a system and something
we made for it this week (a PR, a ticket, a plan), the made thing is the likely target: give
its link and status in one line, then offer the map. 2026-12-01: "show me the infra for
<service>" got a 30-line architecture map; Giga meant the infra PR filed that morning
("I meant the infra PR we created, link it"). One `gh pr view` would have answered.

2026-12-08: "this is too much to read for me, while I am working on parallel on other tasks.
keep it simple" after a 5-step plan. When Giga is multitasking, a status/next-step answer is a
≤5-row table or ≤5 lines with the one action first; the rest waits for "details".

2026-12-11/12: three asks in one session to make a decision reply plainer ("simplify and
shorten the verdict", "simplify this reply", "explain each four, in simple explanational
details"), each after a reply that put options, costs and jargon (changeset, Retain, href) in
the first pass. When Giga must choose between options, write each option as "what it is →
what happens → why it's fine → the alternative", in plain words, from the first reply.

2026-12-23: late in a long staging session, three replies in a row carried a table plus
several sections; Giga answered "please simplify. This context is too much … I cannot follow
that much." The next reply was 6 lines (answer, three steps, one question) and the work moved
again. During hands-on steps (approve, run, paste), reply with the answer, the one action and
at most one question; findings that don't change the next action wait until asked.
