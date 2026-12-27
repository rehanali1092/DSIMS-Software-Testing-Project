# DSIMS Consolidated Test Specification and Traceability Matrix

**Status:** Design baseline. Actual outcomes and measured coverage are kept in separate result registers; this specification preserves the expected outcomes.  
**Approved SUT revision:** `5a7bed38b15f005bcc971c1848d5f8ddbd7f8448`; record the actual checkout revision again at run time.  
**Test basis:** [approved Test Plan](../Test-Plan.md), [SRS/static-review references](../static-testing/Static-Testing-Report.md), [FR-F01 and FR-A08 clarifications](../black-box-testing/Requirement-Clarifications.md), and the source files named in the two linked case specifications. The approved oracle is retained where current code differs.

## 1. Design inventory and interpretation

| Design item | Location and status |
| --- | --- |
| 324 black-box cases, TC-01–TC-324 | [Function-wise inputs and expected results](../black-box-testing/Black-Box-Test-Cases.md). Six techniques: equivalence partitioning 53, boundary analysis 57, robustness 25, worst-case 70, decision tables 57, state transitions 62. Current outcomes are in the [black-box result register](../black-box-testing/Black-Box-Test-Results.csv); TC-170 has a Pending procedure. |
| Two white-box functions | [White-Box Test Design](../white-box-testing/White-Box-Test-Design.md). `updateIssueStatus()` has 15 theoretical normal-flow independent paths, one infeasible; `submitFeedback()` has 14. Mock vectors, exception routes, CFGs, matrices and input tables are there. Achieved percentages are in the [coverage register](../white-box-testing/White-Box-Coverage.csv). |
| Synthetic data and environment | [Fixture index](../fixtures/README.md), [synthetic data review](../fixtures/Synthetic-Test-Data.md), and [readiness record](../environment/Test-Data-and-Readiness.md). The white-box JSON files describe mocks; they are not MongoDB seed records. |
| Additional selected-function observations and quality procedures | Sections 3 and 4 below. Their IDs identify planned design cases/procedures and are separate from TC-01–TC-324. |
| Requirement-to-case matrix | Section 5 below. A link means the requirement has a *planned* observation; it does not imply a pass, a measured percentage or complete verification of every clause. |

For each `TC` case, use the actor, route/setup, input columns and expected result printed in the [black-box tables](../black-box-testing/Black-Box-Test-Cases.md). `Omitted` is absent, `null` is explicit JSON null, and `"x".repeat(n)` is a string of exactly `n` characters. Restore the isolated fixture between mutations. The [white-box tables](../white-box-testing/White-Box-Test-Design.md) use defaults plus explicit vector overrides; their frozen clock is `2026-12-26T12:00:00.000Z`. Private passwords/JWTs come from the ignored local synthetic credential file only after authorized preparation. Do not copy them into evidence.

## 2. Ordered procedures for the existing cases

