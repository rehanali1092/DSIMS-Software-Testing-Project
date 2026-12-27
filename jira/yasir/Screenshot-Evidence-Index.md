# DSIMS Jira screenshot evidence

Fresh screenshots were captured on 28 December 2026 (Pakistan time) using the live Jira site, the published GitHub commit, and the local test results. Files prefixed with **Archived** are Rehan Ali’s existing screenshots, copied from the repository with their original image bytes.

## 1. Reporting and classification

| Evidence | What it shows |
|---|---|
| [Project overview](reporting/screenshots/01-Project-Overview.png) | DTD summary with 42 created, 24 Done and 18 Ready for Review at capture time. |
| [Yasir’s 21 reported issues](reporting/screenshots/02-Yasir-Reporting-21-Issues.png) | Reporter-filtered Jira results with 21 issues, Bug and Task icons, and reporter and assignee columns. A Jira help overlay covers part of the view. |
| [Reported API bug DTD-1](reporting/screenshots/03-Reported-API-Bug-DTD-1.png) | Bug classification, original report details, reporter and assignee, plus current review status. |
| [Reported static finding DTD-11](reporting/screenshots/04-Reported-Static-Finding-DTD-11.png) | Static Task classification, reporter, assignee, priority and recorded approval. |
| [Archived Rehan reporting list](reporting/screenshots/Archived-Rehan-Reported-Issues.webp) | Rehan’s genuine reporting screenshot, published in commit `b2d18fd` on 27 December 2026. |

The original creation-time screenshots were missed. The live captures above show how the reported tickets look now. The original Jira records and [reporting register](reporting/Muhammad-Yasir-DTD-Verified.json) record the earlier state. The type change is also recorded in the Jira history export below.

## 2. Workflow and intermediate stages

| Evidence | What it shows |
|---|---|
| [Saved workflow editor](workflow/screenshots/05-Workflow-Configuration.png) | The configured forward path from To Do through In Progress, Retest and Ready for Review to Done. |
| [Live board](workflow/screenshots/09-Board-Verified.png) | The project board and current workflow columns. The rightmost columns are clipped by the capture window. The project overview shows the complete counts. |
| [Archived priority-based workflow](workflow/screenshots/Archived-Rehan-Priority-Workflow.webp) | Rehan’s submitted board capture, published in `afead0a`. |
| [Archived retest and review board](workflow/screenshots/Archived-Rehan-Retest-and-Review.webp) | Rehan’s original intermediate-stage board showing In Progress, Retest and Ready for Review, published in `523358d`. |
| [Archived Ready for Review list](workflow/screenshots/Archived-Rehan-Assigned-Ready-for-Review.webp) | Rehan’s original review-stage capture, published in `97e9111`. |
| [Verified Jira issue history](workflow/screenshots/verified-jira-stage-history.json) | Timestamped Jira records for DTD-1, DTD-24 and DTD-14, with actors, type correction and status transitions. [Screenshot of the exported history](workflow/screenshots/13-Jira-Change-History-Export.png). |

## 3. Fix implementation, confirmation and regression

| Evidence | What it shows |
|---|---|
| [Published fix commit](resolution/screenshots/12-Published-Fix-Commit.png) | GitHub commit `618f14c` and the published source diff. |
| [Original TC-39 API response evidence](../../testing/black-box-testing/results/bb-20261227-173112/TC-39/api-response.png) | The historical rendered API response record for the original failing case. |
| [DTD-24 resolution comment](resolution/screenshots/07-Fix-and-Confirmation-DTD-24.png) | Root cause, fix, commit, confirmation test and related regression check in Jira. |
| [Saved retest results](resolution/screenshots/10-Local-Retest-Record.png) | Browser view of the earlier machine-readable local retest results. |
| [Fresh confirmation and regression run](resolution/screenshots/11-Fresh-Local-Confirmation-and-Regression.png) | Actual terminal capture of a new local run on 28 December 2026 at about 01:15 PKT. **35 checks passed and 0 failed.** [Raw results](resolution/screenshots/fresh-local-test-results.json). |

The fresh run used checkout `94dc477e2fbf325f47ad01107e93503fbf9af5c3`, whose application and test-runner files match the original fix revision. It checked Yasir’s published fixes for the tickets reported by Rehan. Rehan’s separate local-only implementation changes remain outside that run.

## 4. Review and closure

| Evidence | What it shows |
|---|---|
| [Jira request for independent review](resolution/screenshots/08-Review-Request-DTD-22.png) | The recorded handoff asking Rehan to independently review Yasir’s fixes. |
| [Rehan-reported issues now Done](resolution/screenshots/06-Rehan-Reported-Yasir-Resolved.png) | 21 Done issues assigned to Yasir and reported by Rehan. A Jira help overlay covers part of the view. |
| [Archived Rehan closure view](resolution/screenshots/Archived-Rehan-Reported-Issues-Done.webp) | Rehan’s published closure screenshot for his reported tickets, from commit `01830bd`. |
| [Independent review outcome list](independent-review/Yasir-Jira-Review-List.png) | Yasir’s reported issues after the independent review changes. |
| [DTD-14 passed and Done](independent-review/DTD-14-Review-Pass-Done.png) | The reviewer’s Pass comment and the Done status. |
| [DTD-13 failed review](independent-review/DTD-13-Review-Failed.png) | The Fail comment, `review-failed` label and the still-open issue. |

Jira records show the sample Done transitions and their actors. Separate independent sign-off comments were not available on the 21 Rehan-reported tickets. The 18 Yasir-reported tickets that remain open comprise 3 failed reviews and 15 blocked reviews.
