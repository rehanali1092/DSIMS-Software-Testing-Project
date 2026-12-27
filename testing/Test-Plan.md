**NAMAL UNIVERSITY, MIANWALI**

**Department of Computer Science**

**CSC-422 — Software Testing**

**Complex Computing Problem (CCP)**

# PROJECT TEST PLAN

**Distributed Student Issue Management System (DSIMS)**

**Test Planning**

**Submitted by**

**Rehan Ali**

**Muhammad Yasir**

**Submitted to: CSC-422 Course Instructor**

**26 December 2026**

## Table of Contents

| Contents | Page |
| --- | --- |
| 1. Test Objectives | 3 |
| 2. Testing Scope | 3 |
| 3. Test Items and Source Code Functions | 3 |
| 4. Features to be Tested | 4 |
| 5. Features Not to be Tested and Reasons | 5 |
| 6. Testing Approach, Levels and Types | 6 |
| 7. Testing Resources and Tools | 8 |
| 8. Roles and Responsibilities | 9 |
| 9. Test Environment | 9 |
| 10. Risks and Assumptions | 10 |
| 11. Entry Criteria | 10 |
| 12. Exit Criteria | 11 |
| 13. Completion Criteria | 11 |
| 14. Testing Activities | 11 |
| 15. Test Results Recording | 12 |
| 16. Testing Schedule | 13 |

## 1. Test Objectives

- Verify functional requirements and business rules of DSIMS using valid, invalid and boundary inputs.
- Identify and document defects in requirements, design, database schema, source code and executable workflows, particularly authorization, complaint integrity and feedback privacy.
- Measure statement and branch coverage for the selected decision-intensive modules and evaluate performance, security, concurrency and recovery.
- Maintain requirement traceability and reproducible evidence to support an evidence-based quality assessment.

## 2. Testing Scope

The system under test is the Distributed Student Issue Management System (DSIMS), a web application with React/Vite, Express/Node.js and MongoDB/Mongoose. Testing covers the isolated local application, its REST API, user interfaces, database and selected quality characteristics. The test basis is DSIMS SRS v2.0 (21 December 2026), the project report, repository revision 5a7bed38b15f005bcc971c1848d5f8ddbd7f8448 and the project-specific rules in Section 4. Test documentation follows ISO/IEC/IEEE 29119-3:2013.

Prioritize access control, registration, complaint handling, feedback/privacy, administrative actions, reporting, notifications and persistence. Password recovery and administrator creation are included as additional functional scope. Testing is limited to synthetic data and an isolated local environment.

## 3. Test Items and Source Code Functions

Test items include the SRS, design and database schema, backend controllers and middleware, frontend workflows and REST API. The following 45 source-code functions are selected; file names are relative to backend/controllers unless indicated otherwise.

| Feature | Source file | Functions |
| --- | --- | --- |
| Access and registration | auth.controller.js | registerStudent(), verifyEmail(), loginUser(), logoutUser(), getCurrentUser() |
| Registration approval | admin.controller.js | getPendingStudents(), approveStudent(), rejectStudent() |
| Authorization | middleware/auth.middleware.js; middleware/role.middleware.js | protect(), authorizeRoles() |
| Password recovery | auth.controller.js | forgotPassword(), resetPassword() |
| Complaint creation and retrieval | issues.controller.js | createIssue(), getMyIssues(), getIssueById(), getDepartmentIssues(), getAllIssuesSuperAdmin() |
| Complaint lifecycle | issues.controller.js | assignIssueToAdmin(), updateIssueStatus(), reopenIssue(), updateOwnIssue(), deleteOwnIssue(), superAdminDeleteIssue(), adminEditIssue() |
| Complaint privacy | issues.controller.js | anonymizeIfNeeded() |
| Feedback | feedback.controller.js | submitFeedback(), getMyFeedback(), getMyAdminFeedback(), getEscalatedFeedbacks(), reviewFeedback() |
| Administrator management | admin_management.controller.js | createAdmin(), updateAdminStatus(), listAllAdmins(), getAdminDetail() |
| Notifications | notification.controller.js | getMyNotifications(), getUnreadCount(), markAsRead(), markAllAsRead() |
| Reports and dashboard | report.controller.js; issues.controller.js | getIssueCountByStatus(), buildMatchStage(), getStudentDashboardStats(), getAdminDashboardStats() |
| Supporting lookups | campus.controller.js; department.controller.js; category.controller.js | getAllCampuses(), getDepartmentsByCampus(), getCategories() |

