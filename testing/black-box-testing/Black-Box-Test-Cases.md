# DSIMS Black-Box Test Cases

**Design baseline.** SUT revision `5a7bed38b15f005bcc971c1848d5f8ddbd7f8448`. Run only after explicit approval, on the isolated Phase 1 database. The [approved Test Plan](../Test-Plan.md) and applicable SRS define the expected outcomes. [Static findings](../static-testing/Static-Testing-Report.md) guide selection. The [fixture review package](../fixtures/README.md) defines aliases, base requests, private credentials and restoration. Treat each successful mutation as isolated. Restore the applicable profile before a case that needs its original state. Evaluate expected results through observable UI or API outcomes and permitted read-only database observations. Actual verdicts are in the [status index](Black-Box-Case-Status.csv).

**Approved clarifications for this specification** FR-F01 includes the exact 336-hour cutoff, measured from the latest successful resolution or rejection event. Feedback at exactly 336 hours is accepted; closing or editing does not restart the window. FR-A08 requires at least eight characters for a student registration password. These decisions are recorded in [Requirement Clarifications](Requirement-Clarifications.md) and supplement the original SRS and static-review baseline. TC-170 remains Pending because its replay procedure is unresolved. See the linked status index for the latest case-by-case execution state.

**How to read the tables** Each function has its route and setup above the table. Every input field has its own column; the last column is the expected result. In equivalence partitioning, the expected result begins with **Valid** or **Invalid**. `Omitted` means the field is not sent. `null`, `""`, and `"     "` are distinct values. `"x".repeat(n)` and `"q".repeat(n)` mean exact strings of that length. Authenticated cases use a local Bearer session for the actor email shown. `credentialFile#/password` and token references point to private synthetic values created by the approved fixture load. `ISO(T-5d)` and `ISO(T-1d)` are UTC dates calculated from the recorded fixture time T. The 24-character ObjectIds are deterministic values from [fixture-data.cjs](../fixtures/scripts/fixture-data.cjs) if that profile is loaded. Values unavailable until preparation are listed under [Unresolved exact inputs](#unresolved-exact-inputs).

## 1. Equivalence Partitioning

Select representative values from input groups expected to behave alike.

| Function Name | Reason for Selection | Requirement ID |
| --- | --- | --- |
| registerStudent() | Separates valid institutional identities from invalid and duplicate identities. | FR-A06, FR-A08, DR-04 |
| loginUser() | Separates eligible accounts, ineligible accounts, and incorrect credentials. | FR-A06 |
| getIssueById() | Separates owned and authorized records from foreign scopes. | FR-A07, FR-I03, NFR-04 |
| createIssue() | Separates valid routing/category inputs from mismatched ones. | FR-I01, FR-I02, DR-01, DR-04 |
| getIssueCountByStatus() | Separates authorized report scopes and checks known aggregates. | FR-M03, NFR-04 |
| getMyFeedback() | Separates own feedback, foreign feedback, and a case without feedback. | FR-F04 |
| getMyAdminFeedback() | Checks the departmental privacy equivalence class. | FR-F04, NFR-04 |
| getMyNotifications() | Separates recipient scopes and verifies known counts. | FR-N01 |
| createAdmin() | Separates supported roles and valid references from invalid scope. | Test Plan §4 Administrator creation, DR-01, DR-04 |
| verifyEmail() | Separates valid and expired verification links. | FR-A06, FR-A08; Test Plan §4 |
| protect() | Separates eligible sessions from missing, unusable or revoked sessions. | FR-A09, NFR-04 |
| forgotPassword() | Separates accounts eligible for simulated recovery from ineligible accounts. | Test Plan §4 Password recovery |

### registerStudent()

**Requirements** FR-A06, FR-A08, DR-04  
**Route** `POST /auth/register`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Email | Student ID | Name | Password | Campus ID | Department ID | Semester | Contact No. | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-01 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `6` | `00000009999` | Valid — Create one pending, unverified student. |
| TC-02 | `test26f989999@example.invalid` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `6` | `00000009999` | Invalid — Reject. Create no account. |
| TC-03 | `test26f980001@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `6` | `00000009999` | Invalid — Reject duplicate email. Keep existing student unchanged. |
| TC-04 | `test26f989999@namal.edu.pk` | `CCP-SYN-001` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `6` | `00000009999` | Invalid — Reject duplicate student ID. Create no account. |

### loginUser()

**Requirements** FR-A06  
**Route** `POST /auth/login`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Email | Password | Account Status | Verified | Expected Result |
| --- | --- | --- | --- | --- | --- |
| TC-05 | `test26f980001@namal.edu.pk` | `credentialFile#/password` | `active` | `true` | Valid — Allow login as student. |
| TC-06 | `da-a1@dsims.invalid` | `credentialFile#/password` | `active` | N/A | Valid — Allow login as department admin. |
| TC-07 | `m-a@dsims.invalid` | `credentialFile#/password` | `active` | N/A | Valid — Allow login as management. |
| TC-08 | `sa-1@dsims.invalid` | `credentialFile#/password` | `active` | N/A | Valid — Allow login as super admin. |
| TC-09 | `test26f980008@namal.edu.pk` | `credentialFile#/password` | `pending` | `false` | Invalid — Deny login. Issue no usable session. |
| TC-10 | `test26f980006@namal.edu.pk` | `credentialFile#/password` | `pending` | `true` | Invalid — Deny login while approval is pending. |
| TC-11 | `test26f980009@namal.edu.pk` | `credentialFile#/password` | `suspended` | `true` | Invalid — Deny login. |
| TC-12 | `da-inactive@dsims.invalid` | `credentialFile#/password` | `inactive` | N/A | Invalid — Deny login. |
| TC-13 | `test26f980001@namal.edu.pk` | `"x".repeat(8)` | `active` | `true` | Invalid — Deny login. Issue no usable session. |

### getIssueById()

**Requirements** FR-A07, FR-I03, NFR-04  
**Route** `GET /issues/:issue_id`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Issue Status | Expected Result |
| --- | --- | --- | --- | --- |
| TC-14 | `test26f980001@namal.edu.pk` | `a5d501050000000000000001` | `submitted` | Valid — Return the student's own issue with matching status and history. |
| TC-15 | `test26f980002@namal.edu.pk` | `a5d501050000000000000001` | `submitted` | Invalid — Deny foreign-student access. Return no issue details. |
| TC-16 | `da-a1@dsims.invalid` | `a5d50105000000000000001a` | `under_review` | Valid — Return authorized issue with student identity masked. |
| TC-17 | `da-a3@dsims.invalid` | `a5d501050000000000000001` | `submitted` | Invalid — Deny access across departments in the same campus. |
| TC-18 | `da-b1@dsims.invalid` | `a5d501050000000000000001` | `submitted` | Invalid — Deny access across campuses. |

### createIssue()

**Requirements** FR-I01, FR-I02, DR-01, DR-04  
**Route** `POST /issues`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Title | Description | Primary Category | Subcategory | Priority | Department ID | Anonymous | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-19 | `test26f980001@namal.edu.pk` | `Synthetic Wi-Fi interruption` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Valid — Create exactly one Submitted issue with correct owner and department. |
| TC-20 | `test26f980001@namal.edu.pk` | `Synthetic Wi-Fi interruption` | `Synthetic service interruption in a controlled local environment.` | `internet` | `ac` | `medium` | `a5d501020000000000000001` | `false` | Invalid — Reject invalid category pairing. Create no issue. |
| TC-21 | `test26f980001@namal.edu.pk` | `Synthetic Wi-Fi interruption` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `critical` | `a5d501020000000000000001` | `false` | Invalid — Reject invalid priority. Create no issue. |
| TC-22 | `test26f980001@namal.edu.pk` | `Synthetic Wi-Fi interruption` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000003` | `false` | Invalid — Deny cross-campus routing. Create no issue. |

### getIssueCountByStatus()

**Requirements** FR-M03, NFR-04  
**Route** `GET /reports/status-count`.  
**Setup** Use the isolated reporting fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Campus Filter | From | To | Expected Result |
| --- | --- | --- | --- | --- | --- |
| TC-23 | `m-a@dsims.invalid` | Omitted | Omitted | Omitted | Valid — Return one issue in each of six states, total 6, from C-A. |
| TC-24 | `sa-1@dsims.invalid` | Omitted | Omitted | Omitted | Valid — Return 3 Submitted, 1 Under Review, 2 In Progress, 2 Resolved, 1 Closed, 1 Rejected. Total 10. |
| TC-25 | `sa-1@dsims.invalid` | `a5d502010000000000000002` | Omitted | Omitted | Valid — Return 2 Submitted, 1 In Progress and 1 Resolved. Total 4. |
| TC-26 | `sa-1@dsims.invalid` | Omitted | `ISO(T-5d)` | `ISO(T-1d)` | Valid — Return 2 Submitted and 2 Resolved. Total 4. |
| TC-27 | `m-a@dsims.invalid` | `a5d502010000000000000002` | Omitted | Omitted | Invalid — Reject the foreign-campus filter under corrected SR-11. Return no C-B records. Exact HTTP status is unspecified. |
| TC-28 | `test26f980001@namal.edu.pk` | Omitted | Omitted | Omitted | Invalid — Deny report access. Return no report data. |

### getMyFeedback()

**Requirements** FR-F04  
**Route** `GET /feedback/issue/:issue_id/my`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Existing Feedback ID | Expected Result |
| --- | --- | --- | --- | --- |
| TC-29 | `test26f980001@namal.edu.pk` | `a5d501050000000000000011` | `a5d501060000000000000001` | Valid — Return own F-NORMAL record. |
| TC-30 | `test26f980002@namal.edu.pk` | `a5d501050000000000000011` | `a5d501060000000000000001` | Invalid — Return no foreign feedback or identity. |
| TC-31 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | None | Valid — Return no existing feedback. |

### getMyAdminFeedback()

**Requirements** FR-F04, NFR-04  
**Route** `GET /feedback/my-admin-feedback`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Expected Result |
| --- | --- | --- |
| TC-32 | `da-a1@dsims.invalid` | Valid — Return own-handled feedback without student identity fields. |
| TC-33 | `m-a@dsims.invalid` | Invalid — Deny access. Return no feedback data. |

### getMyNotifications()

**Requirements** FR-N01  
**Route** `GET /notifications?unread=true`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Unread Only | Expected Result |
| --- | --- | --- | --- |
| TC-34 | `test26f980001@namal.edu.pk` | `true` | Valid — Return N-A1-1 and N-A1-2. Unread count 2. |
| TC-35 | `test26f980002@namal.edu.pk` | `true` | Valid — Return only N-A2-1. Unread count 1. |

### createAdmin()

**Requirements** Test Plan §4 Administrator creation, DR-01, DR-04  
**Route** `POST /admins`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Name | New Email | Password | Role | Campus ID | Department ID | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-36 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `department_admin` | `a5d501010000000000000001` | `a5d501020000000000000001` | Valid — Create one scoped department admin. |
| TC-37 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `management` | `a5d501010000000000000001` | Omitted | Valid — Create one campus management account. |
| TC-38 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `super_admin` | `a5d501010000000000000001` | Omitted | Invalid — Reject API creation of super admin. |
| TC-39 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `department_admin` | `a5d501010000000000000001` | `a5d501020000000000000003` | Invalid — Reject mismatched department. Create no admin. |
| TC-40 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `da-a1@dsims.invalid` | `"q".repeat(8)` | `department_admin` | `a5d501010000000000000001` | `a5d501020000000000000001` | Invalid — Reject duplicate email. Create no admin. |
| TC-41 | `da-a1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `department_admin` | `a5d501010000000000000001` | `a5d501020000000000000001` | Invalid — Deny creation by department admin. |

### verifyEmail()

**Requirements** FR-A06, FR-A08; Test Plan §4  
**Route** `GET /auth/verify/:token`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Student Email | Token Reference | Token State | Expected Result |
| --- | --- | --- | --- | --- |
| TC-42 | `test26f980010@namal.edu.pk` | `credentialFile#/tokens/S-VERIFY-VALID/value` | Valid, unused | Valid — Mark verified. Account remains pending approval. |
| TC-43 | `test26f980011@namal.edu.pk` | `credentialFile#/tokens/S-VERIFY-EXPIRED/value` | Expired | Invalid — Reject; keep unverified. |

### protect()

**Requirements** FR-A09, NFR-04  
**Route** `GET /issues/my (TC-44–48); GET /issues/department (TC-297); POST /auth/login (TC-298)`.  
**Setup** Use the isolated core fixture at T. For TC-44, log in as `test26f980001@namal.edu.pk` and use that JWT. TC-45 omits the header; TC-46 sends the literal malformed token; TC-47 uses a locally expired JWT; TC-48 uses a JWT after local logout. See [unresolved private values](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Authorization Header | Password | Operation | Expected Result |
| --- | --- | --- | --- | --- | --- |
| TC-44 | `test26f980001@namal.edu.pk` | Valid local JWT | Omitted | GET /issues/my | Valid — Return authorized own list. |
| TC-45 | `test26f980001@namal.edu.pk` | Missing | Omitted | GET /issues/my | Invalid — Deny protected access. |
| TC-46 | `test26f980001@namal.edu.pk` | `not-a-dsims-jwt` | Omitted | GET /issues/my | Invalid — Deny protected access. |
| TC-47 | `test26f980001@namal.edu.pk` | Expired local JWT | Omitted | GET /issues/my | Invalid — Deny protected access. |
| TC-48 | `test26f980001@namal.edu.pk` | Logged-out local JWT | Omitted | GET /issues/my | Invalid — Deny protected access. |

### forgotPassword()

**Requirements** Test Plan §4 Password recovery  
**Route** `POST /auth/forgot-password`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Email | Account Status | Expected Result |
| --- | --- | --- | --- |
| TC-49 | `test26f980012@namal.edu.pk` | `active` | Valid — Issue an eligible simulated local reset link. |
| TC-50 | `da-reset-valid@dsims.invalid` | `active` | Valid — Issue an eligible simulated local reset link. |
| TC-51 | `test26f980006@namal.edu.pk` | `pending` | Invalid — Issue no usable reset link. |
| TC-52 | `da-inactive@dsims.invalid` | `inactive` | Invalid — Issue no usable reset link. |
| TC-53 | `unknown@dsims.invalid` | Unknown email | Invalid — Issue no usable reset link. |

## 2. Boundary Value Analysis

Vary a bounded field while keeping other inputs nominal. R(n) means exactly n ASCII x characters, without padding unless shown.

| Function Name | Reason for Selection | Requirement ID |
| --- | --- | --- |
| registerStudent() | Exercises both semester endpoints and adjacent values. | FR-A08 |
| createIssue() | Checks the two title limits and the description minimum. | FR-I02 |
| updateIssueStatus() | Checks the minimum resolution summary and rejection reason. | FR-L03, DR-03 |
| reopenIssue() | Verifies the trimmed minimum reason length. | FR-L04 |
| submitFeedback() | Verifies both rating bounds and the optional comment length limit. | FR-F01, FR-F02 |
| resetPassword() | Checks the minimum length without conflating it with token eligibility. | Test Plan §4 Password recovery |
| adminEditIssue() | Checks the minimum edit reason boundary. | Test Plan §4 Administrative editing |
| createAdmin() | Checks the approved minimum password length. | Test Plan §4 Administrator creation, SR-12 |
| superAdminDeleteIssue() | Completes adjacent coverage above the 20-character minimum. | FR-L06, Test Plan §4 Deletion |
| reviewFeedback() | Completes adjacent coverage above the 20-character minimum. | Test Plan §4 Feedback review |

### registerStudent()

**Requirements** FR-A08  
**Route** `POST /auth/register`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Email | Student ID | Name | Password | Campus ID | Department ID | Semester | Contact No. | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-54 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `0` | `00000009999` | Reject registration; create no student. |
| TC-55 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `1` | `00000009999` | Accept registration as pending and unverified. |
| TC-56 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `2` | `00000009999` | Accept registration as pending and unverified. |
| TC-57 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `6` | `00000009999` | Accept registration as pending and unverified. |
| TC-58 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `11` | `00000009999` | Accept registration as pending and unverified. |
| TC-59 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `12` | `00000009999` | Accept registration as pending and unverified. |
| TC-60 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `13` | `00000009999` | Reject registration; create no student. |

### createIssue()

**Requirements** FR-I02  
**Route** `POST /issues`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Title | Description | Primary Category | Subcategory | Priority | Department ID | Anonymous | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-61 | `test26f980001@namal.edu.pk` | `"x".repeat(4)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Reject; no complaint. |
| TC-62 | `test26f980001@namal.edu.pk` | `"x".repeat(5)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Accept; save exactly one Submitted complaint. |
| TC-63 | `test26f980001@namal.edu.pk` | `"x".repeat(6)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Accept; save exactly one Submitted complaint. |
| TC-64 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Accept; save exactly one Submitted complaint. |
| TC-65 | `test26f980001@namal.edu.pk` | `"x".repeat(149)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Accept; save exactly one Submitted complaint. |
| TC-66 | `test26f980001@namal.edu.pk` | `"x".repeat(150)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Accept; save exactly one Submitted complaint. |
| TC-67 | `test26f980001@namal.edu.pk` | `"x".repeat(151)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Reject; no complaint. |
| TC-68 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `"x".repeat(19)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Reject; no complaint. |
| TC-69 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `"x".repeat(20)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Accept; save exactly one Submitted complaint. |
| TC-70 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `"x".repeat(21)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Accept; save exactly one Submitted complaint. |

### updateIssueStatus()

**Requirements** FR-L03, DR-03  
**Route** `PATCH /issues/:issue_id/status`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Current Status | Assigned Admin ID | New Status | Resolution Summary | Rejection Reason | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-71 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `resolved` | `"x".repeat(29)` | Omitted | Reject; keep In Progress and history unchanged. |
| TC-72 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `resolved` | `"x".repeat(30)` | Omitted | Resolve and append one event. |
| TC-73 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `resolved` | `"x".repeat(31)` | Omitted | Resolve and save the summary. |
| TC-74 | `da-a1@dsims.invalid` | `a5d501050000000000000005` | `under_review` | `DA-A1` | `rejected` | Omitted | `"x".repeat(19)` | Reject mutation; retain Under Review and history. |
| TC-75 | `da-a1@dsims.invalid` | `a5d501050000000000000005` | `under_review` | `DA-A1` | `rejected` | Omitted | `"x".repeat(20)` | Save Rejected and append one event. |
| TC-76 | `da-a1@dsims.invalid` | `a5d501050000000000000005` | `under_review` | `DA-A1` | `rejected` | Omitted | `"x".repeat(21)` | Save Rejected and record the reason. |

### reopenIssue()

**Requirements** FR-L04  
**Route** `PATCH /issues/:issue_id/reopen`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Current Status | Prior Reopens | Reason | Expected Result |
| --- | --- | --- | --- | --- | --- | --- |
| TC-77 | `test26f980001@namal.edu.pk` | `a5d50105000000000000001c` | `resolved` | `0` | `"x".repeat(19)` | Reject; keep Resolved and history unchanged. |
| TC-78 | `test26f980001@namal.edu.pk` | `a5d50105000000000000001c` | `resolved` | `0` | `"x".repeat(20)` | Move to In Progress and append one reopen event. |
| TC-79 | `test26f980001@namal.edu.pk` | `a5d50105000000000000001c` | `resolved` | `0` | `"x".repeat(21)` | Move to In Progress and append one reopen event. |
| TC-80 | `test26f980001@namal.edu.pk` | `a5d50105000000000000001c` | `resolved` | `0` | `" xxxxxxxxxxxxxxxxxxx "` | Reject; trimmed length is 19. |

### submitFeedback()

**Requirements** FR-F01, FR-F02  
**Route** `POST /feedback/issue/:issue_id`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Use the issue state and handling time in each row; `None` means no successful handling event. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Issue Status | Existing Feedback ID | Rating | Review Flag | Actually Resolved | Comment | Handling Time | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-81 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `0` | `false` | `true` | Omitted | `T-345600000ms` | Reject; no feedback. |
| TC-82 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `1` | `false` | `true` | Omitted | `T-345600000ms` | Accept one feedback record. |
| TC-83 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `2` | `false` | `true` | Omitted | `T-345600000ms` | Accept one feedback record. |
| TC-84 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `3` | `false` | `true` | Omitted | `T-345600000ms` | Accept one feedback record. |
| TC-85 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `true` | Omitted | `T-345600000ms` | Accept one feedback record. |
| TC-86 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `5` | `false` | `true` | Omitted | `T-345600000ms` | Accept one feedback record. |
| TC-87 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `6` | `false` | `true` | Omitted | `T-345600000ms` | Reject; no feedback. |
| TC-88 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `true` | `"x".repeat(1999)` | `T-345600000ms` | Accept one feedback record. |
| TC-89 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `true` | `"x".repeat(2000)` | `T-345600000ms` | Accept one feedback record. |
| TC-90 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `true` | `"x".repeat(2001)` | `T-345600000ms` | Reject; no feedback. |

### resetPassword()

**Requirements** Test Plan §4 Password recovery  
**Route** `PATCH /auth/reset-password/:token`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Account Email | Token Reference | Token State | New Password | Expected Result |
| --- | --- | --- | --- | --- | --- |
| TC-91 | `test26f980012@namal.edu.pk` | `credentialFile#/tokens/S-RESET-VALID/value` | Valid, unused | `"q".repeat(7)` | Reject; existing password stays valid. |
| TC-92 | `test26f980012@namal.edu.pk` | `credentialFile#/tokens/S-RESET-VALID/value` | Valid, unused | `"q".repeat(8)` | Reset succeeds; old password becomes invalid and token is consumed. |
| TC-93 | `test26f980012@namal.edu.pk` | `credentialFile#/tokens/S-RESET-VALID/value` | Valid, unused | `"q".repeat(9)` | Reset succeeds; old password becomes invalid and token is consumed. |

### adminEditIssue()

**Requirements** Test Plan §4 Administrative editing  
**Route** `PATCH /issues/:issue_id/admin-edit`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Title | Description | Edit Reason | Expected Result |
| --- | --- | --- | --- | --- | --- | --- |
| TC-94 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `Synthetic title update` | Omitted | `"x".repeat(14)` | Reject; title, status and history unchanged. |
| TC-95 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `Synthetic title update` | Omitted | `"x".repeat(15)` | Save new title and edit history; preserve issue status. |
| TC-96 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `Synthetic title update` | Omitted | `"x".repeat(16)` | Save new title and edit history; preserve issue status. |

### resetPassword() — token lifetime

**Requirements** Test Plan §4 Password recovery, SR-02  
**Route** `PATCH /auth/reset-password/:token`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Account Email | Token Reference | Token State | New Password | Expected Result |
| --- | --- | --- | --- | --- | --- |
| TC-204 | `test26f980012@namal.edu.pk` | `credentialFile#/tokens/S-RESET-VALID/value` | Expiry=T+1s | `"q".repeat(8)` | Accept and consume the token. |
| TC-205 | `test26f980012@namal.edu.pk` | `credentialFile#/tokens/S-RESET-VALID/value` | Expiry=T | `"q".repeat(8)` | Reject. The one-hour lifetime has ended; password unchanged. |
| TC-206 | `test26f980012@namal.edu.pk` | `credentialFile#/tokens/S-RESET-VALID/value` | Expiry=T-1s | `"q".repeat(8)` | Reject expired token; password unchanged. |

### submitFeedback() — handling-time boundary

**Requirements** FR-F01, Test Plan §4, SR-08  
**Route** `POST /feedback/issue/:issue_id`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Use the issue state and handling time in each row; `None` means no successful handling event. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Issue Status | Existing Feedback ID | Rating | Review Flag | Actually Resolved | Comment | Handling Time | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-207 | `test26f980001@namal.edu.pk` | `{controlled issue id}` | `resolved` | None | `4` | `false` | `true` | Omitted | `T-14d+1s` | Accept one feedback record. |
| TC-208 | `test26f980001@namal.edu.pk` | `{controlled issue id}` | `resolved` | None | `4` | `false` | `true` | Omitted | `T-14d` | Accept one feedback record at the inclusive cutoff. |
| TC-209 | `test26f980001@namal.edu.pk` | `{controlled issue id}` | `resolved` | None | `4` | `false` | `true` | Omitted | `T-14d-1s` | Reject; create no feedback. |

### createAdmin()

**Requirements** Test Plan §4 Administrator creation, SR-12  
**Route** `POST /admins`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Name | New Email | Password | Role | Campus ID | Department ID | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-210 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(7)` | `department_admin` | `a5d501010000000000000001` | `a5d501020000000000000001` | Reject; no account created. |
| TC-211 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `department_admin` | `a5d501010000000000000001` | `a5d501020000000000000001` | Create one scoped administrator. |
| TC-212 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(9)` | `department_admin` | `a5d501010000000000000001` | `a5d501020000000000000001` | Create one scoped administrator. |

### registerStudent() — registration password boundary

**Requirements** FR-A08; approved registration password clarification  
**Route** `POST /auth/register`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Email | Student ID | Name | Password | Campus ID | Department ID | Semester | Contact No. | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-213 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(7)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `6` | `00000009999` | Reject registration; create no account. |
| TC-214 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `6` | `00000009999` | Accept valid registration as pending and unverified. |
| TC-215 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(9)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `6` | `00000009999` | Accept valid registration as pending and unverified. |

### superAdminDeleteIssue()

**Requirements** FR-L06, Test Plan §4 Deletion  
**Route** `DELETE /issues/:issue_id/super-delete`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Issue Status | Delete Reason | Expected Result |
| --- | --- | --- | --- | --- | --- |
| TC-216 | `sa-1@dsims.invalid` | `a5d501050000000000000015` | `resolved` | `"x".repeat(21)` | Delete eligible issue and preserve audit evidence. |

### reviewFeedback()

**Requirements** Test Plan §4 Feedback review  
**Route** `PATCH /feedback/:feedback_id/review`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Feedback ID | Escalated Before | Reviewed Before | Review Notes | Expected Result |
| --- | --- | --- | --- | --- | --- | --- |
| TC-217 | `sa-1@dsims.invalid` | `a5d501060000000000000002` | `true` | `false` | `"x".repeat(21)` | Persist review and deliver anonymous handling-admin notification. |


## 3. Robustness Testing

Use out-of-range, missing, malformed, and wrong-type values to check safe rejection.

| Function Name | Reason for Selection | Requirement ID |
| --- | --- | --- |
| registerStudent() | Exercises required fields and invalid numeric types. | FR-A08, DR-04 |
| createIssue() | Checks API validation before persistence. | FR-I01, FR-I02, DR-01 |
| updateIssueStatus() | Checks missing fields, malformed IDs, and invalid outcome types. | FR-L02, FR-L03, FR-L07, SC-16 |
| submitFeedback() | Distinguishes malformed body values from valid feedback. | FR-F02 |
| createAdmin() | Verifies rejection of malformed administrator creation inputs. | Test Plan §4 Administrator creation |

### registerStudent()

**Requirements** FR-A08, DR-04  
**Route** `POST /auth/register`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Email | Student ID | Name | Password | Campus ID | Department ID | Semester | Contact No. | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-97 | Omitted | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `6` | `00000009999` | Reject missing email. Create no account. |
| TC-98 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `1.5` | `00000009999` | Reject non-integer semester. Create no account. |
| TC-99 | `test26f989999@namal.edu.pk` | `CCP-INPUT-UNIQUE` | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `null` | `00000009999` | Reject missing valid semester. Create no account. |
| TC-100 | `test26f989999@namal.edu.pk` | Omitted | `Synthetic Intake Student` | `"x".repeat(8)` | `a5d501010000000000000001` | `a5d501020000000000000001` | `6` | `00000009999` | Reject missing student ID. Create no account. |

### createIssue()

**Requirements** FR-I01, FR-I02, DR-01  
**Route** `POST /issues`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Title | Description | Primary Category | Subcategory | Priority | Department ID | Anonymous | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-101 | `test26f980001@namal.edu.pk` | Omitted | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Reject missing title. No issue. |
| TC-102 | `test26f980001@namal.edu.pk` | `7` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Reject wrong title type without creating an issue. |
| TC-103 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `{}` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Reject wrong description type without creating an issue. |
| TC-104 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `bad-id` | `false` | Reject malformed department ID. No issue. |
| TC-105 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `ffffffffffffffffffffffff` | `false` | Reject nonexistent department. No issue. |

### updateIssueStatus()

**Requirements** FR-L02, FR-L03, FR-L07, SC-16  
**Route** `PATCH /issues/:issue_id/status`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Current Status | Assigned Admin ID | New Status | Resolution Summary | Rejection Reason | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-106 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | Omitted | `"x".repeat(30)` | Omitted | Reject; no status/history change. |
| TC-107 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `unrecognized` | `"x".repeat(30)` | Omitted | Reject; no status/history change. |
| TC-108 | `da-a1@dsims.invalid` | `bad-id` | — | `null` | `resolved` | `"x".repeat(30)` | Omitted | Reject before mutation. |
| TC-109 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `resolved` | `30` | Omitted | Reject invalid summary type; no mutation. |

### submitFeedback()

**Requirements** FR-F02  
**Route** `POST /feedback/issue/:issue_id`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Use the issue state and handling time in each row; `None` means no successful handling event. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Issue Status | Existing Feedback ID | Rating | Review Flag | Actually Resolved | Comment | Handling Time | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-110 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | Omitted | `false` | `true` | Omitted | `T-345600000ms` | Reject; no feedback. |
| TC-111 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `"5"` | `false` | `true` | Omitted | `T-345600000ms` | Reject non-numeric input; no feedback. |
| TC-112 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `2.5` | `false` | `true` | Omitted | `T-345600000ms` | Reject non-integer rating; no feedback. |
| TC-113 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `"true"` | Omitted | `T-345600000ms` | Reject invalid outcome type; no feedback. |
| TC-114 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | Omitted | Omitted | `T-345600000ms` | Reject missing outcome; no feedback. |

### createIssue() — empty fields and category

**Requirements** FR-I01, FR-I02, DR-04  
**Route** `POST /issues`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Title | Description | Primary Category | Subcategory | Priority | Department ID | Anonymous | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-218 | `test26f980001@namal.edu.pk` | `""` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Reject; no complaint. |
| TC-219 | `test26f980001@namal.edu.pk` | `"     "` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Reject after trimming; no complaint. |
| TC-220 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `null` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Reject; no complaint. |
| TC-221 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `Synthetic service interruption in a controlled local environment.` | `unknown_category` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Reject unsupported category; no complaint. |

### createAdmin()

**Requirements** Test Plan §4 Administrator creation  
**Route** `POST /admins`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Name | New Email | Password | Role | Campus ID | Department ID | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-222 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `observer` | `a5d501010000000000000001` | `a5d501020000000000000001` | Reject unsupported role; create no account. |
| TC-223 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `null` | `department_admin` | `a5d501010000000000000001` | `a5d501020000000000000001` | Reject null password; create no account. |
| TC-224 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `department_admin` | `bad-id` | `a5d501020000000000000001` | Reject malformed campus ID; create no account. |


Classical robustness for independent inputs with two bounds uses six values per variable (min−1, min, min+1, max−1, max, max+1) plus the all-nominal case, for **6n + 1** when varying one factor at a time. Reuse TC-54–TC-60 for semester, TC-61–TC-67 for title, and TC-81–TC-87 for rating boundary values instead of duplicating executions. Apply only documented endpoints to minimum-only fields. Invalid inputs in this section must produce controlled rejection, with no unintended mutation, unexpected HTTP 500, or process crash. TC-105 covers a nonexistent department and TC-107 an invalid status value.

## 4. Worst-Case Testing

Apply a Cartesian product to boundary values of multiple fields. Title has two documented limits; description has one. Use title lengths {5, 6, 78, 149, 150} × description lengths {20, 21, 65} = 15 valid combinations. No description maximum is assumed.

| Function Name | Reason for Selection | Requirement ID |
| --- | --- | --- |
| createIssue() | Checks whether valid text boundaries remain valid when combined. | FR-I01, FR-I02 |
| submitFeedback() | Combines valid rating boundaries and the documented optional comment limit. | FR-F01, FR-F02; documented 2,000-character comment maximum |
| updateOwnIssue() | Combines the independent valid title and description boundaries on edit. | FR-I02, FR-I04 |
| adminEditIssue() | Combines title boundaries and threshold-adjacent edit reasons. | Test Plan §4 Administrative editing, FR-I02 |

### createIssue()

**Requirements** FR-I01, FR-I02  
**Route** `POST /issues`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Title | Description | Primary Category | Subcategory | Priority | Department ID | Anonymous | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-115 | `test26f980001@namal.edu.pk` | `"x".repeat(5)` | `"x".repeat(20)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-116 | `test26f980001@namal.edu.pk` | `"x".repeat(5)` | `"x".repeat(21)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-117 | `test26f980001@namal.edu.pk` | `"x".repeat(5)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-118 | `test26f980001@namal.edu.pk` | `"x".repeat(6)` | `"x".repeat(20)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-119 | `test26f980001@namal.edu.pk` | `"x".repeat(6)` | `"x".repeat(21)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-120 | `test26f980001@namal.edu.pk` | `"x".repeat(6)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-121 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `"x".repeat(20)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-122 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `"x".repeat(21)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-123 | `test26f980001@namal.edu.pk` | `"x".repeat(78)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-124 | `test26f980001@namal.edu.pk` | `"x".repeat(149)` | `"x".repeat(20)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-125 | `test26f980001@namal.edu.pk` | `"x".repeat(149)` | `"x".repeat(21)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-126 | `test26f980001@namal.edu.pk` | `"x".repeat(149)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-127 | `test26f980001@namal.edu.pk` | `"x".repeat(150)` | `"x".repeat(20)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-128 | `test26f980001@namal.edu.pk` | `"x".repeat(150)` | `"x".repeat(21)` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |
| TC-129 | `test26f980001@namal.edu.pk` | `"x".repeat(150)` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Save one Submitted complaint with exact chosen text lengths and correct scope. |

### submitFeedback()

**Requirements** FR-F01, FR-F02; documented 2,000-character comment maximum  
**Route** `POST /feedback/issue/:issue_id`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Use the issue state and handling time in each row; `None` means no successful handling event. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Issue Status | Existing Feedback ID | Rating | Review Flag | Actually Resolved | Comment | Handling Time | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-225 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `1` | `false` | `true` | `""` | `T-345600000ms` | Save one feedback; escalation true with flag No and resolved Yes. |
| TC-226 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `1` | `false` | `true` | `"x".repeat(1)` | `T-345600000ms` | Save one feedback; escalation true with flag No and resolved Yes. |
| TC-227 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `1` | `false` | `true` | `"x".repeat(1000)` | `T-345600000ms` | Save one feedback; escalation true with flag No and resolved Yes. |
| TC-228 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `1` | `false` | `true` | `"x".repeat(1999)` | `T-345600000ms` | Save one feedback; escalation true with flag No and resolved Yes. |
| TC-229 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `1` | `false` | `true` | `"x".repeat(2000)` | `T-345600000ms` | Save one feedback; escalation true with flag No and resolved Yes. |
| TC-230 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `2` | `false` | `true` | `""` | `T-345600000ms` | Save one feedback; escalation true with flag No and resolved Yes. |
| TC-231 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `2` | `false` | `true` | `"x".repeat(1)` | `T-345600000ms` | Save one feedback; escalation true with flag No and resolved Yes. |
| TC-232 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `2` | `false` | `true` | `"x".repeat(1000)` | `T-345600000ms` | Save one feedback; escalation true with flag No and resolved Yes. |
| TC-233 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `2` | `false` | `true` | `"x".repeat(1999)` | `T-345600000ms` | Save one feedback; escalation true with flag No and resolved Yes. |
| TC-234 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `2` | `false` | `true` | `"x".repeat(2000)` | `T-345600000ms` | Save one feedback; escalation true with flag No and resolved Yes. |
| TC-235 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `3` | `false` | `true` | `""` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-236 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `3` | `false` | `true` | `"x".repeat(1)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-237 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `3` | `false` | `true` | `"x".repeat(1000)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-238 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `3` | `false` | `true` | `"x".repeat(1999)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-239 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `3` | `false` | `true` | `"x".repeat(2000)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-240 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `true` | `""` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-241 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `true` | `"x".repeat(1)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-242 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `true` | `"x".repeat(1000)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-243 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `true` | `"x".repeat(1999)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-244 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `true` | `"x".repeat(2000)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-245 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `5` | `false` | `true` | `""` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-246 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `5` | `false` | `true` | `"x".repeat(1)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-247 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `5` | `false` | `true` | `"x".repeat(1000)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-248 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `5` | `false` | `true` | `"x".repeat(1999)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |
| TC-249 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `5` | `false` | `true` | `"x".repeat(2000)` | `T-345600000ms` | Save one feedback; escalation false with flag No and resolved Yes. |

### updateOwnIssue()

**Requirements** FR-I02, FR-I04  
**Route** `PATCH /issues/:issue_id`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Current Status | Title | Description | Expected Result |
| --- | --- | --- | --- | --- | --- | --- |
| TC-250 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(5)` | `"x".repeat(20)` | Save both edited fields and keep Submitted status. |
| TC-251 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(5)` | `"x".repeat(21)` | Save both edited fields and keep Submitted status. |
| TC-252 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(5)` | `Synthetic service interruption in a controlled local environment.` | Save both edited fields and keep Submitted status. |
| TC-253 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(6)` | `"x".repeat(20)` | Save both edited fields and keep Submitted status. |
| TC-254 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(6)` | `"x".repeat(21)` | Save both edited fields and keep Submitted status. |
| TC-255 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(6)` | `Synthetic service interruption in a controlled local environment.` | Save both edited fields and keep Submitted status. |
| TC-256 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(78)` | `"x".repeat(20)` | Save both edited fields and keep Submitted status. |
| TC-257 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(78)` | `"x".repeat(21)` | Save both edited fields and keep Submitted status. |
| TC-258 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(78)` | `Synthetic service interruption in a controlled local environment.` | Save both edited fields and keep Submitted status. |
| TC-259 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(149)` | `"x".repeat(20)` | Save both edited fields and keep Submitted status. |
| TC-260 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(149)` | `"x".repeat(21)` | Save both edited fields and keep Submitted status. |
| TC-261 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(149)` | `Synthetic service interruption in a controlled local environment.` | Save both edited fields and keep Submitted status. |
| TC-262 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(150)` | `"x".repeat(20)` | Save both edited fields and keep Submitted status. |
| TC-263 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(150)` | `"x".repeat(21)` | Save both edited fields and keep Submitted status. |
| TC-264 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `"x".repeat(150)` | `Synthetic service interruption in a controlled local environment.` | Save both edited fields and keep Submitted status. |

### adminEditIssue()

**Requirements** Test Plan §4 Administrative editing, FR-I02  
**Route** `PATCH /issues/:issue_id/admin-edit`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Title | Description | Edit Reason | Expected Result |
| --- | --- | --- | --- | --- | --- | --- |
| TC-265 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(5)` | Omitted | `"x".repeat(15)` | Save title, preserve status and record edit history. |
| TC-266 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(5)` | Omitted | `"x".repeat(16)` | Save title, preserve status and record edit history. |
| TC-267 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(5)` | Omitted | `"x".repeat(30)` | Save title, preserve status and record edit history. |
| TC-268 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(6)` | Omitted | `"x".repeat(15)` | Save title, preserve status and record edit history. |
| TC-269 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(6)` | Omitted | `"x".repeat(16)` | Save title, preserve status and record edit history. |
| TC-270 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(6)` | Omitted | `"x".repeat(30)` | Save title, preserve status and record edit history. |
| TC-271 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(78)` | Omitted | `"x".repeat(15)` | Save title, preserve status and record edit history. |
| TC-272 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(78)` | Omitted | `"x".repeat(16)` | Save title, preserve status and record edit history. |
| TC-273 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(78)` | Omitted | `"x".repeat(30)` | Save title, preserve status and record edit history. |
| TC-274 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(149)` | Omitted | `"x".repeat(15)` | Save title, preserve status and record edit history. |
| TC-275 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(149)` | Omitted | `"x".repeat(16)` | Save title, preserve status and record edit history. |
| TC-276 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(149)` | Omitted | `"x".repeat(30)` | Save title, preserve status and record edit history. |
| TC-277 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(150)` | Omitted | `"x".repeat(15)` | Save title, preserve status and record edit history. |
| TC-278 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(150)` | Omitted | `"x".repeat(16)` | Save title, preserve status and record edit history. |
| TC-279 | `da-a1@dsims.invalid` | `a5d501050000000000000018` | `"x".repeat(150)` | Omitted | `"x".repeat(30)` | Save title, preserve status and record edit history. |


## 5. Decision Table Testing

Separate conditions that independently trigger an action. Each row is a rule or risk-relevant combination.

| Function Name | Reason for Selection | Requirement ID |
| --- | --- | --- |
| submitFeedback() | Separates eligibility from the three independent escalation triggers. | FR-F01, FR-F03, FR-F05 |
| reviewFeedback() | Combines escalation state, reviewer role, and notes validity. | Test Plan §4 Feedback review |
| approveStudent() | Combines account eligibility and campus/department scope. | FR-A06, FR-M01 |
| superAdminDeleteIssue() | Combines actor, issue state and reason. | FR-L06, Test Plan §4 Deletion |
| markAsRead() | Checks both ownership outcomes on existing notification records. | FR-N01, NFR-04 |
| resetPassword() | Separates valid, expired, malformed, and consumed token states. | Test Plan §4 Password recovery |
| rejectStudent() | Combines pending state and administrator scope. | FR-M01 |
| createIssue() | Distinguishes repeated submission from a different deliberate action. | FR-I05, NFR-03 |
| createAdmin() | Separates permission and conditional required fields. | Test Plan §4 Administrator creation, SR-12 |

### submitFeedback()

**Requirements** FR-F01, FR-F03, FR-F05  
**Route** `POST /feedback/issue/:issue_id`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Use the issue state and handling time in each row; `None` means no successful handling event. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Issue Status | Existing Feedback ID | Rating | Review Flag | Actually Resolved | Comment | Handling Time | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-130 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `true` | Omitted | `T-345600000ms` | Accept; escalation false. |
| TC-131 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `2` | `false` | `true` | Omitted | `T-345600000ms` | Accept; escalation true from rating. |
| TC-132 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `true` | `true` | `"x".repeat(30)` | `T-345600000ms` | Accept; escalation true from explicit review. |
| TC-133 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `false` | Omitted | `T-345600000ms` | Accept; escalation true from disputed resolution. |
| TC-134 | `test26f980001@namal.edu.pk` | `a5d501050000000000000010` | `rejected` | None | `4` | `false` | `false` | Omitted | `T-345600000ms` | Accept; escalation false from disputed rejection alone. |
| TC-135 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `1` | `true` | `false` | `"x".repeat(30)` | `T-345600000ms` | Accept one feedback; escalation true. |
| TC-136 | `test26f980002@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `false` | `true` | Omitted | `T-345600000ms` | Deny foreign-owner submission. |
| TC-137 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000f` | `closed` | None | `4` | `false` | `true` | Omitted | `T-345600000ms` | Accept; eligible assigned Closed issue. |
| TC-138 | `test26f980001@namal.edu.pk` | `a5d50105000000000000001b` | `rejected` | None | `4` | `false` | `true` | Omitted | `T-345600000ms` | Reject; no handling admin assigned. |
| TC-139 | `test26f980001@namal.edu.pk` | `a5d501050000000000000019` | `in_progress` | None | `4` | `false` | `true` | Omitted | None | Reject issue in an unhandled state. |
| TC-140 | `test26f980001@namal.edu.pk` | `a5d501050000000000000011` | `resolved` | `a5d501060000000000000001` | `4` | `false` | `true` | Omitted | `T-345600000ms` | Reject duplicate; existing feedback remains unique. |
| TC-141 | `test26f980001@namal.edu.pk` | `a5d501050000000000000021` | `resolved` | None | `4` | `false` | `true` | Omitted | `T-1209540000ms` | Accept within the 14-day handling window. |
| TC-142 | `test26f980001@namal.edu.pk` | `a5d501050000000000000022` | `resolved` | None | `4` | `false` | `true` | Omitted | `T-1209660000ms` | Reject outside the 14-day window. |
| TC-143 | `test26f980001@namal.edu.pk` | `a5d501050000000000000023` | `resolved` | None | `4` | `false` | `true` | Omitted | `T-1296000000ms` | Reject. Recent edit does not restart the handling window. |
| TC-280 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `true` | `false` | `"x".repeat(30)` | `T-345600000ms` | Accept and escalate: explicit review and disputed resolution. |
| TC-281 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `2` | `false` | `false` | Omitted | `T-345600000ms` | Accept and escalate: low rating and disputed resolution. |
| TC-282 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `2` | `true` | `true` | `"x".repeat(30)` | `T-345600000ms` | Accept and escalate: low rating and explicit review. |
| TC-283 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `true` | `true` | Omitted | `T-345600000ms` | Accept and escalate. Comment is optional under corrected FR-F02. |
| TC-284 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `true` | `true` | `""` | `T-345600000ms` | Accept and escalate. No minimum comment length. |
| TC-285 | `test26f980001@namal.edu.pk` | `a5d50105000000000000000e` | `resolved` | None | `4` | `true` | `true` | `"x".repeat(29)` | `T-345600000ms` | Accept and escalate. No minimum comment length. |


### reviewFeedback()

**Requirements** Test Plan §4 Feedback review  
**Route** `PATCH /feedback/:feedback_id/review`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Feedback ID | Escalated Before | Reviewed Before | Review Notes | Expected Result |
| --- | --- | --- | --- | --- | --- | --- |
| TC-144 | `sa-1@dsims.invalid` | `a5d501060000000000000002` | `true` | `false` | `"x".repeat(20)` | Record reviewed state and issue anonymous notification to handling admin. |
| TC-145 | `sa-1@dsims.invalid` | `a5d501060000000000000002` | `true` | `false` | `"x".repeat(19)` | Reject; feedback stays unreviewed. |
| TC-146 | `da-a1@dsims.invalid` | `a5d501060000000000000002` | `true` | `false` | `"x".repeat(20)` | Deny review; no state change. |
| TC-147 | `sa-1@dsims.invalid` | `a5d501060000000000000001` | `false` | `false` | `"x".repeat(20)` | Reject review of non-escalated feedback. |

### approveStudent()

**Requirements** FR-A06, FR-M01  
**Route** `PATCH /admin/approve/:student_id`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Student Email | Student DB ID | Account Status | Verified | Expected Result |
| --- | --- | --- | --- | --- | --- | --- |
| TC-148 | `da-a1@dsims.invalid` | `test26f980006@namal.edu.pk` | `a5d501030000000000000006` | `pending` | `true` | Approve verified pending student in own scope. |
| TC-149 | `da-a1@dsims.invalid` | `test26f980008@namal.edu.pk` | `a5d501030000000000000008` | `pending` | `false` | Reject; student stays pending. |
| TC-150 | `da-a1@dsims.invalid` | `test26f980014@namal.edu.pk` | `a5d50103000000000000000e` | `pending` | `true` | Deny cross-campus approval. |
| TC-151 | `da-a3@dsims.invalid` | `test26f980006@namal.edu.pk` | `a5d501030000000000000006` | `pending` | `true` | Deny cross-department approval. |
| TC-152 | `da-a1@dsims.invalid` | `test26f980001@namal.edu.pk` | `a5d501030000000000000001` | `active` | `true` | Reject already processed account. |
| TC-153 | `m-a@dsims.invalid` | `test26f980006@namal.edu.pk` | `a5d501030000000000000006` | `pending` | `true` | Deny approval outside the departmental role. |

### superAdminDeleteIssue()

**Requirements** FR-L06, Test Plan §4 Deletion  
**Route** `DELETE /issues/:issue_id/super-delete`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Issue Status | Delete Reason | Expected Result |
| --- | --- | --- | --- | --- | --- |
| TC-154 | `sa-1@dsims.invalid` | `a5d501050000000000000015` | `resolved` | `"x".repeat(20)` | Delete Resolved issue and preserve audit evidence. |
| TC-155 | `sa-1@dsims.invalid` | `a5d501050000000000000016` | `closed` | `"x".repeat(20)` | Delete Closed issue and preserve audit evidence. |
| TC-156 | `sa-1@dsims.invalid` | `a5d501050000000000000015` | `resolved` | `"x".repeat(19)` | Reject; issue stays unchanged. |
| TC-157 | `sa-1@dsims.invalid` | `a5d501050000000000000017` | `in_progress` | `"x".repeat(20)` | Reject; issue stays In Progress. |
| TC-158 | `da-a1@dsims.invalid` | `a5d501050000000000000015` | `resolved` | `"x".repeat(20)` | Deny; no deletion. |

### markAsRead()

**Requirements** FR-N01, NFR-04  
**Route** `PATCH /notifications/:id/read`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Notification ID | Read Before | Expected Result |
| --- | --- | --- | --- | --- |
| TC-159 | `test26f980001@namal.edu.pk` | `a5d501070000000000000001` | `false` | Mark read; own unread count changes from 2 to 1. |
| TC-160 | `test26f980001@namal.edu.pk` | `a5d501070000000000000004` | `false` | Deny foreign mutation. Both accounts' counts stay unchanged. |

### resetPassword()

**Requirements** Test Plan §4 Password recovery  
**Route** `PATCH /auth/reset-password/:token`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Account Email | Token Reference | Token State | New Password | Expected Result |
| --- | --- | --- | --- | --- | --- |
| TC-161 | `test26f980012@namal.edu.pk` | `credentialFile#/tokens/S-RESET-VALID/value` | Valid, unused | `"q".repeat(8)` | Change password and consume token. |
| TC-162 | `test26f980013@namal.edu.pk` | `credentialFile#/tokens/S-RESET-EXPIRED/value` | Expired | `"q".repeat(8)` | Reject; password unchanged. |
| TC-163 | `test26f980012@namal.edu.pk` | `not-a-dsims-jwt` | Malformed token literal `not-a-dsims-jwt` | `"q".repeat(8)` | Reject; password unchanged. |
| TC-164 | `test26f980015@namal.edu.pk` | `credentialFile#/tokens/S-RESET-CONSUMED/value` | Consumed after first reset with `"q".repeat(8)` | `"q".repeat(9)` | Reject reuse. First replacement password remains valid and second candidate is unusable. |

### rejectStudent()

**Requirements** FR-M01  
**Route** `PATCH /admin/reject/:student_id`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Student Email | Student DB ID | Account Status | Verified | Rejection Reason | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TC-165 | `da-a1@dsims.invalid` | `test26f980007@namal.edu.pk` | `a5d501030000000000000007` | `pending` | `true` | `"x".repeat(20)` | Reject the in-scope registration and record its non-active outcome. |
| TC-166 | `da-a1@dsims.invalid` | `test26f980014@namal.edu.pk` | `a5d50103000000000000000e` | `pending` | `true` | `"x".repeat(20)` | Deny cross-campus rejection. Keep account pending. |
| TC-167 | `m-a@dsims.invalid` | `test26f980007@namal.edu.pk` | `a5d501030000000000000007` | `pending` | `true` | `"x".repeat(20)` | Deny departmental rejection by Management. |
| TC-286 | `da-a1@dsims.invalid` | `test26f980008@namal.edu.pk` | `a5d501030000000000000008` | `pending` | `false` | `"x".repeat(20)` | Reject the rejection action; the unverified applicant stays pending. |
| TC-287 | `da-a1@dsims.invalid` | `test26f980001@namal.edu.pk` | `a5d501030000000000000001` | `active` | `true` | `"x".repeat(20)` | Reject the action on an already processed account; active state unchanged. |


### createIssue()

**Requirements** FR-I05, NFR-03  
**Route** `POST /issues`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. TC-170 remains Pending because API replay identity is undefined. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Title | Description | Primary Category | Subcategory | Priority | Department ID | Anonymous | Action | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-168 | `test26f980001@namal.edu.pk` | `Synthetic Wi-Fi interruption` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | One browser submit, duplicate activation | Exactly one issue for the same operation; compare owner and record count. |
| TC-169 | `test26f980001@namal.edu.pk` | `Synthetic Wi-Fi interruption` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Two separate submissions | Create exactly two distinct complaints, with different issue IDs and one record per intentional submission. |
| TC-170 | `test26f980001@namal.edu.pk` | `Synthetic Wi-Fi interruption` | `Synthetic service interruption in a controlled local environment.` | `internet` | `wifi` | `medium` | `a5d501020000000000000001` | `false` | Same-operation API replay (Pending) | Pending until the baseline-compatible operation identity is agreed. Expected invariant is one issue. |

### createAdmin()

**Requirements** Test Plan §4 Administrator creation, SR-12  
**Route** `POST /admins`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Name | New Email | Password | Role | Campus ID | Department ID | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-288 | `sa-1@dsims.invalid` | Omitted | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `department_admin` | `a5d501010000000000000001` | `a5d501020000000000000001` | Reject; no admin created. |
| TC-289 | `sa-1@dsims.invalid` | `Synthetic New Admin` | Omitted | `"q".repeat(8)` | `department_admin` | `a5d501010000000000000001` | `a5d501020000000000000001` | Reject; no admin created. |
| TC-290 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | Omitted | `department_admin` | `a5d501010000000000000001` | `a5d501020000000000000001` | Reject; no admin created. |
| TC-291 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | Omitted | `a5d501010000000000000001` | `a5d501020000000000000001` | Reject; no admin created. |
| TC-292 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `department_admin` | Omitted | `a5d501020000000000000001` | Reject; no admin created. |
| TC-293 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `department_admin` | `a5d501010000000000000001` | Omitted | Reject; no admin created. |
| TC-294 | `sa-1@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `management` | `a5d501010000000000000001` | Omitted | Accept with valid name, email, password and campus. |
| TC-295 | `m-a@dsims.invalid` | `Synthetic New Admin` | `fresh-admin@dsims.invalid` | `"q".repeat(8)` | `management` | `a5d501010000000000000001` | Omitted | Deny; only super admin can create the account. |


The eight escalation combinations, in order low rating / review requested / disputed resolution, are NNN → TC-130, NNY → TC-133, NYN → TC-132, NYY → TC-280, YNN → TC-131, YNY → TC-281, YYN → TC-282, YYY → TC-135. SC-09 is covered by TC-283–285 plus reused TC-132 for omitted, empty, 29-character and 30-character comments respectively.

## 6. State Transition Testing

Compare the starting state, attempted action and resulting state. Invalid moves must leave the tracked record unchanged.

| Function Name | Reason for Selection | Requirement ID |
| --- | --- | --- |
| assignIssueToAdmin() | Checks the self-assignment event and state guards. | FR-L01, FR-L05, DR-03 |
| updateIssueStatus() | Covers the permitted transitions and invalid terminal or actor flows. | FR-L02, FR-L03, FR-L07, DR-03 |
| reopenIssue() | Covers owner-only reopen, terminal state and the successful-event count. | FR-L04, DR-03 |
| updateAdminStatus() | Checks active/inactive transitions and last-super-admin protection. | FR-M02 |
| updateOwnIssue() | Checks edit eligibility by owner and lifecycle state. | FR-I04 |
| deleteOwnIssue() | Checks deletion eligibility by owner and lifecycle state. | FR-I04, FR-L06 |
| markAllAsRead() | Checks the unread-to-read transition and recipient isolation. | FR-N01 |
| protect() | Checks access before and after an authorized suspension. | FR-A10, SC-01 |

### assignIssueToAdmin()

**Requirements** FR-L01, FR-L05, DR-03  
**Route** `PATCH /issues/:issue_id/assign`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Current Status | Assigned Admin ID | Expected Result |
| --- | --- | --- | --- | --- | --- |
| TC-171 | `da-a1@dsims.invalid` | `a5d501050000000000000001` | `submitted` | `null` | Set assignee to DA-A1 and move to Under Review. Append one assignment event. |
| TC-172 | `da-b1@dsims.invalid` | `a5d501050000000000000001` | `submitted` | `null` | Deny cross-campus assignment. |
| TC-173 | `da-a2@dsims.invalid` | `a5d501050000000000000005` | `under_review` | `DA-A1` | Deny replacement; keep the existing assignee. |

### updateIssueStatus()

**Requirements** FR-L02, FR-L03, FR-L07, DR-03  
**Route** `PATCH /issues/:issue_id/status`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Current Status | Assigned Admin ID | New Status | Resolution Summary | Rejection Reason | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-174 | `da-a1@dsims.invalid` | `a5d501050000000000000001` | `submitted` | `null` | `under_review` | Omitted | Omitted | Reject direct status change; self-assignment is the designated route. |
| TC-175 | `da-a1@dsims.invalid` | `a5d501050000000000000001` | `submitted` | `null` | `rejected` | Omitted | `"x".repeat(20)` | Save Rejected and append one event. |
| TC-176 | `da-a1@dsims.invalid` | `a5d501050000000000000005` | `under_review` | `DA-A1` | `in_progress` | Omitted | Omitted | Save In Progress and append one event. |
| TC-177 | `da-a1@dsims.invalid` | `{controlled issue_id}` | `under_review` | `null` | `in_progress` | Omitted | Omitted | Reject. Keep status and history unchanged. |
| TC-178 | `da-a1@dsims.invalid` | `a5d501050000000000000005` | `under_review` | `DA-A1` | `rejected` | Omitted | `"x".repeat(20)` | Save Rejected and append one event. |
| TC-179 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `resolved` | `"x".repeat(30)` | Omitted | Save Resolved and append one event. |
| TC-180 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `rejected` | Omitted | `"x".repeat(20)` | Save Rejected and append one event. |
| TC-181 | `da-a1@dsims.invalid` | `a5d501050000000000000007` | `resolved` | `DA-A1` | `closed` | Omitted | Omitted | Save Closed and append one event. |
| TC-182 | `da-a1@dsims.invalid` | `a5d501050000000000000007` | `resolved` | `DA-A1` | `in_progress` | Omitted | Omitted | Reject admin reopening; keep Resolved. |
| TC-183 | `da-a1@dsims.invalid` | `a5d501050000000000000005` | `under_review` | `DA-A1` | `resolved` | `"x".repeat(30)` | Omitted | Reject skipped state. |
| TC-184 | `da-a1@dsims.invalid` | `a5d501050000000000000008` | `closed` | `DA-A1` | `in_progress` | Omitted | Omitted | Reject terminal-state transition. |
| TC-185 | `da-a1@dsims.invalid` | `a5d501050000000000000009` | `rejected` | `DA-A1` | `in_progress` | Omitted | Omitted | Reject terminal-state transition. |
| TC-186 | `da-a1@dsims.invalid` | `a5d501050000000000000005` | `under_review` | `DA-A1` | `under_review` | Omitted | Omitted | Reject same-state mutation and append no success history. |
| TC-299 | `da-a1@dsims.invalid` | `a5d501050000000000000001` | `submitted` | `null` | `submitted` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-300 | `da-a1@dsims.invalid` | `a5d501050000000000000001` | `submitted` | `null` | `in_progress` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-301 | `da-a1@dsims.invalid` | `a5d501050000000000000001` | `submitted` | `null` | `resolved` | `"x".repeat(30)` | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-302 | `da-a1@dsims.invalid` | `a5d501050000000000000001` | `submitted` | `null` | `closed` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-303 | `da-a1@dsims.invalid` | `a5d501050000000000000005` | `under_review` | `DA-A1` | `submitted` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-304 | `da-a1@dsims.invalid` | `a5d501050000000000000005` | `under_review` | `DA-A1` | `closed` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-305 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `submitted` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-306 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `under_review` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-307 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `in_progress` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-308 | `da-a1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `closed` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-309 | `da-a1@dsims.invalid` | `a5d501050000000000000007` | `resolved` | `DA-A1` | `submitted` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-310 | `da-a1@dsims.invalid` | `a5d501050000000000000007` | `resolved` | `DA-A1` | `under_review` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-311 | `da-a1@dsims.invalid` | `a5d501050000000000000007` | `resolved` | `DA-A1` | `resolved` | `"x".repeat(30)` | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-312 | `da-a1@dsims.invalid` | `a5d501050000000000000007` | `resolved` | `DA-A1` | `rejected` | Omitted | `"x".repeat(20)` | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-313 | `da-a1@dsims.invalid` | `a5d501050000000000000008` | `closed` | `DA-A1` | `submitted` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-314 | `da-a1@dsims.invalid` | `a5d501050000000000000008` | `closed` | `DA-A1` | `under_review` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-315 | `da-a1@dsims.invalid` | `a5d501050000000000000008` | `closed` | `DA-A1` | `resolved` | `"x".repeat(30)` | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-316 | `da-a1@dsims.invalid` | `a5d501050000000000000008` | `closed` | `DA-A1` | `closed` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-317 | `da-a1@dsims.invalid` | `a5d501050000000000000008` | `closed` | `DA-A1` | `rejected` | Omitted | `"x".repeat(20)` | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-318 | `da-a1@dsims.invalid` | `a5d501050000000000000009` | `rejected` | `DA-A1` | `submitted` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-319 | `da-a1@dsims.invalid` | `a5d501050000000000000009` | `rejected` | `DA-A1` | `under_review` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-320 | `da-a1@dsims.invalid` | `a5d501050000000000000009` | `rejected` | `DA-A1` | `resolved` | `"x".repeat(30)` | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-321 | `da-a1@dsims.invalid` | `a5d501050000000000000009` | `rejected` | `DA-A1` | `closed` | Omitted | Omitted | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-322 | `da-a1@dsims.invalid` | `a5d501050000000000000009` | `rejected` | `DA-A1` | `rejected` | Omitted | `"x".repeat(20)` | Reject; status, assignment, reopen count and history remain unchanged. |
| TC-323 | `da-a3@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `resolved` | `"x".repeat(30)` | Omitted | Deny cross-department update; status, assignment, reopen count and history unchanged. |
| TC-324 | `da-b1@dsims.invalid` | `a5d501050000000000000006` | `in_progress` | `DA-A1` | `resolved` | `"x".repeat(30)` | Omitted | Deny cross-campus update; status, assignment, reopen count and history unchanged. |


### reopenIssue()

**Requirements** FR-L04, DR-03  
**Route** `PATCH /issues/:issue_id/reopen`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Current Status | Prior Reopens | Reason | Expected Result |
| --- | --- | --- | --- | --- | --- | --- |
| TC-187 | `test26f980001@namal.edu.pk` | `a5d50105000000000000001c` | `resolved` | `0` | `"x".repeat(20)` | Move to In Progress and append one reopen event. |
| TC-188 | `test26f980001@namal.edu.pk` | `a5d50105000000000000001e` | `resolved` | `2` | `"x".repeat(20)` | Allow third reopen; append one reopen event. |
| TC-189 | `test26f980001@namal.edu.pk` | `a5d50105000000000000001f` | `resolved` | `3` | `"x".repeat(20)` | Deny fourth reopen; status and history unchanged. |
| TC-190 | `test26f980001@namal.edu.pk` | `a5d501050000000000000020` | `resolved` | `2` | `"x".repeat(20)` | Allow third actual reopen; ignore the unrelated note in the count. |
| TC-191 | `test26f980002@namal.edu.pk` | `a5d50105000000000000001c` | `resolved` | `0` | `"x".repeat(20)` | Deny foreign-owner reopen. |
| TC-192 | `test26f980001@namal.edu.pk` | `a5d501050000000000000008` | `closed` | `0` | `"x".repeat(20)` | Deny reopen of Closed issue. |

### updateAdminStatus()

**Requirements** FR-M02  
**Route** `PATCH /admins/:admin_id/status`.  
**Setup** Use the isolated core fixture at T and restore it before each case. Log in with the actor email shown and restore account status after a successful change. For TC-195, set `sa-2@dsims.invalid` (`a5d501040000000000000009`) inactive while `sa-1@dsims.invalid` remains active. The pinned route checks self-target first, so this case cannot isolate its last-active count guard. See [unresolved private values](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Target Email | Target Admin ID | Current Status | New Status | Reason | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TC-193 | `sa-1@dsims.invalid` | `da-a2@dsims.invalid` | `a5d501040000000000000002` | `active` | `inactive` | `"x".repeat(20)` | Persist suspension. |
| TC-194 | `sa-1@dsims.invalid` | `da-inactive@dsims.invalid` | `a5d50104000000000000000a` | `inactive` | `active` | `"x".repeat(20)` | Persist reactivation. |
| TC-195 | `sa-1@dsims.invalid` | `sa-1@dsims.invalid` | `a5d501040000000000000008` | `active` | `inactive` | `"x".repeat(20)` | Deny; at least one super admin remains active. |
| TC-196 | `da-a1@dsims.invalid` | `da-a2@dsims.invalid` | `a5d501040000000000000002` | `active` | `inactive` | `"x".repeat(20)` | Deny role; target stays active. |
| TC-296 | `sa-1@dsims.invalid` | `sa-2@dsims.invalid` | `a5d501040000000000000009` | `active` | `inactive` | `"x".repeat(20)` | Suspend SA-2. SA-1 remains active. |


### updateOwnIssue()

**Requirements** FR-I04  
**Route** `PATCH /issues/:issue_id`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Current Status | Title | Description | Expected Result |
| --- | --- | --- | --- | --- | --- | --- |
| TC-197 | `test26f980001@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `Synthetic title update` | Omitted | Save changed title; issue stays Submitted. |
| TC-198 | `test26f980001@namal.edu.pk` | `a5d501050000000000000005` | `under_review` | `Synthetic title update` | Omitted | Reject owner edit outside Submitted. |
| TC-199 | `test26f980002@namal.edu.pk` | `a5d501050000000000000002` | `submitted` | `Synthetic title update` | Omitted | Reject foreign-owner edit. |

### deleteOwnIssue()

**Requirements** FR-I04, FR-L06  
**Route** `DELETE /issues/:issue_id`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Issue ID | Current Status | Expected Result |
| --- | --- | --- | --- | --- |
| TC-200 | `test26f980001@namal.edu.pk` | `a5d501050000000000000003` | `submitted` | Remove own issue. |
| TC-201 | `test26f980001@namal.edu.pk` | `a5d501050000000000000005` | `under_review` | Reject; issue remains stored. |
| TC-202 | `test26f980002@namal.edu.pk` | `a5d501050000000000000003` | `submitted` | Reject; foreign issue remains stored. |

### markAllAsRead()

**Requirements** FR-N01  
**Route** `PATCH /notifications/read-all`.  
**Setup** Use the isolated core fixture at reference time T and restore it before each case. For authenticated rows, use a local Bearer session for the actor email shown. Restore the original record and any created records before the next case. Private tokens, clocks and controlled record IDs are listed in [Unresolved exact inputs](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Own Unread Before | Other Student Unread Before | Expected Result |
| --- | --- | --- | --- | --- |
| TC-203 | `test26f980001@namal.edu.pk` | `2` | `1` | S-A1 unread count becomes 0. S-A2 unread count remains 1. |

### protect()

**Requirements** FR-A10, SC-01  
**Route** `GET /issues/my (TC-44–48); GET /issues/department (TC-297); POST /auth/login (TC-298)`.  
**Setup** Use the isolated core fixture at T and restore it before each case. Obtain the actor's local JWT when needed. For TC-297 and TC-298, first log in as `da-a2@dsims.invalid`, then use `sa-1@dsims.invalid` to send `PATCH /admins/a5d501040000000000000002/status` with `new_status=inactive` and `reason="x".repeat(20)`. TC-297 reuses the earlier JWT; TC-298 attempts a fresh login. Restore the administrator afterward. See [unresolved private values](#unresolved-exact-inputs).

| Test Case ID | Actor Email | Authorization Header | Password | Operation | Expected Result |
| --- | --- | --- | --- | --- | --- |
| TC-297 | `da-a2@dsims.invalid` | Pre-suspension local JWT | Omitted | GET /issues/department after suspension | Deny protected access; return no issue data. |
| TC-298 | `da-a2@dsims.invalid` | N/A (fresh login) | `credentialFile#/password` | POST /auth/login after suspension | Deny login; issue no usable session. |


### Direct administrative status matrix

All 36 pairs use scoped DA-A1 and the corresponding existing issue state. For In Progress entry use the assigned Under Review record. For each rejection verify that status, assignee, successful reopen count, and history all remain unchanged. Keep self-assignment and student-owner reopening on their own functions. TC-177 separately isolates the assignment prerequisite; TC-323 and TC-324 cover unauthorized scope.

| Current / Requested | Submitted | Under Review | In Progress | Resolved | Closed | Rejected |
| --- | --- | --- | --- | --- | --- | --- |
| Submitted | Reject / TC-299 | Reject / TC-174 | Reject / TC-300 | Reject / TC-301 | Reject / TC-302 | Allow / TC-175 |
| Under Review | Reject / TC-303 | Reject / TC-186 | Allow / TC-176 | Reject / TC-183 | Reject / TC-304 | Allow / TC-178 |
| In Progress | Reject / TC-305 | Reject / TC-306 | Reject / TC-307 | Allow / TC-179 | Reject / TC-308 | Allow / TC-180 |
| Resolved | Reject / TC-309 | Reject / TC-310 | Reject / TC-182 | Reject / TC-311 | Allow / TC-181 | Reject / TC-312 |
| Closed | Reject / TC-313 | Reject / TC-314 | Reject / TC-184 | Reject / TC-315 | Reject / TC-316 | Reject / TC-317 |
| Rejected | Reject / TC-318 | Reject / TC-319 | Reject / TC-185 | Reject / TC-320 | Reject / TC-321 | Reject / TC-322 |

## Review notes and remaining setup

- The **unassigned Under Review variant** is an additional isolated edge-state fixture for the assignment guard. Derive it from I-REVIEW only after approval. Restore it immediately after the case. It does not belong in the normal baseline dataset.
- The **last-active super-admin variant** is prepared from the two baseline accounts during authorized setup. It needs a separate state and restoration. The 14-day boundary uses the fixture reference time, with a fresh anchor if the before-window margin has elapsed.
- TC outcomes describe required behavior. Role and record-state values in these tables refer to provided synthetic accounts. Credentials and usable tokens are obtained privately using the fixture instructions.
- FR-I05 concurrency characterization, FR-L05 competing assignment, FR-F05 concurrent uniqueness, and FR-L07 controlled write failure have linked design procedures in the [consolidated Test Specification](../specifications/Test-Specification.md). TC-170's API replay procedure remains Pending. NFR measurement designs and the project-wide RTM are in that specification; measured outcomes and white-box coverage remain unavailable until execution.
- The approved plan settles owner reopening, Closed feedback eligibility, and Resolved/Closed super-admin deletion. TC-27 uses corrected SR-11 for explicit rejection. Exact HTTP status is unspecified. Do not infer that recorded static corrections were already implemented.
- Identical scenarios may share later execution evidence only when actor, payload, starting fixture state and observations match. Candidate pairs are TC-72/TC-179, TC-75/TC-178, TC-78/TC-187, and TC-85/TC-130. The robustness rationale also cites existing boundary cases TC-54–TC-60, TC-61–TC-67 and TC-81–TC-87 without adding cases. Record a separate verdict for each listed ID in any authorized run. The [fixture verification report](Fixture-Verification-Report.md) records exact reuse conditions.

## Requirement traceability by case range

| Function | Requirement or approved rule | Cases |
| --- | --- | --- |
| registerStudent() | FR-A06, FR-A08, DR-04 | TC-01–TC-04 |
| loginUser() | FR-A06 | TC-05–TC-13 |
| getIssueById() | FR-A07, FR-I03, NFR-04 | TC-14–TC-18 |
| createIssue() | FR-I01, FR-I02, DR-01, DR-04 | TC-19–TC-22 |
| getIssueCountByStatus() | FR-M03, NFR-04 | TC-23–TC-28 |
| getMyFeedback() | FR-F04 | TC-29–TC-31 |
| getMyAdminFeedback() | FR-F04, NFR-04 | TC-32–TC-33 |
| getMyNotifications() | FR-N01 | TC-34–TC-35 |
| createAdmin() | Test Plan §4 Administrator creation, DR-01, DR-04 | TC-36–TC-41 |
| verifyEmail() | FR-A06, FR-A08; Test Plan §4 | TC-42–TC-43 |
| protect() | FR-A09, NFR-04 | TC-44–TC-48 |
| forgotPassword() | Test Plan §4 Password recovery | TC-49–TC-53 |
| registerStudent() | FR-A08 | TC-54–TC-60 |
| createIssue() | FR-I02 | TC-61–TC-70 |
| updateIssueStatus() | FR-L03, DR-03 | TC-71–TC-76 |
| reopenIssue() | FR-L04 | TC-77–TC-80 |
| submitFeedback() | FR-F01, FR-F02 | TC-81–TC-90 |
| resetPassword() | Test Plan §4 Password recovery | TC-91–TC-93 |
| adminEditIssue() | Test Plan §4 Administrative editing | TC-94–TC-96 |
| resetPassword() — token lifetime | Test Plan §4 Password recovery, SR-02 | TC-204–TC-206 |
| submitFeedback() — handling-time boundary | FR-F01, Test Plan §4, SR-08 | TC-207–TC-209 |
| createAdmin() | Test Plan §4 Administrator creation, SR-12 | TC-210–TC-212 |
| registerStudent() — registration password boundary | FR-A08; approved eight-character registration minimum | TC-213–TC-215 |
| superAdminDeleteIssue() | FR-L06, Test Plan §4 Deletion | TC-216 |
| reviewFeedback() | Test Plan §4 Feedback review | TC-217 |
| registerStudent() | FR-A08, DR-04 | TC-97–TC-100 |
| createIssue() | FR-I01, FR-I02, DR-01 | TC-101–TC-105 |
| updateIssueStatus() | FR-L02, FR-L03, FR-L07, SC-16 | TC-106–TC-109 |
| submitFeedback() | FR-F02 | TC-110–TC-114 |
| createIssue() — empty fields and category | FR-I01, FR-I02, DR-04 | TC-218–TC-221 |
| createAdmin() | Test Plan §4 Administrator creation | TC-222–TC-224 |
| createIssue() | FR-I01, FR-I02 | TC-115–TC-129 |
| submitFeedback() | FR-F01, FR-F02; documented 2,000-character comment maximum | TC-225–TC-249 |
| updateOwnIssue() | FR-I02, FR-I04 | TC-250–TC-264 |
| adminEditIssue() | Test Plan §4 Administrative editing, FR-I02 | TC-265–TC-279 |
| submitFeedback() | FR-F01, FR-F03, FR-F05 | TC-130–TC-143, TC-280–TC-285 |
| reviewFeedback() | Test Plan §4 Feedback review | TC-144–TC-147 |
| approveStudent() | FR-A06, FR-M01 | TC-148–TC-153 |
| superAdminDeleteIssue() | FR-L06, Test Plan §4 Deletion | TC-154–TC-158 |
| markAsRead() | FR-N01, NFR-04 | TC-159–TC-160 |
| resetPassword() | Test Plan §4 Password recovery | TC-161–TC-164 |
| rejectStudent() | FR-M01 | TC-165–TC-167, TC-286–TC-287 |
| createIssue() | FR-I05, NFR-03 | TC-168–TC-170 |
| createAdmin() | Test Plan §4 Administrator creation, SR-12 | TC-288–TC-295 |
| assignIssueToAdmin() | FR-L01, FR-L05, DR-03 | TC-171–TC-173 |
| updateIssueStatus() | FR-L02, FR-L03, FR-L07, DR-03 | TC-174–TC-186, TC-299–TC-324 |
| reopenIssue() | FR-L04, DR-03 | TC-187–TC-192 |
| updateAdminStatus() | FR-M02 | TC-193–TC-196, TC-296 |
| updateOwnIssue() | FR-I04 | TC-197–TC-199 |
| deleteOwnIssue() | FR-I04, FR-L06 | TC-200–TC-202 |
| markAllAsRead() | FR-N01 | TC-203 |
| protect() | FR-A10, SC-01 | TC-297–TC-298 |
| loginUser() | FR-A10, SC-01 | TC-298 |

### Remaining selected functions

- **Auth integration:** `logoutUser` and `getCurrentUser`. The logged-out token rejection is already represented under `protect`.
- **Authorization and issue views:** `authorizeRoles()` is allocated to API role and route authorization checks. `getPendingStudents`, `getMyIssues`, `getDepartmentIssues`, `getAllIssuesSuperAdmin`, and `anonymizeIfNeeded` are allocated to scoped API/UI list workflows. Anonymous issue detail is already represented in the case table.
- **Feedback, admin, notifications:** `getEscalatedFeedbacks`, `listAllAdmins`, `getAdminDetail`, and `getUnreadCount` are integration observations linked to relevant mutation and privacy cases.
- **Report and lookups:** `buildMatchStage` is reached through reports; `getStudentDashboardStats`, `getAdminDashboardStats`, `getAllCampuses`, `getDepartmentsByCampus`, `getCategories` remain in dashboard/GUI and supporting API coverage.
- **Other procedures:** FR-L05 competing assignment, FR-F05 concurrent uniqueness and FR-L07 controlled persistence failure require dedicated execution procedures. DR-02 and quantitative NFR measurements remain separate.

## Fixture traceability

The [Fixture Verification Report](Fixture-Verification-Report.md) maps every case from TC-01 through TC-324 to exact JSON definitions and records whether an exceptional state or fresh record must be prepared. The checked-in aliases and input vectors were reviewed statically during design. Later owner-run profile loads and case results are recorded in the [status index](Black-Box-Case-Status.csv) and execution evidence.

| Fixture family | Existing definitions | Cases and preparation |
| --- | --- | --- |
| Accounts, campus scope and registration inputs | [Students](../fixtures/data/students.json), [administrators](../fixtures/data/administrators.json), [campuses](../fixtures/data/campuses.json), [departments](../fixtures/data/departments.json), [input vectors](../fixtures/black-box-inputs/input-vectors.json) | Fresh positive identities and authorized profile restoration; see report for exact case ranges. |
| Issue lifecycle, feedback and notifications | [Issues](../fixtures/data/complaints.json), [feedback](../fixtures/data/feedback.json), [notifications](../fixtures/data/notifications.json) | Owner, scope, state, reopen and unread-count definitions reviewed; controlled mutation restoration remains. |
| Authentication and timed cases | [Auth methods](../fixtures/data/auth-scenarios.json), [approved clarifications](Requirement-Clarifications.md) | Private tokens, exact cutoff clocks and fresh issue variants require controlled setup. |
| Reporting | [Reporting records](../fixtures/reporting/complaints.json), [expected counts](../fixtures/reporting/expected-counts.json) | TC-23–TC-28 use the reporting profile alone. |
| Operations and isolation | [Fixture procedures](../fixtures/README.md), [guarded manager](../fixtures/scripts/manage-fixtures.cjs) | Later seed, reset, clear and restore require separate approval. |

### Controlled setup and pending expectations

- **TC-177:** Clone I-REVIEW as a disposable record with fresh alias/ObjectId, S-A1 ownership and A-CS/C-A scope, Under Review status, and a null assignee. The valid core fixture is assigned. Creating this otherwise unreachable guard state and restoring it require later approval.
- **TC-195:** Start the case in an isolated one-active-super-admin snapshot with SA-1 active and SA-2 inactive. TC-296 starts with both active. Restore the core fixture between them.
- **TC-204–206:** Use a fresh local reset token per case, with controlled request time T. At T the stored expiry is respectively T+1 s, T, and T−1 s. Use a future approved clock control for exact equality. TC-164 instead consumes its token first and retries with a distinct replacement password.
- **TC-207–209:** Derive fresh I-F-RES variants owned by S-A1, assigned to DA-A1, with no prior feedback. Set the latest successful handling event to T−14 days+1 s, T−14 days, or T−14 days−1 s for controlled request time T. Preserve chronological history. At exactly T−14 days, TC-208 expects acceptance under the approved inclusive rule. Later closing or editing must leave that handling event as the anchor.
- **TC-213–215:** Use the approved eight-character registration minimum. Supply a distinct fresh identity or restore between accepted registrations; these outcomes are defined, while runtime execution remains pending authorization.
- **TC-170:** Same-operation API replay remains Pending because no supported operation identity or retry procedure is defined. TC-169 is separate and expects two distinct complaint IDs for two deliberate submissions.
- Allocate fresh positive registration identities and restore the profile around mutations. Duplicate-email and duplicate-ID variants intentionally use S-A1. Use one profile at a time and keep usable credentials local.

## Unresolved exact inputs

| Input or setup | Affected cases | Why the exact runtime value is unavailable | Resolution before any authorized execution |
| --- | --- | --- | --- |
| Synthetic password and private credential filename | Login, authenticated requests and TC-298 | [manage-fixtures.cjs](../fixtures/scripts/manage-fixtures.cjs) generates a random password and a UUID-named ignored credential file only during seed or reset. The defined profile shares that password across its synthetic accounts; no dedicated per-account value exists. | Read `/password` from the `credentialFile` path returned by the approved profile load. Never put the value in this repository. |
| Verification and reset token strings | TC-42–TC-43, TC-49–TC-50, TC-91–TC-93, TC-161–TC-164 and TC-204–TC-206 | [auth-scenarios.json](../fixtures/data/auth-scenarios.json) defines aliases and expiry offsets, while usable token strings are generated privately during an approved load or reset. | Read the named `/tokens/<alias>/value` and `/expires` fields from `credentialFile`; for forgot-password obtain the new simulated link privately. |
| Local JWT strings | TC-44, TC-47–TC-48 and TC-297 | Valid, expired, logged-out and pre-suspension sessions are runtime products, not fixture literals. | Obtain or preserve the local synthetic session under the methods in auth-scenarios.json. TC-45 uses no token; TC-46 uses the exact literal `not-a-dsims-jwt`. |
| Absolute reference time and exact UTC query dates | TC-26, TC-141–TC-143, TC-204–TC-209 and other time-sensitive feedback cases | `T` is chosen only at approved preparation time. The checked-in data defines exact offsets, not an actual run instant. | Record T and convert the displayed offsets into ISO-8601 UTC instants. Keep the request time controlled for equality cases. |
| Disposable issue IDs | TC-177 and TC-207–TC-209 | These controlled variants are documented but absent from the checked-in core JSON, so their future ObjectIds cannot be verified now. | Allocate IDs during authorized isolated preparation, record owner, scope, assignee, history and exact timestamps, then fill the route parameter and restore after the case. |
| IDs returned by successful create operations | Positive registration, complaint, administrator and feedback creation rows | New MongoDB ObjectIds are assigned only when an approved case runs. Their input identities and payloads are printed in the rows. | Capture returned IDs in the execution log; do not invent them in design documentation. |
| Duplicate browser activation procedure | TC-168 | The payload is fixed. [P-UI-DBLCLICK](../specifications/Test-Specification.md#2-ordered-procedures-for-the-existing-cases) now defines one filled form, a single double-click action on **Submit Issue**, and before/after owner record counts. | Design settled; execution remains Not Executed. Keep TC-169 as two separately intentional submissions. |
| API replay identity and procedure | TC-170 | The approved project has no defined same-operation identifier or replay protocol. | Keep TC-170 Pending until the owner defines the operation boundary and replay method. |
| Last-active-super-admin guard isolation | TC-195 | The pinned `updateAdminStatus()` rejects a self-target request before checking the last-active count. With only one active super admin, the authenticated caller is that same target. The stated denial is observable, but this route cannot isolate the last-active guard. | Preserve the expected denial and record this coverage limitation. Any change to the case purpose or setup requires a policy decision; do not credit last-active-guard coverage from TC-195. |

**Existing design literals absent from the same-field fixture catalog.** The prior specification already required these exact negative or combination inputs, but [input-vectors.json](../fixtures/black-box-inputs/input-vectors.json) does not list each as a separate variant for that field. They are printed as executable literals in the rows and were not added to the dataset: empty `title` in TC-218; empty `comment` in TC-225, TC-230, TC-235, TC-240, TC-245 and TC-284; 29-character comment in TC-285; 1,000-character comment in TC-227, TC-232, TC-237, TC-242 and TC-247; 30-character `edit_reason` in TC-267, TC-270, TC-273, TC-276 and TC-279. TC-53's `unknown@dsims.invalid` is intentionally absent from the account fixtures. TC-224's `bad-id` and the 20-character `reject_reason` reuse exact literals defined for another input field in the existing catalog. Requested status strings are verified against the pinned source enums and fixture states. These provenance gaps need review if machine-readable catalog coverage is required; they do not justify changing the approved expected results or claiming a run.

## Case count

| Technique | Test Cases |
| --- | ---: |
| Equivalence Partitioning | 53 |
| Boundary Value Analysis | 57 |
| Robustness Testing | 25 |
| Worst-Case Testing | 70 |
| Decision Table Testing | 57 |
| State Transition Testing | 62 |
| **Total** | **324** |
