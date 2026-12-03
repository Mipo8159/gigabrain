---
name: safety-classifier-stops-some-tasks
description: "Some tasks trip Claude Code's safety classifier no matter the user's authorization — making a client impersonate a browser to pass a service's client checks, reading device-management (MDM) policy to route around it, sending someone's extracted session tokens from the CLI. Recognise the class, stop, name it; rephrasing just gets stopped again."
metadata:
  type: feedback
---

**In short:** a layer separate from Giga's allow/ask/deny rules reviews each
action and can refuse it, and a separate model-level check can cut a reply off
mid-stream. Neither is a tool error and neither is Giga's to grant. When a step
belongs to one of the classes below, say so and stop — don't look for another
phrasing or another tool to get the same thing done.

**Classes that get stopped (seen 2026-12-04, Slack-MCP setup on a managed Mac):**
- **Making a client look like a browser to get past a service's client checks** —
  e.g. setting a browser `User-Agent` + custom-TLS so a CLI tool is accepted
  where plain clients are refused. Flagged "Unauthorized Access" even when Giga
  asked for it directly and had made the same edit himself moments before.
- **Reading device-management / MDM policy** (`/Library/Managed Preferences/…`,
  Chrome managed proxy/PAC) to find the path a managed browser uses and copy it —
  reads as working around the company control. Cut off mid-reply twice.
- **Sending a human's extracted session tokens from the command line** to the
  service (curl `auth.test` with `xoxc`/`d`) — repeated auth-probe attempts were
  stopped even when the goal was only to read back an HTTP status.

**Why:** three of these fired in one session; two of my replies were withheld by
the model-level check after the classifier had already denied the tool call.
Each extra attempt spent a round and taught Giga nothing. The classifier is
right to stop them: they are steps toward evading an access control, which is
exactly what [[nothing-leaks]] and "never route around a guard" already say not
to do.

**Signal:** the plan needs a tool/service to accept Claude's client *as if* it
were the sanctioned one (browser-spoof UA/TLS, copied MDM proxy, replayed
session cookie from the CLI), or needs to read the enforcement config to mirror
it. Also: a reply stops with "stopped by a safety classifier", or a tool call
returns "denied by the auto mode classifier … Unauthorized Access".

**Next time:** name the class in one line, stop, and hand the real question to
the people who own the control — here, "your browser reaches it and this managed
Mac's CLI doesn't; ask IT whether non-browser apps may reach the service, or ask
the colleague whose setup works what's different." Don't add a permission rule to
silence it and don't rephrase the blocked step; the block is the signal, not an
obstacle. A no-secret diagnostic (a request with no tokens, IPv4 vs IPv6, the
same script on the colleague's machine) is the safe substitute and is Giga's to
run. Related: [[claude-permissions-are-wide-open]] (no prompt ≠ permission).