## 4. Features to be Tested

Functional checks are traced to SRS requirement IDs. Additional rules are project-specific test expectations; they are not presented as existing SRS requirements.

| Feature / test item | Principal checks | SRS IDs |
| --- | --- | --- |
| Access and registration (P1) | Registration, approval, authentication, session validity, roles and access restrictions. | FR-A06–A10; FR-M01 |
| Complaint intake (P1) | Submission, required fields, category and campus routing, retrieval; own Submitted edit/delete; duplicate-operation prevention. | FR-I01–I05 |
| Assignment and lifecycle (P1) | Assignment, valid/invalid transitions, reopening, deletion, history, administrative edit and competing writes. | FR-L01–L07 |
| Feedback and privacy (P1) | Owner eligibility, rating, uniqueness, escalation, privacy and super-admin review. | FR-F01–F05 |
| Administration and reports (P1/P2) | Administrator suspension/reactivation, last active super admin, report counts and access filters. | FR-M02–M03 |
| Notifications (P2) | Own notifications, read status and unread count. | FR-N01 |
| Database and quality (P1/P2) | References, persistence, history, unique records, enums, performance, security and recovery. | DR-01–04; NFR-01–05 |
| Password recovery (P1) | Known/unknown account, reset-token expiry and reuse, password boundaries and login after reset. | Additional rule |
| Administrator creation (P1) | Super-admin permission, required fields, valid roles, unique email, campus/department validity and password validation. | Additional rule |

### Expected business rules for selected features

| Functionality | Expected behavior | Requirement / basis |
| --- | --- | --- |
| Reopening and closing | Only the owner can reopen a Resolved complaint to In Progress, up to 3 successful times; reason ≥20 trimmed characters. Department admin may close a Resolved complaint within authorized scope, but may not reopen it. | FR-L02, FR-L04 |
| Deletion | Student can delete only own Submitted complaint. Department admin cannot delete. Super admin may delete Resolved or Closed complaints with reason ≥20 trimmed characters and audit evidence. | FR-I04, FR-L06 |
| Feedback submission | Owner may submit one feedback for an assigned Resolved, Closed or Rejected complaint within 14 days of the handling outcome. | FR-F01, FR-F05; additional rule |
| Reports | Management can access only own campus reports; super admin can access all campuses and apply valid campus/date filters. Counts must match the dataset. | FR-M03 |
| Administrative editing | Department admin may edit complaint details within own campus and department except Closed or Rejected complaints. Reason ≥15 trimmed characters; preserve status and record history. | Additional rule |
| Password recovery | Active, verified and approved students and active admins may reset. Minimum password length 8; reset token expires after 1 hour and is single-use. Simulated link only; invalid, expired and reused tokens rejected. | Additional rule |
| Administrator creation | Only super admin may create department admin or management accounts; creation of super-admin accounts through API is prohibited. Unique email, required fields, password ≥8, valid campus and campus-matching department for department admin. | Additional rule |
| Feedback review | Only super admin may review escalated feedback. Review notes ≥20 trimmed characters; department admin receives anonymous notification. | Additional rule |
| Duplicate complaint | Repeated requests for the same submission operation (e.g., double-click or replay) produce exactly one complaint. Separate intentional submissions remain allowed. | FR-I05 |

## 5. Features Not to be Tested and Reasons

| Excluded feature / activity | Reason for exclusion |
| --- | --- |
| Actual email delivery | Email verification and password reset use local simulated links. Real inbox delivery is not integrated. |
| File uploading | Not implemented in the selected system. |
| WebSockets | Real-time WebSocket communication is not part of the current implementation. |
| Native mobile application | The system is web-based; no native mobile app is available for testing. |
| Two-factor authentication | Not implemented in the selected system. |
| Announcements | Implemented, but detailed expected behavior is not specified in the SRS. Not included in scored functional scope. |
| Resource requests | Implemented, but detailed workflow and acceptance rules are not specified. Not included in scored functional scope. |
| Profile management | Detailed requirements and acceptance criteria are not defined. Not included in scored functional scope. |
| Additional analytics | Detailed calculation and filtering rules are not specified. Core SRS reporting remains in scope. |
| Production infrastructure testing | Testing is limited to an isolated local environment; no live writes, production load or destructive tests on shared data. |
| Cloud failover and production-scale certification | Required infrastructure and validated workload targets are outside the local test environment. |

