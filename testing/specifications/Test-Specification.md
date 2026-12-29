# DSIMS Test Specification — Testing Levels and Case Traceability

This specification organizes the **existing** test cases by testing level. It replaces the previous content of this file; the filename stays `Test-Specification.md`. No new test result is claimed here. The approved [Test Plan](../Test-Plan.md) defines scope and expected business rules. Exact black-box inputs and expected results remain in [Black-Box-Test-Cases.md](../black-box-testing/Black-Box-Test-Cases.md); exact white-box mock inputs and structural design remain in [White-Box-Test-Design.md](../white-box-testing/White-Box-Test-Design.md) and the [two fixture files](../fixtures/white-box-fixtures/). The [324-row case status and requirement index](../black-box-testing/Black-Box-Case-Status.csv) links each TC ID to requirement IDs and its latest result.

The approved plan names SUT revision `5a7bed38b15f005bcc971c1848d5f8ddbd7f8448`. The saved owner-run results identify executed revision `22bb9da6d4b90c398989d33385b854019c8e219e`. All dynamic evidence cited below comes from the isolated local environment with synthetic data.

## 1. Result table by testing level

| Level or interface | Existing case IDs / scenarios | Pass | Fail | Blocked | Not Executed | Pending | Result source |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Unit | 60 WI/WF mocked controller vectors | 54 | 6 | 0 | 0 | 0 | [White-box results](../white-box-testing/White-Box-Test-Results.csv), [coverage](../white-box-testing/White-Box-Coverage.csv) |
| API | 322 TC IDs: TC-01–TC-167 and TC-170–TC-324 | 259 | 40 | 0 | 22 | 1 | [Latest TC status/requirements](../black-box-testing/Black-Box-Case-Status.csv), [run log](../black-box-testing/Black-Box-Test-Results.csv) |
| API–database integration | 269 of the executed API TCs have saved database `state_observation` | 230 | 39 | 0 | 0 | 0 | Same TC runs and linked `api-evidence.json` records in the [status index](../black-box-testing/Black-Box-Case-Status.csv) |
| System/browser | TC-168, TC-169 and supplemental AC-TRACK-01 | 1 | 0 | 1 | 1 | 0 | [TC status index](../black-box-testing/Black-Box-Case-Status.csv), [browser/acceptance result](../black-box-testing/System-Acceptance-Results.csv) |
| System integration | AC-TRACK-01 only | 1 | 0 | 0 | 0 | 0 | [Real UI screenshots and observation](../black-box-testing/results/ui-20261227-163146/AC-TRACK-01/) |
| Acceptance | Team-run AC-TRACK-01; representative-user procedure QP-NFR02 | 1 | 0 | 0 | 1 | 0 | [Team-run record](../black-box-testing/System-Acceptance-Results.csv); QP-NFR02 has no run |

**Do not add the rows.** The integration cases are a subset of the API cases, and AC-TRACK-01 appears in three views of **one** observation. The unique black-box design is 324 TC IDs: 259 Pass, 40 Fail, 1 Blocked, 23 Not Executed and 1 Pending. AC-TRACK-01 and QP-NFR02 are outside those 324 IDs. A level's Pass count is not whole-system acceptance.

## 2. Unit testing: selected controllers

**Purpose and procedure.** Invoke the real `updateIssueStatus()` or `submitFeedback()` controller with a fresh mock request, response, model calls and controlled time for each vector. Jest compares the response and model/notification calls with the approved oracle. This checks code decisions without a real HTTP request or MongoDB. The test script is [white_box.test.cjs](../white-box-testing/white_box.test.cjs); exact vector inputs are in [update-issue-status.json](../fixtures/white-box-fixtures/update-issue-status.json) and [submit-feedback.json](../fixtures/white-box-fixtures/submit-feedback.json).

| Function and procedure | Designed unit case IDs | Actual result |
| --- | --- | --- |
| `updateIssueStatus()`; `P-MOCK-U` | WI-01, WI-02, WI-03, WI-04, WI-05, WI-06A, WI-06B, WI-07, WI-08, WI-09, WI-10A, WI-10B, WI-11, WI-12A, WI-12B, WI-13, WI-14A, WI-14B, WI-15, WI-16, WI-17, WI-18, WI-19, WI-X1, WI-X2, WI-X3 | 26 vectors; WI-18 and WI-19 Fail. Achieved 41/42 statements, 46/48 branches and 27/28 decision outcomes. |
| `submitFeedback()`; `P-MOCK-F` | WF-01, WF-02A, WF-02B, WF-02C, WF-02D, WF-03, WF-04, WF-05A, WF-05B, WF-06, WF-07, WF-08, WF-09, WF-10A, WF-10B, WF-10C, WF-11, WF-12, WF-13, WF-14, WF-15, WF-16, WF-17, WF-18, WF-19, WF-20, WF-21, WF-MCC-04, WF-MCC-06, WF-MCC-07, WF-MCC-08, WF-X1, WF-X2, WF-X3 | 34 vectors; WF-05A, WF-05B, WF-17 and WF-18 Fail. Achieved 42/42 statements, 42/42 branches and 26/26 decision outcomes. |

