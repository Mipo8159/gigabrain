---
name: test-aws-sdk-v3-request-shaping-offline
description: "Unit tests that stub an AWS SDK v3 client's send() never run its marshalling, so options like removeUndefinedValues go untested. Capture the request with a build-step middleware instead; give the test dummy env credentials, because v3 resolves credentials before the build step (a host with ~/.aws passes, a container without credentials fails)."
metadata:
  type: reference
---

**Rule:** to test how an AWS SDK v3 client shapes a request (marshalling options, serialized body), add a `build`-step middleware that records `args.request.body` and rejects. Don't stub `send()`, which skips the serializer entirely.

**Why:** 2026-12-01, a migration review found `marshallOptions: { removeUndefinedValues: true }` untested: every test replaced `db.send`, so marshalling never ran, and deleting the option kept CI green while a nested `undefined` would have thrown in production. The first version of the fix stubbed the client's `requestHandler`; it passed on the host and failed in the Linux container, because v3 resolves credentials *before* the build step: the host found `~/.aws`, the container found none.

**How to apply:**
- `client.middlewareStack.add(() => (args) => { body = JSON.parse(args.request.body); return Promise.reject(new Error("stop")); }, { step: "build", name: "capture" })`, remove it in `finally`.
- Set `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY` to dummy values for that test and restore `process.env` after; nothing is sent, because the middleware stops the request before signing.
- Prove it with a mutation: flip the option and the test must go red.

**Signal:** a test file that replaces `client.send` / `db.send`, next to a client created with `marshallOptions` or custom middleware.
**Next time:** add one middleware-capture test per shaping option, and run the suite in a credential-less container as well as on the host.