Local simulated links, synthetic data and bounded local load remain in scope. Record any incidental observation separately without expanding the planned testing scope.

## 6. Testing Approach, Levels and Types

Use a risk-based approach: assess work products without execution; derive test cases from requirements and business rules; verify code decisions, API/database interactions and end-to-end behavior; then measure non-functional characteristics. Start with smoke tests and prioritize security, ownership and data integrity. Include positive, negative, boundary and concurrency scenarios.

| Level / type | Target and planned activity | Evidence |
| --- | --- | --- |
| Static review | Review SRS, design, schema, controllers and middleware using checklists; verify requirements without execution. | Checklist, findings ID, file/section/line reference. |
| Unit | Test real controller functions with fixtures, assertions, parameterized cases, exceptions and mocks; use setup/teardown and test discovery. | Test runner output and coverage; separate mocked results from integration. |
| Integration | Use Python Requests on REST/JSON endpoints (GET, POST, PATCH, DELETE); check headers, parameters, status, body and MongoDB changes. | Sanitized requests/responses, before/after queries, logs. |
| System | Automate core browser workflows using Selenium locators, inputs, dropdowns, explicit waits, navigation, assertions and delete-confirm dialog. | Selenium logs, screenshots, data verification. |
| System integration | Check frontend-to-API and API-to-database boundaries, local verification flow and notification integration. | Interface results and logs. External email delivery excluded. |
| Acceptance | Representative scenarios derived from specified user requirements: register, submit, handle, track and provide feedback. | Scenario checklist and observations; label team walkthrough if no external users. |
| Non-functional | Measure performance and authorization security; concurrency and recovery; usability with representative users when available. | Measurement records, thresholds, raw outputs. |
| Smoke, confirmation, regression | Smoke before suites; rerun reproducer after an available fix and related high-risk cases. | Readiness log, linked retest/regression runs. |

### Test design techniques

| Technique | DSIMS-specific application |
| --- | --- |
| Static review | Check quantifiability, correctness, unambiguity, consistency, completeness, updates and traceability. Record differences as review findings; record discrepancies against specified rules. |
| Equivalence partitioning | Institutional vs invalid email; known vs unknown recovery account; own vs foreign records; eligible vs ineligible states; valid vs invalid rating and admin role. |
| Boundary value checking | Title 5–150, semester 1–12, rating 1–5; description ≥20, resolution ≥30 and rejection/reopen reason ≥20. Test password length and token expiry against project-specific rules. |
| Robustness and worst-case | Robustness: inputs outside bounds, missing and invalid types. Worst-case: combinations of valid boundary values across bounded form fields. |
| State-transition testing | Build state graph/table for six complaint states; exercise permitted and forbidden transitions, assignment prerequisite, terminal states and reopening. |
| Decision-table testing | Cover account eligibility, role/ownership, deletion, escalation, reset-token eligibility and administrator creation permissions; simplify or expand immaterial conditions when needed. |
| Structural testing | Construct CFGs and graph/connection matrices; calculate cyclomatic complexity and independent paths. Measure statement and branch coverage; exercise condition, decision/condition and multiple-condition coverage for feasible predicates. |

### White-box module selection

Select updateIssueStatus (backend/controllers/issues.controller.js) for lifecycle transitions and submitFeedback (backend/controllers/feedback.controller.js) for eligibility, uniqueness and escalation. Both contain decision-intensive logic that affects complaint integrity and privacy. Construct control-flow graphs and matrices, calculate cyclomatic complexity, determine independent paths, develop structural cases, execute feasible predicates, and record statement and branch/decision coverage. Justify infeasible paths.

Priority: P1 for security, ownership, integrity and critical workflow rules; P2 for remaining functional validation, reports and notifications; P3 for lower-risk presentation scenarios. Use the risk register to order test execution.