These are **function-level** requirement groups: `updateIssueStatus()` relates to FR-L01, FR-L02, FR-L04 and FR-L07; `submitFeedback()` relates to FR-F01–FR-F05 and DR-04. Individual vector purposes and approved expected behavior are in the linked [white-box design](../white-box-testing/White-Box-Test-Design.md). The design identifies 15 theoretical normal-flow paths for the first function (one infeasible) and 14 for the second. The 60 vectors include extra boundaries, compound conditions and exception cases, so vector count need not equal path count. The [run register](../white-box-testing/White-Box-Test-Results.csv) gives each vector's verdict, reason and raw Jest evidence. Unit failures are not automatically confirmed API defects.

## 3. API testing

**Case set.** TC-01–TC-167 and TC-170–TC-324 are designed HTTP API cases. TC-168 and TC-169 specifically require browser operations and are in Section 5. The [black-box case tables](../black-box-testing/Black-Box-Test-Cases.md) give each TC's requirement, actor, route, exact inputs and expected result; the six design techniques are equivalence partitioning (53), boundary value analysis (57), robustness (25), worst-case (70), decision tables (57) and state transitions (62) across the full 324 TC set.

**Procedures.** For `P-API-READ`, record the source revision and isolated fixture, use the synthetic actor's local token, send the specified GET request, and compare status/body, scope and IDs with the approved case oracle. For `P-API-WRITE`, record the starting fixture and relevant before-state, send the specified POST/PATCH/DELETE request once unless the case defines a replay/concurrency action, compare response and after-state, and restore the synthetic fixture before another isolated mutation. Preserve run ID, actual response and evidence. No production credential or Azure service is used.

**Result and trace.** 299 API IDs have a latest HTTP verdict: 259 Pass and 40 Fail. Another 22 API IDs are Not Executed; TC-170 is Pending because the same-operation replay identity/procedure is unresolved. [Black-Box-Case-Status.csv](../black-box-testing/Black-Box-Case-Status.csv) provides the **case ID → requirement ID → latest status → run ID → evidence path** trace; the [append-only run register](../black-box-testing/Black-Box-Test-Results.csv) retains retries. Example: FR-I03 → TC-14 → `P-API-READ` → Pass → [HTTP evidence](../black-box-testing/results/bb-20261227-144945/TC-14/api-evidence.json).

## 4. API–database integration testing

**Purpose and boundary.** This is the subset of API cases whose saved run evidence also records MongoDB state. The request tests the backend route/controller with the local database; `state_observation` captures relevant IDs, counts, status, history or notifications before/after as applicable. The following **269 existing TC IDs** have such evidence (inclusive ranges):

TC-01–TC-04, TC-19–TC-22, TC-36–TC-43, TC-49–TC-90, TC-94–TC-140, TC-144–TC-160, TC-165–TC-167, TC-171–TC-176, TC-178–TC-194, TC-196–TC-203, TC-210–TC-296, and TC-299–TC-324.

These are **not 269 additional tests**: they are 230 Pass and 39 Fail cases already counted in API testing. The other 30 executed API records contain an HTTP response without an explicit database `state_observation`; do not credit them with a demonstrated database check. Example: FR-L02/FR-L03/FR-L07/DR-03 → TC-174 → `P-API-WRITE` → Fail; [evidence](../black-box-testing/results/bb-20261227-161123/TC-174/api-evidence.json) shows HTTP 200 and changed issue/history/notification state where denial was expected; see [INC-002](../incidents/INC-002-TC-174.md). Competing-write and controlled fault-injection integration checks were not executed, so these 269 observations do not prove concurrency or rollback correctness.

<a id="2-ordered-procedures-for-the-existing-cases"></a>

## 5. System and system integration testing

| Case | Requirement and procedure | Expected browser/system result | Actual result and evidence |
| --- | --- | --- | --- |
| TC-168 | FR-I05/NFR-03; `P-UI-DBLCLICK`: one filled issue form, one double-click on Submit | Exactly one new issue for that operation | **Blocked**: browser action timed out before a conclusive submission result. [Latest attempt](../black-box-testing/results/bb-20261227-160329/TC-168/) |
| TC-169 | FR-I05/NFR-03; `P-UI`: two separately intended form submissions | Two distinct complaints with different IDs | **Not Executed**; no browser result or screenshots. [Design row](../black-box-testing/Black-Box-Test-Cases.md) |
| AC-TRACK-01 | FR-I03, linked to TC-14; `P-UI-TRACK`: synthetic student signs in, opens My Issues and issue detail, compares title/status with authorized API and checks state remains unchanged | Matching UI/API title and status; no issue/notification change | **Pass** for this narrow team-run scenario. [Result row](../black-box-testing/System-Acceptance-Results.csv), [real UI screenshots and JSON](../black-box-testing/results/ui-20261227-163146/AC-TRACK-01/) |

