---
name: tmp-cache-markers-outlive-their-files
description: "A deps cache under macOS $TMPDIR (/var/folders/.../T) lost files overnight while its '.ok' marker and folders stayed, so the cache looked valid and builds failed with 'Cannot find module'; check a real file, not a marker."
metadata:
  type: feedback
---

**In short:** a local gate cached `node_modules` under `$TMPDIR` with a `.ok` marker file. Twice in
two days the build then failed with `Cannot find module 'esbuild'`: the package folders were still
there, the files inside were gone, and `.ok` still said the cache was good.

**Why:** 2026-12-09 and 2026-12-10, a local migration gate's old-build row. The emptied folders all
had the same early-morning mtime, which suggests macOS's temp cleanup removed old files (a guess:
not traced to the cleanup job itself). Each time the fix was deleting the cache and rerunning, and
the first time cost a debugging round.

**How to apply:**
- Keep caches that must survive overnight out of `$TMPDIR` (use `~/.cache/<tool>`), or
- validate content, not a marker: `[ -f "$C/node_modules/<key-pkg>/package.json" ]` before reuse,
  and rebuild when it's missing.

**Signal:** "Cannot find module X" from a cached build that passed yesterday, with `X`'s folder
present but empty.
**Next time:** check the key file in the cache first; if it's gone, delete the cache and rerun
before debugging anything else.
