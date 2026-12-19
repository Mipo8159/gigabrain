---
name: researcher-agent-returns-text-not-files
description: "The `researcher` agent has no Write or Bash tool: a brief that tells it to write a file gets the content back in its reply instead. Ask for the text, and let the main session save it."
metadata:
  type: feedback
---

**Rule:** never ask the `researcher` agent to write a file. Ask it for the content
in its final reply (with the target path named), and save it from the main session
or from a write-capable agent.

**Why:** 2026-12-19 (personal curriculum, T2 track): two researchers were briefed to
write `BRIEF.md` / a research note to disk. Both did the research well, but neither
could save it (its tools are Read, Grep, Glob, WebSearch, WebFetch, context7). Both
pasted 100–220 lines into the reply instead. The downstream agents (lesson, exams,
videos) waited until the main session wrote the files by hand. No harm this time,
but a fan-out that starts dependent agents on "the brief is at <path>" would read a
missing file.

**How to apply:** in the researcher prompt, say "return the brief as your final
reply; I'll save it to <path>". Save it before launching any agent that reads that
path. If a file *must* come from an agent, use `general-purpose`.

**Signal:** a brief for `researcher` that contains "write to", "save to" or a path.

**Next time:** replace "write it to <path>" with "reply with it; the main session
saves it to <path>".