| Procedure ID | Cases and level | Ordered steps | Expected observation and evidence to record later |
| --- | --- | --- | --- |
| P-API-READ | TC read and denial rows; API/integration | 1. Record source revision and isolated database profile. 2. Verify synthetic actor and obtain the applicable local JWT. 3. Send the exact method, route, parameters and body from the case. 4. Record sanitized status/body and compare returned IDs/fields with the fixture manifest. | Scope, privacy and response match each case oracle. Record run ID, case ID, request/response and permitted read-only database observation. |
| P-API-WRITE | TC mutation rows; API/integration | 1. Restore the case's starting profile or controlled overlay. 2. Capture the target record and related history/count before the request. 3. Send the exact request once unless the case explicitly says concurrent/replayed. 4. Capture response and after-state. 5. Restore created or changed synthetic records before the next isolated case. | Compare status, actor, state, history, references, notification and count against the case. A denied action must leave protected state unchanged. |
| P-TIME | TC-141–TC-143, TC-204–TC-209 and white-box WF-10A/B/C/17/18 | 1. Set or record the controlled request time T. 2. Prepare the exact token expiry or latest successful handling history event required by the row. 3. Keep later edits/closes separate from that event. 4. Send one request and compare response plus record count. | FR-F01 accepts through exactly 336 hours and denies later requests; token validity uses its documented expiry. A runtime clock or token is not guessed from the document date. |
| P-MOCK-U | UI-P01–UI-P15, WI vectors; unit/structural | 1. Load the [status-update mock definition](../fixtures/white-box-fixtures/update-issue-status.json). 2. Apply one vector to a fresh default request/document, including `omit` rules. 3. Invoke the real exported `updateIssueStatus()` with mocked persistence/response collaborators. 4. Assert response, mutation, history and notification calls. | Check reachable graph edges and approved oracle separately. UI-P09 is infeasible; WI-09 returns earlier at U7. Log source-route differences only after a run. |
| P-MOCK-F | FB-P01–FB-P14, WF vectors; unit/structural | 1. Load the [feedback mock definition](../fixtures/white-box-fixtures/submit-feedback.json) with its frozen clock and exact history events. 2. Apply one vector to fresh defaults. 3. Make `Feedback.create` return its fixed `_id` and copy `rating`, `was_actually_resolved`, `flag_for_review` from its create argument. 4. Invoke the real exported `submitFeedback()` and assert response, feedback write and notification calls. | Compare approved handling-event cutoff and optional-comment oracle with actual source route. The JSON mock contract is a design instruction for the future harness, not an execution result. |
| P-UI | Selected system/acceptance cases derived from TC rows | 1. Sign in with the synthetic actor. 2. Start from the named page/state. 3. Enter the same exact case inputs, operate one control, and wait for the observable response. 4. Compare UI state with a sanitized API/database observation where appropriate. | Record actual browser screenshots only during an authorized run. Preserve the TC ID and do not substitute a UI observation for a different API payload. |
| P-UI-DBLCLICK | TC-168 only; browser/system | 1. Restore core and sign in as `test26f980001@namal.edu.pk`. 2. Open `/student/issues/new`; fill TC-168's exact title, description, category, subcategory, priority, department and anonymity inputs. 3. Record the pre-submit count for this synthetic owner. 4. Issue one double-click action on the **Submit Issue** button without leaving or refilling the form. 5. Wait for the response/navigation; read the owner's matching issue IDs and count once. | Exactly one new complaint for that single filled-form operation, with the expected owner and fields. A disabled second click counts as prevention; do not relabel two separately refilled submissions as this case. Record both UI observation and resulting database count during the future run. |

**P-UI-TRACK / AC-TRACK-01 (supplemental system/team-run acceptance observation).** Restore core, sign in as the synthetic student, read the owner's first issue through the local API, open My Issues in the real UI, follow its link to the detail page, compare displayed title/status with the authorized API detail, and confirm issue/notification records remain unchanged. Save actual list/detail screenshots. This is linked to TC-14 and FR-I03, separate from the 324 TC IDs and from representative-user usability.

Every run must record date/time, source revision, database profile/reference T, tester, case ID, actual result, Pass/Fail/Blocked/Not Executed, and sanitized evidence link. Expected outcomes remain in the case tables. No status in this specification is a current-run result.

## 3. Supplemental observations for selected functions

These planned `SX` cases cover selected read/helper functions that do not have a dedicated TC row. They use the isolated **core** profile and a fresh local JWT for the stated actor. Compare complete returned IDs and counts to the materialized fixture manifest at the recorded T; never infer a pass from route availability alone. The routes below were checked against the pinned source. All are Not Executed.

