---
name: unanchored-gitignore-hides-source
description: "A .gitignore line like `media/` matches a folder of that name at any depth, so source files silently never reach the repo. List ignored files under the source folders before a first push or a first CI build."
metadata:
  type: feedback
---

**Rule:** anchor ignore rules for data folders with a leading slash (`/media/`,
not `media/`). Before a repo's first push or first CI build, list what git ignores
inside the source folders.

**Why:** 2026-12-26, side project: `media/` was meant for a local data folder at the
root, but it also hid 7 source files in an API module of the same name. Every local
build passed, because the files were on disk. A build from a fresh clone (CI) would
have missed them.

**How to apply:** `git ls-files --others --ignored --exclude-standard -- apps packages src`,
skip `node_modules` and build output, and explain every line that is left.
`git check-ignore -v <file>` names the rule that hides a file. The full proof is a build from a fresh clone.

**Signal:** first push of a project that was built locally, "works here, module not
found in CI", or a data folder that shares its name with a code module.
**Next time:** run the listing before handing over the push commands.
Related: [[check-the-pushed-commit-not-the-claim]]
