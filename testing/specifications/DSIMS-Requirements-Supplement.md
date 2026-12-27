# DSIMS requirements supplement

This supplement records the changes for DTD-31, DTD-33–36 and DTD-38 against SRS v2. It draws on the approved [Test Plan](../Test-Plan.md), including its project-specific rules, and the [Static Testing Report](../static-testing/Static-Testing-Report.md). Keep the original SRS, test oracles and execution evidence as the historical baseline.

| Requirement | Revised acceptance requirement | Traceability |
|---|---|---|
| FR-A08 | Registration accepts institutional email addresses matching `^[a-z]{4}\\d{2}[abcdef]\\d{1,6}@namal\\.edu\\.pk$`, unique student ID and email, integer semester 1–12, and a password of at least eight characters. The account starts pending and unverified. Its simulated verification token is valid for 24 hours and can be consumed once. Only after email verification may the assigned department administrator approve it. Login requires verified active status. | DTD-33, SR-01, D-06, TC-54–60, TC-98 |
| FR-A11 | Password recovery applies to verified active students and active administrators. A reset token expires after one hour, is single-use, and changes the password only if the account is still eligible and the new password is at least eight characters. Invalid, used, expired or ineligible tokens must leave credentials unchanged. Delivery uses the existing console simulation for test purposes. | DTD-34, SR-02, TC-51–52 |
| FR-F06 | Only a super administrator can review escalated feedback. Review notes must contain at least 20 characters after trimming. Successful review stores the reviewer and notes and notifies the handling administrator without identifying the student. Ineligible reviews produce no review or notice. | DTD-31, SR-10, TC-144–147 |
| FR-M04 | Only a super administrator may create department administrators and management accounts. Creation requires name, unique account email, a password of at least eight characters, role and an existing campus. A department administrator also requires an existing department in that campus. Management is campus-scoped. Invalid data produces no account or notification. | DTD-35, SR-12, TC-39 |
| DR-01 | Students and departments reference an existing campus. Each student's department belongs to that campus. Complaints reference their student, department and campus. Any handling administrator matches the complaint's department and campus. Feedback references its complaint, student and handling administrator. A history actor refers to a student for student events and an administrator otherwise. | DTD-38, SR-14, DR-01 |
| DR-04 | A student ID is unique. Emails are unique within each account collection, and the same email must not identify both a student and an administrator. Feedback is unique per issue. Complaint statuses are submitted, under_review, in_progress, resolved, closed and rejected. Priorities are low, medium, high and urgent. Roles are student, department_admin, management and super_admin. Student status is pending, active or suspended. Administrator status is active or inactive. | DTD-38, SR-14, DR-04 |

DR-01 and DR-04 define the required data contract. Cross-collection email enforcement and student history actor references require separate implementation and migration review. This supplement records the requirements independently of implementation coverage.

## NFR acceptance conditions

| Requirement | Environment and acceptance rule |
|---|---|
| NFR-01 | On the dedicated local system with 1,000 synthetic complaints, fetch the first 20 complaints for one student. Run 5 warm-ups and 30 sequential measured reads. The nearest-rank p95 is the 29th sorted sample and must be at most 1,000 ms. Record errors, times and environment. |
| NFR-02 | At least four of five representative users submit a valid complaint within 120 seconds from a signed-in dashboard without moderator assistance. Record unavailable representative testing as Not Executed. |
| NFR-03 | Run 20 concurrent list reads with zero server errors or scope violations. For approved competing writes, verify a single retained assignee, one complaint per identified operation and one feedback per issue with database snapshots. Same-operation identity stays pending until agreed. |
| NFR-04 | Run the approved role, action and ownership matrix with synthetic accounts. Reject restricted access and mutations without exposing or changing unauthorized data. |
| NFR-05 | Restart the isolated application and database in an orderly manner. Previously committed complaint and feedback IDs, statuses, history and data must remain accessible and unchanged. |

These NFR conditions reconcile DTD-36 and SR-13 with the approved Test Plan. They define acceptance and do not record execution results.
