---
name: read-prod-datastores-by-metadata-first
description: "A 'read-only' scan of a prod table still spends its read capacity: check billing mode/capacity first and answer counts from describe/metrics, never a full scan"
metadata:
  type: feedback
---

**Rule:** before any query against a prod datastore, check its capacity (DynamoDB
`BillingMode`, provisioned RCU; RDS load). For counts and health, use metadata
(`describe-table` ItemCount, about 6 h stale) or CloudWatch metrics, never a scan.

**Why:** 2026-12-10, work repo: to prove a migrated prod table was being written to, Claude
ran a `Select=COUNT` scan. The table was PROVISIONED at 1 RCU, so the scan caused 5
ReadThrottleEvents in the live service's read path. No errors reached users, but it was a
prod impact from a "read-only" check, and Giga had to be told.

**How to apply:**
- "Read-only" means no writes, not no cost: a scan, a big `SELECT`, or a paginated export
  all compete with live traffic.
- Proof of traffic: `ConsumedWriteCapacityUnits` / `ConsumedReadCapacityUnits` sums, the
  service's own Lambda or API metrics, queue sent/received/deleted counts.
- If row-level data is really needed, ask Giga first, use the smallest keyed `GetItem`
  or `Query`, and never export prod rows locally (customer data, [[nothing-leaks]]).

**Signal:** "prove it's being used", "how many items", a scan or count on a prod table.
**Next time:** run `describe-table` (capacity + ItemCount) first and answer from metrics.
