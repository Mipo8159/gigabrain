---
name: userpromptsubmit-block-not-rewrite
description: "A Claude Code UserPromptSubmit hook can add context or block a prompt, never rewrite it; the block reason goes to the user, not Claude; and a stateful gate must end on the next prompt of any kind."
metadata:
  type: reference
---

**In short:** to make a prompt "better before it runs", a hook has two options: add
`additionalContext`, which Claude reads, or block. It cannot replace the text Claude
receives.

**Why:** these come from the live hooks docs (code.claude.com/docs/en/hooks, read
2026-12-15) and a `coach.py` build:
- Blocking: print `{"decision": "block", "reason": …}` with exit 0, or exit 2 with
  the reason on stderr. The `reason` is **shown to the user and not added to Claude's
  context**. Claude Code then appends "Original prompt:" with the user's text, so don't
  echo it yourself.
- Any other non-zero exit does not block, so a crashing hook fails open.
- A gate with state per session (block, then resubmit) must count **the next prompt of
  any kind** as the end. A reviewer found that counting only the next *matching* prompt
  blocked an unrelated prompt typed much later.

**How to apply:** for a rewrite you approve, block with a suggestion the user can copy
and edit, or inject context and let Claude rewrite in-session, where it can read the
repo. A model call inside the hook adds latency, can't see the repo, and sends prompt
text through a second process.

**Signal:** "the hook should rewrite my prompt", or a hook that tracks gate state.
**Next time:** choose between block and inject before designing. Cap the blocks per
session, and close the gate on any following prompt.
