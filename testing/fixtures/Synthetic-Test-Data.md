# DSIMS Synthetic Test Data Review

**Phase 2.1 - Prepared for review. Database loading, reset and test execution await explicit approval.**

The fixture uses the application at revision `5a7bed38b15f005bcc971c1848d5f8ddbd7f8448`. Actual field names, model relationships and enums follow the pinned source. Expected behavior follows the approved Test Plan and SRS. Related static findings inform scenario selection.

Full machine values are in [data/](data/), the [request vectors](black-box-inputs/input-vectors.json), and the [startup and isolation instructions](README.md). In the tables below, `T` is the supplied reference time. ObjectId references are readable synthetic aliases until materialization. All names and input identities are synthetic. Institutional-format values are local-only and do not indicate real mailboxes. No mail is sent.

## Approved Black-Box oracle clarifications

The project owner approved two supplemental decisions on 27 December 2026. Under FR-F01, feedback at exactly 14 days (336 hours) from the latest successful resolution or rejection event is eligible; at 336 hours plus one second it is ineligible. Closing or editing does not restart the window. TC-207–TC-209 need fresh assigned Resolved issue variants with no feedback and controlled handling-event times at T−14 days+1 second, T−14 days, and T−14 days−1 second. Under FR-A08, student registration passwords require at least eight characters. The [input catalog](black-box-inputs/input-vectors.json) contains R(7), R(8) and R(9) disposable candidates for TC-213–TC-215. Each accepted registration needs a fresh identity or restored profile. These decisions are recorded in [Requirement Clarifications](../black-box-testing/Requirement-Clarifications.md). They do not alter the original SRS or static findings, and no timed variant has been seeded.

## Campuses

| Alias | Name | Location | Status | Created at |
| --- | --- | --- | --- | --- |
| C-A | CCP Synthetic Campus A | Fixture Campus A | active | T-7776000000ms |
| C-B | CCP Synthetic Campus B | Fixture Campus B | active | T-7776000000ms |

## Departments

| Alias | Name | Type | Email | Office location | Campus | Created at |
| --- | --- | --- | --- | --- | --- | --- |
| A-CS | Synthetic A Computing | academic | a-cs@dsims.invalid | Fixture room A-CS | C-A | T-7344000000ms |
| A-SVC | Synthetic A Services | support | a-svc@dsims.invalid | Fixture room A-SVC | C-A | T-7344000000ms |
| B-CS | Synthetic B Computing | academic | b-cs@dsims.invalid | Fixture room B-CS | C-B | T-7344000000ms |
| B-SVC | Synthetic B Services | administrative | b-svc@dsims.invalid | Fixture room B-SVC | C-B | T-7344000000ms |

## Students