### Non-functional characteristics and acceptance criteria

| Characteristic | Method and acceptance criteria |
| --- | --- |
| Performance (NFR-01) | 1,000 synthetic complaints; retrieve first 20 for a student; 5 warm-up and 30 sequential measured requests. p95 ≤1,000 ms; record durations, errors, throughput, CPU/RAM where available and runtime. |
| Security (NFR-04) | Role × action × ownership/campus/department matrix; missing, invalid and logged-out tokens, foreign records, feedback/notification privacy, administrator creation and invalid reset tokens. All restricted operations denied; no unauthorized data exposure or mutation. |
| Concurrency (NFR-03; FR-I05, FR-L05, FR-F05) | 20 concurrent list reads without server errors or scope violations; two competing assignments retain one assignee; repeat same submission produces one complaint; two simultaneous valid feedback submissions persist one record. Inspect responses and database. |
| Recovery (NFR-05; DR-02) | Orderly restart of local services and database. All previously committed complaint and feedback IDs, status and history remain accessible and unchanged. |
| Usability (NFR-02) | At least 4 of 5 representative users complete a valid complaint submission within 120 seconds from signed-in dashboard without moderator help. Record success and timings. If unavailable, record representative evaluation as Not Executed; team walkthrough is separately labeled. |

### Additional controlled performance checks

| Type | Planned local workload and evidence |
| --- | --- |
| Smoke | 1 virtual user, 30 s; check expected responses and recording. |
| Load | 5 and 10 virtual users, 60 s each; p95, throughput, errors and resource trend. |
| Stress | Ramp 5 to 20 virtual users in 2 min; stop at persistent errors or saturation; record limits. |
| Spike | 5 → 20 → 5 virtual users, 30 s per stage; record response and recovery. |
| Short endurance | 5 virtual users for 5 min; compare early/late timings and resources. Not long-duration certification. |

Use a local synthetic dataset only. Record workload, dataset, hardware, tool and raw timings; report additional workloads as characterization rather than pass/fail where no acceptance limit is specified. Stop if resources become unstable.

## 7. Testing Resources and Tools

| Resource / tool | Purpose |
| --- | --- |
| Git, GitHub, VS Code | Source revision, review materials, automation, test documents and versioned evidence. |
| Node.js, npm, test runner and coverage tooling (e.g., Jest/c8 or Istanbul) | Install dependencies; execute unit and structural cases; measure statement and branch coverage. |
| Python Requests / Postman | REST API tests, authorization, response and persisted-state checks. |
| Selenium WebDriver | Browser automation with locators, inputs, dropdowns, waits, assertions and screenshots. |
| k6 / JMeter or documented HTTP client | Performance, concurrency and raw timing measurements. |
| MongoDB / mongosh | Create synthetic fixtures and compare saved state before/after actions. |
| GitHub Issues or equivalent defect tracker | Individual incidents with IDs, severity, priority, status and linked evidence. |
| Local computer and browser | Run frontend, backend, database and tests; record CPU, RAM, OS, versions and browser. |

## 8. Roles and Responsibilities

| Member | Responsibilities |
| --- | --- |
| Rehan Ali | Test Plan, requirement traceability, black-box test cases, API and Selenium testing, performance measurements, results documentation. |
| Muhammad Yasir | Local environment and test fixtures, static testing, white-box testing and coverage, unit tests, database integrity and incident tracking. |
| Both members | Execute assigned procedures; preserve evidence; reconcile defects, coverage, results, completion report and submission. |

## 9. Test Environment

Run DSIMS locally on an isolated test database; never use production credentials or production data. Record actual installed versions and host details when preparing the environment.

| Component | Required setup |
| --- | --- |
| Source | Checkout the recorded revision. Install frontend/backend dependencies from lockfiles. |
| Application | Express/Node.js API (normally port 5000), React/Vite frontend (normally port 5173), compatible browser and test-only JWT secret; configure CORS and local URLs. |
| Database | Dedicated local MongoDB (e.g., dsims_csc422_test), accessible via mongosh. Verify database target before seeding/resetting. |
| Test accounts and evidence | Use disposable credentials and simulated email/reset links. Sanitize outputs, redact secrets, preserve run evidence. |
| Host and runtime | Record OS, CPU/RAM, Node.js, npm, MongoDB, browser, drivers and tool versions. Run dependency, service and smoke checks before dynamic testing. |

