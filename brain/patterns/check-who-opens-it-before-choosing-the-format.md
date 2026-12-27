---
name: check-who-opens-it-before-choosing-the-format
description: "Before building something Giga will send to a person outside the company, settle how that person opens it (account, sign-in, sharing policy, updates) in the first question batch. Prove it with an empty test page or a private window before writing content."
metadata:
  type: feedback
---

**In short:** "I can share it with my friend" is an access requirement. Settle it
before the build, because it decides the format and which account hosts it.

**Why:** 2026-12-24, a language course for a friend. Claude's gate asked about the
voice, goal, scope and start level, but never how the friend would open the page. It was
built as a hosted artifact on a work account. Only after delivery did it come out that the
organization blocks public links, so the friend met a sign-in page. Claude had known the
risk (it built an offline copy "in case") and mentioned it as a caveat instead of testing it.
Cost: about 6 more prompts and a copy moved to a personal account, a move Giga then dropped.

**How to apply:**
- Ask in the first batch: who opens it, do they have an account, should later edits reach
  them at the same link?
- Match the delivery to the answer: no account → a public link that is proven to open, a
  static host, an unlisted video or a file. A file never updates; a hosted link does.
- Personal project → personal account from the start. Work accounts often block public
  sharing, and only an admin can change that.
- Prove it on day zero: Giga shares an empty test page and opens it in a private window.
  Claude can't change artifact sharing, so this is Giga's one click.

**Signal:** "share", "send to my friend", "a link for a client", "a link that never changes".

**Next time:** put "opens without a login in a private window" in the done-line, and test it
before the first page of content. See [[outward-claims-carry-their-proof]].

**Updating a page that is already shared (2026-12-27).** 29 lessons were added to the course
and had to reach the friend at the same link. The build was signed in to the work account; the
page belonged to the personal one, so each access check answered "not found" and the publish
waited at the end for a login switch.
- "Not found" on a page Giga says exists usually means the wrong account, not a missing page.
  Probe write access to the target **before** the build, and hand over the login steps then.
- Don't publish a second copy on the account that works: the friend's link would not change.
- Before overwriting, compare the live files with the local copy by hash (nothing of Giga's
  lost); after publishing, compare again. Upload assets first and the page last, so visitors
  never meet a half-updated page.
- The signed-out look stays with Giga: the host's bot check stops an automated browser.
