---
name: slim-a-container-image-by-layer
description: "Make a Node container image smaller: measure layers first, copy only the node binary onto plain Alpine, prune types/maps/browser builds from node_modules in the build stage, then run the full e2e suite on the slim image."
metadata:
  type: project
---

**In short:** measure where the weight is before deleting code. Repo files and test
scripts are usually not in the image at all; the base image and `node_modules` are.

**Why:** 2026-12-25, a request to "remove all the tests to make the build lightweight".
The test scripts were already in `.dockerignore`, and an unused-code scan found almost
nothing. The real wins were in the images: API 221 → 158 MB, web 199 → 172 MB.

**How to apply:**
1. `docker history` for layer sizes, `du` inside the container for packages.
2. Runtime stage: `alpine:<same release as the node image>` + `apk add libstdc++` + a `node`
   user with uid 1000 (volume ownership) + `COPY --from` of the node binary. This drops npm,
   yarn, corepack and headers (about 30 MB). The Alpine release must match, so note that in the file.
3. Prune in the *build* stage; deleting in a later layer saves nothing. Safe to drop:
   `*.d.ts`, `*.map`, `*.md`, an ORM's `browser/` copy, `src/` and `bundles/` folders.
4. Proof on the slim image: e2e suite, by-hand commands (migrate, send-test), one outgoing
   HTTPS call, image resizing. Lazily loaded files fail only when they are used.
5. Say what it does not do: smaller deploys, not faster pages. Node itself (about 130 MB) stays.

**Signal:** "make the build lighter", "clean up before launch", "remove the tests".
**Next time:** show the size table first, then ask what to remove. See [[prove-unused-before-removing]].
