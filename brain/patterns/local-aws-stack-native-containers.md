---
name: local-aws-stack-native-containers
description: "Run a planned serverless AWS app locally with native containers behind adapters (Postgres, an S3-compatible store, plain Node servers), not an AWS emulator; what that proves, what it doesn't, and the storage-image licence traps found 2026-11."
metadata:
  type: project
---

**Rule:** before an AWS account exists, run the same handlers against native containers and swap only the
adapters (SQL client, blob store, auth, event source). An emulator is worth it only when the thing under
test is the AWS wiring itself.

**How to apply:**
- API: one framework app, a Node server locally and a Lambda entry file in the cloud. Ingest: a polling watcher
  locally, the bucket event in the cloud, both calling one `ingestRun`.
- Object store, as checked 2026-11-20 (recheck, this moves): the MinIO community edition is source-only since
  2025-10; LocalStack needs a token and its free tier is non-commercial. RustFS 1.0.6 worked. Set
  `RUSTFS_REGION`, or creating a bucket in another region is rejected.
- Three run modes: `replay` (a recorded sample, no VPN), `sync` (one real run), `live` (timer). The first
  keeps work possible when the real source is unreachable.
- e2e runs in a **throwaway compose project** with its own ports and volumes, never on the dev data.
- Say what it does not prove: IAM, cold starts, the managed SQL API's limits, event delivery.

**Why:** 2026-11-20: the whole flow (exporter → S3 → ingest → Postgres → API → web) ran locally in one session,
19 unit + 10 integration tests and the e2e twice, with no cloud account. The real-source run is still unproven.
**Signal:** "something like localstack", "test locally until we push".
**Next time:** list the adapters first; if there are more than ~5, the emulator deserves a second look.

Related: [[prove-integration-without-real-target]], [[incremental-export-cursor-only-advances-on-complete-runs]]
