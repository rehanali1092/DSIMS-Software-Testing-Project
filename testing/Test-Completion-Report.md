# DSIMS CSC-422 Test Completion Report

**Status:** Incomplete at the 27 December 2026 reporting checkpoint. This report records actual work and remaining cases; it does not claim that all planned testing or exit criteria are complete.

## Basis and test item

The finalized [Test Plan](Test-Plan.md), [Test Specification and traceability matrix](specifications/Test-Specification.md), SRS v2 and [Static Testing Report](static-testing/Static-Testing-Report.md) define the expected outcomes. The tested application source revision recorded in the owner-run results is `22bb9da6d4b90c398989d33385b854019c8e219e`; the plan names the earlier approved SUT revision `5a7bed38b15f005bcc971c1848d5f8ddbd7f8448`. Tracked backend/frontend content was previously checked against that plan baseline. No application correction was made during this testing work.

All dynamic work represented here was run by the project owner against loopback services and the dedicated `dsims_csc422_test` MongoDB replica set on port 27018 using synthetic fixtures. Core, reporting and performance profiles were loaded separately. Runtime credentials remain in ignored local directories; sanitized raw evidence is committed under the three testing `results/` folders. These results do not measure Azure production.

## Execution and coverage summary

| Activity | Actual result | Evidence |
| --- | --- | --- |
| Static review | 48 documented findings: SR-01–14, DE-01–08, SC-01–18 and DB-01–08. Documented corrections are not implemented or dynamically confirmed. | [Static report](static-testing/Static-Testing-Report.md) |
| Black-box design | 324 exact-input cases across six techniques and requirement links. | [Case specification](black-box-testing/Black-Box-Test-Cases.md), [RTM](specifications/Test-Specification.md) |
| Black-box execution | **300 unique cases attempted:** 259 Pass, 40 Fail, 1 Blocked. **23 Not Executed; 1 Pending** (TC-170). There are 304 run rows because some cases were retried. The latest result per case determines this count. | [Execution log and deviations](execution/Execution-Log.md), [324-row status index](black-box-testing/Black-Box-Case-Status.csv), [append-only run register](black-box-testing/Black-Box-Test-Results.csv), committed `black-box-testing/results/` |
| White-box structural execution | Owner run `wb-20261227-150039`: 60 vectors, 54 Pass and 6 Fail. `updateIssueStatus()` achieved 97.62% statement, 95.83% branch and 96.43% decision coverage. `submitFeedback()` achieved 100% for all three. These percentages apply to the selected functions only. | [Result register](white-box-testing/White-Box-Test-Results.csv), [coverage register](white-box-testing/White-Box-Coverage.csv), committed `white-box-testing/results/` |
| System/team acceptance observation | AC-TRACK-01 Pass: the synthetic student's issue title/status matched in the API and real own-list/detail UI; issue/notification state was unchanged. This observation is separate from the 324 cases and is not representative-user usability testing. | [Acceptance register](black-box-testing/System-Acceptance-Results.csv), committed real browser screenshots under `black-box-testing/results/ui-20261227-163146/AC-TRACK-01/` |
| Non-functional QP-NFR01 | Pass on local 1,000-issue fixture: 30 measured sequential reads after five warm-ups, zero errors, nearest-rank p95 **16.268 ms** against the 1,000 ms criterion. | [NFR register](non-functional/NFR-Results.csv), committed raw CSV and summary under `non-functional/results/nfr-20261227-162239/` |
| Non-functional QP-NFR03 | Pass on local performance fixture: 20/20 concurrent scoped reads returned correct HTTP/body data, zero server/transport errors and zero scope mismatches. Observed maximum 377.6 ms is diagnostic, not an acceptance threshold. | [NFR register](non-functional/NFR-Results.csv), committed raw CSV and summary under `non-functional/results/nfr-20261227-162542/` |

The black-box **execution rate is 300/324 = 92.6%**. The Pass count is not a system-wide pass rate: unexecuted and pending cases are retained in the denominator and unresolved failures remain. Design traceability covers the plan's 35 requirement IDs, but achieved requirement execution coverage has not been established.

## Failed cases and incident management

The **40 latest black-box Fail verdicts** map to **19 open incident records**. Several input variations expose the same observed discrepancy; this count is not 40 distinct defects. [INC-001–003](incidents/INC-001-TC-27.md), [INC-004–010](incidents/INC-004-to-010-Black-Box-Findings.md) and [INC-011–019](incidents/INC-011-to-019-Black-Box-Findings.md) provide unique IDs, reproducing steps, expected/actual outcomes, provisional severity and priority, status and exact owner-run evidence links. TC-109 and TC-190 have their own records; the 19 escalation-notification and three optional-comment failures are grouped by shared observation. All incidents remain Open. No application fix, correction-confirmation retest or post-fix regression is claimed.

The white-box owner run also has six approved-oracle failures (WI-18, WI-19, WF-05A, WF-05B, WF-17, WF-18). WI-18/WI-19 link to the status-transition incidents; WF-05A/WF-05B support INC-014; WF-17/WF-18 are recorded as [unit-level INC-020](incidents/INC-020-Feedback-Window-Unit-Observation.md), pending API/database confirmation. These are not six additional independently confirmed integration defects.

## Blocked, pending and unexecuted work

TC-168 remains **Blocked** after two browser attempts timed out during setup/submission; neither produced a conclusive duplicate-submission observation. TC-170 is **Pending** because the same-operation API replay identity/procedure is undefined. The remaining **23 Not Executed** case IDs and their setup/procedure limitations are listed in the [execution deviation log](execution/Execution-Log.md). The owner chose to leave these cases unexecuted; they have not been assigned inferred outcomes.

The approved Test Plan's exit criteria are **not met**: all available P1 cases have not been executed, the full planned functional/level/non-functional evaluation is incomplete, and unresolved incidents remain. Representative-user acceptance/usability, additional end-to-end workflows, competing-write checks and recovery checks were not measured. The two completed NFR checks support only their stated local criteria.

## Evidence handling and conclusion

Every executed case in the run registers carries a run ID, source revision, fixture reference, verdict, reason when applicable and evidence path. API PNGs are rendered response records, **not actual application UI screenshots**. AC-TRACK-01 contains real UI screenshots. The repository includes the sanitized result folders with images and raw measurements; the final Word report should cite or embed the relevant real evidence. Do not include private credential files or real student data.

**Conclusion:** This checkpoint shows substantial static, design, structural, API and two measured non-functional activities, plus confirmed mismatches. It does not support a claim that DSIMS passed the full Test Plan. The next work is to execute remaining high-priority cases with complete oracles, triage open incidents, and update this report and its 324-case status index from new owner-run evidence.
