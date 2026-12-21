---
name: answer-open-questions-yourself-first
description: "Before listing questions for Giga or another team, try to answer each with the read access already in hand (code, history, metrics, cloud read-only); hand over only what truly needs someone else, with why."
metadata:
  type: feedback
---

**Rule:** an open question in an analysis is a task, not an output. For each one, try
the read-only sources already available (code on main, git history, tracker, metrics,
read-only cloud calls via a script Giga runs). Hand over only what is left, with the
reason no source answers it and the one command or person that would.

**Why:** 2026-12-20/21, work ticket analysis: the verdict ended with questions for
owners. Giga pushed back three times: "could we answer all these questions ourselves?
don't we have that reach?", "could we not find the answers on our own?", "why is that a
problem? could we not investigate this ourselves?". Each time, metric counts and a
read-only script Giga ran answered the question within minutes.

**Evidence 2026-12-21:** Giga set the bar outright: a question to the ticket's author or
DevOps must be "huge and groundbreaking"; small ones come back as "look at the plan / follow
the known pattern" and cost days. A precedent-triage agent (sibling tickets, closed tickets
that fixed the same class of bug) marked 0 of 8 open questions blocking. What the owners
still needed went into the PR's "Not in this PR" list and a ticket comment as facts, not asks.

**How to apply:** after drafting open questions, mark each `answered (source)` /
`answerable with <access>` / `needs <person>: why`. Work the middle column before
handing over: write the query or script, and say which ones need Giga to run them.

**Signal:** a verdict, plan or ticket draft that ends in "questions for X" or "to confirm
with owners".

**Next time:** ship the questions with the middle column already worked, not empty.
