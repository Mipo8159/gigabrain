---
name: steer-parallelism-and-agent-roles
description: "For any multi-part task, propose the concrete split up front: which phase runs in a background task, which in a worktree, which in a subagent role (analyze / fix / test / review)."
metadata:
  type: feedback
---

**In short:** at the start of a multi-part task, say exactly which parts run
in the background, in a worktree, or in a subagent, and launch your share.

Giga asked for this on 2026-10-02, and wants to learn it: worktrees,
background tasks, separate agent roles. A one-line "this could run in a
worktree" is not enough.

**Why:** in a debugging session with two bugs in two repos, everything ran one
after another in one context. Two log searches hit the 2-minute foreground
timeout before being moved to the background. A connection to a private
database hung for 2 minutes. The UI half (a 6-line change in a second repo)
waited for a backend investigation it didn't depend on. Giga rated the session
about 7/10 and named this as the gap. The same day it worked once: a `verifier`
checked cloud infrastructure and a `researcher` checked provider behaviour in
the background while Claude built the production image. Three layers finished
in one pass, saving ~9 minutes of checks in a row. Giga's standing ask since
then: "always squeeze the most out of agents, skills and hooks."

**How to apply.** In the first reply to a multi-part task, add a short "Split"
block that maps each phase to a tool. Then launch the parts that are Claude's
to launch:

| Phase | Default tool | Notes |
|---|---|---|
| Broad analysis (logs, many files, docs) | `Explore` or `researcher` subagent, or Bash with `run_in_background` | Anything that may take over ~60 s or floods the context. Keep the conclusion, not the dump. |
| Narrow analysis (one code path) | main session | Subagents start cold; not for a 3-file read. |
| Fixes in independent halves (backend repo vs UI repo) | a separate worktree that Giga launches: `cd <repo> && claude -w <task>` | Name the moment and the command. Giga launches it so they practise it. |
| Test / verify | `verifier` subagent in the background, or a one-shot `claude -p` | Reruns the original repro plus one nearby case. Reports VERIFIED, FAILED, PLAUSIBLE or BLOCKED. Use it before saying "confirmed". |
| Review | `reviewer` subagent in the background | Diffs over ~100 lines, or touching auth, money, data or infrastructure (CORE.md rule). Pass it the ticket/spec whenever one exists: on `bin/eval-intent` (2026-10-12) reviewer without spec caught 4/7 business gaps, with spec 7/7, the purpose-built `intent-reviewer` 6/7. Use `intent-reviewer` only when its report shape is the deliverable. |
| Parts that must argue (competing hypotheses, multi-lens review) | agent team, 3–5 teammates | Experimental, costs several times the tokens. When to pick it over a subagent or worktree: [[worktrees-and-agent-teams]]. |

Rules:
- **Check access before the first probe:** SSO login fresh, VPN or bastion for
  private databases, browser extension connected. Ask for all of them in the
  opening question batch, not one at a time as each fails.
- **Isolate parallel agents.** Give each one its own work dir named after its task,
  absolute paths only. 2026-10-14: 3 lesson builders shared one scratchpad; one
  ran another's script, whose unset `$S` created `undefined/figs/` inside the repo
  (caught and removed by the agent; the repo stayed clean). 2026-10-15: 14 exam
  writers shared one scratchpad and one overwrote another's `patch.py`. The rule
  existed but was not in the prompts, so put the dir in each prompt.
  Third time 2026-12-20 (curriculum build): two background agents briefed without a
  dir wrote to one scratchpad and one overwrote the other's exam generator (output
  survived by luck). The rule was known and still skipped: the dir goes in the brief
  template, every spawn. Same session: Claude treated an agent as finished before its
  completion notice arrived and went digging in its transcript (empty). Until the
  notice lands, the agent is "still running"; never act on a guessed result.
  The same goes for shared host state: 2026-11-09, 8 sync agents ran the repos' stock
  test scripts, which use fixed docker names (`db`, `lint-target`); two deleted each
  other's containers and one ran `docker volume prune -f`. Each brief must say: unique
  container/volume names (suffix the task), never prune or remove what you didn't create.
- **Give a reviewer the requirement as written, not your summary.** 2026-11-25: a
  condensed ticket brief turned "either A, or B plus tests" into "A plus tests", and
  the intent reviewer reported a should-fix the ticket never asked for (caught by
  re-reading the ticket). Save the source text to a scratch file and point the agent at
  it; if you must condense, keep every either/or and "prefer" word.
