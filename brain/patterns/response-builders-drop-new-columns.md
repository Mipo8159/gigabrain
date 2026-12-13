---
name: response-builders-drop-new-columns
description: "In APIs that build responses through hand-written model builders/mappers (fixed field list), a new entity column never reaches clients until the builder copies it; type-check passes, the field is just absent. Grep the response model whenever a column is added."
metadata:
  type: feedback
---

**Rule:** adding a column to an entity is not done until every response
model/mapper that exposes that entity copies it. Type-checking cannot catch
this: the field is optional or the builder simply never sets it.

**Why:** hit twice in one backend: list endpoints returned `creator: null`
(2026-11-22), and 2026-12-13 a new storage-type column never reached the
admin, so a UI branch keyed on it could never run. A background reviewer
caught the second one before any manual test; no compile step would have.

**How to apply:** after adding a column, `grep -rn 'build\(Entity\)\|new <Name>Model\|toDomain' ` for the entity and add the field to each builder (and its API doc decorator). Prove it with one real response (curl or the network tab), not the types.

**Signal:** "the field is missing", "the UI never shows X", a new column plus a
frontend branch on it.

**Next time:** the done-line for a new column includes "field visible in a real response".