AC-TRACK-01 is also the **only conclusive system integration observation**: it connects the real browser UI, local API and stored issue/notification state. It is outside the 324 TC IDs. The [environment readiness record](../environment/Test-Data-and-Readiness.md) showed frontend-to-backend connectivity, but that readiness check is not a system test case. Full end-to-end browser workflows were not completed.

## 6. Acceptance testing

AC-TRACK-01 is a **team-run acceptance observation** of student issue tracking, with the Pass and evidence above. It is not representative-user acceptance. `QP-NFR02` was the planned five-user unaided submission/usability procedure: at least four of five representative users must submit a correct complaint within 120 seconds from a signed-in dashboard. Its status is **Not Executed**; no user success counts, timings or screenshots exist. The broader register/submit/handle/feedback acceptance flow in the [Test Plan](../Test-Plan.md) has no completed acceptance verdict.

<a id="5-requirement-traceability-matrix"></a>

## 7. Traceability and interpretation

For every existing black-box TC, follow **requirement → TC ID → exact input/expected result → procedure → latest run/status → evidence** using the [case tables](../black-box-testing/Black-Box-Test-Cases.md), [324-row requirement/status index](../black-box-testing/Black-Box-Case-Status.csv) and [execution log](../execution/Execution-Log.md). For WI/WF unit IDs, use the two fixture JSON files, white-box design, [result register](../white-box-testing/White-Box-Test-Results.csv) and [coverage register](../white-box-testing/White-Box-Coverage.csv). AC-TRACK-01 has its own [acceptance register](../black-box-testing/System-Acceptance-Results.csv). The selected [non-functional results](../non-functional/NFR-Results.csv) and [incident records](../incidents/) are separate cross-cutting evidence, not extra level-case counts.

Statuses in this document summarize recorded owner-run evidence. `Blocked`, `Not Executed` and `Pending` do not imply product Pass or Fail. API PNGs are renderings of responses, not application screenshots. The [Test Completion Report](../Test-Completion-Report.md) records the incomplete exit criteria, deviations and residual risks; no correction-confirmation or post-fix regression is claimed.

<a id="3-supplemental-observations-for-selected-functions"></a>

## 8. Other designed API observations

The separately identified `SX-01`–`SX-15` observations target selected read/helper functions: current user and logout, pending students, own/department/all issues, escalated feedback, administrator list/detail, unread count, student/admin dashboard counts, campuses, departments and categories. They are **Not Executed**, outside the 324 TC IDs, and must not be counted in the API result row above. Existing TC cases cover the main selected functions; the [Test Plan](../Test-Plan.md) defines the function scope.

<a id="4-measurable-quality-and-integrity-procedures"></a>
<a id="4-targeted-quality-and-integrity-procedures"></a>

## 9. Related quality and integrity procedures

These procedure IDs are separate from the level-case counts. The approved expected behavior stays in the Test Plan; actual measurements, where available, stay in the [NFR results](../non-functional/NFR-Results.csv).

| Procedure | Planned observation and criterion | Recorded position |
| --- | --- | --- |
| QP-L05 | Two simultaneous valid assignments of one unassigned Submitted issue: one assignee and one assignment/history event persist. | Not Executed. |
| QP-F05 | Two simultaneous valid feedback submissions for one eligible issue: exactly one feedback record persists. | Not Executed. |
| QP-L07 | Induce a local notification failure during valid issue status change; compare issue/history/notification before and after, requiring no partial protected mutation. | Integration fault-injection not executed. Mock call order alone does not prove rollback. |
| QP-DR02 | Orderly local service/database restart; committed issue, history and feedback IDs/fields remain accessible and unchanged. | Not Executed. |
| QP-NFR01 | On 1,000 synthetic issues, make five warm-up and 30 measured sequential student-list reads; require correct first 20/total and p95 at most 1,000 ms with no errors. | Pass for the bounded local check: p95 16.268 ms; [raw result](../non-functional/results/nfr-20261227-162239/). |
| QP-NFR02 | Five representative users submit unaided; at least four succeed within 120 seconds. | Not Executed. |
| QP-NFR03 | Twenty simultaneous scoped list reads without server error or scope mismatch; competing writes are separate QP-L05/QP-F05. | Read portion Pass: 20/20 correct; [raw result](../non-functional/results/nfr-20261227-162542/). Write portions not executed. |
| QP-NFR04 | Full role/action/ownership security matrix, including invalid/expired/logout tokens and foreign records, must deny all forbidden access or mutation. | Full matrix not completed; individual TC verdicts are in the black-box status index. |