| Case ID | Selected function(s) | Exact actor and request | Expected result |
| --- | --- | --- | --- |
| SX-01 | `getCurrentUser()` | `test26f980001@namal.edu.pk`; `GET /auth/me` with that student's local JWT | Return only that authenticated student's identity and role; no other account details. |
| SX-02 | `logoutUser()`, `protect()` | Same student; `POST /auth/logout` with local JWT, then `GET /auth/me` using that same JWT | Logout succeeds; reused token cannot access `/auth/me`. Link denial to TC-48. |
| SX-03 | `getPendingStudents()` | `da-a1@dsims.invalid`; `GET /admin/pending-students` | Return only eligible pending registrations within C-A/A-CS; compare IDs and states with the core manifest. |
| SX-04 | `getMyIssues()` | `test26f980001@namal.edu.pk`; `GET /issues/my` | Every issue belongs to S-A1; total, statuses and IDs match the materialized core fixture. |
| SX-05 | `getDepartmentIssues()`, `anonymizeIfNeeded()` | `da-a1@dsims.invalid`; `GET /issues/department` | Only C-A/A-CS issues; anonymous student identity masked in every applicable row. |
| SX-06 | `getAllIssuesSuperAdmin()` | `sa-1@dsims.invalid`; `GET /issues/all?page=1&limit=20` | Return the core fixture's cross-campus issue set within the page; total and IDs match its manifest while anonymous presentation follows the approved privacy rule. |
| SX-07 | `getEscalatedFeedbacks()` | `sa-1@dsims.invalid`; `GET /feedback/escalated` | Return only flagged feedback accessible to super admin; compare IDs/flags with fixture feedback. |
| SX-08 | `listAllAdmins()` | `sa-1@dsims.invalid`; `GET /admins` | Return the seeded administrator list with correct roles/status and no password hashes or tokens. |
| SX-09 | `getAdminDetail()` | `sa-1@dsims.invalid`; `GET /admins/a5d501040000000000000001` (DA-A1) | Return DA-A1's identity, role and C-A/A-CS scope; no password hash/token. |
| SX-10 | `getUnreadCount()` | `test26f980001@namal.edu.pk`; `GET /notifications/unread-count` | Own unread count is 2 in the restored core fixture, matching TC-34; no other student's notification data. |
| SX-11 | `getStudentDashboardStats()` | `test26f980001@namal.edu.pk`; `GET /issues/dashboard/student` | Total, status counts and recent issue IDs match S-A1's core records only. |
| SX-12 | `getAdminDashboardStats()`, `anonymizeIfNeeded()` | `da-a1@dsims.invalid`; `GET /issues/dashboard/admin` | C-A/A-CS issue counts and pending approvals match core records; anonymous identities are masked. |
| SX-13 | `getAllCampuses()` | Unauthenticated synthetic local request; `GET /campuses` | Return only active campuses from [campuses.json](../fixtures/data/campuses.json); no inactive campus. |
| SX-14 | `getDepartmentsByCampus()` | Unauthenticated synthetic local request; `GET /departments?campus_id=a5d501010000000000000001` | Return only C-A departments, including A-CS/A-SVC; exclude C-B departments. |
| SX-15 | `getCategories()` | Unauthenticated synthetic local request; `GET /categories` | Return the configured category map from `backend/utils/categories.js`; compare `internet`/`wifi` with the source map. |

`authorizeRoles()` is exercised at route boundaries by negative-role TC cases such as TC-28, TC-33, TC-41 and TC-146. `buildMatchStage()` is exercised through report filters TC-23–TC-28. Existing TC rows cover the other selected functions. SX cases add no black-box TC IDs and do not change the six-technique count.

### Allocation of the 45 selected source functions

This table follows the approved Test Plan's function selection. Each row names the designed cases or procedure that reaches those functions; the linked case tables carry their exact inputs and expected results. Shared helpers are evaluated through the named route observation.

| Selected functions | Designed observation |
| --- | --- |
| `registerStudent`, `verifyEmail`, `loginUser`, `logoutUser`, `getCurrentUser` | TC-01–TC-13, TC-42–TC-43, TC-54–TC-60, TC-97–TC-100, TC-213–TC-215, SX-01–SX-02 |
| `getPendingStudents`, `approveStudent`, `rejectStudent` | SX-03, TC-148–TC-153, TC-165–TC-167, TC-286–TC-287 |
| `protect`, `authorizeRoles` | TC-28, TC-33, TC-41, TC-44–TC-48, TC-146, TC-297–TC-298, SX-02 |
| `forgotPassword`, `resetPassword` | TC-49–TC-53, TC-91–TC-93, TC-161–TC-164, TC-204–TC-206 |
| `createIssue`, `getMyIssues`, `getIssueById`, `getDepartmentIssues`, `getAllIssuesSuperAdmin` | TC-14–TC-22, TC-61–TC-70, TC-101–TC-105, TC-115–TC-129, TC-168–TC-170, SX-04–SX-06 |
| `assignIssueToAdmin`, `updateIssueStatus`, `reopenIssue`, `updateOwnIssue`, `deleteOwnIssue`, `superAdminDeleteIssue`, `adminEditIssue` | TC-71–TC-80, TC-94–TC-96, TC-106–TC-109, TC-154–TC-158, TC-171–TC-202, TC-216, TC-250–TC-279, TC-299–TC-324, QP-L05, QP-L07, UI-P01–UI-P15 |
| `anonymizeIfNeeded` | TC-16, SX-05, SX-12 |
| `submitFeedback`, `getMyFeedback`, `getMyAdminFeedback`, `getEscalatedFeedbacks`, `reviewFeedback` | TC-29–TC-33, TC-81–TC-90, TC-110–TC-114, TC-130–TC-147, TC-207–TC-209, TC-217, TC-225–TC-249, TC-280–TC-285, SX-07, QP-F05, FB-P01–FB-P14 |
| `createAdmin`, `updateAdminStatus`, `listAllAdmins`, `getAdminDetail` | TC-36–TC-41, TC-193–TC-196, TC-210–TC-212, TC-222–TC-224, TC-288–TC-296, SX-08–SX-09 |
| `getMyNotifications`, `getUnreadCount`, `markAsRead`, `markAllAsRead` | TC-34–TC-35, TC-159–TC-160, TC-203, SX-10 |
| `getIssueCountByStatus`, `buildMatchStage`, `getStudentDashboardStats`, `getAdminDashboardStats` | TC-23–TC-28, SX-11–SX-12 |
| `getAllCampuses`, `getDepartmentsByCampus`, `getCategories` | SX-13–SX-15 |

