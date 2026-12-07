---
name: clone-tenant-content-read-unique-fks-first
description: Copying content rows into another tenant/region of the same DB: unique FK columns decide what must be duplicated vs shared; a target-empty guard makes the dry run and the real run the same script.
metadata:
  type: project
---

**Rule:** before cloning rows (courses, lessons, media…) into another tenant or
region of the same database, list the UNIQUE constraints on every FK column you
will copy. A unique FK (`cover_id UNIQUE`, `content_id UNIQUE`) means the target
row needs its **own duplicate** of the referenced row, including any child row with
its own unique FK (a video rendition with a unique `media_id`). A non-unique FK
can be **shared**.

**Why:** 2026-12-08, a work repo. Seeding an empty English region from a Spanish
one: course covers and reel videos and covers were unique, lesson videos weren't.
Reading `pg_constraint` and the unique indexes first gave the plan: 63 media rows
duplicated (with their rendition rows), lesson media shared. Without that step the
first INSERT would have failed mid-transaction. Also checked: nothing in the code
deletes the underlying storage objects, so shared files survive a later delete of
the copy.

**How to apply:** one transaction; first assert the target is empty
(`RAISE EXCEPTION` otherwise) and every sequence is ≥ `MAX(id)`. Write a temp
`old_id → new_id` map so links (section ↔ course, lesson → course) remap. Run it
with `ROLLBACK` to show counts and samples, then the same file with `COMMIT`.
Write the undo from the committed `RETURNING` ids (see
[[stale-serial-after-explicit-id-seed]]). Skip rows with per-owner invariants
(one channel per creator).

**Signal:** "copy / move content to the new region / tenant / market".
**Next time:** query unique constraints and FKs → decide share or duplicate per
column → guarded dry run → commit → undo from real ids.
