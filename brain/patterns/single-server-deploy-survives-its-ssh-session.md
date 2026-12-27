---
name: single-server-deploy-survives-its-ssh-session
description: "Deploying Docker Compose to one server over SSH from CI: run the deploy detached, keep a 'last proven' release (images AND config), dump the DB first, probe real pages, and test each failure before going live."
metadata:
  type: feedback
---

**Rule:** a deploy script that CI runs over SSH must finish or roll back even if the
SSH connection dies, and rollback must restore config files as well as images.

**Why:** 2026-12-26, side project (one small server, images built in CI). The first
version worked, but the reviewer found that a dropped connection skipped the
rollback, that rollback restored images but not the compose/proxy files, that the
DB dump could be skipped, and that health checks passed while pages were broken.
All were fixed, then proven on an isolated copy of the stack.

**How to apply:**
1. Upload to an `incoming/` folder; start the deploy with `setsid`, log to a file, and
   let CI follow the log.
2. Take the DB dump first; no dump, no deploy.
3. Probe real pages, not only container health. Only after that, copy images' tags and stack
   files to `good/`. Rollback uses `good/`, not "the previous one". The probe's own
   success test must match the *real* production response: 2026-12-27 a go-live auto-
   switched-off because the check accepted only `200` while a product URL legitimately
   `301`-redirects — a healthy deploy rolled itself back on a false alarm. Follow redirects
   or accept the real status set, and confirm the "failing" response also occurs with the
   change off before treating it as a fault.
4. Rehearse on a copy: new version crashes, home page returns 500, a setting is
   missing, the SSH client is killed, the DB is down, an image doesn't exist.
5. Put the switch that turns deploys on (a repo variable) last, and say plainly that
   from then on a push to the main branch is a live release.
A rollback doesn't undo a DB migration: keep migrations compatible with the old version.

**Signal:** "deploy it on one server/droplet", a workflow step with `ssh host ./deploy.sh`.
**Next time:** start from this list instead of adding it after review.
Related: [[merge-can-be-a-deploy-pin-the-abort-line-first]], [[slim-a-container-image-by-layer]]