## 4. Targeted quality and integrity procedures

Each `QP` item is a **designed procedure**, not an executed test. Use a disposable local MongoDB profile and synthetic accounts only after explicit authorization. No public deployment is an execution target.

| ID | Requirement and setup | Ordered action and measurable expected result | Current design/execution status |
| --- | --- | --- | --- |
| QP-L05 | FR-L05; restore unassigned Submitted issue I-SUB (`a5d501050000000000000001`) in C-A/A-CS. Use two valid local JWTs for DA-A1 (`da-a1@dsims.invalid`) and DA-A2 (`da-a2@dsims.invalid`). | Release two `PATCH /issues/a5d501050000000000000001/assign` requests together; record both statuses/bodies and before/after issue. Exactly one assignee persists, with one successful Under Review/assignment history event; no later overwrite. | Procedure designed; not executed. |
| QP-F05 | FR-F05; restore eligible no-feedback Resolved issue I-F-RES (`a5d50105000000000000000e`) owned by S-A1 and assigned to DA-A1, with recent successful handling event. | Release two student `POST /feedback/issue/a5d50105000000000000000e` requests together, each body `{"rating":4,"was_actually_resolved":true,"flag_for_review":false}`. Read collection after both complete; exactly one feedback document references that issue. Record both responses and unique-index result. | Procedure designed; not executed. |
| QP-L07 | FR-L07; use WI-X2/WI-X3 with a fresh mock issue, then a disposable local integration record with a controlled notification failure after a valid status change. | Record issue status, assignment, reopen count, history and notifications before/after. A failed mutation must leave protected fields unchanged. A mock can check call ordering but cannot prove persistent rollback; integration observation is required. | Fault-injection mechanism for the local integration harness still requires implementation; no result. |
| QP-DR02 | DR-02 and NFR-05; core profile with one committed issue/history and feedback record; record exact IDs, fields and T. | Read before snapshot; perform an **orderly local** backend/database stop and restart; read the same IDs afterward. Every committed status, history entry and feedback field remains accessible and unchanged. | Designed; requires authorized service control and execution. |
| QP-NFR01 | NFR-01; performance profile of exactly 1,000 synthetic complaints, S-A1 (`test26f980001@namal.edu.pk`) with 400 complaints and a recorded local host/runtime. | Request S-A1's first 20 complaints through `GET /issues/my?page=1&limit=20` five warm-up times, then 30 sequential timed HTTP requests. Require 20 correct records (`P-S-A1-0400` through `P-S-A1-0381`), `total=400`, and no errors; sort 30 durations, use 29th as nearest-rank p95, require p95 ≤1,000 ms. Preserve raw timings. | Designed; no timing data. |
| QP-NFR02 | NFR-02; five available representative users, each signed into a synthetic student dashboard with an isolated valid submission identity. | Without moderator help, time each correct complaint submission from dashboard start until confirmation. At least 4/5 must finish within 120 seconds. Record each duration, success and difficulty. | Designed; representative-user availability unverified. If unavailable, Not Executed. |
| QP-NFR03 | NFR-03; isolated core/performance profile as appropriate and 20 valid local read sessions. | Release 20 concurrent scoped list reads; require no server errors or scope leaks. Separately use QP-L05 and QP-F05 for competing writes. For FR-I05's same-operation replay, preserve TC-170 as Pending until operation identity is defined. | Designed; no concurrency or load run. |
| QP-NFR04 | NFR-04; use negative actor/action/ownership/scope cases TC-14–TC-18, TC-28, TC-33, TC-41, TC-44–TC-48, TC-136, TC-146, TC-158, TC-172, TC-323–TC-324 and TC-297–TC-298. | For each request, record denial and confirm no forbidden data or mutation. Include invalid, expired and logged-out JWT variants. Require all approved forbidden combinations to deny. | Designed; exact run outcome unavailable. |