| Alias | Student ID | Name | Email | Campus | Department | Semester | Status | Verified | Contact |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S-A1 | CCP-SYN-001 | Synthetic Student 01 | test26f980001@namal.edu.pk | C-A | A-CS | 1 | active | Yes | 00000000001 |
| S-A2 | CCP-SYN-002 | Synthetic Student 02 | test26f980002@namal.edu.pk | C-A | A-CS | 12 | active | Yes | 00000000002 |
| S-A3 | CCP-SYN-003 | Synthetic Student 03 | test26f980003@namal.edu.pk | C-A | A-SVC | 6 | active | Yes | 00000000003 |
| S-B1 | CCP-SYN-004 | Synthetic Student 04 | test26f980004@namal.edu.pk | C-B | B-CS | 3 | active | Yes | 00000000004 |
| S-B2 | CCP-SYN-005 | Synthetic Student 05 | test26f980005@namal.edu.pk | C-B | B-SVC | 8 | active | Yes | 00000000005 |
| S-PENDING-APPROVE | CCP-SYN-006 | Synthetic Student 06 | test26f980006@namal.edu.pk | C-A | A-CS | 4 | pending | Yes | 00000000006 |
| S-PENDING-REJECT | CCP-SYN-007 | Synthetic Student 07 | test26f980007@namal.edu.pk | C-A | A-CS | 5 | pending | Yes | 00000000007 |
| S-PENDING-UNVERIFIED | CCP-SYN-008 | Synthetic Student 08 | test26f980008@namal.edu.pk | C-A | A-CS | 4 | pending | No | 00000000008 |
| S-SUSPENDED | CCP-SYN-009 | Synthetic Student 09 | test26f980009@namal.edu.pk | C-A | A-CS | 7 | suspended | Yes | 00000000009 |
| S-VERIFY-VALID | CCP-SYN-010 | Synthetic Student 10 | test26f980010@namal.edu.pk | C-A | A-CS | 5 | pending | No | 00000000010 |
| S-VERIFY-EXPIRED | CCP-SYN-011 | Synthetic Student 11 | test26f980011@namal.edu.pk | C-A | A-CS | 5 | pending | No | 00000000011 |
| S-RESET-VALID | CCP-SYN-012 | Synthetic Student 12 | test26f980012@namal.edu.pk | C-A | A-CS | 6 | active | Yes | 00000000012 |
| S-RESET-EXPIRED | CCP-SYN-013 | Synthetic Student 13 | test26f980013@namal.edu.pk | C-A | A-CS | 6 | active | Yes | 00000000013 |
| S-B-PENDING | CCP-SYN-014 | Synthetic Student 14 | test26f980014@namal.edu.pk | C-B | B-CS | 2 | pending | Yes | 00000000014 |
| S-RESET-CONSUMED | CCP-SYN-015 | Synthetic Student 15 | test26f980015@namal.edu.pk | C-A | A-CS | 6 | active | Yes | 00000000015 |

Every student has role `student`, `createdAt = T-60 days`, `updatedAt = T-45 days`, and no last-login history. Account hashes are generated at approved load. Unused verification and password-reset fields are null, with the six private token overlays specified in [auth-scenarios.json](data/auth-scenarios.json).

## Administrators

| Alias | Name | Email | Role | Campus | Department | Status |
| --- | --- | --- | --- | --- | --- | --- |
| DA-A1 | Synthetic Administrator DA-A1 | da-a1@dsims.invalid | department_admin | C-A | A-CS | active |
| DA-A2 | Synthetic Administrator DA-A2 | da-a2@dsims.invalid | department_admin | C-A | A-CS | active |
| DA-A3 | Synthetic Administrator DA-A3 | da-a3@dsims.invalid | department_admin | C-A | A-SVC | active |
| DA-B1 | Synthetic Administrator DA-B1 | da-b1@dsims.invalid | department_admin | C-B | B-CS | active |
| DA-B2 | Synthetic Administrator DA-B2 | da-b2@dsims.invalid | department_admin | C-B | B-SVC | active |
| M-A | Synthetic Administrator M-A | m-a@dsims.invalid | management | C-A | n/a | active |
| M-B | Synthetic Administrator M-B | m-b@dsims.invalid | management | C-B | n/a | active |
| SA-1 | Synthetic Administrator SA-1 | sa-1@dsims.invalid | super_admin | C-A | n/a | active |
| SA-2 | Synthetic Administrator SA-2 | sa-2@dsims.invalid | super_admin | C-B | n/a | active |
| DA-INACTIVE | Synthetic Administrator DA-INACTIVE | da-inactive@dsims.invalid | department_admin | C-A | A-CS | inactive |
| DA-RESET-VALID | Synthetic Administrator DA-RESET-VALID | da-reset-valid@dsims.invalid | department_admin | C-A | A-CS | active |

Administrator timestamps are `createdAt = T-65 days` and `updatedAt = T-50 days`. The models allow a null department for management and super-admin accounts. Missing scope is never substituted for a scoped department administrator.

The last-active-super-admin case needs an isolated case state with only one active super admin. Prepare that state during authorized execution using the two baseline accounts, record the setup separately, and restore the profile before other admin cases.

