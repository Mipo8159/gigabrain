---
name: major-bump-proved-by-side-by-side-run
description: "A major-version bump of a library the code calls in a few places is proved by running the real call sites on old and new versions side by side (npm aliases in a scratch dir), not by reading changelogs or deferring it to its own ticket."
metadata:
  type: feedback
---

**Rule:** when a reviewer asks for a big jump (10 majors of a validation library) on a
change that deploys with no approval step, don't argue "its own ticket" from the
changelog. Install both versions under aliases in a scratch dir
(`"old": "npm:<pkg>@8.4.2", "new": "npm:<pkg>@18.3.2"`), build the repo's real schema
or call against each, and diff the results on the inputs production sends plus the
edges (empty, null, unknown keys, odd ids). Then check the strings the repo's tests
assert, and grep where error text flows.

**Why (2026-12-11, work repo):** a PR body said the library "stays on 8, the upgrade
gets its own ticket" because the merge deploys straight to prod. The side-by-side run
took minutes: 15 of 15 inputs were accepted or rejected the same way. The only
difference was nested error messages gaining the key path, and no test or caller
depended on it. The bump landed in the same PR, the dependency audit went from 3
findings to 0, and a local `any` type shim could be deleted.

**How to apply:** use the call site's exact shape, not a toy one. Add an input that
the old version accepts loosely (braced or uppercase ids). Report the result as
"same results on N inputs; differences: …", and name what the run did not cover
(here, no deployed stack ran the new version until the next staging call).

**Signal:** "bump to latest", a major version jump, or "upgrade gets its own ticket".
**Next time:** write a scratch package.json with both aliases and a parity script
before giving a risk verdict.

Related: [[measure-baselines-in-a-scratch-copy]], [[a-test-must-be-able-to-fail]].