TC-168 now has the explicit P-UI-DBLCLICK browser operation above. TC-170 API replay remains **Pending**: the approved baseline defines the exactly-one invariant but does not define a same-operation identifier or replay protocol. Do not invent one. TC-195 can observe denial of a one-active-super-admin self-target request, but the pinned route's earlier self-target guard prevents isolation of its last-active guard. No result may be credited to that guard from TC-195.

## 5. Requirement traceability matrix

The **35** functional/data/quality IDs in Test Plan Section 4 are listed individually below. `TC` points to [black-box tables](../black-box-testing/Black-Box-Test-Cases.md), `UI-P`/`FB-P` and `WI`/`WF` to [white-box design](../white-box-testing/White-Box-Test-Design.md), `SX` to Section 3, and `QP` to Section 4. Ranges are inclusive. “Designed” means a planned input and oracle exist; it is not a run verdict. “Partial” identifies a known design/isolatability limit.

| Requirement | Planned case or procedure links | Design status / remaining condition |
| --- | --- | --- |
| FR-A06 | TC-01–TC-13, TC-42–TC-43, TC-148–TC-153, SX-03 | Designed; registration, verification, login and approval. |
| FR-A07 | TC-14–TC-18, SX-04–SX-06 | Designed; own/foreign and scoped issue retrieval. |
| FR-A08 | TC-01–TC-04, TC-42–TC-43, TC-54–TC-60, TC-97–TC-100, TC-213–TC-215 | Designed; approved eight-character registration minimum. |
| FR-A09 | TC-44–TC-48, SX-02 | Designed; session validity and logout reuse. |
| FR-A10 | TC-297–TC-298 | Designed; suspended admin's old session and fresh login. |
| FR-I01 | TC-19–TC-22, TC-101–TC-105, TC-115–TC-129, TC-218–TC-221 | Designed; required fields, correct creation and routing. |
| FR-I02 | TC-19–TC-22, TC-61–TC-70, TC-101–TC-105, TC-115–TC-129, TC-218–TC-221, TC-250–TC-264 | Designed; issue field boundaries and validation. |
| FR-I03 | TC-14–TC-18, SX-04–SX-06 | Designed; status/history retrieval and scoped views. |
| FR-I04 | TC-197–TC-202, TC-250–TC-264 | Designed; owner-only Submitted edit/delete. |
| FR-I05 | TC-168–TC-170, QP-NFR03 | **Partial:** TC-170's same-operation API replay identity/procedure remains Pending; TC-169 is a separate deliberate submission. |
| FR-L01 | TC-171–TC-173, TC-174, WI-19 | Designed; self-assignment and direct-status denial. |
| FR-L02 | TC-106–TC-109, TC-174–TC-186, TC-299–TC-324, UI-P01–UI-P15, WI-18–WI-19 | Designed; UI-P09 is structurally infeasible; admin reopen oracle differs from current source. |
| FR-L03 | TC-71–TC-76, TC-106–TC-109, TC-175, TC-178–TC-180, WI-10A–WI-13 | Designed; reason/summary boundaries and accepted outcomes. |
| FR-L04 | TC-77–TC-80, TC-187–TC-192, TC-182, WI-18 | Designed; owner reopen limit and admin-denial oracle. |
| FR-L05 | TC-171–TC-173, QP-L05 | Designed competing-assignment procedure; no concurrency evidence. |
| FR-L06 | TC-154–TC-158, TC-200–TC-202, TC-216 | Designed; role/state/reason and preserved audit. |
| FR-L07 | TC-106–TC-109, TC-174–TC-186, TC-299–TC-324, WI-X2–WI-X3, QP-L07 | Designed oracle; integration fault-injection mechanism must be prepared before run. |
| FR-F01 | TC-81–TC-90, TC-130–TC-143, TC-207–TC-209, TC-225–TC-249, WF-10A–WF-10C, WF-17–WF-18 | Designed; exact event-time oracle and late edit/close variants now defined. |
| FR-F02 | TC-81–TC-90, TC-110–TC-114, TC-225–TC-249, WF-02A–WF-05B, WF-19–WF-21 | Designed; optional comment rule remains distinct from current source. |
| FR-F03 | TC-130–TC-135, TC-280–TC-285, WF-12–WF-16, WF-MCC-04/06/07/08 | Designed; eight logical escalation combinations. |
| FR-F04 | TC-29–TC-33, TC-136, SX-07 | Designed; own/department/super-admin privacy. |
| FR-F05 | TC-140, TC-280–TC-285, QP-F05 | Designed concurrent uniqueness procedure; no evidence yet. |
| FR-M01 | TC-148–TC-153, TC-165–TC-167, TC-286–TC-287, SX-03 | Designed; scoped approval/rejection and pending list. |
| FR-M02 | TC-193–TC-196, TC-296, SX-08–SX-09 | **Partial:** TC-195 denial is designed, but last-active guard cannot be isolated through the pinned self-target route. |
| FR-M03 | TC-23–TC-28, SX-11–SX-12 | Designed; known reporting counts and dashboard scopes. |
| FR-N01 | TC-34–TC-35, TC-159–TC-160, TC-203, SX-10 | Designed; own notifications and unread state. |
| DR-01 | TC-19–TC-22, TC-36–TC-41, TC-101–TC-105, SX-14 | Designed; entity references and same-campus routing. |
| DR-02 | QP-DR02 | Designed orderly local restart and before/after record comparison. |
| DR-03 | TC-71–TC-76, TC-171–TC-186, TC-187–TC-192, UI-P01–UI-P15 | Designed; lifecycle history and actor/time observations. |
| DR-04 | TC-01–TC-04, TC-19–TC-22, TC-36–TC-41, TC-97–TC-100, TC-140, QP-F05 | Designed; uniqueness and enum/reference checks. |
| NFR-01 | QP-NFR01 | Designed p95 ≤1,000 ms measurement; unmeasured. |
| NFR-02 | QP-NFR02 | Designed 4/5 within 120 seconds; representative users unverified. |
| NFR-03 | TC-168–TC-170, QP-L05, QP-F05, QP-NFR03 | **Partial:** 20 reads and competing-write procedures designed; TC-170's replay identity remains Pending. |
| NFR-04 | TC-14–TC-18, TC-28, TC-33, TC-41, TC-44–TC-48, TC-136, TC-146, TC-158, TC-172, TC-297–TC-298, TC-323–TC-324, QP-NFR04 | Designed negative authorization checks; no run evidence. |
| NFR-05 | QP-DR02 | Designed orderly restart check; no recovery evidence. |