- **A file contract makes a two-session split work (2026-12-16, first real worktree run in
  parallel with a main session).** One STEPS file gave each lane numbered steps, each with
  "Done when" and "Stop if". The sessions shared state only through 4 files (decisions,
  preflight, code status, rollout). The code worktree ran 7 steps alone to 2 local commits
  (tests 714 → 805, red-first proven by mutation) and stopped exactly at the one decision it
  had been told not to guess. The coordination lane drafted messages meanwhile. Before
  advising on the next move, the main session read the other lane's status file and found
  it already done, so it didn't repeat the 11-17 stale-state miss. Cost: two copy-paste
  prompts confused Giga until they were numbered by destination ([[answer-shape-short-first-map-for-how]] item 8).
- **Two sessions on one task: read the other's latest state before answering.**
  2026-11-17: one session taught and answered questions while a second one ran the
  read-only checks for the same ticket. The first gave answers from its own older
  reading (a secret "only in old CI", DB and event permissions "needed", an SSM line
  "to confirm"). The second had already shown these were wrong or out of date in its
  draft and handoff. Before stating the
  state of shared work, `ls -t` the task's tools dir and read the repo handoff; say
  which session's artifact the answer comes from, and point to the newer one.
- **Two sessions drifted onto one deliverable without anyone noticing (2026-12-25).** One session
  held a script waiting for approval while another, opened for a related goal, took newer feedback on
  the same video and started its own version 3. Giga noticed, not Claude. What untangled it:
  `ListAgents`, then only the typed text and answers from the other transcript, the user feedback
  sorted **by time** (newest wins, conflicts named), one owner session, a `HANDOFF.md` beside the
  files, and a message to the owner. The other session then stops editing. Moving to a new session
  would have lost the running work. **Next time:** before starting a new version of a shared
  file, look for a live session in the same folder.
- **A builder agent's own review is not the independent review.** 2026-12-19:
  two lab-builder subagents each reported "reviewer ran, all findings fixed";
  a fresh `reviewer` given only the files and the requirement then found 5
  should-fix items in each (gate passing without the index, a spend cap that
  missed failed-judge costs, wrong learner code passing every test). The builder's
  reviewer was briefed by the builder, so it shared its blind spots. **Next time:**
  run `reviewer` from the main session on the final files, after the builder
  reports, and rerun the done-check yourself after its fixes.
- **Have agents write the report to a file.** 2026-11-09: 5 of 8 background reviewers'
  results were cut off mid-findings in the idle notification (even at a 40-line cap), costing a
  resend round each. Put `write your final report to <scratch>/<name>.md, reply with the path`
  in the brief. And verify before relaying: 2 of ~20 agent claims were wrong (a key-prefix
  guess, a DB-scheduled-job guess), both caught by a one-line code check.
- **Pick the smallest tool:** default to a subagent; move up to a worktree only when
  **files collide**, and to an agent team only when the **parts must disagree**
  (how-to and costs: [[worktrees-and-agent-teams]]). Giga launches worktrees; Claude
  launches subagents and teams. Long unattended runs: [[unattended-runs-keep-mac-awake]].
- **Argue the split.** Parallel work has costs: agents start without context,
  merges can conflict, and it takes Giga's attention. Say which part stays in
  order and why. A small fix in one file gets no worktree.
- **The agent definitions** live in `gigabrain/global/agents/`: `researcher`,
  `reviewer`, `verifier` (added 2026-10-02, after Claude called a diagnosis
  "confirmed" too early) and `intent-reviewer` (2026-10-12). Propose a new role only after a session shows it
  would have been used, never in advance. A new review agent must beat `reviewer` + spec
  on the same eval, with a negative control, before it joins a workflow.
- How agents are discovered and overridden, and how to prove one loads: see
  [[claude-config-changes-need-human-installer]].

Related: [[working-style-interview-then-autonomous-loop]] (the split belongs in
that one up-front interview), [[giga-wants-argued-recommendations]].

**A lock only works if every session takes it: put it in the shared tool, not one
prompt** (2026-12-19, 4 parallel curriculum sessions): one track wrapped its CPU-heavy
video renders in a `mkdir` lock; the other tracks never heard of it and ran about a
dozen renders at once, so the locked renders queued ~20 min. When parallel sessions
share a local resource (renderer, DB, port, GPU), put the serialisation inside the
shared script or the shared contract every brief reads, before launching the sessions.
