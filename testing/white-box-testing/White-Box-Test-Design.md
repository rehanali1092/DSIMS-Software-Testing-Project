# DSIMS White-Box Test Design

**Status:** Design only; no structural case has been executed and no coverage has been measured.  
**SUT baseline:** `5a7bed38b15f005bcc971c1848d5f8ddbd7f8448` (the revision named by the approved [Test Plan](../Test-Plan.md#white-box-module-selection)). The working copy must be checked and its actual revision recorded before execution.  
**Selected functions:** `updateIssueStatus()` and `submitFeedback()`. This is the pair fixed in the approved Test Plan; the application is not changed for this design.

## 1. Selection and test oracle

| Function and source | Why selected | Approved behavior and principal references |
| --- | --- | --- |
| `updateIssueStatus()` in [`backend/controllers/issues.controller.js`](../../backend/controllers/issues.controller.js), lines 286–391 | Controls scoped complaint-state changes, history, and student notification. Its guards combine status, ownership scope, assignment, and reason lengths. | FR-L01, FR-L02, FR-L04, FR-L07; the [Test Plan](../Test-Plan.md#expected-business-rules-for-selected-features) and [static findings](../static-testing/Static-Testing-Report.md). An admin must not perform the owner-only Resolved → In Progress reopen; initial Submitted → Under Review requires atomic self-assignment. |
| `submitFeedback()` in [`backend/controllers/feedback.controller.js`](../../backend/controllers/feedback.controller.js), lines 11–150 | Controls owner eligibility, one feedback per issue, a 14-day window, and escalation to super admins. Its compound predicates allow condition coverage. | FR-F01–F05, DR-04, [FR-F01 clarification](../black-box-testing/Requirement-Clarifications.md), and static findings SC-08/SC-09. Optional comment is at most 2,000 characters; the cutoff is 336 hours after the latest successful resolution/rejection event, inclusive. |

The graphs below describe **current source flow**. Expected outcomes in a future run come from the approved requirements. A mismatch between the two is a *test hypothesis*, not a confirmed runtime defect. The existing mock vectors are in [`update-issue-status.json`](../fixtures/white-box-fixtures/update-issue-status.json) and [`submit-feedback.json`](../fixtures/white-box-fixtures/submit-feedback.json). They use synthetic mock ObjectIds, not a loaded MongoDB record. Each vector's `defaults` plus its `overrides` and `omit` entries define the complete request and mocked state; the vector IDs below refer to those exact definitions. No live or production service is involved.

## 2. How to read the control-flow analysis

A **control-flow graph (CFG)** shows the routes a function can take from entry to exit. A **node** is one step in that graph: it can represent a condition, a group of consecutive actions, the start, or the exit. An **edge** is an arrow from one node to the next. The arrows show which step runs next; they do not show elapsed time.

| Label or term | Meaning in this document |
| --- | --- |
| `S` and `X` | Start and exit of a function. A rejected request returns through `X`; a successful request also reaches `X` after its response. |
| `U1`–`U14` | Numbered conditions in `updateIssueStatus()`. For example, `U1` checks whether `new_status` is missing. |
| `F1`–`F13` | Numbered conditions in `submitFeedback()`. For example, `F1` checks the issue ID. |
| `T` and `F` on an arrow | The condition evaluated **true** or **false**. If `U1` is true, the function returns an error; if false, it continues to `U2`. |
| `A` | The successful status-update actions: change issue fields, append history, save, notify, and respond. |
| `ET`, `EF`, and `R` | In feedback: send the extra escalation notification (`ET`), skip it (`EF`), then send the response (`R`). |
| Predicate or decision node | A node containing a condition with two outgoing routes. A diamond in the diagrams represents one such node. |
| Independent path | A complete route from `S` to `X` that introduces at least one graph edge absent from the previously selected paths. |
| Infeasible path | A route drawn in the source-level graph that no valid input can actually follow because an earlier condition prevents it. |

The table of numbered conditions maps each diamond to its source line. Each CFG is followed by an edge list and a square **connection matrix**. In that matrix, a row is the starting node and a column is the destination node: `1` means an arrow exists, and a blank cell means no arrow exists. `Outgoing 1s` counts arrows leaving a node. For example, `U1` has one arrow to `X` for true and one to `U2` for false, so its row has two `1`s.

**Cyclomatic complexity**, written `V(G)`, counts the graph's linearly independent paths. `E` is the number of edges, `N` the number of nodes, and `P` the number of two-way decision nodes. This document checks `V(G)` as `E − N + 2`, `P + 1`, and `1 +` the sum of `(outgoing 1s − 1)` for nonempty matrix rows. For a path such as `S-U1F-U2T-X`, begin at `S`, take U1's false edge, then U2's true edge and exit. A `return` joins the common exit node. Consecutive successful actions are grouped into one action node to keep the graph readable.

The graphs describe **normal flow through the `try` block**. Exception and `catch` routes are listed separately. An instrumentation tool may count additional branches in `||`, `&&`, and conditional expressions. Graph calculations describe the code's structure; they are not achieved test coverage.

## 3. `updateIssueStatus()`

This function is selected because it controls scoped complaint status changes, history, and student notification. Its decisions combine status, campus and department scope, assignment, and reason lengths. The approved oracle is FR-L01, FR-L02, FR-L04 and FR-L07 in the [Test Plan](../Test-Plan.md#expected-business-rules-for-selected-features) and [static findings](../static-testing/Static-Testing-Report.md).

### 3.1 Source code analyzed

The following constants and complete handler are copied from [`backend/controllers/issues.controller.js`](../../backend/controllers/issues.controller.js), lines 8–20 and 286–391. The controller imports `mongoose`, `Issue`, and `Notification` elsewhere in that file.

The number before `|` is the original source-file line number; it is not part of the JavaScript. Lines 21–285 contain other code and are intentionally omitted here.

**Lines 8–20: status constants**

```text
  8 | const ALLOWED_STATUSES = [
  9 |   "submitted", "under_review", "in_progress",
 10 |   "resolved", "closed", "rejected"
 11 | ];
 12 | 
 13 | const STATUS_TRANSITIONS = {
 14 |   submitted:    ["under_review", "rejected"],
 15 |   under_review: ["in_progress", "rejected"],
 16 |   in_progress:  ["resolved", "rejected"],
 17 |   resolved:     ["closed", "in_progress"],
 18 |   closed:       [],
 19 |   rejected:     []
 20 | };
```

**Lines 286–391: `updateIssueStatus()`**

```text
286 | const updateIssueStatus = async (req, res) => {
287 |   try {
288 |     const { issue_id } = req.params;
289 |     const { new_status, message, resolution_summary } = req.body;
290 |     const user = req.user;
291 | 
292 |     if (!new_status) {
293 |       return res.status(400).json({ message: "new_status is required." });
294 |     }
295 | 
296 |     if (!ALLOWED_STATUSES.includes(new_status)) {
297 |       return res.status(400).json({ message: "Invalid status value." });
298 |     }
299 | 
300 |     if (!mongoose.Types.ObjectId.isValid(issue_id)) {
301 |       return res.status(400).json({ message: "Invalid issue id." });
302 |     }
303 | 
304 |     const issue = await Issue.findById(issue_id);
305 |     if (!issue) return res.status(404).json({ message: "Issue not found." });
306 | 
307 |     if (
308 |       issue.campus_id.toString() !== String(user.campus_id) ||
309 |       issue.department_id.toString() !== String(user.department_id)
310 |     ) {
311 |       return res.status(403).json({ message: "Unauthorized access to this issue." });
312 |     }
313 | 
314 |     const oldStatus = issue.status;
315 | 
316 |     if (oldStatus === new_status) {
317 |       return res.status(400).json({ message: "Status is already set to this value." });
318 |     }
319 | 
320 |     const allowedNext = STATUS_TRANSITIONS[oldStatus] || [];
321 |     if (!allowedNext.includes(new_status)) {
322 |       return res.status(400).json({
323 |         message: `Invalid status transition. Cannot move from '${oldStatus}' to '${new_status}'. Allowed next: [${allowedNext.join(", ") || "none — terminal state"}].`
324 |       });
325 |     }
326 | 
327 |     if (["closed", "rejected"].includes(oldStatus)) {
328 |       return res.status(400).json({
329 |         message: `This issue is already in a terminal state ('${oldStatus}') and cannot be changed.`
330 |       });
331 |     }
332 | 
333 |     if (new_status === "resolved") {
334 |       if (!resolution_summary || resolution_summary.trim().length < 30) {
335 |         return res.status(400).json({
336 |           message: "Resolution summary is required and must be at least 30 characters."
337 |         });
338 |       }
339 |       issue.resolution_summary = resolution_summary.trim();
340 |     }
341 | 
342 |     if (new_status === "rejected") {
343 |       if (!message || message.trim().length < 20) {
344 |         return res.status(400).json({
345 |           message: "A clear rejection reason (min 20 characters) is required."
346 |         });
347 |       }
348 |     }
349 | 
350 |     if (new_status === "in_progress" && !issue.assigned_to_admin_id) {
351 |       return res.status(400).json({
352 |         message: "Issue must be assigned to an admin before being marked 'in_progress'."
353 |       });
354 |     }
355 | 
356 |     if (message && message.length > 1000) {
357 |       return res.status(400).json({ message: "Status update message cannot exceed 1000 characters." });
358 |     }
359 | 
360 |     issue.status = new_status;
361 | 
362 |     issue.updates.push({
363 |       updated_by: user.user_id,
364 |       updater_role: user.role,
365 |       message: message ? message.trim() : `Status changed from ${oldStatus} to ${new_status}`,
366 |       old_status: oldStatus,
367 |       new_status
368 |     });
369 | 
370 |     await issue.save();
371 | 
372 |     await Notification.create({
373 |       recipient_id: issue.student_id,
374 |       recipient_role: "student",
375 |       issue_id: issue._id,
376 |       message: new_status === "resolved"
377 |         ? `Your issue has been marked as resolved by the admin. Please review the resolution.`
378 |         : new_status === "rejected"
379 |           ? `Your issue has been rejected. Reason: ${message.trim()}`
380 |           : `Your issue status changed to ${new_status}.`
381 |     });
382 | 
383 |     res.json({
384 |       message: "Issue status updated successfully",
385 |       issue
386 |     });
387 |   } catch (error) {
388 |     console.error("Update status error:", error);
389 |     res.status(500).json({ message: error.message });
390 |   }
391 | };
```

### 3.2 Decision nodes and control-flow graph

| Node | Source line | True condition |
| --- | ---: | --- |
| U1 | 292 | `new_status` absent/falsy |
| U2 | 296 | status outside allowed enum |
| U3 | 300 | malformed issue ObjectId |
| U4 | 305 | issue lookup returned none |
| U5 | 307–309 | campus **or** department differs from actor |
| U6 | 316 | new status equals old status |
| U7 | 321 | transition absent from `STATUS_TRANSITIONS` |
| U8 | 327 | old status is Closed or Rejected |
| U9 | 333 | destination is Resolved |
| U10 | 334 | resolution summary missing or under 30 trimmed characters |
| U11 | 342 | destination is Rejected |
| U12 | 343 | rejection reason missing or under 20 trimmed characters |
| U13 | 350 | destination is In Progress **and** assignee missing |
| U14 | 356 | supplied message exceeds 1,000 characters |

Control-flow graph (`S` = entry; `A` = mutation, notification, success response; `X` = exit). Diamonds are decision nodes. The node table above supplies the actual predicate at each diamond.

```mermaid
flowchart TD
  S((S)) --> U1{U1}
  U1 -- T --> X((X))
  U1 -- F --> U2{U2}
  U2 -- T --> X
  U2 -- F --> U3{U3}
  U3 -- T --> X
  U3 -- F --> U4{U4}
  U4 -- T --> X
  U4 -- F --> U5{U5}
  U5 -- T --> X
  U5 -- F --> U6{U6}
  U6 -- T --> X
  U6 -- F --> U7{U7}
  U7 -- T --> X
  U7 -- F --> U8{U8}
  U8 -- T --> X
  U8 -- F --> U9{U9}
  U9 -- T --> U10{U10}
  U9 -- F --> U11{U11}
  U10 -- T --> X
  U10 -- F --> U11
  U11 -- T --> U12{U12}
  U11 -- F --> U13{U13}
  U12 -- T --> X
  U12 -- F --> U13
  U13 -- T --> X
  U13 -- F --> U14{U14}
  U14 -- T --> X
  U14 -- F --> A[A]
  A --> X
```

Connection matrix, with `1` in each named destination cell:

| Matrix row | T → column | F → column | Outgoing 1s | Count − 1 |
| --- | --- | --- | ---: | ---: |
| S | U1 | — | 1 | 0 |
| U1 | X | U2 | 2 | 1 |
| U2 | X | U3 | 2 | 1 |
| U3 | X | U4 | 2 | 1 |
| U4 | X | U5 | 2 | 1 |
| U5 | X | U6 | 2 | 1 |
| U6 | X | U7 | 2 | 1 |
| U7 | X | U8 | 2 | 1 |
| U8 | X | U9 | 2 | 1 |
| U9 | U10 | U11 | 2 | 1 |
| U10 | X | U11 | 2 | 1 |
| U11 | U12 | U13 | 2 | 1 |
| U12 | X | U13 | 2 | 1 |
| U13 | X | U14 | 2 | 1 |
| U14 | X | A | 2 | 1 |
| A | X | — | 1 | 0 |
| X | — | — | 0 | — |

Full **17 × 17 connection matrix** (blank = 0; `1` = directed link). The last two columns count outgoing links and their contribution to complexity; they are outside the square matrix.

| Node | S | U1 | U2 | U3 | U4 | U5 | U6 | U7 | U8 | U9 | U10 | U11 | U12 | U13 | U14 | A | X | 1s | Count − 1 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | ---: | ---: |
| S |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 0 |
| U1 |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| U2 |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| U3 |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| U4 |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| U5 |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| U6 |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| U7 |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  | 1 | 2 | 1 |
| U8 |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  | 1 | 2 | 1 |
| U9 |  |  |  |  |  |  |  |  |  |  | 1 | 1 |  |  |  |  |  | 2 | 1 |
| U10 |  |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  | 1 | 2 | 1 |
| U11 |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 1 |  |  |  | 2 | 1 |
| U12 |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  |  | 1 | 2 | 1 |
| U13 |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 1 | 2 | 1 |
| U14 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 1 | 2 | 1 |
| A |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 1 | 0 |
| X |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | — |

Matrix check: `Σ(count − 1) + 1 = 14 + 1 = 15`.

This graph has **14 decision nodes, 17 nodes, and 30 edges**. Thus `V(G) = E − N + 2 = 30 − 17 + 2 = 15`; independently, `V(G) = P + 1 = 14 + 1 = 15`; the connection-matrix method gives `Σ(count − 1) + 1 = 14 + 1 = 15`. This is a structural count, not a measured coverage result.

The following complete paths form the theoretical basis. `F` and `T` mark the outgoing false and true edges. UI-P09 is infeasible under the current transition map.

Complete paths from start to exit are listed below. The `T` or `F` after each decision label records which outgoing arrow the route follows:

```text
UI-P01 S-U1F-U2F-U3F-U4F-U5F-U6F-U7F-U8F-U9F-U11F-U13F-U14F-A-X
UI-P02 S-U1T-X
UI-P03 S-U1F-U2T-X
UI-P04 S-U1F-U2F-U3T-X
UI-P05 S-U1F-U2F-U3F-U4T-X
UI-P06 S-U1F-U2F-U3F-U4F-U5T-X
UI-P07 S-U1F-U2F-U3F-U4F-U5F-U6T-X
UI-P08 S-U1F-U2F-U3F-U4F-U5F-U6F-U7T-X
UI-P09 S-U1F-U2F-U3F-U4F-U5F-U6F-U7F-U8T-X  [infeasible]
UI-P10 S-U1F-U2F-U3F-U4F-U5F-U6F-U7F-U8F-U9T-U10T-X
UI-P11 S-U1F-U2F-U3F-U4F-U5F-U6F-U7F-U8F-U9T-U10F-U11F-U13F-U14F-A-X
UI-P12 S-U1F-U2F-U3F-U4F-U5F-U6F-U7F-U8F-U9F-U11T-U12T-X
UI-P13 S-U1F-U2F-U3F-U4F-U5F-U6F-U7F-U8F-U9F-U11T-U12F-U13F-U14F-A-X
UI-P14 S-U1F-U2F-U3F-U4F-U5F-U6F-U7F-U8F-U9F-U11F-U13T-X
UI-P15 S-U1F-U2F-U3F-U4F-U5F-U6F-U7F-U8F-U9F-U11F-U13F-U14T-X
```

**Inputs for each path.** Each request input has its own column, followed by the expected result. For all rows, the synthetic actor is `user_id=a5d501040000000000000001`, `role=department_admin`; the mock issue has `campus_id=a5d501010000000000000001`, `department_id=a5d501020000000000000001`, `student_id=a5d501030000000000000001`, and `updates=[]`, except when the lookup is `null`. `Issue.save` and `Notification.create` resolve unless an exception vector is selected. `omitted` means the request property is absent, not an empty string.

| Path / vector | `issue_id` | `new_status` | `message` | `resolution_summary` | Mock old `status` | Mock `assigned_to_admin_id` | Actor `campus_id` | Actor `department_id` | Mock issue lookup | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UI-P01 / WI-01 | `a5d501060000000000000001` | `closed` | omitted | omitted | `resolved` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 200; Closed status, one history entry and student notification. |
| UI-P02 / WI-02 | `a5d501060000000000000001` | omitted | omitted | omitted | `resolved` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 400; no save or notification. |
| UI-P03 / WI-03 | `a5d501060000000000000001` | `unknown` | omitted | omitted | `resolved` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 400; invalid enum, no mutation. |
| UI-P04 / WI-04 | `invalid` | `closed` | omitted | omitted | `resolved` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 400; malformed ObjectId, no lookup. |
| UI-P05 / WI-05 | `a5d501060000000000000001` | `closed` | omitted | omitted | — | — | `a5d501010000000000000001` | `a5d501020000000000000001` | `null` | 404; issue absent, no mutation. |
| UI-P06 / WI-06A | `a5d501060000000000000001` | `closed` | omitted | omitted | `resolved` | `a5d501040000000000000001` | `a5d501010000000000000002` | `a5d501020000000000000001` | found | 403; foreign campus, no mutation. |
| UI-P07 / WI-07 | `a5d501060000000000000001` | `resolved` | omitted | omitted | `resolved` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 400; repeated state, no mutation. |
| UI-P08 / WI-08 | `a5d501060000000000000001` | `submitted` | omitted | omitted | `resolved` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 400; forbidden transition, no mutation. |
| UI-P09 attempted / WI-09 | `a5d501060000000000000001` | `in_progress` | omitted | omitted | `closed` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 400 at U7; U8 true remains infeasible. |
| UI-P10 / WI-10A | `a5d501060000000000000001` | `resolved` | omitted | omitted | `in_progress` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 400; summary missing, no mutation. |
| UI-P11 / WI-11 | `a5d501060000000000000001` | `resolved` | omitted | `"x".repeat(30)` | `in_progress` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 200; Resolved with stored summary, history and notification. |
| UI-P12 / WI-12A | `a5d501060000000000000001` | `rejected` | omitted | omitted | `under_review` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 400; rejection reason missing. |
| UI-P13 / WI-13 | `a5d501060000000000000001` | `rejected` | `"x".repeat(20)` | omitted | `under_review` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 200; Rejected with history and student notification. |
| UI-P14 / WI-14A | `a5d501060000000000000001` | `in_progress` | omitted | omitted | `under_review` | `null` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 400; assignment required. |
| UI-P15 / WI-15 | `a5d501060000000000000001` | `closed` | `"x".repeat(1001)` | omitted | `resolved` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | found | 400; message over 1,000 characters. |

**Infeasible UI-P09:** `STATUS_TRANSITIONS.closed` and `.rejected` are both empty. U7 therefore returns for every requested transition from either terminal state before U8 is evaluated. WI-09 checks that earlier rejection; it does **not** execute UI-P09. The U8 true edge is structurally present but unreachable without changing code or the transition map; it must be reported as an infeasible branch, never as covered. The map also permits Resolved → In Progress in this admin handler; the approved oracle reserves that action for the owner through the reopen workflow. That difference needs a separate expected-denial case at execution, not a rewritten oracle.

**Mock setup:** the `updateIssueStatus` default lookup now includes `_id=a5d501060000000000000001`, matching the mock request ID used by the notification call. This is a mocked ObjectId; it is not a loaded core-profile complaint.

### 3.3 Additional conditions, exceptions, and business-rule checks

| Predicate / risk | Planned vectors and observation |
| --- | --- |
| U5 campus `\|\|` department | WI-06A and WI-06B isolate each mismatch; WI-01 supplies both matches; WI-16 makes both mismatched. Assert 403 and no save. |
| U10 summary missing `\|\|` short | WI-10A, WI-10B, WI-11 cover missing, 29, 30 trimmed characters. |
| U12 reason missing `\|\|` short | WI-12A, WI-12B, WI-13 cover missing, 19, 20 trimmed characters. |
| U13 destination `&&` unassigned | WI-14A and WI-14B cover unassigned/assigned In Progress; WI-01 covers a different destination. |
| U14 message present `&&` overlength | WI-01 omits it; WI-13 supplies 20; WI-17 supplies exactly 1,000; WI-15 supplies 1,001. |
| Exception routes | WI-X1/X2/X3 plan lookup, save, and notification failures. The handler catches each and sends 500. A mock call check cannot prove database atomicity; assess FR-L07 with separate integration evidence. |
| Business-rule checks | WI-18 checks admin Resolved → In Progress expected denial; WI-19 checks Submitted → Under Review without self-assignment expected denial. Link to SC-04 and the approved actor/assignment rules. Source predicts success; neither case has a verdict. |

The added vectors use the same default actor and mock issue values stated in Section 3.2. Only the listed fields change. Their outcomes are approved-oracle expectations except WI-17's source boundary. They have not been executed.

| Case / vector | `issue_id` | `new_status` | `message` | Mock old `status` | Mock assignee | Actor `campus_id` | Actor `department_id` | Expected Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WB-U-C04 / WI-16 | `a5d501060000000000000001` | `closed` | omitted | `resolved` | `a5d501040000000000000001` | `a5d501010000000000000002` | `a5d501020000000000000002` | 403; both scopes mismatch, no mutation. |
| WB-U-B01 / WI-17 | `a5d501060000000000000001` | `closed` | `"x".repeat(1000)` | `resolved` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | Source boundary: 200; exactly 1,000 characters is allowed by this handler. |
| WB-U-B02 / WI-18 | `a5d501060000000000000001` | `in_progress` | omitted | `resolved` | `a5d501040000000000000001` | `a5d501010000000000000001` | `a5d501020000000000000001` | Approved FR-L02/FR-L04: deny admin reopen and preserve issue/history; current source predicts success. |
| WB-U-B03 / WI-19 | `a5d501060000000000000001` | `under_review` | omitted | `submitted` | `null` | `a5d501010000000000000001` | `a5d501020000000000000001` | Approved FR-L01/FR-L02: deny direct unassigned transition and preserve issue/history; current source predicts success. |

`T` and `F` mean an individual condition evaluates true or false. `—` means JavaScript stops evaluating the expression before reaching that condition. These are **planned** outcomes derived from the source, not recorded execution. The expected result remains the last column.

### 3.4 Scope decision U5 (`campus mismatch || department mismatch`)

The mock issue campus is `a5d501010000000000000001`, its department is `a5d501020000000000000001`, its old status is `resolved`, and the request is `new_status=closed`. `C1` is campus mismatch, `C2` is department mismatch, and `D` is U5. The campus and department inputs occupy separate columns.

| Case / vector | Actor `campus_id` | Actor `department_id` | C1 | C2 | D | Expected Result |
| --- | --- | --- | :---: | :---: | :---: | --- |
| WB-U-C01 / WI-01 | `a5d501010000000000000001` | `a5d501020000000000000001` | F | F | F | 200; scoped close succeeds. |
| WB-U-C02 / WI-06A | `a5d501010000000000000002` | `a5d501020000000000000001` | T | — | T | 403; no mutation. |
| WB-U-C03 / WI-06B | `a5d501010000000000000001` | `a5d501020000000000000002` | F | T | T | 403; no mutation. |
| WB-U-C04 / WI-16 | `a5d501010000000000000002` | `a5d501020000000000000002` | T | — | T | 403; no mutation. |

### 3.5 Statement and branch coverage record

| Run ID / revision | Statements covered / total | Statement coverage | Instrumented branches covered / total | Branch coverage | Decision coverage and evidence |
| --- | --- | --- | --- | --- | --- |
| Pending | Pending | Unmeasured | Pending | Unmeasured | Pending; U8 true is infeasible under the current transition map. |

## 4. `submitFeedback()`

This function is selected because it controls owner eligibility, one feedback per issue, the 14-day window, and escalation. The approved oracle is FR-F01–F05, DR-04, the [FR-F01 clarification](../black-box-testing/Requirement-Clarifications.md), and static findings SC-08/SC-09.

### 4.1 Source code analyzed

The following constant and complete handler are copied from [`backend/controllers/feedback.controller.js`](../../backend/controllers/feedback.controller.js), lines 6 and 11–150. The controller imports `mongoose`, `Feedback`, `Issue`, and `Notification` elsewhere in that file.

The number before `|` is the original source-file line number; it is not part of the JavaScript. Lines 7–10 contain the section heading and are intentionally omitted here.

**Line 6: feedback-window constant**

```text
  6 | const FEEDBACK_WINDOW_DAYS = 14;
```

**Lines 11–150: `submitFeedback()`**

```text
 11 | const submitFeedback = async (req, res) => {
 12 |   try {
 13 |     const { issue_id } = req.params;
 14 |     const {
 15 |       rating,
 16 |       was_actually_resolved,
 17 |       comment,
 18 |       flag_for_review
 19 |     } = req.body;
 20 | 
 21 |     const user = req.user;
 22 | 
 23 |     if (!mongoose.Types.ObjectId.isValid(issue_id)) {
 24 |       return res.status(400).json({ message: "Invalid issue id." });
 25 |     }
 26 | 
 27 |     if (rating == null || !Number.isInteger(rating) || rating < 1 || rating > 5) {
 28 |       return res.status(400).json({ message: "Rating is required and must be an integer between 1 and 5." });
 29 |     }
 30 | 
 31 |     if (typeof was_actually_resolved !== "boolean") {
 32 |       return res.status(400).json({
 33 |         message: "was_actually_resolved is required (true or false)."
 34 |       });
 35 |     }
 36 | 
 37 |     if (comment && comment.length > 2000) {
 38 |       return res.status(400).json({ message: "Comment too long (max 2000 chars)." });
 39 |     }
 40 | 
 41 |     // flag_for_review requires a meaningful comment
 42 |     if (flag_for_review === true) {
 43 |       if (!comment || comment.trim().length < 30) {
 44 |         return res.status(400).json({
 45 |           message: "When flagging for super admin review, a comment of at least 30 characters is required explaining the issue."
 46 |         });
 47 |       }
 48 |     }
 49 | 
 50 |     const issue = await Issue.findById(issue_id);
 51 |     if (!issue) return res.status(404).json({ message: "Issue not found." });
 52 | 
 53 |     // Ownership
 54 |     if (issue.student_id.toString() !== String(user.user_id)) {
 55 |       return res.status(403).json({
 56 |         message: "You can only give feedback on your own issues."
 57 |       });
 58 |     }
 59 | 
 60 |     // Must be final state
 61 |     if (!["resolved", "closed", "rejected"].includes(issue.status)) {
 62 |       return res.status(400).json({
 63 |         message: `Feedback can only be given for resolved, closed, or rejected issues. Current status: '${issue.status}'.`
 64 |       });
 65 |     }
 66 | 
 67 |     // Must have been assigned
 68 |     if (!issue.assigned_to_admin_id) {
 69 |       return res.status(400).json({
 70 |         message: "Cannot give feedback — this issue was never assigned to an admin."
 71 |       });
 72 |     }
 73 | 
 74 |     // Feedback window
 75 |     const windowMs = FEEDBACK_WINDOW_DAYS * 24 * 60 * 60 * 1000;
 76 |     const issueAge = Date.now() - new Date(issue.updatedAt).getTime();
 77 |     if (issueAge > windowMs) {
 78 |       return res.status(400).json({
 79 |         message: `Feedback window has closed. You can only submit feedback within ${FEEDBACK_WINDOW_DAYS} days of resolution.`
 80 |       });
 81 |     }
 82 | 
 83 |     // One feedback per issue
 84 |     const existing = await Feedback.findOne({ issue_id });
 85 |     if (existing) {
 86 |       return res.status(400).json({
 87 |         message: "You have already submitted feedback for this issue."
 88 |       });
 89 |     }
 90 | 
 91 |     // Determine escalation
 92 |     const requires_super_admin_attention =
 93 |       rating <= 2 ||
 94 |       flag_for_review === true ||
 95 |       (was_actually_resolved === false && issue.status === "resolved");
 96 | 
 97 |     const feedback = await Feedback.create({
 98 |       issue_id,
 99 |       student_id: user.user_id,
100 |       admin_id: issue.assigned_to_admin_id,
101 |       issue_final_status: issue.status,
102 |       rating,
103 |       was_actually_resolved,
104 |       comment: comment ? comment.trim() : null,
105 |       flag_for_review: flag_for_review === true,
106 |       requires_super_admin_attention,
107 |       campus_id: issue.campus_id,
108 |       department_id: issue.department_id
109 |     });
110 | 
111 |     // Notify admin (anonymous — no student reference)
112 |     await Notification.create({
113 |       recipient_id: issue.assigned_to_admin_id,
114 |       recipient_role: "department_admin",
115 |       issue_id: issue._id,
116 |       message: `You received feedback on a handled issue. Rating: ${rating}/5.`
117 |     });
118 | 
119 |     // If escalated, notify super admins
120 |     if (requires_super_admin_attention) {
121 |       await Notification.create({
122 |         recipient_id: user.user_id,
123 |         recipient_role: "super_admin",
124 |         issue_id: issue._id,
125 |         message: `⚠️ Negative feedback received on issue "${issue.title}". Rating: ${rating}/5. Needs super admin review.`
126 |       });
127 |     }
128 | 
129 |     res.status(201).json({
130 |       message: "Feedback submitted successfully. Thank you for helping improve the system.",
131 |       escalated: requires_super_admin_attention,
132 |       feedback: {
133 |         _id: feedback._id,
134 |         rating: feedback.rating,
135 |         was_actually_resolved: feedback.was_actually_resolved,
136 |         flagged: feedback.flag_for_review,
137 |         escalated_to_super_admin: requires_super_admin_attention
138 |       }
139 |     });
140 | 
141 |   } catch (error) {
142 |     if (error.code === 11000) {
143 |       return res.status(400).json({
144 |         message: "You have already submitted feedback for this issue."
145 |       });
146 |     }
147 |     console.error("Submit feedback error:", error);
148 |     res.status(500).json({ message: error.message });
149 |   }
150 | };
```

### 4.2 Decision nodes and control-flow graph

| Node | Source line | True condition |
| --- | ---: | --- |
| F1 | 23 | malformed issue ObjectId |
| F2 | 27 | rating absent, noninteger, under 1, or over 5 |
| F3 | 31 | resolution answer is not Boolean |
| F4 | 37 | present comment exceeds 2,000 characters |
| F5 | 42 | review flag is exactly `true` |
| F6 | 43 | flagged comment absent or under 30 trimmed characters |
| F7 | 51 | issue lookup returned none |
| F8 | 54 | issue belongs to another student |
| F9 | 61 | status outside Resolved, Closed, Rejected |
| F10 | 68 | no handling admin assigned |
| F11 | 77 | `Date.now() − issue.updatedAt` exceeds 336 hours |
| F12 | 85 | feedback already exists for issue |
| F13 | 120 | escalation flag is true |

F13 is calculated at lines 92–95 as `rating <= 2 || flag_for_review === true || (was_actually_resolved === false && issue.status === "resolved")`. `ET` means create the extra escalation notification; `EF` means skip it; `R` means success response.

```mermaid
flowchart TD
  S((S)) --> F1{F1}
  F1 -- T --> X((X))
  F1 -- F --> F2{F2}
  F2 -- T --> X
  F2 -- F --> F3{F3}
  F3 -- T --> X
  F3 -- F --> F4{F4}
  F4 -- T --> X
  F4 -- F --> F5{F5}
  F5 -- T --> F6{F6}
  F5 -- F --> F7{F7}
  F6 -- T --> X
  F6 -- F --> F7
  F7 -- T --> X
  F7 -- F --> F8{F8}
  F8 -- T --> X
  F8 -- F --> F9{F9}
  F9 -- T --> X
  F9 -- F --> F10{F10}
  F10 -- T --> X
  F10 -- F --> F11{F11}
  F11 -- T --> X
  F11 -- F --> F12{F12}
  F12 -- T --> X
  F12 -- F --> F13{F13}
  F13 -- T --> ET[ET]
  F13 -- F --> EF[EF]
  ET --> R[R]
  EF --> R
  R --> X
```

Connection matrix, with `1` in each named destination cell:

| Matrix row | T → column | F → column | Outgoing 1s | Count − 1 |
| --- | --- | --- | ---: | ---: |
| S | F1 | — | 1 | 0 |
| F1 | X | F2 | 2 | 1 |
| F2 | X | F3 | 2 | 1 |
| F3 | X | F4 | 2 | 1 |
| F4 | X | F5 | 2 | 1 |
| F5 | F6 | F7 | 2 | 1 |
| F6 | X | F7 | 2 | 1 |
| F7 | X | F8 | 2 | 1 |
| F8 | X | F9 | 2 | 1 |
| F9 | X | F10 | 2 | 1 |
| F10 | X | F11 | 2 | 1 |
| F11 | X | F12 | 2 | 1 |
| F12 | X | F13 | 2 | 1 |
| F13 | ET | EF | 2 | 1 |
| ET | R | — | 1 | 0 |
| EF | R | — | 1 | 0 |
| R | X | — | 1 | 0 |
| X | — | — | 0 | — |

Full **18 × 18 connection matrix** (blank = 0; `1` = directed link). The last two columns count outgoing links and their contribution to complexity; they are outside the square matrix.

| Node | S | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | F9 | F10 | F11 | F12 | F13 | ET | EF | R | X | 1s | Count − 1 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | ---: | ---: |
| S |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 0 |
| F1 |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| F2 |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| F3 |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| F4 |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| F5 |  |  |  |  |  |  | 1 | 1 |  |  |  |  |  |  |  |  |  |  | 2 | 1 |
| F6 |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| F7 |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  | 1 | 2 | 1 |
| F8 |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  | 1 | 2 | 1 |
| F9 |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  | 1 | 2 | 1 |
| F10 |  |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  | 1 | 2 | 1 |
| F11 |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  | 1 | 2 | 1 |
| F12 |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  | 1 | 2 | 1 |
| F13 |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 1 |  |  | 2 | 1 |
| ET |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 1 | 0 |
| EF |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 1 | 0 |
| R |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 1 | 0 |
| X |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | — |

Matrix check: `Σ(count − 1) + 1 = 13 + 1 = 14`.

This graph has **13 predicate nodes, 18 nodes, and 30 edges**. Thus `V(G) = E − N + 2 = 30 − 18 + 2 = 14`; independently, `V(G) = P + 1 = 13 + 1 = 14`; the connection-matrix method gives `Σ(count − 1) + 1 = 13 + 1 = 14`. The catch block at lines 141–149 contains one further decision (`error.code === 11000`), so its duplicate-key and generic-error alternatives must also be designed. It is excluded from the normal-flow number above; the count must be labeled with this convention in any report.

The following complete paths form the normal-flow theoretical basis. Each has a path-derived input row below.

Complete paths from start to exit are listed below. FB-P14 adds F13's true edge, FB-P07 adds F6's false edge, and FB-P06 adds F6's true edge. This shows why these paths contribute distinct routes.

```text
FB-P01 S-F1F-F2F-F3F-F4F-F5F-F7F-F8F-F9F-F10F-F11F-F12F-F13F-EF-R-X
FB-P02 S-F1T-X
FB-P03 S-F1F-F2T-X
FB-P04 S-F1F-F2F-F3T-X
FB-P05 S-F1F-F2F-F3F-F4T-X
FB-P06 S-F1F-F2F-F3F-F4F-F5T-F6T-X
FB-P14 S-F1F-F2F-F3F-F4F-F5F-F7F-F8F-F9F-F10F-F11F-F12F-F13T-ET-R-X
FB-P07 S-F1F-F2F-F3F-F4F-F5T-F6F-F7F-F8F-F9F-F10F-F11F-F12F-F13T-ET-R-X
FB-P08 S-F1F-F2F-F3F-F4F-F5F-F7T-X
FB-P09 S-F1F-F2F-F3F-F4F-F5F-F7F-F8T-X
FB-P10 S-F1F-F2F-F3F-F4F-F5F-F7F-F8F-F9T-X
FB-P11 S-F1F-F2F-F3F-F4F-F5F-F7F-F8F-F9F-F10T-X
FB-P12 S-F1F-F2F-F3F-F4F-F5F-F7F-F8F-F9F-F10F-F11T-X
FB-P13 S-F1F-F2F-F3F-F4F-F5F-F7F-F8F-F9F-F10F-F11F-F12T-X
```

**Inputs for each path.** The synthetic actor is `user_id=a5d501030000000000000001`, `role=student`; the mock clock is fixed at `2026-12-26T12:00:00.000Z`. Except where the lookup is `null`, the mock issue has `campus_id=a5d501010000000000000001`, `department_id=a5d501020000000000000001`, and `title="Synthetic complaint"`. `Feedback.create` and `Notification.create` resolve unless an exception vector is selected. `omitted` is an absent request property. The expected result is the last column.

| Path / vector | `issue_id` | `rating` | `was_actually_resolved` | `comment` | `flag_for_review` | Mock issue `status` | Mock issue `student_id` | Mock `assigned_to_admin_id` | Mock issue `updatedAt` | Mock `Feedback.findOne` | Expected Result |
| --- | --- | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FB-P01 / WF-12 | `a5d501060000000000000001` | `4` | `true` | omitted | `false` | `resolved` | `a5d501030000000000000001` | `a5d501040000000000000001` | `2026-12-25T12:00:00.000Z` | `null` | 201; one feedback, admin notification, no escalation. |
| FB-P02 / WF-01 | `invalid` | `4` | `true` | omitted | `false` | `resolved` | `a5d501030000000000000001` | `a5d501040000000000000001` | `2026-12-25T12:00:00.000Z` | `null` | 400; no lookup or write. |
| FB-P03 / WF-02A | `a5d501060000000000000001` | `null` | `true` | omitted | `false` | `resolved` | `a5d501030000000000000001` | `a5d501040000000000000001` | `2026-12-25T12:00:00.000Z` | `null` | 400; rating invalid, no write. |
| FB-P04 / WF-03 | `a5d501060000000000000001` | `4` | `"true"` | omitted | `false` | `resolved` | `a5d501030000000000000001` | `a5d501040000000000000001` | `2026-12-25T12:00:00.000Z` | `null` | 400; resolution answer must be Boolean. |
| FB-P05 / WF-04 | `a5d501060000000000000001` | `4` | `true` | `"x".repeat(2001)` | `false` | `resolved` | `a5d501030000000000000001` | `a5d501040000000000000001` | `2026-12-25T12:00:00.000Z` | `null` | 400; comment over 2,000 characters. |
| FB-P06 / WF-05A | `a5d501060000000000000001` | `4` | `true` | omitted | `true` | `resolved` | `a5d501030000000000000001` | `a5d501040000000000000001` | `2026-12-25T12:00:00.000Z` | `null` | Approved oracle: 201, escalated; current source route is 400 (SC-09 hypothesis). |
| FB-P07 / WF-13 | `a5d501060000000000000001` | `4` | `true` | `"x".repeat(30)` | `true` | `resolved` | `a5d501030000000000000001` | `a5d501040000000000000001` | `2026-12-25T12:00:00.000Z` | `null` | 201, escalated by review flag. |
| FB-P08 / WF-06 | `a5d501060000000000000001` | `4` | `true` | omitted | `false` | — | — | — | — | `null` | 404; issue lookup is `null`. |
| FB-P09 / WF-07 | `a5d501060000000000000001` | `4` | `true` | omitted | `false` | `resolved` | `a5d501030000000000000002` | `a5d501040000000000000001` | `2026-12-25T12:00:00.000Z` | `null` | 403; foreign student, no write. |
| FB-P10 / WF-08 | `a5d501060000000000000001` | `4` | `true` | omitted | `false` | `submitted` | `a5d501030000000000000001` | `a5d501040000000000000001` | `2026-12-25T12:00:00.000Z` | `null` | 400; unhandled issue, no write. |
| FB-P11 / WF-09 | `a5d501060000000000000001` | `4` | `true` | omitted | `false` | `resolved` | `a5d501030000000000000001` | `null` | `2026-12-25T12:00:00.000Z` | `null` | 400; no handling admin, no write. |
| FB-P12 / WF-10A | `a5d501060000000000000001` | `4` | `true` | omitted | `false` | `resolved` | `a5d501030000000000000001` | `a5d501040000000000000001` | `2026-12-12T11:59:59.999Z` | `null` | 400; latest successful resolution is 336 hours plus 1 ms before the mock request. |
| FB-P13 / WF-11 | `a5d501060000000000000001` | `4` | `true` | omitted | `false` | `resolved` | `a5d501030000000000000001` | `a5d501040000000000000001` | `2026-12-25T12:00:00.000Z` | `{_id:"a5d501070000000000000001"}` | 400; second feedback denied. |
| FB-P14 / WF-14 | `a5d501060000000000000001` | `2` | `true` | omitted | `false` | `resolved` | `a5d501030000000000000001` | `a5d501040000000000000001` | `2026-12-25T12:00:00.000Z` | `null` | 201, escalated by low rating. |

**Mock return contract:** the `Feedback.create` mock returns `_id=a5d501070000000000000001` and copies `rating`, `was_actually_resolved`, and `flag_for_review` from the object passed to `Feedback.create`. This makes the returned feedback agree with each vector's request. A future harness must implement this documented mock contract; no controller code has been changed.

WF-10A/B/C now contain explicit successful resolution history events at the three cutoff timestamps. WF-17 and WF-18 keep that older handling event while setting a later edit or close time. The approved FR-F01 oracle uses the handling event, whereas this source uses `issue.updatedAt`; the latter two are expected-denial hypotheses. WF-15 isolates an unresolved claim on a Resolved issue; WF-16 now carries a matching Rejected history event and checks that the same answer does not itself escalate. WF-05A/B are expected to be accepted under the approved optional-comment rule, with any observed denial recorded after an authorized run rather than changed in the specification.

### 4.3 Additional conditions, exceptions, and business-rule checks

| Predicate / risk | Planned vectors and observation |
| --- | --- |
| F2 four-part rating `\|\|` | WF-02A/B/C/D isolate rejecting operands; WF-19/20 supply valid ratings 1 and 5, while WF-12 supplies 4. |
| F4 comment present `&&` overlength | WF-12 omits comment; WF-13 has 30; WF-21 has exactly 2,000; WF-04 has 2,001. |
| F5/F6 review flag and comment | WF-05A/B, WF-13 and WF-12 distinguish flag false, missing, 29, and 30. The approved optional-comment oracle and source route differ. |
| F13 three-way escalation `\|\|` | WF-12 (none), WF-14 (low rating), WF-13 (review flag), WF-15 (unresolved Resolved), WF-16 (unresolved Rejected) isolate feasible terms. Section 4.5 designs all eight logical combinations; none is covered until execution. |
| Exception routes | WF-X1/X2/X3 plan duplicate-key, persistence, and notification failures. The catch block returns 400 for code 11000 and 500 for other errors. Mock calls alone cannot prove persistence or rollback. |
| Business-rule checks | WF-10A/B/C use explicit latest-handling timestamps. WF-17/18 isolate later edit/close without restarting the window. Link to SC-08 and SC-09. Source predictions are not verdicts. |

The following cases use the mock actor `a5d501030000000000000001`, owned and assigned issue `a5d501060000000000000001`, `Feedback.findOne=null`, and request time `2026-12-26T12:00:00.000Z`. All values shown are exact overrides or defaults from [submit-feedback.json](../fixtures/white-box-fixtures/submit-feedback.json). “Handling event” is the latest successful `resolved` or `rejected` entry in `Issue.findById.updates`, separate from `updatedAt`.

| Vector | `issue_id` | `rating` | `was_actually_resolved` | `flag_for_review` | `comment` | Issue `status` | Handling event `timestamp` | Issue `updatedAt` | Expected Result |
| --- | --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| WF-10A | `a5d501060000000000000001` | `4` | `true` | `false` | omitted | `resolved` | `2026-12-12T11:59:59.999Z` | `2026-12-12T11:59:59.999Z` | 400; 336 hours plus 1 ms has elapsed. |
| WF-10B | `a5d501060000000000000001` | `4` | `true` | `false` | omitted | `resolved` | `2026-12-12T12:00:00.001Z` | `2026-12-12T12:00:00.001Z` | 201; 1 ms remains in the window. |
| WF-10C | `a5d501060000000000000001` | `4` | `true` | `false` | omitted | `resolved` | `2026-12-12T12:00:00.000Z` | `2026-12-12T12:00:00.000Z` | 201; exact 336-hour cutoff is inclusive. |
| WF-17 | `a5d501060000000000000001` | `4` | `true` | `false` | omitted | `resolved` | `2026-12-11T12:00:00.000Z` | `2026-12-26T11:00:00.000Z` | Approved FR-F01: 400; later edit does not restart the 15-day-old window. Current source predicts 201. |
| WF-18 | `a5d501060000000000000001` | `4` | `true` | `false` | omitted | `closed` | `2026-12-11T12:00:00.000Z` | `2026-12-26T11:00:00.000Z` | Approved FR-F01: 400; later close does not restart the 15-day-old window. Current source predicts 201. |
| WF-19 | `a5d501060000000000000001` | `1` | `true` | `false` | omitted | `resolved` | `2026-12-25T12:00:00.000Z` | `2026-12-25T12:00:00.000Z` | 201; lowest valid rating, escalation true. |
| WF-20 | `a5d501060000000000000001` | `5` | `true` | `false` | omitted | `resolved` | `2026-12-25T12:00:00.000Z` | `2026-12-25T12:00:00.000Z` | 201; highest valid rating, escalation false. |
| WF-21 | `a5d501060000000000000001` | `4` | `true` | `false` | `"x".repeat(2000)` | `resolved` | `2026-12-25T12:00:00.000Z` | `2026-12-25T12:00:00.000Z` | 201; maximum accepted comment length. |

`T` and `F` mean an individual condition evaluates true or false. `—` means JavaScript stops evaluating the expression before reaching that condition. These are **planned** outcomes derived from the source, not recorded execution. The expected result remains the last column.

### 4.4 Rating decision F2 (`null || noninteger || below 1 || above 5`)

All rows use `issue_id=a5d501060000000000000001` and the feedback default mock state. `C1` means null, `C2` noninteger, `C3` below 1, `C4` above 5, and `D` means the rating is rejected.

| Case / vector | `rating` | C1 | C2 | C3 | C4 | D | Expected Result |
| --- | ---: | :---: | :---: | :---: | :---: | :---: | --- |
| WB-F-R01 / WF-02A | `null` | T | — | — | — | T | 400; no feedback. |
| WB-F-R02 / WF-02B | `"4"` | F | T | — | — | T | 400; no feedback. |
| WB-F-R03 / WF-02C | `0` | F | F | T | — | T | 400; no feedback. |
| WB-F-R04 / WF-02D | `6` | F | F | F | T | T | 400; no feedback. |
| WB-F-R05 / WF-12 | `4` | F | F | F | F | F | 201; one feedback. |
| WB-F-R06 / WF-19 | `1` | F | F | F | F | F | 201; valid lower boundary, escalation true. |
| WB-F-R07 / WF-20 | `5` | F | F | F | F | F | 201; valid upper boundary, escalation false. |

### 4.5 Escalation F13: multiple-condition coverage design

The three Boolean conditions are `C1 = rating <= 2`, `C2 = flag_for_review === true`, and `C3 = was_actually_resolved === false && issue.status === "resolved"`; `D = C1 || C2 || C3`. The table lists all **eight** possible true/false input combinations. All cases use mock issue `a5d501060000000000000001`, owned by `a5d501030000000000000001`, assigned to `a5d501040000000000000001`, in `resolved` status with handling event and `updatedAt=2026-12-25T12:00:00.000Z`, clock `2026-12-26T12:00:00.000Z`, and `Feedback.findOne=null`. The review-flagged cases use a 30-character comment so the current source can reach F13. Every named WF vector is now defined in JSON; no case has been run.

| Case / existing vector | `rating` | `flag_for_review` | `comment` | `was_actually_resolved` | Mock issue `status` | C1 | C2 | C3 | D | Expected Result |
| --- | ---: | --- | --- | --- | --- | :---: | :---: | :---: | :---: | --- |
| WB-F-MCC-01 / WF-12 | `4` | `false` | omitted | `true` | `resolved` | F | F | F | F | 201; escalation false, no super-admin notification. |
| WB-F-MCC-02 / WF-15 | `4` | `false` | omitted | `false` | `resolved` | F | F | T | T | 201; escalation true. |
| WB-F-MCC-03 / WF-13 | `4` | `true` | `"x".repeat(30)` | `true` | `resolved` | F | T | F | T | 201; escalation true. |
| WB-F-MCC-04 / WF-MCC-04 | `4` | `true` | `"x".repeat(30)` | `false` | `resolved` | F | T | T | T | 201; escalation true. |
| WB-F-MCC-05 / WF-14 | `2` | `false` | omitted | `true` | `resolved` | T | F | F | T | 201; escalation true. |
| WB-F-MCC-06 / WF-MCC-06 | `2` | `false` | omitted | `false` | `resolved` | T | F | T | T | 201; escalation true. |
| WB-F-MCC-07 / WF-MCC-07 | `2` | `true` | `"x".repeat(30)` | `true` | `resolved` | T | T | F | T | 201; escalation true. |
| WB-F-MCC-08 / WF-MCC-08 | `2` | `true` | `"x".repeat(30)` | `false` | `resolved` | T | T | T | T | 201; escalation true. |

For combinations where `C1` is true, JavaScript short-circuits and does not *evaluate* `C2` or `C3`; the table lists their logical input values, not observed evaluation. Likewise, when `C2` is true after `C1` is false, `C3` is not evaluated. Thus the eight-input decision table does **not** by itself prove eight runtime evaluation traces. Future coverage reporting must distinguish logical combinations, evaluated atomic conditions, and instrumenter branch counts. Do not claim MC/DC or multiple-condition coverage achieved before execution.

### 4.6 Statement and branch coverage record

| Run ID / revision | Statements covered / total | Statement coverage | Instrumented branches covered / total | Branch coverage | Decision coverage and evidence |
| --- | --- | --- | --- | --- | --- |
| Pending | Pending | Unmeasured | Pending | Unmeasured | Pending. |

The existing vectors are a design starting point. For every structural case, future assertions should check status/body, mutations and nonmutations, history or feedback count, notification recipients, and mock call counts as applicable. Use separate integration cases for persistence and uniqueness under concurrency.

## 5. Execution and evidence rules

Execution is **Not Started**. Only after explicit authorization, use an isolated local database for integration, synthetic accounts, the recorded source revision, and controlled mock unit cases. Capture the instrumenter's raw report for each selected file; record `statements covered / total`, `branches covered / total`, and decision outcomes separately. Explain excluded or infeasible edges, especially U8 true, and any branches created by short-circuit or ternary expressions. Link each run ID, case ID, actual result, evidence and incident ID in the execution log. Current achieved statement coverage: **unavailable**. Current achieved branch/decision coverage: **unavailable**.

Calculate `statement coverage = executed statements / total instrumented statements × 100`. For decision coverage, check whether each reachable decision produced both true and false outcomes. The instrumenter's branch total may include more than the CFG's explicit `if` outcomes. Keep those two denominators separate.

The later execution log should keep **Case ID, actual result, Pass/Fail/Blocked/Not Executed, run date, revision, and evidence link**. Planned values in the tables above are never substituted for actual results.
