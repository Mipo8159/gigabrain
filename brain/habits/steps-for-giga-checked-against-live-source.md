---
name: steps-for-giga-checked-against-live-source
description: "Before telling Giga to do something by hand (move a ticket, click a UI path, run a file), check it against the live source: the tracker state, the component that renders the screen, the file on disk. 3 wrong hand-offs in one session, 2026-12-13/14."
metadata:
  type: feedback
---

**Rule:** a "you do X" step is a claim about the world. Check it with one
read before writing it: the ticket's live status and board type, the UI
component's labels and tabs, the file's content.

**Why:** 2026-12-13/14, work repo, one session, three wrong steps for Giga:
- "Move the ticket into the current sprint": the board is Kanban with no
  sprints; a leftover sprint field from an old project misled Claude. Giga
  corrected it with a board screenshot.
- "Move the ticket to In Review": an automation had already moved it when
  the PR opened. One issue read showed it.
- "Pick the URL tab, paste the address": that tab only lists existing
  builds; adding lives under another tab. Claude wrote the path from labels
  remembered earlier, not from the component tree. Giga hit an empty list.
Each cost Giga a round trip and a little trust in the next step.

Repeat, 2026-12-14 (same workspace, a mobile-install check by hand): Claude
guessed which response field held the install link (took a "web page" link
field for the manifest link) and read a 403 from a hand-pasted token as "no
access to that collection". About 8 round trips and "why is this taking so
long? should have been clicks away". Reading the client hook that builds the
download (one grep) showed the real field, that it is fetched only on a click,
and that the account had access all along: 3 more steps, done.

Third repeat, 2026-12-24: the same wrong tab as 2026-12-13. Claude took the
click path from its own older test plan, which still held the mistake, even
though it had just grepped the upload component. Giga found the right tab
unaided. A step file Claude wrote is not a live source; the component that
holds the tabs is. When a wrong step is corrected, fix the file it came from.

**How to apply:** tracker chore → read the issue (status, board, automation
hints) first. UI walkthrough → grep the component's message file and tabs for
the exact labels and which tab holds the action. File to run → `cat` it.
DevTools/API walkthrough → find in the client code which request and field
the UI itself uses, and what triggers it, before naming a field. A 403 from a
token Giga pasted by hand proves nothing about access until the UI's own
session is tried. If the check isn't possible, say "unchecked" on that step.

**Signal:** about to write "move", "click", "open", "run this file" for Giga.
**Next time:** one read per step, then write the step with the real label.
Related: [[sql-handed-to-a-human-to-run]], [[outward-claims-carry-their-proof]].

**Say what the right place looks like (2026-12-25).** Step 1 of an upload guide said to switch
account, but not how to see that it had worked. The file went to the wrong account and had to be
uploaded again; a screenshot caught it before publishing. When one login holds several accounts or
environments, make the first step a visible check ("the logo next to the bell must be X; if it is
your photo, stop"), and ask for a screenshot before the step that can't be undone.

**After a mid-setup provider change, re-check every value by its effect (2026-12-26).** Storage moved to
another provider halfway through a setup. The server's env file still had the old endpoint, and the public
address held the API address. The site was up, so nothing looked wrong. **Next time:** list each setting that
changes with what the right value looks like, then prove it from the running app (host names only,
a login to the bucket, a CORS preflight), never by printing the file.

**Links are steps too: read the page, not the status (2026-12-28).** Claude guessed a vendor's contact address, saw 200 and an
empty title, and sent it; Giga got "404 - Page Not Found" and asked if it was the right company at all. Take links from the site's
own menu, check that the page's text has what you promise, and name the company once with each address's job
("same company: this one is for contact, that one is the login") before sending a second address.