## Core complaint records

| Alias | Owner | Campus | Department | Status | Assignee | Anonymous | History events | Last update |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I-SUB | S-A1 | C-A | A-CS | submitted | n/a | No | 1 | T-345600000ms |
| I-SUB-EDIT | S-A1 | C-A | A-CS | submitted | n/a | No | 1 | T-345600000ms |
| I-SUB-DELETE | S-A1 | C-A | A-CS | submitted | n/a | No | 1 | T-345600000ms |
| I-RACE-ASSIGN | S-A1 | C-A | A-CS | submitted | n/a | No | 1 | T-345600000ms |
| I-REVIEW | S-A1 | C-A | A-CS | under_review | DA-A1 | No | 2 | T-345600000ms |
| I-PROGRESS | S-A1 | C-A | A-CS | in_progress | DA-A1 | No | 3 | T-345600000ms |
| I-RES | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 4 | T-345600000ms |
| I-CLOSED | S-A1 | C-A | A-CS | closed | DA-A1 | No | 5 | T-343800000ms |
| I-REJ | S-A1 | C-A | A-CS | rejected | DA-A1 | No | 3 | T-345600000ms |
| I-OTHER-OWNER | S-A2 | C-A | A-CS | submitted | n/a | No | 1 | T-345600000ms |
| I-A-OTHER-DEPT | S-A3 | C-A | A-SVC | under_review | DA-A3 | No | 2 | T-345600000ms |
| I-B-CROSS | S-B1 | C-B | B-CS | resolved | DA-B1 | No | 4 | T-345600000ms |
| I-B-OTHER-DEPT | S-B2 | C-B | B-SVC | submitted | n/a | No | 1 | T-345600000ms |
| I-F-RES | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 4 | T-345600000ms |
| I-F-CLOSED | S-A1 | C-A | A-CS | closed | DA-A1 | No | 5 | T-343800000ms |
| I-F-REJ | S-A1 | C-A | A-CS | rejected | DA-A1 | No | 3 | T-345600000ms |
| I-F-ALREADY | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 4 | T-345600000ms |
| I-F-ESC-OPEN | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 4 | T-345600000ms |
| I-F-ESC-REVIEWED | S-A2 | C-A | A-CS | resolved | DA-A1 | No | 4 | T-345600000ms |
| I-F-RACE | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 4 | T-345600000ms |
| I-DEL-RES | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 4 | T-345600000ms |
| I-DEL-CLOSED | S-A1 | C-A | A-CS | closed | DA-A1 | No | 5 | T-343800000ms |
| I-DEL-INELIGIBLE | S-A1 | C-A | A-CS | in_progress | DA-A1 | No | 3 | T-345600000ms |
| I-ADMIN-EDIT | S-A1 | C-A | A-CS | under_review | DA-A1 | No | 2 | T-345600000ms |
| I-F-UNHANDLED | S-A1 | C-A | A-CS | in_progress | DA-A1 | No | 3 | T-345600000ms |
| I-ANON | S-A1 | C-A | A-CS | under_review | DA-A1 | Yes | 2 | T-345600000ms |
| I-F-UNASSIGNED | S-A1 | C-A | A-CS | rejected | n/a | No | 2 | T-345600000ms |
| I-REOPEN-0 | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 4 | T-345600000ms |
| I-REOPEN-1 | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 6 | T-345600000ms |
| I-REOPEN-2 | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 8 | T-345600000ms |
| I-REOPEN-3 | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 10 | T-345600000ms |
| I-REOPEN-WORD | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 9 | T-343800000ms |
| I-F-BEFORE | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 4 | T-1209540000ms |
| I-F-AFTER | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 4 | T-1209660000ms |
| I-F-EDITED-EXPIRED | S-A1 | C-A | A-CS | resolved | DA-A1 | No | 5 | T-600000ms |

