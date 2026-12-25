---
name: test-a-guide-with-a-fresh-agent
description: "Before trusting a playbook, handoff or runbook, give it to a fresh agent with no other context, have it do the real task, and ask for the gaps. Then run the documented commands from a clean place. The writer can't see what is missing."
metadata:
  type: feedback
---

**The rule:** a guide is done when someone who has only the guide can do the task, not when it
reads well. Give a fresh agent the guide alone, a real task and one extra question: "what did you
have to guess, and what would break?" Fix the gaps, then run the documented steps in a clean copy.

**Evidence (2026-12-25):** a production playbook split into one shared guide plus one file per
channel looked complete to its writer. The fresh agent did the writing part well, but found that
the copied scripts would put the first channel's name on the second channel's end card, that four
folders had to exist first, that an unlisted name would still print "ok", and three places where the rules
contradicted each other. A small setup script then replaced most of the written steps, and running
the copied pipeline in a throwaway folder, with a before/after listing of the original's file sizes
and times, showed that the original was untouched.

**Also from this:**
- One shared guide plus a short file per project beats two full copies, which drift apart.
- Scripts with fixed output paths are single-use. Before a second project uses them, give each
  project its own folder, and make the setup refuse a folder that exists.
- After the fixes, say what was not retested.

**Why:** the writer fills gaps from memory without noticing. See [[prove-the-check-reached-the-change]]
and [[a-test-must-be-able-to-fail]].

**How to apply:** use it when a new session, person or project will rely on the text. Skip it for a
note only this session needs.

**Signal:** "save this experience", "write the handoff", "so a new session can continue", or a
second project about to reuse the first one's scripts.

**Next time:** run the fresh-agent test before telling Giga the guide is ready, and name the test
in the reply.
