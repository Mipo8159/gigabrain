---
name: browser-token-tools-can-be-blocked-before-auth
description: "A locally-run tool that reuses a browser session's tokens (Slack xoxc/xoxd and the like) can get an empty 403 that is refused before the token is ever checked. On a managed machine the browser's network path and the CLI's can differ, so valid tokens still fail. Distinguish it from invalid_auth, and treat it as an IT/environment question, not a setup bug."
metadata:
  type: feedback
---

**In short:** when a tool authenticates as the user by replaying their browser
session (e.g. `korotovsky/slack-mcp-server` with `xoxc` + the `d` cookie), an
**empty-body 403** means the request was refused *before* auth, not that the
token was wrong. A wrong/expired token comes back as a JSON body with
`"error":"invalid_auth"` and a 200 HTTP status. Empty 403 = the edge rejected the
client itself.

**Why:** 2026-12-04, setting up Slack MCP on a company-managed Mac. Fresh
`xoxc`/`d` taken from a session that was still logged in and working in the
browser gave `403` with a 0-byte body — from the server, and from plain `curl`
with a browser `User-Agent`. A no-token `api.test` returned 200, so the network
and DNS were fine. The browser reached Slack; the CLI on the same machine did
not. The likely cause (never confirmed, because confirming it meant reading MDM
policy, which the safety classifier stops — see
[[safety-classifier-stops-some-tasks]]) was a managed-device network path the
browser uses and command-line apps don't.

**Later evidence (same week, another session) weakens the network-path guess.**
The same `d` cookie with the token of a *second* workspace the user belonged to
got `ok: true` from the CLI, while the main workspace's token kept getting the
empty 403. That held with the token from `localStorage`, with one copied from a
live request payload, and after dropping the spoofed UA/TLS settings so the
config matched a colleague's working one (only the two tokens). So the CLI's
network path was fine and the refusal was specific to that workspace (or that
cookie/session pairing). A third session ruled out the rest: a single `d`
cookie, a fresh sign-out/sign-in pair, server versions from three releases, VPN
on and off (with the proxy PAC checked: chat hosts went direct). All gave 403.
Remaining suspect: **account type**. The user was a workspace *guest*, and the
colleague for whom it worked may be a full member. Unconfirmed.

**Compare accounts before machines.** When "identical setup works for a
colleague", ask early whether you have the same role/account type
(guest vs member, admin, SSO-only). It costs one message, and it is the one
difference no amount of token or network testing can reach. Here it was found
only after seven ruled-out rows.

**Gotcha: pick the workspace token by team ID, never by domain substring.**
`localConfig_v2.teams` holds one token per signed-in workspace. Matching the
domain with `includes('<company>')` silently picked a test workspace. All
searches then came back empty, and that was the tell. Take the team ID from the
URL (`app.slack.com/client/T…`) and index `teams['T…']`. Check what you got with
`channels_me` before the first real query.

**How to tell it apart, cheapest first (all no-secret, Giga runs them):**
0. Same `d` cookie with another workspace's token: `ok` there means the cookie
   and the network path are fine, and the problem is that workspace.
1. `curl -s -o /dev/null -w '%{http_code}' https://<service>/api/<noauth-endpoint>`
   — 200 proves the network is fine; the block is client- or path-specific.
2. Reload the browser tab: still logged in ⇒ tokens are valid, so the 403 isn't
   them. Logged out ⇒ the service revoked the session (then stop; see below).
3. `curl -4` vs `curl -6` to a no-token endpoint — one working and not the other
   points at an address-family rule.
4. Run the **same wrapper** on a colleague's machine with *their* tokens; or
   their tokens on yours. Isolates machine/network vs account/token.

**Signal:** a browser-session-token tool fails with an empty-body 403 or
`CONNECTION_CLOSED` at startup; the same credentials work in the browser;
"it works for a colleague with the identical setup."

**Next time:** don't keep re-extracting tokens or adding browser-spoof env vars —
repeated failed logins risk the service flagging the account, and each new token
pair behaves the same. Prove the token is valid (step 2), prove the network is up
(step 1), then escalate the difference to whoever owns the device/network, or ask
the colleague whose identical setup works what their machine or network has that
yours doesn't. The clean alternative to browser tokens is a proper app/user token
(Slack `xoxp` from an installed app), which needs a workspace admin.
Related: [[nothing-leaks]] (tokens never transit the chat).

2026-12-23, same root cause at an API gateway: a hand `curl` with a browser login token got
403 three times on three different service paths. Each round was spent doubting the token, the
path or a placeholder id. The gateway's audience policy let browser tokens reach only the
GraphQL and platform routes; direct service routes were refused before any service ran.
**Signal:** every direct call returns the same short 403 body with no upstream status in the
gateway trace. **Next time:** before designing an outside-in negative test, read the gateway's
allow rules for that token type (or look at one gateway trace for the first 403). If the caller
type cannot reach the route, record the refusal as the staging result, keep the negative case
in unit tests, and test the normal path from live traffic instead.

2026-12-30, one URL gave a 403 from three different layers in one evening: the CDN firewall
(caller not on the VPN), the gateway's audience rule, and the service's own new check. Only
the last one proved the change. Claude's first test printed the status code alone, so any of
the three would have looked like a pass.
**Next time:** in a negative test, print the body as well as the code, know the exact text the
service returns (even spacing: `{"message": "x"}` vs `{"message":"x"}`), and call it proven
only when the service's own log has the refusal line. First show that a call reaches the
service at all (no token gives its 401). The same firewall page also explains CI end-to-end
tests that fail everywhere: hosted runners are not on the allowlist.