Every core complaint uses title `Synthetic complaint <alias>`, the literal description and valid `internet / wifi` category pair in [complaints.json](data/complaints.json), `medium` priority, and an empty attachment list. The JSON supplies the complete ordered `updates` history including actor, role, message, timestamp and old/new state. Resolved and Closed records have the valid resolution summary shown there. Rejected records store the rejection reason in their history.

## Time-sensitive and reopen records

| Alias or group | Fixture detail | Planned use |
| --- | --- | --- |
| I-REOPEN-0 / 1 / 2 / 3 | Exactly 0, 1, 2, or 3 Resolved to In Progress owner events, each followed by a resolution | Initial reopen, third permitted reopen and fourth refusal |
| I-REOPEN-WORD | 2 actual reopens plus one same-state history note containing "reopened" | Distinguish a history note from a successful reopen |
| I-F-BEFORE | Resolution at T-14 days+60 seconds | Feedback within window when executed close to T |
| I-F-AFTER | Resolution at T-14 days-60 seconds | Feedback outside handling window |
| I-F-EDITED-EXPIRED | Resolution at T-15 days; wording edit at T-10 minutes | Handling timestamp versus updatedAt |
| I-F-UNASSIGNED | Unassigned issue rejected directly from Submitted | Handling-state eligibility isolated from assignment |
| I-RACE-ASSIGN / I-F-RACE | Separate Submitted and assigned Resolved records | Do not share a record between assignment and feedback races |

For the before-window API case, arrange the call within the 60-second margin or rebuild with a fresh reference. Use the mock clock for exact and +/-1 ms predicate cases. Do not interpret an outdated fixture as a boundary failure.

## Feedback

| Alias | Issue | Student | Admin | State | Rating | Resolved claim | Flag | Escalated | Reviewed | Reviewer |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F-NORMAL | I-F-ALREADY | S-A1 | DA-A1 | resolved | 5 | Yes | No | No | No | n/a |
| F-ESC-OPEN | I-F-ESC-OPEN | S-A1 | DA-A1 | resolved | 2 | Yes | No | Yes | No | n/a |
| F-ESC-REVIEWED | I-F-ESC-REVIEWED | S-A2 | DA-A1 | resolved | 4 | No | No | Yes | Yes | SA-1 |
| F-DELETE-LINKED | I-DEL-CLOSED | S-A1 | DA-A1 | closed | 4 | Yes | No | No | No | n/a |

[feedback.json](data/feedback.json) supplies the exact comment, scope references, notes, and timestamps. The pinned schema has no dedicated review timestamp field. The fixture does not add one. `F-DELETE-LINKED` supplies the existing feedback relationship for the approved local deletion scenario.

## Notifications

| Alias | Recipient | Role | Linked issue | Message | Read |
| --- | --- | --- | --- | --- | --- |
| N-A1-1 | S-A1 | student | I-SUB | Synthetic complaint was received. | No |
| N-A1-2 | S-A1 | student | I-RES | Synthetic complaint was resolved. | No |
| N-A1-3 | S-A1 | student | I-REVIEW | Synthetic case entered department review. | Yes |
| N-A2-1 | S-A2 | student | I-OTHER-OWNER | Synthetic second-account notice. | No |
| N-DA-ANON | DA-A1 | department_admin | I-F-ALREADY | Anonymous feedback received for a handled issue. Rating: 5/5. | No |
| N-DA-REVIEW | DA-A1 | department_admin | I-F-ESC-REVIEWED | An escalated feedback review was completed. | Yes |
| N-SA-ESC | SA-1 | super_admin | I-F-ESC-OPEN | Synthetic feedback requires review. | No |
| N-MA-1 | M-A | management | n/a | Synthetic management readiness notice. | Yes |

The initial core profile gives `S-A1` two unread and one read notification, and `S-A2` one unread. The admin feedback notification contains no student identifier. Original field values are in [notifications.json](data/notifications.json).

## Reporting profile - records

