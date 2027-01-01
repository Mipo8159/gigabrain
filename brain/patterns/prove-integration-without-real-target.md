---
name: prove-integration-without-real-target
description: "How to prove a third-party send (push/email/payment) works when no real target (device token, inbox, card) is available: build the production image, run the provider's dry-run against a broadcast target, read the error order, and check researcher claims against the installed SDK's typings."
metadata:
  type: project
---

**In short:** "it builds and the unit path ran" is not "it will work when deployed". Prove
it in layers: packaging, a provider dry-run, error ordering, infra checks,
offline validation.

1. **Packaging:** build the real production Dockerfile locally. A `npm ci --only=production`
   stage, a Node version floor (firebase-admin 14 needs Node ≥ 21) or a generated
   package.json can drop a dependency that dev mode had. Then run a one-liner inside the image
   (`docker run --entrypoint node <img> -e "require('<pkg>/<subpath>')"`).
2. **Provider dry-run to a broadcast target:** e.g. FCM `sendEach(msgs, true)` to a *topic*.
   It goes through full auth, IAM and payload validation with no device and no delivery.
   That proves credentials and payload together.
3. **Error ordering as evidence:** a malformed target that comes back `INVALID_ARGUMENT`
   means auth already passed. Bad credentials fail earlier (401/403). Log `error.message`,
   not just the code, so a payload error and a target error can be told apart.
4. **Infra in parallel:** a read-only verifier agent checks outbound network access (subnet route to NAT/IGW, security group),
   secret IAM (`simulate-principal-policy`), and that a sibling system already sends
   successfully with the same credentials.
5. **Researcher answers marked "doc-knowledge" are hypotheses.** The installed SDK's `.d.ts`
   JSDoc mirrors the API reference. On 2026-10-02 it corrected the claim "unknown Android
   channel = notification dropped" (actually: FCM falls back to the manifest channel).
6. **Local-only layer, when no external call is allowed** (2026-10-05): run the SDK's own
   payload validator offline on the exact message the service builds, plus a **control case**
   it must reject (FCM: a numeric `data` value), so the check can't pass vacuously. A queue
   with `removeOnComplete` keeps no payload, so capture the job as written with `redis-cli MONITOR`.
   Use targets with no tokens so the worker ends with `sent:0` and nothing leaves the machine. An ORM getter can be what keeps an INTEGER id a
   string in the payload. Name it, because deleting it breaks every send silently when the
   send errors are swallowed.
7. **"Is it ready to give to the client?" means the end user's whole path, not the artifact.**
   2026-10-15: the downloader itself was fine (tests, reproducible builds), but the gaps were
   outside it. The server listened on localhost only, so the client's PC couldn't reach it.
   The bundle's import guide named match columns the CSVs didn't have. Deal products sat in a
   file the import wizard can't link. Walk the path step by step: the user's machine, the
   network to the server, the data, the import in the target system, the docs. Check each claim
   in a guide file against the actual output (headers, column count).
8. Unprovable without a device: OS display (foreground handling), the iOS APNs key in the
   provider console, and real token validity. Name them as owner-side checks.

9. **Bundled services: run the built artifact** (Aug 2026, merged from
   prove-the-built-artifact-runs). `tsc` + packaging green proved nothing three times:
   esbuild drops `design:paramtypes`, so constructor DI (tsyringe, Inversify, Nest)
   resolves `undefined` (fix in the build layer, e.g. an SWC esbuild plugin); a middy
   4→7 upgrade broke GETs with no body; two "can't upgrade past X, it's ESM-only"
   ceilings were false. After a build-config or dependency change, invoke the built
   bundle once per handler shape (GET no body, JSON POST, scheduled event, authorizer),
   assert injected deps are defined, and build+run the newer version before writing
   any version ceiling.

**Device-only flows (2026-12-14):** to prove a server-built mobile install
manifest with no phone, upload a synthetic artifact that holds only what the
server parses (an app archive zipped with just its metadata plist), through
the real UI, so the server runs end to end. Then fetch the install link's
manifest and lint it with the platform's own parser (`plutil -lint`, read the
title back). Name the file after the hostile test value when the upload takes
its name from the file name. Report "device install not run" as its own gap.


**Whole-server move (2026-12-25):** rehearse on a local container with the *target's*
OS packages (same web server, runtime and database versions), not with whatever images
are handy. Load the real dump with the network off, stub the outside services, run the
payment suite, then compare table checksums after a backup and restore. Add cloud
`--dry-run` calls for permissions. Also drop packets to one dependency instead of
refusing them: a missing VPN looks like a 10-second hang, not an error. Report
simulated services as "not proven".

**A green suite does not clear a newer runtime (2026-12-25, same move):** a newer major
runtime passed the whole 45-check payment suite and was recommended, but crashed 6 admin
pages and every product page with a missing price. Before recommending a version, crawl
**every** public and admin page on it, run the original code on the same replica as the
control, and compare with the live site. For a short-lived stopgap, keep the major version
the code already runs on. **Signal:** "do we need the exact version?" **Next time:** crawl
first, recommend after.

**A live page Claude can't open (2026-12-24 → 2027-01-01):** saving was tested only
against a simulated database, because the host asked for a human check. Empty storage
later proved nothing: it looks the same when saving is broken and when nobody has used
the page. Once the owner had used it, one read of the page's own stored data settled it.
**Signal:** "tested locally, not on the live page". **Next time:** ask the owner for one
real action, then read the stored record. Until then, say "not proven", not "broken".

**A payment provider rejects your own test account (2026-12-31):** send the identical
request through the provider's public demo account as the control, and vary amount and
method on yours. Read which layer answers: "invalid signature" is a wrong key; a page that
opens with your shop's name and then says "merchant configured incorrectly" is account
setup, which only the provider can fix. Hand them the request ids and stop retrying.
Also read the provider's go-live conditions *before* ordering the steps: here they wanted
the finished site and test payments (card and both phone wallets) before live mode, so
"wait for activation, then install" was backwards. Copy the way the live server runs the
code too (separate worker process or inside the web server), not only its version.
**Signal:** "did I give you a wrong key?" **Next time:** demo account first, then answer.
