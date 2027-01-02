---
name: eval-test-set-written-by-someone-else
description: "The builder's own eval cases are too easy. Have a separate agent write the final test set from the label rules alone, a second one label it blind, freeze, then run it once. 2027-01-01: 35/36 on own cases, 35/40 on sealed ones, and the main failure type appeared only in the sealed set."
metadata:
  type: feedback
---

**Rule:** before writing a prompt, write the label rules. Tune on your own cases, but
judge on cases written by someone who never saw the prompt, run once after freezing.

**Why:** 2027-01-01, a chat-to-order extractor. The small model scored 35/36 on the
builder's cases after one prompt round, then 35/40 on a sealed set from another agent.
Its main failure, size slang, wasn't in the builder's set at all. The sealed run also
showed that the builder's design did **not** measurably beat one good prompt (p = 0.63).

**How to apply:**
1. Write label rules and a comparison plan (which pair, which test) before any model call.
2. One agent writes the test cases from the rules and data only; its report must not quote them.
3. A second agent labels the unlabelled chats blind; settle disputes on the rules alone.
4. Check the file with your own script that prints counts, not cases.
5. Hash prompts and code, run once, report every system and the silent errors. After that
   the set is spent: a prompt change needs new cases.

Limit: if models write both cases and labels, full agreement shows consistency, not truth.

**Signal:** "how good is it?", a prompt or model comparison, a score above 90% on your own cases.
**Next time:** start the case-writing agent before writing the first prompt.

Related: [[a-test-must-be-able-to-fail]], [[import-knowledge-on-demand]].