| Alias | Owner | Campus | Department | Status | Created at |
| --- | --- | --- | --- | --- | --- |
| R-01 | S-A1 | C-A | A-CS | submitted | T-172800000ms |
| R-02 | S-A1 | C-A | A-CS | under_review | T-781200000ms |
| R-03 | S-A1 | C-A | A-CS | in_progress | T-784800000ms |
| R-04 | S-A3 | C-A | A-SVC | resolved | T-183600000ms |
| R-05 | S-A3 | C-A | A-SVC | closed | T-792000000ms |
| R-06 | S-A3 | C-A | A-SVC | rejected | T-784800000ms |
| R-07 | S-B1 | C-B | B-CS | submitted | T-172800000ms |
| R-08 | S-B2 | C-B | B-SVC | submitted | T-777600000ms |
| R-09 | S-B1 | C-B | B-CS | in_progress | T-784800000ms |
| R-10 | S-B2 | C-B | B-SVC | resolved | T-183600000ms |

## Reporting profile - expected counts

| Scope | submitted | under_review | in_progress | resolved | closed | rejected | Total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All campuses | 3 | 1 | 2 | 2 | 1 | 1 | 10 |
| C-A | 1 | 1 | 1 | 1 | 1 | 1 | 6 |
| C-B | 2 | 0 | 1 | 1 | 0 | 0 | 4 |
| A-CS | 1 | 1 | 1 | 0 | 0 | 0 | 3 |
| A-SVC | 0 | 0 | 0 | 1 | 1 | 1 | 3 |
| B-CS | 1 | 0 | 1 | 0 | 0 | 0 | 2 |
| B-SVC | 1 | 0 | 0 | 1 | 0 | 0 | 2 |

Date filter `from = T-5 days` and `to = T-1 day` applies to `createdAt`. It includes only `R-01`, `R-04`, `R-07`, and `R-10`: 2 Submitted, 2 Resolved, 2 on Campus A and 2 on Campus B. Unfiltered Management A expects 6 authorized records. Unfiltered super admin expects 10, and Campus B filter expects 4. [Exact expected counts](reporting/expected-counts.json).

## Performance profile - 1,000 complaints

| Owner | Campus | Department | submitted | under_review | in_progress | resolved | closed | rejected | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S-A1 | C-A | A-CS | 67 | 67 | 67 | 67 | 66 | 66 | 400 |
| S-A2 | C-A | A-CS | 34 | 34 | 33 | 33 | 33 | 33 | 200 |
| S-A3 | C-A | A-SVC | 25 | 25 | 25 | 25 | 25 | 25 | 150 |
| S-B1 | C-B | B-CS | 25 | 25 | 25 | 25 | 25 | 25 | 150 |
| S-B2 | C-B | B-SVC | 17 | 17 | 17 | 17 | 16 | 16 | 100 |
| All owners | n/a | n/a | 168 | 168 | 167 | 167 | 165 | 165 | 1000 |

Campus A total is **750** and Campus B total is **250**. The deterministic generator cycles through the six states for each owner, starting with Submitted. For the first-page case, `S-A1` has 400 matching complaints. With `createdAt` descending and page size 20, the expected aliases are `P-S-A1-0400` through `P-S-A1-0381`, in descending order. The profile contains no core complaint, notification, or feedback records. Use the read-only performance profile for the bounded HTTP workloads and the separate core race records for competing writes. [Distribution](performance/distribution.json).

## Token data and private values

| State | Preparation |
| --- | --- |
| valid JWT | Obtain from successful local login during an authorized run. |
| expired JWT | At unit level use a controlled clock; for API coverage, preserve a locally issued token past its expiry while keeping the same service and session configuration. |
| invalid JWT | Use this deliberately malformed noncredential input in the isolated test. |
| logged-out JWT | Obtain a local token, perform an authorized logout, then retain only in local memory for the planned rejection check. |
| suspended-account JWT | Obtain a valid local token before a permitted super-admin suspension, then use that same local token for the case whose acceptance status is approved. |
| valid or expired verification token | Use a generated value and its explicit expiry from the ignored credentials file. |
| valid or expired reset token | Use the generated value and expiry. For exact boundary predicates use a unit-level clock. |
| previously consumed reset token | Start with its valid token. After an authorized successful reset, reuse the same token to observe actual consumption behavior. The fixture does not pre-label an unused token as consumed. |

