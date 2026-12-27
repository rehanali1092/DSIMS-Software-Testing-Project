# DSIMS Phase 2.1 Fixture Review Package

**Review state** · Definitions and scripts prepared. Database loading, clearing, resetting, and scenario execution await explicit approval.

Start with the [complete synthetic data review](Synthetic-Test-Data.md). The [approved Test Plan](../Test-Plan.md), [Static Testing Report](../static-testing/Static-Testing-Report.md), and [Phase 1 readiness record](../environment/Test-Data-and-Readiness.md) supply the baseline, finding references, and isolated target. The application revision is `5a7bed38b15f005bcc971c1848d5f8ddbd7f8448`.

The [Black-Box Fixture Verification Report](../black-box-testing/Fixture-Verification-Report.md) maps all 324 case IDs to these definitions and identifies the controlled states still needed before execution. The [approved FR-F01 and FR-A08 clarifications](../black-box-testing/Requirement-Clarifications.md) are reflected in the synthetic data review and input catalog.

| Location | Review material |
| --- | --- |
| `data/` | Exact core records for campuses, departments, students, administrators, complaints, feedback, and notifications. [Auth scenario methods](data/auth-scenarios.json) define token preparation without including credentials. |
| `black-box-inputs/` | [Request vectors](black-box-inputs/input-vectors.json) for partitioning, boundary and robustness checks, worst-case combinations, decision tables, and state transitions. |
| `white-box-fixtures/` | Mock definitions for [issue status updates](white-box-fixtures/update-issue-status.json) and [feedback submission](white-box-fixtures/submit-feedback.json). They now include exact boundary and business-rule vectors, handling-event timestamps, and a response-copy contract for the future mock harness. No database load is implied. |
| `reporting/` | [Ten exact complaints](reporting/complaints.json) and [expected counts](reporting/expected-counts.json). |
| `performance/` | [Exactly 1,000 complaint allocations](performance/distribution.json), materialized deterministically by the generator. |
| `scripts/` | Offline materialization plus a guarded database management command. |

## Offline review

From the repository root, these commands need Node only. `preview` prints counts. `generate` writes a credential-free JSON rendering of all selected records and their alias-to-ID map under ignored `testing/.local/fixtures/`. Neither connects to MongoDB.

```powershell
node testing/fixtures/scripts/manage-fixtures.cjs preview core 2026-12-26T12:00:00Z
node testing/fixtures/scripts/manage-fixtures.cjs generate performance 2026-12-26T12:00:00Z
```

`T` in repository templates means the supplied reference time. `T-60000ms` means one minute before it. Materialization replaces field references such as `C-A` with deterministic ObjectIds and emits UTC timestamps. `alias` is fixture metadata. It is removed from application documents at materialization. The file `campuses.json` uses the requested filename. Its records map to the pinned Mongoose model's actual collection name, `campus`. Account hashes and usable tokens are generated only during later approved seeding. The example time is for review. Loading relative-time scenarios requires a new reference close to the agreed run time.

## Database commands for later approval

Start the dedicated Phase 1 instance only when authorized. Keep other clients idle while changing fixtures. Use **one profile at a time** so core scenarios cannot contaminate report totals or performance. The database commands use a fixed loopback URI, verify the live port, replica set, writable primary and private data path, and refuse unknown records.

| Action | Required arguments after the script path | Behavior |
| --- | --- | --- |
| Seed | `seed <profile> <reference> 127.0.0.1:27018/dsims_csc422_test` | Requires an empty application dataset. Creates the selected fixture records and a fixture-only manifest in a transaction. |
| Verify | `verify <profile> <reference>` | Read-only inspection of the active manifest, exact IDs, counts, and public fixture fields. Use directly after approved seed or reset. |
| Reset | `reset <profile> <reference> 127.0.0.1:27018/dsims_csc422_test [cleanup-file]` | Restores the same manifest IDs, statuses and timestamps and rotates synthetic credentials. |
| Clear | `clear <profile> <reference> 127.0.0.1:27018/dsims_csc422_test [cleanup-file]` | Removes only manifest-owned records and explicitly approved test-created records. Use before switching profile or choosing a new reference. |

The full reference used at seed is required again for verify, reset, or clear. Reset intentionally keeps the same time anchor. To refresh the 14-day windows, clear the approved profile and seed core with a new anchor.

The fixture operations leave `ccp_environment_probe` untouched. They never drop any database or collection. If a test later creates extra application records, the commands refuse to proceed until those records are identified. When explicitly approved for cleanup, put their exact collection/ObjectId pairs in an ignored JSON file under `testing/.local/fixtures/`. The top-level fields are `run_id` from the private credentials file and `records`, an object mapping collection names to arrays of ObjectId strings. Unknown collections or ownership gaps cause a refusal. Independently verify all listed IDs before approving cleanup.

After an approved seed or reset, the command prints only the path to a local file containing the disposable password, generated account tokens, run ID, and alias map. Keep the contents private. Pre-existing app indexes are preserved. The loader ensures indexes declared by the original models before the data transaction. It does not edit the schema.