### Test data

- Two campuses and at least three departments; student accounts across scopes, including verified/unverified, pending/active and inactive cases.
- Two department admins in one department, others in separate scopes, management and at least two active super admins.
- Complaints across all six states; assigned/unassigned, historical/recent, reopen history, distinct fixtures for simultaneous writes.
- Feedback, notifications, fixed known report counts and a separate 1,000-complaint performance dataset; include eligible, expired and boundary cases.
- Record fixture aliases, reset steps, versions and counts in Test Data and Test Environment Information. Reuse fresh isolated fixtures for destructive or concurrent tests.

## 10. Risks and Assumptions

Risk score = likelihood × impact, using 1 (low), 2 (medium) and 3 (high). P1: 6–9; P2: 3–4; P3: 1–2.

| ID / risk | L × I | Priority | Planned response |
| --- | --- | --- | --- |
| Product: R01 Unauthorized account or cross-scope access | 3 × 3 = 9 | P1 | Negative role matrix, old-token checks, database comparison. |
| Product: R02 Incorrect complaint transitions/history | 3 × 3 = 9 | P1 | State matrix, boundary conditions, actual event/history checks. |
| Product: R03 Duplicate or competing writes | 2 × 3 = 6 | P1 | Isolate race scenarios, verify uniqueness and ownership. |
| Product: R04 Feedback privacy or escalation | 3 × 3 = 9 | P1 | Decision table, role views, recipient and DB checks. |
| Product: R05 Invalid input and errors | 3 × 2 = 6 | P1 | Robustness, invalid data types, boundaries, error outcomes. |
| Product: R06 Reports/notifications inconsistent | 2 × 2 = 4 | P2 | Known fixture counts, ownership and read-state checks. |
| Project: R07 Environment or dependency failure | 2 × 3 = 6 | P1 | Local readiness checklist, smoke first; document blockers. |
| Project: R08 Requirement inconsistency or scope changes | 3 × 3 = 9 | P1 | Use specified business rules; record discrepancies and maintain traceability. |
| Project: R09 Live-data impact or evidence leakage | 2 × 3 = 6 | P1 | Local-only database, synthetic data, redact logs and secrets. |
| Project: R10 Deadline/evidence gaps | 3 × 3 = 9 | P1 | Prioritize high-risk work, preserve logs continuously, report deviations. |

### Assumptions

- The recorded source revision, SRS and design materials are available; expected behavior is defined by the SRS and Section 4 rules. Report implementation differences without rewriting expected results to match defects.
- The isolated local database, synthetic accounts, dependencies and required test tools are available or will be prepared before dynamic testing.
- Actual email delivery, external infrastructure and production-scale certification are out of scope. Representative usability testing requires five participants; if unavailable, record the actual limitation.
- Testing is planned for two members before the 27 December 2026 submission deadline; prioritize P1 cases if time or resources are constrained.

## 11. Entry Criteria

- Static testing: source revision and reference work products are accessible; review checklist is prepared.
- Dynamic testing: dependencies are installed; frontend, API and isolated database are running; test data and credentials are prepared.
- Test cases identify preconditions, steps, expected results and required evidence; tools are available and smoke checks pass.
- No test may operate on production data. Suspend affected tests if the environment, fixtures or evidence recording are unsafe; resume after restoration and repeat smoke checks.

## 12. Exit Criteria

- Execute all planned P1 cases for which prerequisites are met; record and justify every Blocked or Not Executed case. Record execution progress for all planned cases.
- Execute black-box and structural tests with measured statement and branch coverage for both selected modules; record infeasible branches.
- Complete planned functional and non-functional evaluations with measured outcomes and evidence, or document deviations and limitations.
- Log every confirmed defect with evidence; retest corrected defects where fixes are available and run relevant regression tests. Preserve previous results.

## 13. Completion Criteria