## Fixture-to-test mapping

| Case family | Review input | Use |
| --- | --- | --- |
| AU / PR | Student and administrator roles, pending/verified combinations, private token overlays, invalid request vectors | Registration, approval, login and password recovery |
| IS / LC | Core scope/ownership aliases and complaint-state/reopen/delete fixtures | Submission, assignment, ownership, lifecycle, reason boundaries and audit observations |
| FB / NT | Core eligibility, expiry, existing feedback, distinct recipients and unread states | Feedback decision tables, privacy, notification ownership and counts |
| AD / LK | Both campus trees and all administrator roles | Role restrictions, administrator creation and reference validation |
| RP | Reporting profile only | Counts by campus, department, status and date; role views |
| NF-01 and bounded workloads | Performance profile only | Expected 20-item page and read workload distribution |
| NF-03 competing writes / NF-05 recovery | Dedicated core race aliases and committed core records | Validate independent write races and persistence after restart |
| W-I / W-F | Mock fixture JSON only | Handler predicates and controlled exception paths, with no real Mongo references |

## Review files and technique coverage

- [Black-box input catalog](black-box-inputs/input-vectors.json) includes exact base requests, alternative values, missing fields, wrong types, factorized worst-case combinations, and explicit decision/state rows. Negative inputs stay outside the baseline database. Each omit-list member is a separate missing-field variant unless a case explicitly combines them.
- [White-box status-update fixtures](white-box-fixtures/update-issue-status.json) define default mocked lookup, scope, state, document save and notifications, with sparse overrides for guards and controlled exceptions.
- [White-box feedback fixtures](white-box-fixtures/submit-feedback.json) define default mocked ownership, issue timing, duplicate lookup, writes and notification behavior. Mock fixtures are never staged into MongoDB.
- The mock maps use dotted override paths and a separate omit list. Named mock outcomes such as resolve/reject are unit-harness instructions for future design. They are not test verdicts. For a successful feedback variant, the mock creator should return the supplied fields with the fixed fixture ID.
- [Fixture operations and isolation gates](README.md) explain the deterministic aliases, private credential files, time anchors, one-profile policy and restricted reset. No fixture operation has touched the database in this milestone.

## Approved source function groups

| Test data | Selected function group |
| --- | --- |
| Student eligibility, pending accounts and token methods | `registerStudent`, `verifyEmail`, `loginUser`, `logoutUser`, `getCurrentUser`, `getPendingStudents`, `approveStudent`, `rejectStudent`, `protect`, `authorizeRoles`, `forgotPassword`, `resetPassword` |
| Core complaints, foreign scopes, ownership, and masked identity | `createIssue`, `getMyIssues`, `getIssueById`, `getDepartmentIssues`, `getAllIssuesSuperAdmin`, `assignIssueToAdmin`, `updateIssueStatus`, `reopenIssue`, `updateOwnIssue`, `deleteOwnIssue`, `superAdminDeleteIssue`, `adminEditIssue`, `anonymizeIfNeeded` |
| Handled complaints, reviewed/unreviewed feedback and notification recipients | `submitFeedback`, `getMyFeedback`, `getMyAdminFeedback`, `getEscalatedFeedbacks`, `reviewFeedback`, `getMyNotifications`, `getUnreadCount`, `markAsRead`, `markAllAsRead` |
| Administrative roles and status | `createAdmin`, `updateAdminStatus`, `listAllAdmins`, `getAdminDetail` |
| Known counts and campus/category data | `getIssueCountByStatus`, `buildMatchStage`, `getStudentDashboardStats`, `getAdminDashboardStats`, `getAllCampuses`, `getDepartmentsByCampus`, `getCategories` |
