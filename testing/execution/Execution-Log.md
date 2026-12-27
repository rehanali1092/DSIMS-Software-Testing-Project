# DSIMS Task 3 — Execution Log and Deviations

**Checkpoint:** 27 December 2026. This log summarizes owner-run evidence; the append-only registers and per-run records are authoritative. No test was executed while preparing this document. Tested source revision in the linked results: `22bb9da6d4b90c398989d33385b854019c8e219e`. All dynamic runs targeted loopback services and synthetic data in the isolated local MongoDB fixture; none targeted Azure.

## Executed work

| Activity | Actual latest outcome | Execution record and supporting evidence |
| --- | --- | --- |
| Black-box API/browser cases | 324 designed; **304 run rows**, representing **300 unique attempted IDs**. Latest status per ID: **259 Pass, 40 Fail, 1 Blocked, 23 Not Executed, 1 Pending**. | [324-ID latest status index](../black-box-testing/Black-Box-Case-Status.csv), [append-only result log](../black-box-testing/Black-Box-Test-Results.csv), per-case `../black-box-testing/results/<run-id>/<case-id>/api-evidence.json` and labelled API-rendering PNG where present. |
| White-box controller unit/structural tests | Latest owner run `wb-20261227-150039`: **60 vectors; 54 Pass, 6 Fail**. `updateIssueStatus()` covered 41/42 statements, 46/48 branches and 27/28 decision outcomes; `submitFeedback()` covered 42/42, 42/42 and 26/26 respectively. | [White-box results](../white-box-testing/White-Box-Test-Results.csv), [coverage register](../white-box-testing/White-Box-Coverage.csv), local raw Jest/coverage evidence under `../white-box-testing/results/wb-20261227-150039/`. Mocked unit results are separate from API integration results. |
| System/team acceptance observation | `AC-TRACK-01` **Pass** on `ui-20261227-163146`; student issue title/status matched between the real UI and authorized API, with unchanged issue/notification state. | [Acceptance result](../black-box-testing/System-Acceptance-Results.csv), real browser list/detail screenshots and sanitized observation under `../black-box-testing/results/ui-20261227-163146/AC-TRACK-01/`. This is a team observation, not representative-user usability evidence. |
| Local performance `QP-NFR01` | **Pass**: 1,000-issue fixture; 5 warm-ups, 30 measured reads, zero errors, nearest-rank p95 **16.268 ms** against **1,000 ms**. | [NFR register](../non-functional/NFR-Results.csv), `../non-functional/results/nfr-20261227-162239/summary.json` and `measurements.csv`. |
| Local concurrent reads `QP-NFR03` | **Pass**: **20/20** correct scoped reads, zero server/transport errors and zero scope mismatches. Maximum **377.6 ms** is diagnostic, not a separate threshold. | [NFR register](../non-functional/NFR-Results.csv), `../non-functional/results/nfr-20261227-162542/summary.json` and `measurements.csv`. |

The black-box execution rate is **300/324 = 92.6%**. Pass/Fail is determined by each case's approved expected result and its observed response/state, not merely by the HTTP status. The 40 Fail case IDs are mapped to Open incident records in [INC-001–003](../incidents/INC-001-TC-27.md), [INC-004–010](../incidents/INC-004-to-010-Black-Box-Findings.md) and [INC-011–019](../incidents/INC-011-to-019-Black-Box-Findings.md). Several cases can expose the same incident; 40 failures do not imply 40 distinct defects.

## Deviations, blocked work and disposition

| ID | Planned work and actual difference | Disposition |
| --- | --- | --- |
| DEV-01 | **23 black-box cases are Not Executed:** TC-47–48, 91–93, 141–143, 161–164, 169, 177, 195, 204–209 and 297–298. They require controlled JWT/token lifetime, fresh reset state, an exact-time fixture, a dedicated two-operation browser procedure, a controlled issue ID, or a last-active-super-admin guard that the current route cannot isolate. | Retain Not Executed. The project owner chose to leave these cases; do not infer Pass or Fail. Case-specific reasons are in the local `../black-box-testing/results/master-20261227-194420/unexecuted-and-pending.csv`. |
| DEV-02 | TC-168 browser double-click attempt timed out before a conclusive submission result. | **Blocked**. Preserve both attempts; do not count as a product failure. |
| DEV-03 | TC-170 same-operation API replay identity/procedure has no approved definition. | **Pending**, as documented in the specification; do not manufacture a replay result. |
| DEV-04 | The planned full browser system and representative-user acceptance workflows were not completed. AC-TRACK-01 covers tracking only. | Report partial level coverage. No representative-user usability result is claimed. |
| DEV-05 | QP-NFR01 and the 20-read portion of QP-NFR03 were measured, but competing writes, recovery, full authorization matrix and usability were not completed. | Report the two narrow measured checks and leave other planned quality procedures unmeasured. |
| DEV-06 | Static report corrections are documented but not implemented in the application. | No correction-confirmation or regression result is claimed. All incident records remain Open. |
| DEV-07 | Raw run evidence and actual screenshots live in ignored local `results/` directories, not in Git. API PNGs are renderings of API responses, not application UI screenshots. | Preserve exact evidence paths and copy only sanitized evidence into a later submission package; never include private credential/token files. |

## Defect workflow and retest status

The [incident records](../incidents/INC-011-to-019-Black-Box-Findings.md) carry unique IDs, reproducing steps, approved expected behavior, actual observation, provisional severity/priority, Open status and evidence. The original ten incidents remain linked to their owner-run evidence. The six white-box Fail vectors are recorded in the white-box result register: WI-18/WI-19 corroborate INC-003/INC-002; WF-05A/WF-05B support the optional-comment discrepancy also seen in INC-014; WF-17/WF-18 are recorded separately as the **unit-level** [INC-020](../incidents/INC-020-Feedback-Window-Unit-Observation.md), pending API/database confirmation. They are not four additional confirmed API defects.

No application correction is available in this testing baseline. **Confirmation retesting and post-fix regression are Not Executed**, not Pass. The owner-run case reruns in the append-only CSV are execution retries or verdict clarifications, not post-fix retests. If a correction is later approved, record its revision, rerun the linked reproducer, run related regression cases, retain before/after evidence and only then update incident status.