- All planned tests have a recorded final status; every executed test has actual result and supporting evidence.
- Every in-scope requirement has traceability to planned cases; report achieved coverage and uncovered requirements. Reconcile execution totals, coverage and incident records.
- Compile the final Test Completion Report with outcomes, quality measurements, unresolved defects, deviations, residual risks and conclusions. Completion does not imply the system passed all criteria.
- Prepare an accessible repository with source/reference, setup instructions, test documentation, raw evidence and incident links; submit through QOBE by the deadline.

## 14. Testing Activities

| Sequence | Testing activity | Output |
| --- | --- | --- |
| 1 | Identify baseline and prepare test environment and synthetic fixtures. | Readiness and test data records |
| 2 | Review requirements, design, schema and source code. | Static checklists and findings |
| 3 | Design black-box cases, traceability and procedures; analyze two white-box modules. | Consolidated Test Specification and coverage design |
| 4 | Run smoke, unit and API/integration tests. | Execution log, output and coverage |
| 5 | Run Selenium/system and acceptance scenarios. | Execution log and screenshots |
| 6 | Measure non-functional characteristics and record defects. | Raw measurements and incidents |
| 7 | Retest available fixes; run relevant regression. | Linked retest/regression results |
| 8 | Calculate metrics, evaluate quality and consolidate documentation. | Completion report and submission package |

## 15. Test Results Recording

Record expected results before execution. Keep every test case identifiable through a unique ID and requirement, structural or risk reference. The Test Specification includes conditions, design technique, data, expected result, steps and the requirements traceability matrix (RTM). Each run records date/run ID, revision, tester, case ID, actual result, Pass/Fail/Blocked/Not Executed status and evidence link. Preserve sanitized screenshots, request/response logs, database observations, coverage and raw performance results.

For each incident, record a unique ID, summary, test or review reference, reproduction steps, expected and actual results, severity, priority, status and evidence in the defect tracker. Retest with the original reproducer where a fix is available; link regression runs and preserve original failures.

| Deliverable | Location under testing/ |
| --- | --- |
| Test Plan | Test-Plan.docx or PDF |
| Test Specification and RTM | specifications/Test-Specification.md and linked case/RTM records |
| Test Data and Test Environment Information | environment/Test-Data-and-Readiness.md; fixtures/ |
| Test Execution Log | execution/Test-Execution-Log.csv; automation/; evidence/runs/ |
| Static and structural evidence | static-testing/; evidence/static/; evidence/coverage/ |
| Incident Reports | incidents/ index and defect tracker links/exports |
| Test Completion Report | Test-Completion-Report.md; repository README.md for navigation |

### Metrics to record

| Metric | Calculation or evidence |
| --- | --- |
| Requirement coverage | In-scope requirements linked to at least one designed case ÷ total in-scope requirements × 100; report executed coverage separately. |
| Execution progress | (Passed + Failed) ÷ planned cases × 100; record Blocked and Not Executed separately. |
| Pass rate | Passed ÷ (Passed + Failed) × 100. |
| Statement / branch coverage | Executed statements or branches ÷ total instrumented statements or branches × 100 for each module. |
| Defects and quality | Incident counts by severity/status; raw performance timings, errors, authorization outcomes and recovery/concurrency evidence. |

When a metric denominator is zero or required data is unavailable, report N/A. Record real outcomes only after execution.

## 16. Testing Schedule

| Period | Activities / milestone | Combined effort |
| --- | --- | --- |
| 26 Dec, first 2 h | Confirm baseline, static review and environment preparation in parallel. | 4 person-hours |
| 26 Dec, next 3 h | Prepare fixtures; design black-box cases, RTM and structural paths. | 6 person-hours |
| 26 Dec, next 3 h | Run unit and initial API tests; capture coverage and incidents. | 6 person-hours |
| 27 Dec, 08:00–12:00 | Prioritized API, Selenium/system and acceptance tests. | 8 person-hours |
| 27 Dec, 12:00–14:30 | Measure quality characteristics, reproduce defects and retest available fixes. | 5 person-hours |
| 27 Dec, 14:30–17:00 | Reconcile results, coverage and incidents; complete documentation. | 5 person-hours |
| 27 Dec, 17:00–17:45 | Final package check and submission buffer before 18:00 PKT. | 1.5 person-hours |

Estimated combined effort: 35.5 person-hours. Submit before 6:00 PM Pakistan time on 27 December 2026.
