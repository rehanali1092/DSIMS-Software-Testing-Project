# Independent review of Rehan Ali’s DTD corrections

Muhammad Yasir reviewed 21 tickets assigned to Rehan Ali. Jira read-back verified three approved documentation tasks in Done, three failed reviews with `review-failed` labels, and fifteen blocked reviews left open. The workflow has no Failed or return transition available from Ready for Review.

Review sources were Rehan’s Jira checkpoint comments, the original requirements and static findings, and the published repository at main revision `523358d7c7e9a78c9c1cc6c3d7af796b568edccc`. It contained Rehan’s workflow screenshots but none of the cited local implementation changes or the named requirements addendum. Thirteen implementation checks therefore remain blocked. Two documentation items also need the cited corrected artifacts. No fresh runtime verdict was inferred from Rehan’s mock results.

Three documentation approvals cover the requirement or policy recorded in Jira. They do not certify corresponding runtime code. DTD-15, the durable audit implementation, remains open and failed review.

## Evidence

- [Jira post-review issue list](https://namal-testing-team26.atlassian.net/issues?jql=project%20%3D%20DTD%20AND%20reporter%20%3D%20currentUser()%20ORDER%20BY%20key%20ASC).
- [Fresh Jira list screenshot](Yasir-Jira-Review-List.png) shows the reviewed list and Done issue keys after the changes.
- [DTD-14 Pass and Done screenshot](DTD-14-Review-Pass-Done.png) shows the approval comment and Jira status.
- [DTD-13 failed review screenshot](DTD-13-Review-Failed.png) shows the failed review comment, label and open status.
- [Rehan’s original workflow screenshot](Rehan-Ali-Submitted-Workflow.webp) was retrieved from published main and predates independent review.
- [Verified Jira outcomes and comments](Yasir-Rehan-Independent-Review.json), also available as [CSV](Yasir-Rehan-Independent-Review.csv).

## Per-ticket outcomes

| Jira ticket | Review verdict | Jira status | Review note |
|---|---|---|---|
| [DTD-1](https://namal-testing-team26.atlassian.net/browse/DTD-1?focusedCommentId=10048) | Blocked | Ready for Review | The submitted → under_review controller check is mock-only and Rehan’s changed branch is unavailable. Share the fix commit and confirm the direct transition is denied while self-assignment still works. |
| [DTD-2](https://namal-testing-team26.atlassian.net/browse/DTD-2?focusedCommentId=10046) | Blocked | Ready for Review | No fixed source revision is available to independently verify invalid-priority handling through the API and persistence layer. Share the commit and the controlled HTTP 400 and no-insert result. |
| [DTD-3](https://namal-testing-team26.atlassian.net/browse/DTD-3?focusedCommentId=10047) | Blocked | Ready for Review | The proposed department-admin transition change is local-only. Share the commit so closure and student reopening regressions can be checked against the original case. |
| [DTD-4](https://namal-testing-team26.atlassian.net/browse/DTD-4?focusedCommentId=10049) | Blocked | Ready for Review | The numeric-summary correction exists only in Rehan’s local checkout. Independent API verification of HTTP 400, unchanged record and valid resolution is pending. |
| [DTD-5](https://namal-testing-team26.atlassian.net/browse/DTD-5?focusedCommentId=10044) | Blocked | Ready for Review | The type guard is reported as local-only. Independent API verification of HTTP 400 with no insert, plus a valid-submission control, is pending. |
| [DTD-6](https://namal-testing-team26.atlassian.net/browse/DTD-6?focusedCommentId=10045) | Blocked | Ready for Review | The proposed history counting fix is not available in the shared source. The actual third and fourth reopen results still need independent verification. |
| [DTD-7](https://namal-testing-team26.atlassian.net/browse/DTD-7?focusedCommentId=10043) | Blocked | Ready for Review | Mock recipients are reported but no shared testable correction is available. Independent verification must confirm the persisted notifications reach the intended active super administrators. |
| [DTD-8](https://namal-testing-team26.atlassian.net/browse/DTD-8?focusedCommentId=10050) | Blocked | Ready for Review | The assignment correction has no reviewable commit. The repository does not contain the reported conditional update, and real competing writes have not been independently checked. |
| [DTD-9](https://namal-testing-team26.atlassian.net/browse/DTD-9?focusedCommentId=10051) | Blocked | Ready for Review | The revised optional-comment rule is reported only in mock checks. Share the source revision for independent confirmation of omitted, empty and short comments and existing validation. |
| [DTD-10](https://namal-testing-team26.atlassian.net/browse/DTD-10?focusedCommentId=10056) | Blocked | Ready for Review | The local-only time-anchor change cannot be independently checked. The exact accepted cutoff and expiry after later edits also remain unverified. |
| [DTD-11](https://namal-testing-team26.atlassian.net/browse/DTD-11?focusedCommentId=10052) | Pass | Done | Approved the requirements record in Rehan’s Jira comment, which lists all eight category families and supported priorities, rejects mismatched pairs and states campus scope. The catalog agrees with SR-03 and backend/utils/categories.js. Runtime validation defects remain tracked separately. |
| [DTD-12](https://namal-testing-team26.atlassian.net/browse/DTD-12?focusedCommentId=10053) | Pass | Done | Approved the documented deletion policy in Rehan’s Jira comment. It matches SR-06 / DE-02 for student ownership, scoped roles, allowed super-admin states, reason length and required independent audit. Implementation and retention of the audit are separate and remain open in DTD-15. |
| [DTD-13](https://namal-testing-team26.atlassian.net/browse/DTD-13?focusedCommentId=10055) | Fail | Ready for Review | The review submission explicitly confirms no fix was applied. The same-operation key lifecycle and replay contract remain undecided. The exactly-once outcome still needs implementation and verification. |
| [DTD-14](https://namal-testing-team26.atlassian.net/browse/DTD-14?focusedCommentId=10054) | Pass | Done | Approved the explicit FR-L08 requirement in Rehan’s Jira comment. It matches SR-07 on role, campus and department, eligible states, fields, minimum reason, unchanged status and assignment, and history. |
| [DTD-15](https://namal-testing-team26.atlassian.net/browse/DTD-15?focusedCommentId=10059) | Fail | Ready for Review | The review submission explicitly confirms no implementation. The durable audit, policy for associated records and transactional rollback remain outstanding. |
| [DTD-16](https://namal-testing-team26.atlassian.net/browse/DTD-16?focusedCommentId=10057) | Blocked | Ready for Review | The Jira summary matches the FR-F02–04 direction. The closure criteria require consistent updates in both the SRS and logical design. The described local addendum was not shared and neither updated artifact could be verified. |
| [DTD-17](https://namal-testing-team26.atlassian.net/browse/DTD-17?focusedCommentId=10058) | Blocked | Ready for Review | A mock rollback is described but the corrected source is unavailable. A real replica-set rollback under notification failure is still unverified. |
| [DTD-18](https://namal-testing-team26.atlassian.net/browse/DTD-18?focusedCommentId=10063) | Blocked | Ready for Review | The dynamic reference change is local-only. Share the source and verify student and admin history actors populate from the correct collections. |
| [DTD-19](https://namal-testing-team26.atlassian.net/browse/DTD-19?focusedCommentId=10060) | Fail | Ready for Review | The review submission confirms no schema alteration. Uniqueness scope, duplicate migration and matching design/index enforcement remain unresolved. |
| [DTD-20](https://namal-testing-team26.atlassian.net/browse/DTD-20?focusedCommentId=10062) | Blocked | Ready for Review | The integer-only schema validator is reported locally but unavailable in the shared source. Independent validation against the actual Mongoose schema remains pending. |
| [DTD-21](https://namal-testing-team26.atlassian.net/browse/DTD-21?focusedCommentId=10061) | Blocked | Ready for Review | The enum mapping in the Jira comment agrees with the intended stored values. The corrected logical artifact and consistency with fixtures and API mappings could not be verified from the published repository. |

## Follow-up check · 28 December 2026

All 18 open issues were checked again in Jira. There were no new Rehan comments, attachments or issue links providing a corrective revision. GitHub main at `01830bd9e29b4801d3b66a70f0d7d71e28412f4c` added Jira screenshots only. The [newly published Ready for Review screenshot](Rehan-Ali-Assigned-Ready-for-Review.webp) records workflow status. It does not contain the revised source or the requirements addendum. Existing verdicts remain three failed reviews and fifteen blocked reviews.
