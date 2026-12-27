NAMAL UNIVERSITY, MIANWALI

Department of Computer Science

CSC-422 SOFTWARE TESTING

Complex Computing Problem

# Static Testing Report

Distributed Student Issue Management System (DSIMS)

Task 2 — Static Testing

Submitted by

Rehan Ali  
Muhammad Yasir

26 December 2026

## Contents

| Section | DOCX page |
| --- | --- |
| [1. Static review method](#1-static-review-method) | 2 |
| [2. Requirements specification review](#2-requirements-specification-review) | 3 |
| [2.1 Access and registration](#21-access-and-registration) | 3 |
| [2.2 Complaint submission and ownership](#22-complaint-submission-and-ownership) | 4 |
| [2.3 Assignment and complaint lifecycle](#23-assignment-and-complaint-lifecycle) | 5 |
| [2.4 Feedback](#24-feedback) | 7 |
| [2.5 Administration, reports and notifications](#25-administration-reports-and-notifications) | 8 |
| [2.6 Non-functional requirements](#26-non-functional-requirements) | 9 |
| [2.7 Data requirements](#27-data-requirements) | 10 |
| [3. Design materials review](#3-design-materials-review) | 13 |
| [4. Source code review](#4-source-code-review) | 17 |
| [4.1 Authentication and registration](#41-authentication-and-registration) | 17 |
| [4.2 Complaint submission and lifecycle](#42-complaint-submission-and-lifecycle) | 21 |
| [4.3 Feedback](#43-feedback) | 29 |
| [4.4 Administrator management](#44-administrator-management) | 32 |
| [5. Database schema review](#5-database-schema-review) | 34 |
| [6. Review summary](#6-review-summary) | 38 |

## 1. Static review method

The review identifies defects in the SRS, system design, selected source functions and database schema without executing the application. The software baseline is commit 5a7bed38b15f005bcc971c1848d5f8ddbd7f8448. Each review presents the original work product first, followed by a four-column defect and correction table. Original SRS wording and source excerpts are preserved; corrected versions are specified in this report; original baseline code is not modified.

#### Review checklist

| Work product | Review criteria | Review record |
| --- | --- | --- |
| Requirements | Clarity, completeness, consistency, testability, traceability | Original SRS tables and Appendix C reviewed; corrected versions state explicit requirements, with source traceability and documented resolution inputs. |
| Design | Actor/state consistency, data scope, interface and deployment consistency | Project Report §3, 5–8, 11–14, 18; architecture.md and database-design.md checked against requirements and selected implementation. |
| Schema | Types, bounds, enums, uniqueness, references, lifecycle and indexes | Core student/admin/issue/feedback/notification/department/blacklist schemas and relevant write paths inspected. |
| Source | Authentication and authorization, state logic, validation, integrity, concurrency, error handling | Selected critical controllers, routes and middleware inspected; not exhaustive path coverage or dynamic validation. |

Original evidence: SRS v2.0; Project\_Report.docx; repository design documents and implementation at the pinned revision; approved integrated Test Plan. The checklist evaluates clarity, completeness, consistency, correctness, traceability, measurable acceptance, authorization, data integrity and failure handling.

## 2. Requirements specification review

The original SRS tables remain unchanged as evidence. The findings are traced to those original requirements. The corrected versions now state complete, normative expected behavior: the original SRS is the basis, previously confirmed Test Plan decisions resolve open policies, and the pinned system supplies its actual institutional email format, verification duration, category catalog and persisted values. New FR IDs are additions to the corrected specification, not original IDs. These choices do not change the baseline application.

### 2.1 Access and registration

Registration, verification, login, access restriction and session behavior.

#### Original SRS table

| ID | The system shall | Expected result / verification |
| --- | --- | --- |
| FR-A06 | Allow active, verified and approved students, and active administrators, management and super administrators with valid credentials, to sign in and reach their permitted views. | Invalid credentials, unverified/unapproved or inactive account fails without a usable session. |
| FR-A07 | Restrict student complaint access to their own records and departmental administrator access to their assigned campus and department. Enforce the scope on API and UI. | Two students, departments and campuses: no foreign records or unauthorized changes. |
| FR-A08 | Accept only valid institutional student email format, unique email and student ID, and semester 1–12 at registration. | Invalid email, duplicate identifiers, semesters 0 and 13 rejected; valid boundary values accepted. |
| FR-A09 | Invalidate logged-out tokens and refuse expired or invalid tokens on protected routes. Redirect unauthenticated GUI users to login. | After logout, the same test token cannot retrieve protected data; expired token fails. |
| FR-A10<br>(P) | Refuse protected operations by a suspended administrator, including operations attempted through a previously established session. | Suspend a disposable administrator and retry with its existing token; no protected action succeeds. |

#### Defects and corrected versions

| Defect ID | Identified defect | Corrected version | Source requirement (FR / NFR / DR) |
| --- | --- | --- | --- |
| SR-01 | Institutional email format, verification sequence and token validity are not fully specified. | FR-A08 (corrected): Student email shall match ^\[a-z\]{4}\\d{2}\[abcdef\]\\d{1,6}@namal\\.edu\\.pk$ (e.g., bscs23a123@namal.edu.pk). Email and student ID shall be unique; semester shall be an integer from 1 through 12. Registration creates a pending, unverified account. The simulated verification link contains a single-use token valid for 24 hours. Successful verification marks the account verified; department approval activates it. Only active, verified students may sign in. | FR-A06, FR-A08; D-06 |
| SR-02 | Authentication scope is described, but the SRS does not state whether password recovery is included. | FR-A11 (new): Password recovery is in scope. Active, verified and approved students and active administrators may request a simulated password-reset link. The reset token shall be single-use and expire one hour after issuance. The new password shall contain at least 8 characters. Invalid, expired, reused or ineligible-account tokens shall be rejected without changing the password. | Original §1.1 / FR-A06<br>New FR-A11 |

### 2.2 Complaint submission and ownership

Complaint submission, input validation, owner access, editing, deletion and repeated submissions.

#### Original SRS table

| ID | The system shall | Expected result / verification |
| --- | --- | --- |
| FR-I01 | Create exactly one complaint in Submitted status when a student provides a valid title, description, category, subcategory, priority and department. | The created ID, owner, status and selected fields match the confirmation. |
| FR-I02 | Validate title 5–150 trimmed characters; description at least 20 trimmed characters; category/subcategory membership and same-campus department. | Try title 4/5/150/151, description 19/20, spaces-only and mismatched category or campus. |
| FR-I03 | Allow the owner to retrieve a complaint with current status, chronological history and recorded resolution/rejection outcome. | Refresh after a permitted status change; compare response and display with saved data. |
| FR-I04 | Allow students to edit or delete only their own Submitted complaints; refuse other states or owners. | Compare Submitted and Under Review with own/foreign IDs; unauthorized requests do not change records. |
| FR-I05<br>(P) | Prevent repeated submission due to double-click or replay of the same submission operation from creating multiple complaints. | Submit the same operation concurrently; exactly one complaint is created. Define operation identity before execution. |

#### Defects and corrected versions

| Defect ID | Identified defect | Corrected version | Source requirement (FR / NFR / DR) |
| --- | --- | --- | --- |
| SR-03 | Valid category/subcategory and priority domains are not listed. | FR-I01/FR-I02 (corrected): Allowed priorities are low, medium, high, urgent. The allowed category/subcategory pairs are the following complete catalog.<br>campus\_facility: projector, ac, furniture, cleanliness, parking<br>faculty\_issue: grading, attendance, behavior, teaching\_quality<br>hostel\_issue: water, room, cleaning, food, security<br>electricity: fan, switch, generator, wiring, outage<br>internet: wifi, portal, ethernet, speed<br>administration: fee, documents, id\_card, transcript<br>examination: paper, grading, schedule, result<br>transport: bus, route, timing, driver<br>All other values and mismatched pairs are rejected. The selected department belongs to the student's campus. | FR-I01, FR-I02, DR-04 |
| SR-04 | Repeated operation is undefined; duplicate content and separate deliberate submission are not distinguished. | FR-I05 (corrected): Each deliberate complaint submission has one unique operation key scoped to the student's account. A double-click or retry of that same operation shall reuse the key and return the same complaint, without creating another complaint or notification. Reuse of a key with a different submission payload is rejected. A separate intentional submission uses a new key and may create a new complaint. | FR-I05; D-07 |

### 2.3 Assignment and complaint lifecycle

Self-assignment, permitted status transitions, reopening, deletion and audit rules.

#### Original SRS table

| ID | The system shall | Expected result / verification |
| --- | --- | --- |
| FR-L01 | Allow the responsible departmental administrator to self-assign a Submitted complaint, record the assignee and move it to Under Review. | Assignment records one responsible administrator and one appropriate history event. |
| FR-L02 | Allow only the state transitions listed below. Before initial In Progress state, an assigned administrator is required. | Invalid action leaves issue status, owner and history unchanged. |
| FR-L03 | Require resolution summary ≥30 trimmed characters and rejection reason ≥20 trimmed characters; save accepted outcome. | Boundary checks 29/30 and 19/20, plus padding with spaces; short values create no state change. |
| FR-L04 | Allow a student to reopen their own Resolved complaint to In Progress with a reason of at least 20 trimmed characters, at most three successful times. | Reason 19 rejects, 20 accepts; fourth reopen rejects; history records each successful reopen. |
| FR-L05<br>(P) | Preserve exactly one assignee when concurrent assignment requests target the same Submitted complaint; prevent competing actions from overwriting ownership. | Two eligible administrator requests against one isolated fixture; inspect both outcomes and saved issue. |
| FR-L06<br>(B/P) | Prohibit department administrators from deleting complaints. Restrict super administrator deletion to agreed eligible states and require a reason of at least 20 trimmed characters. | Check role/state table, reasons 19/20, and preserved audit evidence. Closed eligibility is D-02. |
| FR-L07<br>(P) | Prevent partial changes to status, assignment, reopen count or history following a failed or rejected mutation. | Compare all fields before/after an invalid action; no partial changes. |

#### Original SRS table — state-transition matrix

| Current state | Permitted next state | Condition |
| --- | --- | --- |
| Submitted | Under Review or Rejected | Department action; self-assignment moves to Under Review. |
| Under Review | In Progress or Rejected | Department action; initial progress needs assignee. |
| In Progress | Resolved or Rejected | Valid outcome text. |
| Resolved | Closed or In Progress | Closing or owner reopening; D-01. |
| Closed, Rejected | None | Terminal for normal workflow. |

#### Defects and corrected versions

| Defect ID | Identified defect | Corrected version | Source requirement (FR / NFR / DR) |
| --- | --- | --- | --- |
| SR-05 | The transition matrix does not identify all actors and assignment conditions. | FR-L01/FR-L02/FR-L04 (corrected): A department administrator in the complaint's campus and department self-assigns an unassigned Submitted complaint and moves it to Under Review atomically. Department-admin transitions: Submitted → Rejected; Under Review → In Progress or Rejected; In Progress → Resolved or Rejected; Resolved → Closed. Only the student owner may reopen Resolved → In Progress, with reason ≥20 trimmed characters, at most 3 successful times. In Progress requires an assignee. Closed and Rejected are terminal. Invalid operations do not change status, assignment or history. | FR-L01, FR-L02, FR-L04; D-01 |
| SR-06 | Super-admin eligible deletion states are unresolved and the deletion descriptions conflict. | FR-I04/FR-L06 (corrected): Students may delete only their own Submitted complaints. Department administrators and management cannot delete complaints. Super administrators may delete only Resolved or Closed complaints, with reason ≥20 trimmed characters. The issue ID, actor, time, scope, reason and final state shall remain in a restricted independent audit record after deletion. | FR-I04, FR-L06; D-02 |
| SR-07 | Appendix C mentions administrative editing but its actor and state rules are unsettled; no scored FR exists. | FR-L08 (new): A department administrator may edit complaint title, description, primary category, subcategory and priority only within their own campus and department, except when status is Closed or Rejected. At least one field shall change; reason ≥15 trimmed characters is mandatory. FR-I02 input constraints apply. Status and assignment remain unchanged, and the history records actor, timestamp, changed fields and reason. | Original D-05<br>New FR-L08 |

### 2.4 Feedback

Feedback eligibility, rating, escalation, privacy and uniqueness.

#### Original SRS table

| ID | The system shall | Expected result / verification |
| --- | --- | --- |
| FR-F01 | Allow the owner to submit at most one feedback record after resolution or rejection; reject unhandled and repeat submissions. Closed and expiry policy: D-03. | Test owner/state/previous feedback combinations; no record for ineligible case. |
| FR-F02 | Accept only integer rating 1–5, optional comment and whether the issue was resolved. | Test 0, 1, 5, 6, 2.5, null and invalid types; only valid integers accepted. |
| FR-F03 | Flag feedback if rating is 1 or 2, student requests review, or an issue marked Resolved is reported unresolved. | Decision table isolates each condition and the no-condition case; compare saved flag. |
| FR-F04 | Provide anonymous feedback to department admins without student identity; permit super-admin identity access for investigation and student access to own feedback only. Deny management access to feedback endpoints. | Inspect GUI and API fields across four roles; no student identity in departmental feedback response. |
| FR-F05 | Persist at most one feedback record per issue, including during concurrent submissions. | Race two valid submissions against an isolated handled issue; one feedback record persists. |

#### Defects and corrected versions

| Defect ID | Identified defect | Corrected version | Source requirement (FR / NFR / DR) |
| --- | --- | --- | --- |
| SR-08 | Closed eligibility and feedback expiry policy are unresolved. | FR-F01 (corrected): The student owner may submit exactly one feedback record for an assigned complaint whose current state is Resolved, Closed or Rejected. The feedback window is 14 days (336 hours) from the latest successful resolution/rejection event. Closing or editing does not reset the deadline. Unassigned, unhandled, foreign, expired or previously rated complaints are rejected without creating feedback. | FR-F01, FR-F05; D-03 |
| SR-09 | Input types, escalation flag and hidden identity fields are not fully explicit. | FR-F02–FR-F04 (corrected): Rating is a required integer 1–5; was\_actually\_resolved is a required Boolean; flag\_for\_review is an optional Boolean default false; comment is optional text (maximum 2,000 characters). Escalation is true if rating is 1 or 2 OR flag\_for\_review is true OR a Resolved complaint is reported unresolved. Department administrators see no student ID, name, email or direct student identifier in feedback. Super admins may see identity for investigation; students see only their own feedback; management has no feedback access. | FR-F02, FR-F03, FR-F04 |
| SR-10 | The overview refers to super administrators reviewing escalated feedback, but no dedicated requirement defines the review operation. | FR-F06 (new): Only super administrators may review escalated feedback. Review notes shall contain at least 20 trimmed characters. Successful review records reviewed=true, reviewer ID, notes and review timestamp; the handling department administrator receives an anonymous notification without student identity. Non-escalated feedback and unauthorized actors are rejected. | Original §2 / FR-F03–04<br>New FR-F06 |

### 2.5 Administration, reports and notifications

Approval, administrator status, analytics authorization and notifications.

#### Original SRS table

| ID | The system shall | Expected result / verification |
| --- | --- | --- |
| FR-M01 | Allow department administrators to approve or reject registrations only within their authorized scope. | Valid pending student accepted; unrelated scope or already processed case must not bypass rules. |
| FR-M02 | Allow super administrators to suspend or reactivate admin accounts, but prohibit suspension of the last active super administrator. | Attempt suspension with two and one active super admins in disposable fixture. |
| FR-M03 | Show accurate status counts in management and super-administrator reports for authorized data and selected filters. | Compare report output with a small known dataset; unauthorized role receives no report. |
| FR-N01 | Allow users to retrieve and mark read only their own notifications; keep the unread count consistent with saved read state. | Use two accounts; mark test notification, compare counts, reject cross-account mutation. |

#### Defects and corrected versions

| Defect ID | Identified defect | Corrected version | Source requirement (FR / NFR / DR) |
| --- | --- | --- | --- |
| SR-11 | Approval state/scope and management reporting campus authorization remain incompletely specified. | FR-M01/FR-M03 (corrected): Only a department administrator may approve or reject verified pending student registrations in their assigned campus and department; already processed accounts are rejected. Management reports are restricted to the user's own campus, including any campus filter. Super administrators may access all campuses and apply valid campus/date filters. Invalid or unauthorized filters are rejected; displayed counts equal the matching stored records. | FR-A06, FR-M01, FR-M03; D-04 |
| SR-12 | The overview refers to administrator account management; creation is not explicitly defined. | FR-M04 (new): Only super administrators may create department-admin or management accounts. The API shall not create super-admin accounts. Name, unique email, password ≥8 characters, role and an existing campus are required. Department-admin creation additionally requires an existing department belonging to that campus. New accounts are active; invalid or duplicate inputs are rejected without insertion. | Original §2 / FR-M02<br>New FR-M04 |

### 2.6 Non-functional requirements

Performance, usability, concurrent writes, authorization and recovery acceptance criteria.

#### Original SRS table

| ID | The system shall | Expected result / verification |
| --- | --- | --- |
| NFR-01<br>(P) | Return the first 20 complaints of a student within p95 ≤1,000 ms using 1,000 synthetic complaints. | Five warm-up and 30 sequential measured HTTP requests; record p95, errors and hardware/runtime. |
| NFR-02<br>(P) | Enable at least 4 of 5 representative users to complete a valid complaint submission within 120 seconds without moderator help. | Start signed-in dashboard; capture times, success and observed difficulties using synthetic data. |
| NFR-03<br>(P) | Serve 20 concurrent list reads without server errors or scope violations and preserve integrity when two writes compete for the same record. | Predefine fixture, isolate write scenarios, record responses and DB snapshots; no live load tests. |
| NFR-04<br>(P) | Refuse restricted data access or mutations in all approved negative authorization cases. | Run agreed role × action × ownership matrix with synthetic accounts; inspect server responses and database. |
| NFR-05<br>(P) | Preserve accessibility of previously committed complaints and feedback after an orderly local service and database restart. | Stop/restart local services; compare IDs, status, history and feedback before and after. |

#### Defects and corrected versions

| Defect ID | Identified defect | Corrected version | Source requirement (FR / NFR / DR) |
| --- | --- | --- | --- |
| SR-13 | Proposed NFR markers and D-07 leave measurement and some test conditions open. | NFR-01–05 (corrected): (1) With 1,000 synthetic complaints, retrieve the first 20 for one student; warm up 5 times, then measure 30 sequential HTTP requests. p95 = 29th smallest measured duration (nearest-rank); p95 ≤1,000 ms. Record host/runtime and errors; successful responses must be correct. (2) At least 4/5 representative users complete correct complaint submission from signed-in dashboard without help within 120 seconds. (3) Twenty concurrent list reads cause no server errors or scope leaks; two competing assignments leave one assignee, same-operation submissions leave one complaint, and simultaneous valid feedback requests leave one feedback. (4) All forbidden role/action/ownership/campus/department combinations deny access and leave data intact, including invalid/expired/logged-out tokens. (5) After orderly restart, previously committed complaint and feedback IDs, states, histories and feedback data remain accessible and unchanged. Missing representative users result in Not Executed, not a pass. | NFR-01–05; D-07 |

### 2.7 Data requirements

Data references, persisted history, domain constraints and relationships.

#### Original SRS table

| ID | The system shall | Expected result / verification |
| --- | --- | --- |
| DR-01 | Student, campus, department, administrator, issue and feedback links reference the appropriate entities; no cross-campus routing. | Compare referenced campus and department records; reject cross-campus routing. |
| DR-02 | Saved complaint status, embedded history and feedback survive orderly application/database restart. | Retrieve the same record after orderly restart and compare its fields. |
| DR-03<br>(P) | Every successful lifecycle change records actor, timestamp, previous/new state (where applicable); failed changes create no success history. | Compare history before and after successful and rejected actions. |
| DR-04 | Unique feedback per issue; account identifiers are unique as specified; status/priority/role values belong to supported enums. | Check duplicate identifier and feedback cases, invalid enum values and database counts. |

#### Original SRS table — entity relationships

| Entity | Key fields and relationships |
| --- | --- |
| Student, campus and department | A student is linked to campus and department; each department belongs to a campus. |
| Department administrator | Administrator has a departmental scope and may handle a complaint. |
| Complaint and history | Complaint has an owner, department, status and embedded history. |
| Feedback | Feedback references one complaint, with at most one feedback record per complaint. |
| Notification | Notification belongs to a recipient and has a read status. |

#### Defects and corrected versions

| Defect ID | Identified defect | Corrected version | Source requirement (FR / NFR / DR) |
| --- | --- | --- | --- |
| SR-14 | Data relationships and allowed values lack explicit domain constraints. | DR-01/DR-04 (corrected): Student and department belong to an existing campus; a student's department and all complaint/administrator scopes shall match the campus. Complaint owner references Student; assigned administrator references Admin in the complaint's campus/department; feedback references its issue, owner and handling admin. Student ID, student email and admin email are unique within their respective account collections; cross-collection email collisions are disallowed for unambiguous login. Feedback issue\_id is unique. Issue states: submitted, under\_review, in\_progress, resolved, closed, rejected. Priorities: low, medium, high, urgent. Roles: student, department\_admin, management, super\_admin. Student status: pending, active, suspended; admin status: active, inactive (inactive denotes suspended). History actor references Student for student events, Admin otherwise. | DR-01, DR-04; FR-I02, FR-F05 |

### Original SRS decision references

The following original Appendix C table supports the D-01–D-07 references in the requirement findings above. It is reproduced as evidence, not a second set of findings.

| ID | Decision to confirm | Affected requirements |
| --- | --- | --- |
| D-01 | Reopen actor: S1 Appendix C leaves admin reopening open; S2 §7 describes student reopening. Proposed: only owner may perform the counted student reopen; clarify closing actor and any separate admin action. | FR-L02, FR-L04 |
| D-02 | Deletion: S2 §8.2 and §8.9 allow super admin deletion of resolved/closed issues; §11 permission matrix says resolved only. Student Submitted deletion appears in §8.2 but the general matrix omits it. Proposed: use documented endpoint-specific conditions after confirmation. | FR-I04, FR-L06 |
| D-03 | Feedback: S2 §12 describes resolved/rejected eligibility; §16 seed includes Closed records, and §8.4 endpoint says after resolution. Confirm Closed eligibility and whether any time window applies. | FR-F01 |
| D-04 | Report scope: S2 §11 emphasizes campus/department scoping while §8.3 describes cross-campus reports for Management+. Confirm exact allowed campus set and filter behavior. | FR-M03 |
| D-05 | Administrative edit: S2 §6.2 and §17 mention edit reason ≥15 characters and admin edit tests; §8.2 lists student edit endpoint, and the role table does not settle admin editing. Confirm actor, state and reason before adding a scored requirement. | Administrative edit (pending) |
| D-06 | Registration verification: S2 §18.2 describes console-link simulation; §19 identifies real email integration as future work. For local testing, use the simulated link; record real inbox delivery as out of baseline unless approved. | FR-A08 |
| D-07 | Concurrency and quality targets: S1 Appendix C leaves NFR acceptance targets open. Agree fixture size, host, duplicate-operation identity, concurrent write semantics and thresholds before execution. | FR-I05, FR-L05, NFR-01–05 |

## 3. Design materials review

This section compares the documented lifecycle, permissions, architectural pipeline, verification deployment, audit design and escalation logic. DES-01–DES-08 identify original design evidence; the following correction table traces each defect to its design evidence ID.

#### Original design evidence (selected verbatim excerpts)

| Design ID | Source / location | Original design evidence |
| --- | --- | --- |
| DES-01 | Project\_Report.docx §§7.1–7.2, 11.2 | State transition table (selected row):<br>From &#124; Allowed Next States<br>resolved &#124; closed, in\_progress (student reopen)<br>Permission matrix (selected row):<br>Action &#124; Student &#124; Dept Admin &#124; Management &#124; Super Admin<br>Change issue status &#124; No &#124; Yes (FSM) &#124; No &#124; No |
| DES-02 | Project\_Report.docx §§8.2, 8.9, 11.2 | API endpoint table (selected rows):<br>Endpoint &#124; Role &#124; Description<br>DELETE /issues/:id &#124; Student &#124; Delete own issue (only if status is submitted)<br>DELETE /issues/:id/super-delete &#124; Super Admin &#124; Delete resolved/closed issues with audit<br>Permission matrix (selected row):<br>Action &#124; Student &#124; Dept Admin &#124; Management &#124; Super Admin<br>Delete issues &#124; No &#124; No &#124; No &#124; Yes (resolved only)<br>Design decision §8.9:<br>A deliberate design choice was made to prevent department admins from having any deleted capability for issues. This means an admin cannot make a student's complaint disappear regardless of personal feelings toward the student. Only the super admin can delete issues, and only those that have already been resolved or closed, with a mandatory deletion reason that is preserved for audit purposes. |
| DES-03 | Project\_Report.docx §§8.3, 13.4 | Report endpoint (selected row):<br>Endpoint &#124; Role &#124; Description<br>GET /reports/status-counts &#124; Management+ &#124; Cross-campus status distribution<br>The management interface includes a dashboard with campus-wide analytics, report pages with interactive charts showing status distribution, category breakdown, monthly trends, resolution metrics, and department performance comparisons, announcement creation and management, and resource request review and approval.<br>The reports section uses Recharts to render bar charts, line graphs, and pie charts that visualize the aggregation pipeline data from the backend. Management users can filter reports by campus, date range, and other parameters. |
| DES-04 | docs/architecture.md:27,41–48; backend/server.js:19–25 | [DES-04](#des-04) |
| DES-05 | docs/architecture.md:45; backend/server.js:36–40 | [DES-05](#des-05) |
| DES-06 | Project\_Report.docx §18.2; auth.controller.js:66–68 | [DES-06](#des-06) |
| DES-07 | Project\_Report.docx §§5.3, 8.9 | Original audit design:<br>The issues collection uses embedded sub-documents for the updates\[\] audit trail rather than a separate collection. This is because updates are always read together with the parent issue and are never queried independently. A single query returns the complete issue with its full status history.<br>Deletion design:<br>A deliberate design choice was made to prevent department admins from having any deleted capability for issues. This means an admin cannot make a student's complaint disappear regardless of personal feelings toward the student. Only the super admin can delete issues, and only those that have already been resolved or closed, with a mandatory deletion reason that is preserved for audit purposes. |
| DES-08 | docs/database-design.md:132–136 | Original database design:<br>132  - \`rating\` — Number 1 to 5<br>133  - \`was\_actually\_resolved\` — Boolean student verification<br>134  - \`comment\` — Maximum 2000 characters<br>135  - \`flag\_for\_review\` — Boolean<br>136  - \`requires\_super\_admin\_attention\` — Auto-set when rating is 2 or below |

##### DES-04

Original design:  
 27  - Processes every request through a five-stage middleware pipeline  
…  
 41  Middleware Pipeline (executes in this order):  
 42  1. CORS validation  
 43  2. Helmet security headers  
 44  3. JSON body parser  
 45  4. Rate limiter (200 req/15min general, 10 req/15min for auth)  
 46  5. Authentication middleware (JWT verification and blacklist check)  
 47  6. Role authorization middleware  
 48  7. Controller with data scoping

Implementation comparison:

```javascript
 19  app.use(express.json());
 20  app.use(cors({
 21    origin: process.env.FRONTEND_URL || "http://localhost:5173",
 22    credentials: true
 23  }));
 24  app.use(helmet());
 25  app.use(morgan("dev"));
```

##### DES-05

Original design:  
 45  4. Rate limiter (200 req/15min general, 10 req/15min for auth)

Implementation comparison:

```javascript
 36  const authLimiter = rateLimit({
 37    windowMs: 15 * 60 * 1000,
 38    max: 200,
 39    message: { message: "Too many authentication attempts. Try again later." }
 40  });
```

##### DES-06

Original design:  
Additionally, the verification link was hardcoded to use localhost:5000, which does not resolve on the deployed environment. This was addressed by introducing a BACKEND\_URL environment variable that is configured differently for local development and Azure deployment, ensuring the generated links point to the correct server address.

Implementation comparison:

```javascript
 66      console.log("\n===== EMAIL SIMULATION =====");
 67      console.log(`Verification link for ${email}:`);
 68      console.log(`http://localhost:5000/auth/verify/${verification_token}`);
```

#### Design defects and corrected versions

| Defect ID | Identified defect | Corrected version | Design ID |
| --- | --- | --- | --- |
| DE-01 | Permission matrix does not separate student-only reopen from admin FSM changes. | Corrected state/actor design: student owner (Resolved → In Progress; reason ≥20, maximum 3); scoped department admin (Submitted → Under Review via atomic self-assignment; Submitted/Under Review → Rejected; Under Review → In Progress only with assignee; In Progress → Resolved/Rejected; Resolved → Closed). Closed/Rejected: terminal. No admin reopening; no management/super-admin lifecycle mutation. | DES-01 |
| DE-02 | Permission matrix conflicts with endpoint and deletion design. | Corrected deletion permission matrix: Student = own Submitted only, DELETE /issues/:id; Department Admin = No; Management = No; Super Admin = Resolved or Closed only, DELETE /issues/:id/super-delete, reason ≥20 trimmed characters and persistent structured audit. No other deletion is permitted. | DES-02 |
| DE-03 | Management authorization boundary differs across design sections. | Corrected report access design: Management filter always includes campus\_id = authenticated user's campus. A different campus filter is denied. Super Admin has global scope and may narrow by valid campus; both roles may filter by valid date range. Student/department-admin access to these report endpoints is denied. Apply scope before aggregation; all counts derive from matching records. | DES-03 |
| DE-04 | Pipeline diagram/order and stage count do not match configuration. | Corrected pipeline design: Global sequence = JSON parser → CORS validation → Helmet → Morgan logging → general rate limiter. /auth additionally uses the auth limiter. Protected routes then apply JWT/blacklist/current account checks → role authorization → controller scope validation → business logic → response. Public routes omit authentication and role checks as applicable. Not a fixed five-stage pipeline. | DES-04 |
| DE-05 | Authentication throttling policy inconsistent with static configuration. | Corrected throttling design: General limiter = 200 requests per client IP per 15-minute window; /auth limiter = 10 per client IP per 15-minute window (additional to general limiter), matching documented security design. The 11th auth request within the window returns HTTP 429. In server.js, authLimiter uses windowMs: 15 \* 60 \* 1000, max: 10. | DES-05 |
| DE-06 | Documented verification deployment solution and implementation differ. | Corrected deployment design: Verification link is generated using BACKEND\_URL with trailing slash removed, then /auth/verify/{verification\_token}. Local BACKEND\_URL defaults to http://localhost:5000; deployed environment supplies its public backend URL. Token lifetime is 24 hours. Verification link is simulated; real inbox delivery is outside scope. | DES-06 |
| DE-07 | Design does not specify durable deletion-audit storage independent of parent issue. | Corrected deletion/audit design: New IssueDeletionAudit collection retains issue\_id, issue\_snapshot, feedback\_snapshot, actor ID/role, campus/department, final status, deletion reason and deleted\_at. Super-admin-only audit access; no automatic expiry. Super-admin deletion archives issue and feedback snapshots then deletes active records and related notifications within one database transaction; rollback on failure. Active feedback cannot reference a deleted issue. | DES-07 |
| DE-08 | Database design omits explicit review and unresolved-dispute escalation cases. | Corrected escalation design: requires\_super\_admin\_attention = rating &lt;= 2 &#124;&#124; flag\_for\_review === true &#124;&#124; (issue.status === "resolved" &amp;&amp; was\_actually\_resolved === false). All three cases independently trigger escalation. Super admins receive notifications; handling department admins receive anonymous feedback notifications. | DES-08 |

## 4. Source code review

The source review targets the functions selected in the approved Test Plan. Original excerpts and repository line numbers are evidence; each defect has a corrected JavaScript snippet and precise replacement location. Corrections are written as target code, not merely suggestions, but are not applied to the original baseline. Preserve surrounding authorization, validation and response handling except where replaced.

### 4.1 Authentication and registration

Authentication, active account enforcement, password recovery and registration approval.

#### Original source code evidence

| Evidence ID / function | Original file and lines | Original code (numbered excerpt) |
| --- | --- | --- |
| SRC-01<br>protect | backend/middleware/auth.middleware.js<br>Lines 14–23 | [SRC-01](#src-01) |
| SRC-02<br>forgotPassword / resetPassword | backend/controllers/auth.controller.js<br>Lines 233–240, 246–255, 284–294, 300–303 | [SRC-02](#src-02) |
| SRC-12 (1/2)<br>approveStudent / rejectStudent | backend/routes/admin.routes.js<br>Lines 20–30 | [SRC-12 Part 1 of 2](#src-12-part-1-of-2) |
| SRC-12 (2/2)<br>approveStudent / rejectStudent | backend/controllers/admin.controller.js<br>Lines 63–74, 129–140 | [SRC-12 Part 2 of 2](#src-12-part-2-of-2) |
| SRC-13<br>approveStudent / rejectStudent | backend/controllers/admin.controller.js<br>Lines 76–85, 126–127, 142–143 | [SRC-13](#src-13) |
| SRC-18<br>resetPassword | backend/controllers/auth.controller.js<br>Lines 284–294, 300–303 | [SRC-18](#src-18) |

##### SRC-01

```javascript
 14      // ✅ NEW: Check blacklist first
 15      const blacklisted = await TokenBlacklist.findOne({ token });
 16      if (blacklisted) {
 17        return res.status(401).json({ message: "Token invalidated. Please log in again." });
 18      }
 19  
 20      const decoded = jwt.verify(token, process.env.JWT_SECRET);
 21      req.user = decoded;
 22      req.token = token;   // ✅ Pass token to next handler (for logout)
 23      next();
```

##### SRC-02

```javascript
233      // Try student first
234      let account = await Student.findOne({ email });
235      let accountType = "student";
236  
237      if (!account) {
238        account = await Admin.findOne({ email });
239        accountType = "admin";
240      }
…
246      if (accountType === "student" && !account.is_email_verified) {
247        return res.status(403).json({ message: "Email not verified." });
248      }
249  
250      const reset_token = crypto.randomBytes(32).toString("hex");
251      const reset_password_expires = new Date(Date.now() + 60 * 60 * 1000);
252  
253      account.reset_password_token = reset_token;
254      account.reset_password_expires = reset_password_expires;
255      await account.save();
…
284      let account = await Student.findOne({
285        reset_password_token: token,
286        reset_password_expires: { $gt: new Date() }
287      });
288  
289      if (!account) {
290        account = await Admin.findOne({
291          reset_password_token: token,
292          reset_password_expires: { $gt: new Date() }
293        });
294      }
…
300      account.password_hash = await bcrypt.hash(new_password, 10);
301      account.reset_password_token = null;
302      account.reset_password_expires = null;
303      await account.save();
```

##### SRC-12 Part 1 of 2

```javascript
 20  router.patch(
 21    "/approve/:student_id",
 22    protect,
 23    authorizeRoles("department_admin", "management", "super_admin"),
 24    approveStudent
 25  );
 26  
 27  router.patch(
 28    "/reject/:student_id",                                  // ✅ FIXED: added missing path
 29    protect,
 30    authorizeRoles("department_admin", "management", "super_admin"),
```

##### SRC-12 Part 2 of 2

```javascript
 63      if (user.role === "department_admin") {
 64        if (
 65          student.campus_id.toString() !== String(user.campus_id) ||
 66          student.department_id.toString() !== String(user.department_id)
 67        ) {
 68          return res.status(403).json({ message: "Unauthorized to approve this student." });
 69        }
 70      } else if (user.role === "management") {
 71        if (student.campus_id.toString() !== String(user.campus_id)) {
 72          return res.status(403).json({ message: "Unauthorized to approve this student." });
 73        }
 74      }
…
129      if (user.role === "department_admin") {
130        if (
131          student.campus_id.toString() !== String(user.campus_id) ||
132          student.department_id.toString() !== String(user.department_id)
133        ) {
134          return res.status(403).json({ message: "Unauthorized." });
135        }
136      } else if (user.role === "management") {
137        if (student.campus_id.toString() !== String(user.campus_id)) {
138          return res.status(403).json({ message: "Unauthorized." });
139        }
140      }
```

##### SRC-13

```javascript
 76      if (student.status === "active") {
 77        return res.status(400).json({ message: "Student is already active." });
 78      }
 79  
 80      if (!student.is_email_verified) {
 81        return res.status(400).json({ message: "Student email not verified yet." });
 82      }
 83  
 84      student.status = "active";
 85      await student.save();
…
126      const student = await Student.findById(student_id);
127      if (!student) return res.status(404).json({ message: "Student not found." });
…
142      student.status = "suspended";
143      await student.save();
```

##### SRC-18

```javascript
284      let account = await Student.findOne({
285        reset_password_token: token,
286        reset_password_expires: { $gt: new Date() }
287      });
288  
289      if (!account) {
290        account = await Admin.findOne({
291          reset_password_token: token,
292          reset_password_expires: { $gt: new Date() }
293        });
294      }
…
300      account.password_hash = await bcrypt.hash(new_password, 10);
301      account.reset_password_token = null;
302      account.reset_password_expires = null;
303      await account.save();
```

#### Source code defects and corrected versions

| Defect ID | Identified defect | Corrected version | Evidence ID / requirement |
| --- | --- | --- | --- |
| SC-01 | Previously issued valid session can continue through protected routes after suspension (static path). | Corrected behavior: protect() verifies JWT/blacklist, loads the current Student or Admin and denies inactive/suspended or unverified student accounts with HTTP 403. req.user role and scope come from the current record; no stale privilege is accepted. | SRC-01<br>FR-A10, NFR-04 |
| SC-02 | Verified pending/suspended student or inactive administrator can reach reset path despite eligibility rule. | Corrected behavior: forgotPassword() issues tokens only to active accounts; students must also be verified. resetPassword() applies the same eligibility predicate at atomic consumption (SC-18). | SRC-02<br>Test Plan: password recovery |
| SC-12 | Role permissions exceed department-admin-only approval/rejection requirement. | Corrected behavior: pending-student, approve and reject routes permit department\_admin only, with current campus/department controller validation. | SRC-12<br>FR-M01 |
| SC-13 | Already processed/suspended accounts may transition through registration approval/rejection. | Corrected behavior: approval/rejection atomically matches a verified pending registration in the authenticated administrator campus and department; sets active or suspended. An unmatched account returns 409. | SRC-13<br>FR-M01 |
| SC-18 | Single-use reset is checked before separate save; competing reset requests may both observe valid token. | Corrected behavior: resetPassword() performs one conditional atomic update matching the unexpired token and active eligible account, sets the bcrypt hash and clears token/expiry; a second concurrent consumer receives rejection. | SRC-18<br>Test Plan: password recovery |

#### Corrected code snippets

| Defect ID | Corrected JavaScript |
| --- | --- |
| SC-01<br>auth.middleware.js — protect(), replace lines 20–23. Add Student/Admin imports at module scope. Refresh role and scope from the stored account. | [SC-01](#sc-01) |
| SC-02<br>auth.controller.js — forgotPassword(), replace eligibility guard at lines 246–248. resetPassword() checks the same rule in SC-18. | [SC-02](#sc-02) |
| SC-12<br>admin.routes.js — replace authorizeRoles arguments at lines 23 and 30. Also restrict pending-student listing at line 16 for consistent approval workflow. Preserve protect and controller scope checks. | [SC-12](#sc-12) |
| SC-13<br>admin.controller.js — approveStudent() and rejectStudent(), replace status guard/status save after authorization. Use a single conditional update in each function; keep existing notification and response. The code below is the approve case; reject uses status "suspended". Rename original const student to let for reassignment, or use updated in later response. | [SC-13](#sc-13) |
| SC-18<br>auth.controller.js — resetPassword(), replace lookup and save at lines 284–303. Existing password validation remains. One atomic write consumes an unexpired token and checks eligibility. Use a unique token policy across accounts. | [SC-18](#sc-18) |

##### SC-01

```javascript
// Module imports
const Student = require("../models/students.model");
const Admin = require("../models/admins.model");

// Inside protect(), after blacklist check
const decoded = jwt.verify(token, process.env.JWT_SECRET);
const isStudent = decoded.role === "student";
const Model = isStudent ? Student : Admin;
const account = await Model.findById(decoded.user_id);
if (!account || account.status !== "active" ||
    (isStudent && !account.is_email_verified)) {
  return res.status(403).json({ message: "Account not active." });
}
req.user = {
  ...decoded, role: account.role,
  campus_id: account.campus_id,
  department_id: account.department_id || null
};
req.token = token;
next();
```

##### SC-02

```javascript
if (account.status !== "active" ||
    (accountType === "student" && !account.is_email_verified)) {
  return res.status(403).json({
    message: "Account is not eligible for password reset."
  });
}
// Continue with existing reset token generation.
```

##### SC-12

```javascript
router.get("/pending-students", protect,
  authorizeRoles("department_admin"), getPendingStudents);
router.patch("/approve/:student_id", protect,
  authorizeRoles("department_admin"), approveStudent);
router.patch("/reject/:student_id", protect,
  authorizeRoles("department_admin"), rejectStudent);
```

##### SC-13

```javascript
const nextStatus = "active"; // reject: "suspended"
const updated = await Student.findOneAndUpdate({
  _id: student_id,
  campus_id: user.campus_id,
  department_id: user.department_id,
  status: "pending",
  is_email_verified: true
}, { $set: { status: nextStatus } },
{ new: true, runValidators: true });
if (!updated) return res.status(409).json({
  message: "Student is not an eligible pending registration."
});
// Use updated in existing notification and response
// instead of the previously loaded student.
```

##### SC-18

```javascript
const password_hash = await bcrypt.hash(new_password, 10);
const tokenFilter = {
  reset_password_token: token,
  reset_password_expires: { $gt: new Date() },
  status: "active"
};
const update = { $set: {
  password_hash,
  reset_password_token: null,
  reset_password_expires: null
}};
let account = await Student.findOneAndUpdate(
  { ...tokenFilter, is_email_verified: true },
  update, { new: true, runValidators: true }
);
if (!account) {
  account = await Admin.findOneAndUpdate(
    tokenFilter, update, { new: true, runValidators: true }
  );
}
if (!account) return res.status(400).json({
  message: "Invalid, expired or ineligible reset token."
});
// Keep the existing success response.
```

### 4.2 Complaint submission and lifecycle

Complaint creation, status transitions, assignment, reopening, mutation failure, input validation and deletion.

#### Original source code evidence

| Evidence ID / function | Original file and lines | Original code (numbered excerpt) |
| --- | --- | --- |
| SRC-03<br>createIssue | backend/controllers/issues.controller.js<br>Lines 79–87, 95–108 | [SRC-03](#src-03) |
| SRC-04 (1/2)<br>updateIssueStatus / reopenIssue | backend/controllers/issues.controller.js<br>Lines 13–19, 320–325 | [SRC-04 Part 1 of 2](#src-04-part-1-of-2) |
| SRC-04 (2/2)<br>updateIssueStatus / reopenIssue | backend/routes/issues.routes.js<br>Lines 66, 73 | [SRC-04 Part 2 of 2](#src-04-part-2-of-2) |
| SRC-05<br>assignIssueToAdmin | backend/controllers/issues.controller.js<br>Lines 405–406, 415–425, 429–434, 446 | [SRC-05](#src-05) |
| SRC-06<br>updateIssueStatus | backend/controllers/issues.controller.js<br>Lines 13–19, 320–325, 350–354 | [SRC-06](#src-06) |
| SRC-07<br>reopenIssue | backend/controllers/issues.controller.js<br>Lines 820–832 | [SRC-07](#src-07) |
| SRC-15<br>updateIssueStatus | backend/controllers/issues.controller.js<br>Lines 360–370, 372–375, 383–389 | [SRC-15](#src-15) |
| SRC-16<br>createIssue / updateIssueStatus | backend/controllers/issues.controller.js<br>Lines 47–55, 333–345, 387–389 | [SRC-16](#src-16) |
| SRC-17<br>superAdminDeleteIssue | backend/controllers/issues.controller.js<br>Lines 759–769, 771–784 | [SRC-17](#src-17) |

##### SRC-03

```javascript
 79      const issue = await Issue.create({
 80        title: title.trim(),
 81        description: description.trim(),
 82        primary_category,
 83        subcategory,
 84        priority,
 85        campus_id: user.campus_id,
 86        student_id: user.user_id,
 87        department_id,
…
 95        }]
 96      });
 97  
 98      await Notification.create({
 99        recipient_id: user.user_id,
100        recipient_role: "student",
101        issue_id: issue._id,
102        message: "Your issue has been submitted successfully."
103      });
104  
105      res.status(201).json({
106        message: "Issue created successfully",
107        issue
108      });
```

##### SRC-04 Part 1 of 2

```javascript
 13  const STATUS_TRANSITIONS = {
 14    submitted:    ["under_review", "rejected"],
 15    under_review: ["in_progress", "rejected"],
 16    in_progress:  ["resolved", "rejected"],
 17    resolved:     ["closed", "in_progress"],
 18    closed:       [],
 19    rejected:     []
…
320      const allowedNext = STATUS_TRANSITIONS[oldStatus] || [];
321      if (!allowedNext.includes(new_status)) {
322        return res.status(400).json({
323          message: `Invalid status transition. Cannot move from '${oldStatus}' to '${new_status}'. Allowed next: [${allowedNext.join(", ") || "none — terminal state"}].`
324        });
325      }
```

##### SRC-04 Part 2 of 2

```javascript
 66  router.patch("/:issue_id/status",     protect, authorizeRoles("department_admin"), updateIssueStatus);
…
 73  router.patch("/:issue_id/reopen", protect, authorizeRoles("student"), reopenIssue);
```

##### SRC-05

```javascript
405      const issue = await Issue.findById(issue_id);
406      if (!issue) return res.status(404).json({ message: "Issue not found." });
…
415      if (["closed", "rejected"].includes(issue.status)) {
416        return res.status(400).json({
417          message: `Cannot assign an issue that is already '${issue.status}'.`
418        });
419      }
420  
421      if (issue.assigned_to_admin_id && issue.assigned_to_admin_id.toString() === String(user.user_id)) {
422        return res.status(400).json({
423          message: "This issue is already assigned to you."
424        });
425      }
…
429      if (issue.status === "submitted") {
430        issue.status = "under_review";
431        statusChanged = true;
432      }
433  
434      issue.assigned_to_admin_id = user.user_id;
…
446      await issue.save();
```

##### SRC-06

```javascript
 13  const STATUS_TRANSITIONS = {
 14    submitted:    ["under_review", "rejected"],
 15    under_review: ["in_progress", "rejected"],
 16    in_progress:  ["resolved", "rejected"],
 17    resolved:     ["closed", "in_progress"],
 18    closed:       [],
 19    rejected:     []
…
320      const allowedNext = STATUS_TRANSITIONS[oldStatus] || [];
321      if (!allowedNext.includes(new_status)) {
322        return res.status(400).json({
323          message: `Invalid status transition. Cannot move from '${oldStatus}' to '${new_status}'. Allowed next: [${allowedNext.join(", ") || "none — terminal state"}].`
324        });
325      }
…
350      if (new_status === "in_progress" && !issue.assigned_to_admin_id) {
351        return res.status(400).json({
352          message: "Issue must be assigned to an admin before being marked 'in_progress'."
353        });
354      }
```

##### SRC-07

```javascript
820      // Count past reopens from updates
821      const reopenCount = issue.updates.filter(u => u.message && u.message.toLowerCase().includes("reopened")).length;
822      if (reopenCount >= 3) {
823        return res.status(400).json({
824          message: "This issue has been reopened too many times. Please contact super admin."
825        });
826      }
827  
828      issue.status = "in_progress";
829      issue.updates.push({
830        updated_by: user.user_id,
831        updater_role: "student",
832        message: `Student reopened issue. Reason: ${reason.trim()}`,
```

##### SRC-15

```javascript
360      issue.status = new_status;
361  
362      issue.updates.push({
363        updated_by: user.user_id,
364        updater_role: user.role,
365        message: message ? message.trim() : `Status changed from ${oldStatus} to ${new_status}`,
366        old_status: oldStatus,
367        new_status
368      });
369  
370      await issue.save();
…
372      await Notification.create({
373        recipient_id: issue.student_id,
374        recipient_role: "student",
375        issue_id: issue._id,
…
383      res.json({
384        message: "Issue status updated successfully",
385        issue
386      });
387    } catch (error) {
388      console.error("Update status error:", error);
389      res.status(500).json({ message: error.message });
```

##### SRC-16

```javascript
 47      if (!title || !description || !primary_category || !subcategory || !priority || !department_id) {
 48        return res.status(400).json({ message: "All required fields must be provided." });
 49      }
 50  
 51      if (title.trim().length < 5 || title.trim().length > 150) {
 52        return res.status(400).json({ message: "Title must be between 5 and 150 characters." });
 53      }
 54      if (description.trim().length < 20) {
 55        return res.status(400).json({ message: "Description must be at least 20 characters for clarity." });
…
333      if (new_status === "resolved") {
334        if (!resolution_summary || resolution_summary.trim().length < 30) {
335          return res.status(400).json({
336            message: "Resolution summary is required and must be at least 30 characters."
337          });
338        }
339        issue.resolution_summary = resolution_summary.trim();
340      }
341  
342      if (new_status === "rejected") {
343        if (!message || message.trim().length < 20) {
344          return res.status(400).json({
345            message: "A clear rejection reason (min 20 characters) is required."
…
387    } catch (error) {
388      console.error("Update status error:", error);
389      res.status(500).json({ message: error.message });
```

##### SRC-17

```javascript
759      const auditSnapshot = {
760        title: issue.title,
761        student_id: issue.student_id,
762        department_id: issue.department_id,
763        campus_id: issue.campus_id,
764        final_status: issue.status,
765        deleted_by: user.user_id,
766        deleted_by_role: user.role,
767        delete_reason: delete_reason.trim(),
768        deleted_at: new Date()
769      };
…
771      await Issue.deleteOne({ _id: issue_id });
772      await Notification.deleteMany({ issue_id: issue._id });
773  
774      await Notification.create({
775        recipient_id: user.user_id,
776        recipient_role: "super_admin",
777        issue_id: null,
778        message: `Issue "${auditSnapshot.title}" (status: ${auditSnapshot.final_status}) was deleted. Reason: ${auditSnapshot.delete_reason}`
779      });
780  
781      res.json({
782        message: "Issue deleted successfully by super admin.",
783        audit: auditSnapshot
784      });
```

#### Source code defects and corrected versions

| Defect ID | Identified defect | Corrected version | Evidence ID / requirement |
| --- | --- | --- | --- |
| SC-03 | Repeated submissions can create multiple complaints; rate limiting is not deduplication. | Corrected behavior: a stable student-scoped operation key and immutable payload fingerprint are stored with a unique index. Atomic upsert returns the original record for same-key replay, refuses conflicting payloads and creates one notification only. | SRC-03<br>FR-I05 |
| SC-04 | Admin status action can reopen Resolved complaint without student reopen restrictions. | Corrected behavior: department-admin transition map permits Resolved → Closed only. Owner reopening uses reopenIssue() with owner, state, reason and count checks. | SRC-04<br>FR-L02, FR-L04 |
| SC-05 | A different administrator may replace existing assignee; concurrent requests are not atomically guarded. | Corrected behavior: assignIssueToAdmin() atomically matches the issue ID, campus, department, Submitted status and null assignee; sets assignee/Under Review and appends one history event. An unmatched competing request returns 409. | SRC-05<br>FR-L01, FR-L05 |
| SC-06 | Status can enter Under Review independently of self-assignment. | Corrected behavior: direct updateIssueStatus() rejects Submitted → Under Review; only assignIssueToAdmin() performs this transition. | SRC-06<br>FR-L01, FR-L02 |
| SC-07 | Free-text admin messages can be counted as student reopen events, causing inaccurate maximum. | Corrected behavior: reopen count equals history events where updater\_role=student, updated\_by=owner, old\_status=resolved and new\_status=in\_progress; 3 successful events block a fourth. | SRC-07<br>FR-L04, DR-03 |
| SC-15 | Failure after status save can return error despite committed status/history change. | Corrected behavior: status, successful audit and notification commit as one MongoDB transaction; on error they roll back together. Conditional scope/status/version matching rejects stale mutations with 409. The local test MongoDB uses replica-set mode. | SRC-15<br>FR-L07, DR-03 |
| SC-16 | Non-string inputs can raise internal error instead of controlled validation rejection. | Corrected behavior: title, description, outcome text and message are type-checked before trim(); invalid types return HTTP 400 and do not mutate data. | SRC-16<br>FR-I02, FR-L03 |
| SC-17 | Full deletion audit including structured actor/time/entity context is not durably recorded. | Corrected behavior: super-admin deletion archives a complete issue and feedback snapshot plus structured audit in IssueDeletionAudit, deletes active issue/feedback and related notifications and records deletion notification in one transaction. Any failure rolls back. | SRC-17<br>FR-L06, DR-03 |

#### Corrected code snippets

| Defect ID | Corrected JavaScript |
| --- | --- |
| SC-03<br>issues.model.js and issues.controller.js — add submission\_id and submission\_fingerprint fields and partial unique index before export. Client sends one UUID per deliberate operation in Idempotency-Key. The server stores an immutable fingerprint of the normalized payload. Replace createIssue creation/notification block after existing validation. Requires replica-set transaction and deployed unique index. | [SC-03](#sc-03) |
| SC-04<br>issues.controller.js — replace STATUS\_TRANSITIONS at lines 13–19. The department-admin map permits closing but not reopening. Student reopenIssue retains owner/reason/count checks. | [SC-04](#sc-04) |
| SC-05<br>issues.controller.js — assignIssueToAdmin(), replace assignment block at lines 405–446 after ID validation. A conditional update reserves one assignee. Use the returned issue for existing notification and response. | [SC-05](#sc-05) |
| SC-06<br>issues.controller.js — updateIssueStatus(), insert after oldStatus is read and before transition check. Self-assignment remains handled by assignIssueToAdmin. | [SC-06](#sc-06) |
| SC-07<br>issues.controller.js — reopenIssue(), replace free-text count at line 821 and original limit check. Count only successful owner reopening history events. | [SC-07](#sc-07) |
| SC-15<br>issues.controller.js — updateIssueStatus(), replace save and notification block after all existing validation. Transaction requires a replica set. Conditional status and version match protect against concurrent mutation; response uses updated. Existing validated resolution\_summary and message are reused. | [SC-15](#sc-15) |
| SC-16<br>issues.controller.js — insert type checks before existing trim() calls in createIssue and updateIssueStatus respectively. Keep current length, category and state validation. | [SC-16](#sc-16) |
| SC-17<br>issues.controller.js — superAdminDeleteIssue(), replace deletion and notification block. Add Feedback and IssueDeletionAudit model imports; the corrected audit schema in DB-06 is required. Archive issue and feedback together, then remove active records within the same transaction. Audit access is restricted to super admins; there is no automatic expiry. | [SC-17](#sc-17) |

##### SC-03

```javascript
// issues.model.js: add before model export
issueSchema.add({
  submission_id: { type: String, trim: true },
  submission_fingerprint: String
});
issueSchema.index({ student_id: 1, submission_id: 1 }, {
  unique: true,
  partialFilterExpression: { submission_id: { $type: "string" } }
});
// issues.controller.js: module scope
const crypto = require("crypto");
// createIssue(): after existing validation
const submission_id = req.get("Idempotency-Key");
if (!submission_id || !submission_id.trim()) {
  return res.status(400).json({ message: "Submission key required." });
}
const key = { student_id: user.user_id, submission_id: submission_id.trim() };
const fields = {
  title: title.trim(), description: description.trim(),
  primary_category, subcategory, priority,
  department_id: String(department_id),
  campus_id: String(user.campus_id), is_anonymous: !!is_anonymous
};
const submission_fingerprint = crypto.createHash("sha256")
  .update(JSON.stringify(fields)).digest("hex");
let issue, created = false;
try {
  await mongoose.connection.transaction(async session => {
    const result = await Issue.updateOne(key, {
      $setOnInsert: { ...key, ...fields, submission_fingerprint,
        status: "submitted", updates: [{
          updated_by: user.user_id, updater_role: user.role,
          message: "Issue submitted", new_status: "submitted"
        }] }
    }, { upsert: true, session, runValidators: true });
    issue = await Issue.findOne(key).session(session);
    created = result.upsertedCount === 1;
    if (created) await Notification.create([{
      recipient_id: user.user_id, recipient_role: "student",
      issue_id: issue._id, message: "Your issue has been submitted successfully."
    }], { session });
  });
} catch (error) {
  if (error.code !== 11000) throw error;
  issue = await Issue.findOne(key); created = false;
  if (!issue) throw error;
}
if (issue.submission_fingerprint !== submission_fingerprint) {
  return res.status(409).json({ message: "Submission key already used." });
}
return res.status(created ? 201 : 200).json({ issue });
```

##### SC-04

```javascript
const STATUS_TRANSITIONS = {
  submitted: ["under_review", "rejected"],
  under_review: ["in_progress", "rejected"],
  in_progress: ["resolved", "rejected"],
  resolved: ["closed"],
  closed: [],
  rejected: []
};
// Do not add "in_progress" to resolved in this admin map.
```

##### SC-05

```javascript
const issue = await Issue.findOneAndUpdate({
  _id: issue_id, campus_id: user.campus_id,
  department_id: user.department_id,
  status: "submitted", assigned_to_admin_id: null
}, {
  $set: { status: "under_review", assigned_to_admin_id: user.user_id },
  $push: { updates: {
    updated_by: user.user_id, updater_role: user.role,
    message: "Issue assigned to department admin",
    old_status: "submitted", new_status: "under_review"
  }}
}, { new: true, runValidators: true });
if (!issue) return res.status(409).json({
  message: "Issue is unavailable for self-assignment."
});
// Continue with the existing notification/response.
```

##### SC-06

```javascript
if (oldStatus === "submitted" && new_status === "under_review") {
  return res.status(400).json({
    message: "Use self-assignment to move issue to under review."
  });
}
```

##### SC-07

```javascript
const reopenCount = issue.updates.filter(u =>
  u.updater_role === "student" &&
  String(u.updated_by) === String(issue.student_id) &&
  u.old_status === "resolved" &&
  u.new_status === "in_progress"
).length;
if (reopenCount >= 3) {
  return res.status(400).json({
    message: "Maximum three successful reopens reached."
  });
}
```

##### SC-15

```javascript
const updated = await mongoose.connection.transaction(async session => {
  const set = { status: new_status };
  if (new_status === "resolved") {
    set.resolution_summary = resolution_summary.trim();
  }
  const changed = await Issue.findOneAndUpdate({
    _id: issue_id, campus_id: user.campus_id,
    department_id: user.department_id,
    status: oldStatus, __v: issue.__v
  }, { $set: set, $inc: { __v: 1 }, $push: { updates: {
    updated_by: user.user_id, updater_role: user.role,
    message: message ? message.trim() :
      "Status changed from " + oldStatus + " to " + new_status,
    old_status: oldStatus, new_status
  }}}, { session, new: true, runValidators: true });
  if (!changed) return null;
  await Notification.create([{
    recipient_id: changed.student_id, recipient_role: "student",
    issue_id: changed._id, message: "Issue status changed to " + new_status
  }], { session });
  return changed;
});
if (!updated) return res.status(409).json({
  message: "Issue changed concurrently. Refresh and retry."
});
return res.json({ message: "Issue status updated successfully", issue: updated });
```

##### SC-16

```javascript
// createIssue(): before title.trim()
if (typeof title !== "string" || typeof description !== "string") {
  return res.status(400).json({ message: "Title and description must be text." });
}

// updateIssueStatus(): before resolution_summary/message trim()
if ((resolution_summary != null && typeof resolution_summary !== "string") ||
    (message != null && typeof message !== "string")) {
  return res.status(400).json({ message: "Outcome text must be a string." });
}
// Existing required-text and minimum length checks follow.
```

##### SC-17

```javascript
// After existing state/reason checks and auditSnapshot creation.
// Add model imports and restrict access to archived identity data.
await mongoose.connection.transaction(async session => {
  const current = await Issue.findOne({
    _id: issue_id, status: issue.status, __v: issue.__v
  }).session(session);
  if (!current) throw new Error("Issue changed concurrently.");
  const feedback = await Feedback.find({ issue_id }).session(session).lean();
  await IssueDeletionAudit.create([{
    ...auditSnapshot, issue_id: current._id,
    issue_snapshot: current.toObject(), feedback_snapshot: feedback
  }], { session });
  await Feedback.deleteMany({ issue_id }, { session });
  await Notification.deleteMany({ issue_id }, { session });
  await Issue.deleteOne({ _id: current._id }, { session });
  await Notification.create([{
    recipient_id: user.user_id, recipient_role: "super_admin",
    issue_id: null, message: "Issue deleted; audit retained."
  }], { session });
});
// Keep existing successful response after commit.
```

### 4.3 Feedback

Feedback eligibility, review condition, escalation notification and review action.

#### Original source code evidence

| Evidence ID / function | Original file and lines | Original code (numbered excerpt) |
| --- | --- | --- |
| SRC-08<br>submitFeedback | backend/controllers/feedback.controller.js<br>Lines 74–81 | [SRC-08](#src-08) |
| SRC-09<br>submitFeedback | backend/controllers/feedback.controller.js<br>Lines 37–48 | [SRC-09](#src-09) |
| SRC-10 (1/2)<br>submitFeedback / getMyNotifications | backend/controllers/feedback.controller.js<br>Lines 119–125 | [SRC-10 Part 1 of 2](#src-10-part-1-of-2) |
| SRC-10 (2/2)<br>submitFeedback / getMyNotifications | backend/controllers/notification.controller.js<br>Lines 14, 25 | [SRC-10 Part 2 of 2](#src-10-part-2-of-2) |
| SRC-11<br>reviewFeedback | backend/controllers/feedback.controller.js<br>Lines 382–388 | [SRC-11](#src-11) |

##### SRC-08

```javascript
 74      // Feedback window
 75      const windowMs = FEEDBACK_WINDOW_DAYS * 24 * 60 * 60 * 1000;
 76      const issueAge = Date.now() - new Date(issue.updatedAt).getTime();
 77      if (issueAge > windowMs) {
 78        return res.status(400).json({
 79          message: `Feedback window has closed. You can only submit feedback within ${FEEDBACK_WINDOW_DAYS} days of resolution.`
 80        });
 81      }
```

##### SRC-09

```javascript
 37      if (comment && comment.length > 2000) {
 38        return res.status(400).json({ message: "Comment too long (max 2000 chars)." });
 39      }
 40  
 41      // flag_for_review requires a meaningful comment
 42      if (flag_for_review === true) {
 43        if (!comment || comment.trim().length < 30) {
 44          return res.status(400).json({
 45            message: "When flagging for super admin review, a comment of at least 30 characters is required explaining the issue."
 46          });
 47        }
 48      }
```

##### SRC-10 Part 1 of 2

```javascript
119      // If escalated, notify super admins
120      if (requires_super_admin_attention) {
121        await Notification.create({
122          recipient_id: user.user_id,
123          recipient_role: "super_admin",
124          issue_id: issue._id,
125          message: `⚠️ Negative feedback received on issue "${issue.title}". Rating: ${rating}/5. Needs super admin review.`
```

##### SRC-10 Part 2 of 2

```javascript
 14      const filters = { recipient_id: user.user_id };
…
 25        Notification.countDocuments({ recipient_id: user.user_id, is_read: false })
```

##### SRC-11

```javascript
382      const feedback = await Feedback.findById(feedback_id);
383      if (!feedback) return res.status(404).json({ message: "Feedback not found." });
384  
385      feedback.super_admin_reviewed = true;
386      feedback.super_admin_reviewed_by = user.user_id;
387      feedback.super_admin_notes = super_admin_notes.trim();
388      await feedback.save();
```

#### Source code defects and corrected versions

| Defect ID | Identified defect | Corrected version | Evidence ID / requirement |
| --- | --- | --- | --- |
| SC-08 | Any later update or closing can extend the 14-day window instead of measuring from resolution/rejection. | Corrected behavior: feedback window starts at the latest successful resolution/rejection history timestamp. The window ends 14 days later; unrelated edits and closing do not extend it. | SRC-08<br>FR-F01 |
| SC-09 | Extra comment rule not specified in original or corrected requirements; valid request may be refused. | Corrected behavior: comment is optional, text up to 2,000 characters. A true review flag does not impose a 30-character minimum; invalid types are rejected with HTTP 400. | SRC-09<br>FR-F02, FR-F03 |
| SC-10 | Escalation recipient is inconsistent with intended role; student may receive misrouted notification and super admin not receive it. | Corrected behavior: submitFeedback() identifies actual active super-admin accounts and creates a notification per recipient using that admin ID, never the student ID. | SRC-10<br>FR-F03, FR-N01 |
| SC-11 | Review path does not enforce escalated-feedback eligibility. | Corrected behavior: reviewFeedback() accepts only super admins and escalated feedback, then persists review details and sends anonymous notification. | SRC-11<br>Test Plan: feedback review |

#### Corrected code snippets

| Defect ID | Corrected JavaScript |
| --- | --- |
| SC-08<br>feedback.controller.js — submitFeedback(), replace window check at lines 74–81. The corrected requirement fixes the 14-day window to the latest successful handling event timestamp. | [SC-08](#sc-08) |
| SC-09<br>feedback.controller.js — submitFeedback(), replace lines 37–48. Corrected FR-F02 retains optional comment (maximum 2,000 characters) and Boolean review flag. | [SC-09](#sc-09) |
| SC-10<br>feedback.controller.js — submitFeedback(), replace notification block at lines 119–125. Add Admin import at module scope; notify actual active super admins. | [SC-10](#sc-10) |
| SC-11<br>feedback.controller.js — reviewFeedback(), insert after lookup and before save. Restrict to escalated feedback, retain 20-character notes validation, and record timestamp. | [SC-11](#sc-11) |

##### SC-08

```javascript
const handling = issue.updates.slice().reverse().find(u =>
  u.new_status === "resolved" || u.new_status === "rejected"
);
const handledAt = handling && new Date(handling.timestamp).getTime();
const windowMs = FEEDBACK_WINDOW_DAYS * 24 * 60 * 60 * 1000;
if (!Number.isFinite(handledAt) || Date.now() - handledAt > windowMs) {
  return res.status(400).json({
    message: "Feedback window is closed or handling date is missing."
  });
}
```

##### SC-09

```javascript
if (comment != null &&
    (typeof comment !== "string" || comment.length > 2000)) {
  return res.status(400).json({ message: "Invalid feedback comment." });
}
if (flag_for_review != null && typeof flag_for_review !== "boolean") {
  return res.status(400).json({ message: "Review flag must be Boolean." });
}
// Remove the 30-character condition for flag_for_review.
```

##### SC-10

```javascript
const Admin = require("../models/admins.model"); // module scope

if (requires_super_admin_attention) {
  const recipients = await Admin.find({
    role: "super_admin", status: "active"
  }).select("_id").lean();
  if (recipients.length) await Notification.insertMany(
    recipients.map(admin => ({
      recipient_id: admin._id, recipient_role: "super_admin",
      issue_id: issue._id,
      message: "Escalated feedback requires review."
    }))
  );
}
```

##### SC-11

```javascript
if (user.role !== "super_admin") {
  return res.status(403).json({ message: "Super admin access required." });
}
if (!feedback.requires_super_admin_attention) {
  return res.status(400).json({ message: "Feedback is not escalated." });
}
feedback.super_admin_reviewed = true;
feedback.super_admin_reviewed_by = user.user_id;
feedback.super_admin_notes = super_admin_notes.trim();
// Add reviewed_at: { type: Date, default: null } to feedbackSchema.
feedback.reviewed_at = new Date();
await feedback.save();
// Continue with existing anonymous notification and response.
```

### 4.4 Administrator management

Administrator creation and valid campus/department references.

#### Original source code evidence

| Evidence ID / function | Original file and lines | Original code (numbered excerpt) |
| --- | --- | --- |
| SRC-14<br>createAdmin | backend/controllers/admin\_management.controller.js<br>Lines 453–466, 477–485 | [SRC-14](#src-14) |

##### SRC-14

```javascript
453      if (!mongoose.Types.ObjectId.isValid(campus_id)) {
454        return res.status(400).json({ message: "Invalid campus_id." });
455      }
456  
457      // Department admin must have department_id
458      if (role === "department_admin" && !department_id) {
459        return res.status(400).json({ 
460          message: "Department is required for department admin." 
461        });
462      }
463  
464      if (department_id && !mongoose.Types.ObjectId.isValid(department_id)) {
465        return res.status(400).json({ message: "Invalid department_id." });
466      }
…
477      const admin = await Admin.create({
478        name: name.trim(),
479        email: email.toLowerCase().trim(),
480        password_hash,
481        role,
482        campus_id,
483        department_id: role === "department_admin" ? department_id : null,
484        status: "active"
485      });
```

#### Source code defects and corrected versions

| Defect ID | Identified defect | Corrected version | Evidence ID / requirement |
| --- | --- | --- | --- |
| SC-14 | Syntactically valid but nonexistent or cross-campus references can be stored. | Corrected behavior: createAdmin() verifies existing campus and, for department-admin role, an existing department in that campus before inserting the account. | SRC-14<br>Test Plan: admin creation, DR-01 |

#### Corrected code snippets

| Defect ID | Corrected JavaScript |
| --- | --- |
| SC-14<br>admin\_management.controller.js — createAdmin(), add Campus/Department imports at module scope and reference checks before Admin.create. Keep existing role and ID-format validation. | [SC-14](#sc-14) |

##### SC-14

```javascript
const Campus = require("../models/campuses.model"); // module scope
const Department = require("../models/departments.model"); // module scope

const campus = await Campus.findById(campus_id);
if (!campus) return res.status(400).json({ message: "Invalid campus." });
if (role === "department_admin") {
  const department = await Department.findOne({
    _id: department_id, campus_id: campus._id
  });
  if (!department) return res.status(400).json({
    message: "Department does not belong to selected campus."
  });
}
// Continue with existing email check and Admin.create.
```

## 5. Database schema review

The database review compares the logical design and the model declarations for the in-scope workflows. SCH-01–SCH-08 identify each original schema item. The findings cover data types, reference integrity, uniqueness, enum consistency and deletion/retention behavior. No live database query or index inspection was performed.

#### Original database design and schema evidence

| Schema ID / item | Original file and lines | Original schema / related excerpt |
| --- | --- | --- |
| SCH-01<br>Issue update history<br>An update stores an actor ObjectId with an Admin reference; updater\_role includes student. | backend/models/issues.model.js<br>Lines 5–15 | [SCH-01](#sch-01) |
| SCH-02<br>Student semester<br>Original model declares a numeric range. | backend/models/students.model.js<br>Lines 45–50 | [SCH-02](#sch-02) |
| SCH-03<br>Feedback rating<br>Original model declares a numeric range. | backend/models/feedback.model.js<br>Lines 26–31 | [SCH-03](#sch-03) |
| SCH-04<br>Admin campus and department<br>Original model declares required campus and optional department. | backend/models/admins.model.js<br>Lines 21–35 | [SCH-04](#sch-04) |
| SCH-05<br>Issue submission identity and indexes<br>The full schema at lines 33–99 and indexes at 101–109 were reviewed; selected excerpts show owner, history and indexes. | backend/models/issues.model.js<br>Lines 73–94, 101–109 | [SCH-05](#sch-05) |
| SCH-06 (1/2)<br>Feedback issue relationship and deletion<br>Original relationship and relevant deletion path. | backend/models/feedback.model.js<br>Lines 5–10 | [SCH-06 Part 1 of 2](#sch-06-part-1-of-2) |
| SCH-06 (2/2)<br>Feedback issue relationship and deletion<br> | backend/controllers/issues.controller.js<br>Lines 771–779 | [SCH-06 Part 2 of 2](#sch-06-part-2-of-2) |
| SCH-07 (1/2)<br>Department location uniqueness<br>Original logical design and schema declaration. | docs/database-design.md<br>Lines 45, 270 | [SCH-07 Part 1 of 2](#sch-07-part-1-of-2) |
| SCH-07 (2/2)<br>Department location uniqueness<br> | backend/models/departments.model.js<br>Lines 15–25, 39–40 | [SCH-07 Part 2 of 2](#sch-07-part-2-of-2) |
| SCH-08 (1/3)<br>Student and admin status/role enum<br>Original logical design and stored model enum declarations. | docs/database-design.md<br>Lines 64, 78–81 | [SCH-08 Part 1 of 3](#sch-08-part-1-of-3) |
| SCH-08 (2/3)<br>Student and admin status/role enum<br> | backend/models/students.model.js<br>Lines 60–64 | [SCH-08 Part 2 of 3](#sch-08-part-2-of-3) |
| SCH-08 (3/3)<br>Student and admin status/role enum<br> | backend/models/admins.model.js<br>Lines 21–25, 36–40 | [SCH-08 Part 3 of 3](#sch-08-part-3-of-3) |

##### SCH-01

```javascript
  5      timestamp: { type: Date, default: Date.now },
  6      updated_by: {
  7        type: mongoose.Schema.Types.ObjectId,
  8        ref: "Admin",
  9        required: true,
 10      },
 11      updater_role: {
 12        type: String,
 13        enum: ["student", "department_admin", "management", "super_admin"],
 14        required: true,
 15      },
```

##### SCH-02

```javascript
 45      semester: {
 46        type: Number,
 47        required: true,
 48        min: 1,
 49        max: 12,
 50      },
```

##### SCH-03

```javascript
 26      rating: {
 27        type: Number,
 28        required: true,
 29        min: 1,
 30        max: 5
 31      },
```

##### SCH-04

```javascript
 21      role: {
 22        type: String,
 23        required: true,
 24        enum: ["department_admin", "management", "super_admin"],
 25      },
 26      campus_id: {
 27        type: mongoose.Schema.Types.ObjectId,
 28        ref: "Campus",
 29        required: true,
 30      },                                            // ✅ FIXED: Added missing closing brace
 31      department_id: {
 32        type: mongoose.Schema.Types.ObjectId,
 33        ref: "Department",
 34        required: false,
 35      },
```

##### SCH-05

```javascript
 73      campus_id: {
 74        type: mongoose.Schema.Types.ObjectId,
 75        ref: "Campus",
 76        required: true,
 77      },
 78      student_id: {
 79        type: mongoose.Schema.Types.ObjectId,
 80        ref: "Student",
 81        required: true,
 82      },
 83      department_id: {
 84        type: mongoose.Schema.Types.ObjectId,
 85        ref: "Department",
 86        required: true,
 87      },                                            // ✅ FIXED: Added missing closing brace
 88      assigned_to_admin_id: {
 89        type: mongoose.Schema.Types.ObjectId,
 90        ref: "Admin",
 91        default: null,
 92      },
 93      attachments: [attachmentSchema],
 94      updates: [updateSchema],
…
101  // Enterprise indexes
102  issueSchema.index({ campus_id: 1 });
103  issueSchema.index({ department_id: 1, status: 1 });
104  issueSchema.index({ student_id: 1 });
105  issueSchema.index({ createdAt: -1 });
106  issueSchema.index({ campus_id: 1, primary_category: 1 });
107  issueSchema.index({ primary_category: 1, subcategory: 1 });
108  // ✅ NEW: text index for fast searching (replaces slow regex)
109  issueSchema.index({ title: "text", description: "text" });
```

##### SCH-06 Part 1 of 2

```javascript
  5      issue_id: {
  6        type: mongoose.Schema.Types.ObjectId,
  7        ref: "Issue",
  8        required: true,
  9        unique: true
 10      },
```

##### SCH-06 Part 2 of 2

```javascript
771      await Issue.deleteOne({ _id: issue_id });
772      await Notification.deleteMany({ issue_id: issue._id });
773  
774      await Notification.create({
775        recipient_id: user.user_id,
776        recipient_role: "super_admin",
777        issue_id: null,
778        message: `Issue "${auditSnapshot.title}" (status: ${auditSnapshot.final_status}) was deleted. Reason: ${auditSnapshot.delete_reason}`
779      });
```

##### SCH-07 Part 1 of 2

```text
 45  - `office_location` — Unique location
…
270  - `{ office_location: 1 }` unique
```

##### SCH-07 Part 2 of 2

```javascript
 15      email: {
 16        type: String,
 17        required: true,
 18        unique: true,
 19        lowercase: true,
 20        trim: true,
 21      },
 22      office_location: {
 23        type: String,
 24        required: true,
 25      },
…
 39  // Index for department-based queries
 40  departmentSchema.index({ campus_id: 1 });
```

##### SCH-08 Part 1 of 3

```text
 64  - `status` — Enum: pending, active, rejected
…
 78  - `role` — Enum: dept_admin, management, super_admin
 79  - `campus_id` — Reference to campus
 80  - `department_id` — Nullable, only required for dept_admin
 81  - `status` — Enum: active, suspended
```

##### SCH-08 Part 2 of 3

```javascript
 60      status: {
 61        type: String,
 62        enum: ["pending", "active", "suspended"],
 63        default: "pending",
 64      },
```

##### SCH-08 Part 3 of 3

```javascript
 21      role: {
 22        type: String,
 23        required: true,
 24        enum: ["department_admin", "management", "super_admin"],
 25      },
…
 36      status: {
 37        type: String,
 38        enum: ["active", "inactive"],
 39        default: "active",
 40      },
```

#### Database schema defects and corrected versions

| Defect ID | Identified defect | Corrected version | Schema ID / requirement |
| --- | --- | --- | --- |
| DB-01 | Actor reference target does not match student history events; typed population may resolve wrong collection. | Corrected updateSchema field: updated\_by: { type: mongoose.Schema.Types.ObjectId, required: true, ref: function () { return this.updater\_role === "student" ? "Student" : "Admin"; } }. updater\_role retains enum \["student","department\_admin","management","super\_admin"\]. The actor is checked against the corresponding collection at write time. | SCH-01<br>DR-03, FR-L04 |
| DB-02 | Fractional semester not excluded by declared schema/controller validation. | Corrected Student.semester: { type: Number, required: true, min: 1, max: 12, validate: Number.isInteger }. Registration rejects non-integer input before Student.create; valid semesters are integers 1–12 only. | SCH-02<br>FR-A08, DR-04 |
| DB-03 | Schema alone does not enforce integer rating; API currently does. | Corrected Feedback.rating: { type: Number, required: true, min: 1, max: 5, validate: Number.isInteger }. API and schema both reject fractional and out-of-range ratings. | SCH-03<br>FR-F02, DR-04 |
| DB-04 | Schema lacks role-dependent department requirement and cross-campus reference constraint. | Corrected Admin.department\_id: { type: mongoose.Schema.Types.ObjectId, ref: "Department", required: function () { return this.role === "department\_admin"; }, default: null }. campus\_id remains required with ref "Campus". The write controller verifies campus existence and department.campus\_id = campus\_id for department admins. Management has null department\_id. | SCH-04<br>Test Plan: admin creation, DR-01 |
| DB-05 | No persisted identity to distinguish a retry from a separate operation. | Corrected Issue fields: submission\_id: { type: String, trim: true }; submission\_fingerprint: { type: String }. Unique partial compound index on { student\_id: 1, submission\_id: 1 } for string submission\_id. New submissions require both values at API boundary; legacy records without keys remain valid. The immutable fingerprint is SHA-256 of the normalized original submission payload; retry matches the original fingerprint, not editable fields. | SCH-05<br>FR-I05 |
| DB-06 | Deleted issue may leave feedback referencing nonexistent parent; no documented archive policy. | Corrected deletion schema: IssueDeletionAudit contains required unique issue\_id (ObjectId, stored identifier, not live ref), issue\_snapshot (Mixed), feedback\_snapshot (\[Mixed\]), campus\_id and department\_id (ObjectId), deleted\_by (Admin ObjectId), deleted\_by\_role (super\_admin), final\_status (resolved/closed), delete\_reason (String, trimmed, minimum 20), deleted\_at (Date, default now). No TTL. Audit is restricted to super admins. In one transaction archive snapshots, delete Feedback records with issue\_id, delete related notifications and delete Issue. Failed transaction leaves original records intact. | SCH-06<br>DR-01, FR-L06 |
| DB-07 | Design/schema constraint mismatch; unique email is declared but office location uniqueness is not. | Corrected Department.office\_location: { type: String, required: true, trim: true, unique: true }. A unique index on office\_location enforces the globally unique location declared in database design. Existing duplicates must be reconciled before index deployment; email remains independently unique. | SCH-07<br>DR-04; design DB §3.2 |
| DB-08 | Logical schema and actual stored enum values disagree. | Corrected canonical schema and logical design: Student.status enum \["pending","active","suspended"\], default "pending"; Admin.role enum \["department\_admin","management","super\_admin"\]; Admin.status enum \["active","inactive"\], default "active". Rejected student registration is stored as suspended; suspended admin is stored as inactive. The logical model, API mappings and fixtures use these exact persisted values. | SCH-08<br>DR-04; design DB §3.3–3.4 |

## 6. Review summary

| Work product | Defect IDs | Findings |
| --- | --- | --- |
| Requirements | SR-01–SR-14 | 14 |
| Design | DE-01–DE-08 | 8 |
| Source code | SC-01–SC-18 | 18 |
| Database schema | DB-01–DB-08 | 8 |
| Total |  | 48 |

The report contains 48 static review records, including related discrepancies and missing-specification gaps. Each correction now states the actual target specification, design, source logic or schema. The source snippets are not integrated or runtime-verified. The original work products and application remain unchanged as the test baseline.
