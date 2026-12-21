---
name: check-the-pushed-commit-not-the-claim
description: "\"I pushed\" means a commit landed, not that it holds the staged feature. Diff the pushed commit's file list against what was staged before testing the deploy."
metadata:
  type: feedback
---

**Rule:** when Giga says "pushed" after Claude staged files, compare
`git show --name-only <origin/main>` with the staged set before any deploy check or
end-to-end test. Report which files are missing, if any, before saying "deployed".

**Why:** 2026-12-21, two repos, one feature. The backend push held every staged
file. The frontend push was an older, unrelated commit, and the feature's files
were still staged. A deploy check would have gone green, and testing "the feature
on staging" would have tested nothing. The file-list diff caught it in one command.

**How to apply:** `git fetch`, then `git show --name-only --format= origin/main`.
Also run `git status --short`: staged files that are still there were not pushed.
After that, check the CI deploy run for that commit (`gh run list -R <repo>`).

**Signal:** "pushed" / "deployed" / "everything in place?" after a staging handover,
especially across more than one repo.
**Next time:** do the file-list check first, then the deploy status, then the live
contract (for example, grep the served OpenAPI for the new field).
