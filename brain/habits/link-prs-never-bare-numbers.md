---
name: link-prs-never-bare-numbers
description: "Giga wants every PR and ticket shown as a clickable link named by its ticket key, never a bare '#57'; status lists show only Giga's own items, in deploy order"
metadata:
  type: feedback
---

**Rule:** when naming a PR or ticket to Giga, write the ticket key and a clickable URL
(`[TICKET-123 staging switch](https://…/pull/178)`), never `#178` or "the second PR".
In status tables, list only what Giga owns, in deploy order, with each status beside it.

**Why:** corrected again on 2026-12-09/10 ("please link the PRs instead of #57 and similar
titles"; "remove non-mine PRs … leave only those created by me"; "put the PRs in their
deploy order") even though a project memory already held the rule. Several PRs across
several repos all look the same as bare numbers, and Giga opens them straight from the
terminal.

**How to apply:** before sending a reply that names a PR, scan it for `#\d+` without a
URL. A first mention gets the full link, and later mentions can use the key.

**Signal:** a status answer, a PR list, "what's next", any reply that names a PR.
**Next time:** link + key on first mention; filter the list to Giga's own items.
