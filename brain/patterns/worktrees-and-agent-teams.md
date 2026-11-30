---
name: worktrees-and-agent-teams
description: "How to run a worktree (`claude -w`) or an agent team, what each costs, and the gotchas seen so far. Which one to pick lives in steer-parallelism-and-agent-roles. Checked against code.claude.com docs 2026-10-17 (Claude Code 2.1.302); teams are experimental, re-check the live docs before relying on details."
metadata:
  type: reference
---

**In short:** a **subagent** is a helper that reports back, a **worktree** is a
second desk with its own checkout, and an **agent team** is a meeting: peers
who message each other. The picking rule (smallest that fits) is in
[[steer-parallelism-and-agent-roles]].

| Need | Use | Why not the others |
|---|---|---|
| A focused answer (search, review, verify) where only the result matters | subagent (`reviewer`, `verifier`, `Explore`, `researcher`) | Cheapest. A team adds chatter, a worktree adds a checkout. |
| Two changes that touch files at the same time (backend + UI, a risky experiment) | worktree, one session each | Subagents in one checkout overwrite each other's edits. |
| Parts that must argue: competing bug hypotheses, multi-lens review, a cross-layer feature with an owner per layer | agent team (3–5 teammates) | Subagents can't talk to each other, so nobody challenges a weak finding. |

## Worktrees: a second desk

**Run it** (docs: code.claude.com/docs/en/worktrees):
- `claude -w <name>` creates `.claude/worktrees/<name>/` on branch
  `worktree-<name>`, by default from the remote default branch
  (`worktree.baseRef`: `"fresh"`, or `"head"` to branch from where you are).
- Gitignored files aren't copied: list the ones a run needs (`.env`) in
  `.worktreeinclude` at the repo root, in gitignore syntax.
  When the missing file is a secret, never copy it: a config check (`docker compose
  config`) runs fine on empty placeholders for the gitignored override and secret
  files, deleted right after (2026-11-06; the user's command failed on the
  missing override, and placeholders gave a clean pass).
- On exit a clean unnamed worktree is removed; otherwise you're asked. Resume with
  `claude -w <name> --resume`. Merge like a teammate's branch:
  `git merge worktree-<name>` after review (Giga commits).
- Subagents can get their own: `isolation: worktree` in the agent's frontmatter.
- **Cost:** a cold start (seed it with a 5-line brief), you do the merge, and both
  sessions share one rate limit.

**Gotchas (first `claude -w` session, 2026-10-22, and after):**
- The worktree sits *inside* the main checkout, so config that cascades up the tree
  is read from the parent too. A legacy `.eslintrc.js` without `root: true` failed
  on unchanged code; use `npx eslint --no-eslintrc -c .eslintrc.js …`. Signal: a
  build or lint failure the same code doesn't show elsewhere; run the baseline first.
- The session is isolated: it refuses git commands aimed at another repo
  (`cd ~/other && git …`) and runtime-computed values (`VAR=${VAR:-x} npm …`). Split
  them into plain commands; cross-repo work (a retro commit) may need its own session.
- **Uncommitted worktree work isn't durable.** Removing the worktree deletes it; a
  proven 13-line fix vanished that way (2026-10-22). Before the session ends, run
  `git diff > <project memory dir>/<name>.patch` and name the patch in the handoff,
  or ask Giga to commit locally to the worktree branch (no push).
- **Clean up at merge, and check PRs, not commits (2026-11-12).** Two parallel
  tickets left 13 sibling worktrees, ~60 stale `/tmp` entries and 45 local branches
  in a multi-repo root. `rev-list --branches --not --remotes` reported 20 repos with
  "unpushed" commits, but squash-merge plus deleted remote branches makes every
  merged branch look like that. Ask GitHub instead
  (`gh pr list --head <branch> --state all`): all 38 were MERGED. Clear the rest by
  content (`git cat-file -e origin/main:<file>`). Order: `worktree remove`, then
  `worktree prune`, check out the default branch, `merge --ff-only`, delete the other
  branches, and keep a check script that exits 1 on leftovers. When local edits are
  kept through a fast-forward (stash, ff, pop), a file the remote deleted conflicts
  as modify/delete. Let the deletion win. "Level with origin" is only true as of
  the last fetch: a serial `--fetch` recheck of 75 repos took over 10 min, found 5
  repos behind (49 new upstream commits) and lost 1 SSH fetch. Fetch in parallel
  with a retry, and put the fetch time in the verdict.
  Bulk "update to main" (2026-12-01, 79 repos, parallel `xargs -P 8`, well under
  the serial 10 min): fast-forward only. For a repo on its default branch and clean,
  `merge --ff-only`. Otherwise move the default ref without a checkout:
  `update-ref refs/heads/<def> <new> <old>` (the old value guards the move), only if
  `merge-base --is-ancestor`. Skip a default branch checked out in another worktree:
  worktrees share refs, so moving it desyncs that checkout. Proof: snapshot
  `for-each-ref refs/heads` plus a `status --porcelain` hash before and after, then
  check every moved ref is an ancestor-move of main/master only (33 moves, 0 problems).
- **Leave the reason behind (2026-10-27).** When creating a worktree, put one line in
  the project handoff ("worktree <path>: <why>, remove after <event>") and tell the
  user then. Before calling an artifact's origin unknown, grep `me/scorecard.md`, the
  journal and the handoffs. Before moving work out, check `git status` in the main
  checkout: a dirty main checkout is usually why the worktree exists.

## Agent teams: a meeting

**Turn it on:** `bin/install.sh` sets `env.CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`
(opted in 2026-10-17; `"0"` turns it off).

**Run it** (docs: code.claude.com/docs/en/agent-teams), interactive only (not `-p`):
> "Spawn 3 teammates: one argues the bug is in the cache layer, one in the
> consumer offset handling, one in the DB transaction. Have them try to
> disprove each other, then report the surviving hypothesis with evidence."

- Teammates message each other by name and share a task list
  (`~/.claude/tasks/<team>/`). Display via `teammateMode` (`in-process` default,
  `tmux`, `iterm2`, which needs the `it2` CLI).
- Limits: one team per session, no nesting, a fixed lead, permissions set at spawn;
  `/resume` and `/rewind` don't bring back in-process teammates.
- **Cost:** "significantly more tokens than a single session" (docs). Side effect of
  the flag: named subagents (`reviewer`, `verifier`) may launch as teammates; if a
  background review acts like a teammate, that's why.
- Gain: findings that survived someone else's challenge (the `debug-protocol` step
  "rank hypotheses, test the cheapest discriminating one", run in parallel).