Additional approved Test Plan rules are traced separately and are **not** presented as original SRS IDs:

| Additional rule | Planned case links | Design status |
| --- | --- | --- |
| Password recovery | TC-49–TC-53, TC-91–TC-93, TC-161–TC-164, TC-204–TC-206 | Designed; simulated links only. |
| Administrator creation | TC-36–TC-41, TC-210–TC-212, TC-222–TC-224, TC-288–TC-295 | Designed; super-admin role and field/reference checks. |
| Administrative editing | TC-94–TC-96, TC-265–TC-279 | Designed; reason/state and history checks. |
| Feedback review | TC-144–TC-147, TC-217 | Designed; super-admin review and anonymity checks. |

## 6. Coverage accounting and remaining gates

All 35 Test Plan Section 4 IDs have at least one planned case or procedure in this matrix. That is **design traceability only**; FR-I05, NFR-03 and the FR-M02 last-active guard have the specific limitations above. The 324 black-box IDs and both normal-flow white-box path sets are retained; UI-P09 is an infeasible theoretical path, not an executable case. There are no current-run pass/fail totals, statement/branch percentages, performance timings, screenshots or confirmed dynamic incidents.

Before any execution, resolve or keep Pending the TC-170 operation identity, implement the local white-box mock return contract and any fault-injection harness, prepare fresh private credentials and T-dependent records, and record the actual SUT revision. An approved local run must produce the execution log and evidence before a Test Completion Report can calculate achieved coverage or quality metrics. TC-195's source-level isolation limit must remain disclosed even if the request is denied.
