"""Generate the concise Task 5 Word package from existing DSIMS records.

This reads recorded documentation, CSVs and real PNGs. It never executes DSIMS,
test scripts or fixture operations. Install python-docx and Pillow under
testing/.local/report-tools as documented in testing/README.md.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTING = ROOT / "testing"
sys.path.insert(0, str(TESTING / ".local" / "report-tools"))

from PIL import Image  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402

OUT = TESTING / (
    "DSIMS_CSC422_Task5_Concise_Preview.docx"
    if "--preview" in sys.argv
    else "DSIMS_CSC422_Integrated_Test_Report.docx"
)
REPO = "https://github.com/rehanali1092/DSIMS-Software-Testing-Project"
REVISION = "22bb9da6d4b90c398989d33385b854019c8e219e"


def records(path: str) -> list[dict[str, str]]:
    with (TESTING / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def table(doc: Document, headers: list[str], rows: list[list[str]], size=8) -> None:
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for j, value in enumerate(headers):
        t.rows[0].cells[j].text = str(value)
    for row in rows:
        cells = t.add_row().cells
        for j, value in enumerate(row):
            cells[j].text = str(value)
    for n, row in enumerate(t.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(1)
                for run in p.runs:
                    run.font.size = Pt(size)
                    if n == 0:
                        run.bold = True
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def bullet(doc: Document, text: str) -> None:
    doc.add_paragraph(text, style="List Bullet")


def source(doc: Document, label: str, path: str) -> None:
    doc.add_paragraph(f"{label}: {path}  |  {REPO}/blob/main/{path}", style="Source")


def picture(doc: Document, rel: str, caption: str, max_w=6.4, max_h=3.5) -> None:
    path = ROOT / rel
    assert path.is_file(), rel
    with Image.open(path) as im:
        w, h = im.size
        im.verify()
    scale = min(max_w / (w / 96), max_h / (h / 96))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(w / 96 * scale), height=Inches(h / 96 * scale))
    c = doc.add_paragraph(caption + " | Full-size file: " + rel, style="Caption")
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def page_number(paragraph) -> None:
    run = paragraph.add_run()
    for kind, text in [("begin", None), (None, " PAGE "), ("end", None)]:
        el = OxmlElement("w:instrText" if text else "w:fldChar")
        if text:
            el.set(qn("xml:space"), "preserve")
            el.text = text
        else:
            el.set(qn("w:fldCharType"), kind)
        run._r.append(el)


def incident_rows() -> list[list[str]]:
    # Summaries come from the repository's INC-001...INC-020 records.
    values = [
        (1, "Foreign-campus report filter accepted; own-campus counts returned", "TC-27", "Medium / P2"),
        (2, "Direct status change bypasses self-assignment", "TC-174", "High / P1"),
        (3, "Admin moves Resolved issue back to In Progress", "TC-182", "High / P1"),
        (4, "Invalid priority causes HTTP 500", "TC-21", "Medium / P2"),
        (5, "Numeric issue title causes HTTP 500", "TC-102", "Medium / P2"),
        (6, "Semester 13 causes HTTP 500", "TC-60", "Medium / P2"),
        (7, "Fractional semester accepted", "TC-98", "Medium / P2"),
        (8, "Cross-campus admin account created", "TC-39", "High / P1"),
        (9, "Pending student given reset token", "TC-51", "High / P1"),
        (10, "Inactive admin given reset token", "TC-52", "High / P1"),
        (11, "Numeric resolution summary causes HTTP 500", "TC-109", "Medium / P2"),
        (12, "Reopen limit counts unrelated history note", "TC-190", "Medium / P2"),
        (13, "Escalation notice recipient mismatches super-admin", "19 feedback cases", "High / P1"),
        (14, "Optional flagged-feedback comment rejected", "TC-283–285", "Medium / P2"),
        (15, "Review accepted for non-escalated feedback", "TC-147", "Medium / P2"),
        (16, "Management performs department student decisions", "TC-153, TC-167", "High / P1"),
        (17, "Unverified registration rejected as eligible", "TC-286", "Medium / P2"),
        (18, "Already-active student rejected again", "TC-287", "High / P1"),
        (19, "Existing assignee replaced", "TC-173", "High / P1"),
        (20, "Later edit/close appears to restart feedback window (unit only)", "WF-17/18", "Medium / P2"),
    ]
    result = []
    for number, summary, cases, severity in values:
        if number <= 3:
            name = {1: "INC-001-TC-27.md", 2: "INC-002-TC-174.md", 3: "INC-003-TC-182.md"}[number]
        elif number <= 10:
            name = "INC-004-to-010-Black-Box-Findings.md"
        elif number <= 19:
            name = "INC-011-to-019-Black-Box-Findings.md"
        else:
            name = "INC-020-Feedback-Window-Unit-Observation.md"
        result.append([f"INC-{number:03d}", summary, cases, severity, "Open", "testing/incidents/" + name])
    return result


def main() -> None:
    cases = records("black-box-testing/Black-Box-Case-Status.csv")
    run_rows = records("black-box-testing/Black-Box-Test-Results.csv")
    white = [r for r in records("white-box-testing/White-Box-Test-Results.csv") if r["Run ID"] == "wb-20261227-150039"]
    nfr = records("non-functional/NFR-Results.csv")
    rtm = (TESTING / "specifications/Test-Specification.md").read_text(encoding="utf-8")
    requirement_ids = re.findall(r"^\| ((?:FR|DR|NFR)-[A-Z]?\d\d) \|", rtm, re.M)
    static = (TESTING / "static-testing/Static-Testing-Report.md").read_text(encoding="utf-8")
    finding_ids = set(re.findall(r"\b(?:SR|DE|SC|DB)-\d{2}\b", static))
    counts = Counter(r["Final Status"] for r in cases)
    assert len(cases) == 324 and len({r["Case ID"] for r in cases}) == 324
    assert len(run_rows) == 304 and len(white) == 60 and len(nfr) == 2
    assert len(requirement_ids) == 35 and len(finding_ids) == 48
    assert counts == {"Pass": 259, "Fail": 40, "Blocked": 1, "Not Executed": 23, "Pending": 1}

    doc = Document()
    s = doc.sections[0]
    s.top_margin = s.bottom_margin = Inches(0.65)
    s.left_margin = s.right_margin = Inches(0.72)
    styles = doc.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(9)
    styles["Normal"].paragraph_format.space_after = Pt(4)
    for style, size in [("Title", 22), ("Heading 1", 15), ("Heading 2", 11)]:
        styles[style].font.name = "Aptos Display"
        styles[style].font.size = Pt(size)
        styles[style].font.color.rgb = RGBColor(28, 59, 92)
    source_style = styles.add_style("Source", 1)
    source_style.font.name = "Aptos"
    source_style.font.size = Pt(7.5)
    source_style.font.color.rgb = RGBColor(40, 80, 130)
    footer = s.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.add_run("DSIMS CSC-422 | Page ")
    page_number(footer)

    doc.add_heading("DSIMS — CSC-422 Software Testing", 0)
    doc.add_paragraph("Concise integrated project documentation package")
    table(doc, ["Document information", "Value"], [
        ["Document ID / version", "DSIMS-CSC422-DOC-01 / 2.0 (concise)"],
        ["Group", "Rehan Ali; Muhammad Yasir — Namal University, Mianwali"],
        ["Basis", "Approved DSIMS Test Plan; SRS v2; Project CSC-422 CCP Description; ISO/IEC/IEEE 29119-3:2013"],
        ["Tested application revision", REVISION],
        ["Result checkpoint", "27 December 2026; latest recorded black-box master batch"],
        ["Status", "Evidence-based report; Test Plan exit criteria not met; academic approval not recorded"],
        ["Repository", REPO],
    ], 8.5)
    doc.add_paragraph("This Word file contains only the six document/record types requested in Task 5. Detailed case definitions, the 324-row execution record, individual incidents and all original evidence remain in the linked repository paths. No test was run to produce this document. API response images are labelled separately from real application screenshots.")

    doc.add_heading("A. Project Test Plan", 1)
    table(doc, ["Required item", "Approved DSIMS plan"], [
        ["Objective and scope", "Test student registration/authentication, issues, lifecycle, feedback, admin scope, reports, notifications and selected quality characteristics; retain the plan's stated exclusions."],
        ["Strategy and levels", "Static review; six black-box design techniques; two white-box controllers; local unit, API integration, selected browser/system and team acceptance observations; bounded non-functional checks."],
        ["Resources and tools", "Two named group members; Node/Express, React, MongoDB, Jest/c8, Python Requests/Selenium, Chrome and JMeter. Actual role assignments and schedule are in Test-Plan.md sections 7–8 and 16."],
        ["Environment and data", "Disposable loopback backend/frontend and dsims_csc422_test replica set on port 27018; synthetic fixture profiles. No Azure execution."],
        ["Risks and controls", "Authorization/state defects, clock and token boundaries, fixture drift, rate limiting and incomplete UI workflows; guarded fixture reset, source revision and per-run evidence."],
        ["Entry / exit", "Entry: approved basis, runnable isolated environment, synthetic data and defined oracles. Exit: plan section 12 criteria. Exit is not met at this checkpoint."],
        ["Deliverables", "Plan, consolidated specification/RTM, data/environment record, execution log, incidents, completion report and evidence links."],
    ])
    source(doc, "Approved 16-section plan, including exact inclusions/exclusions, risks, schedule and criteria", "testing/Test-Plan.md")

    doc.add_heading("B. Consolidated Test Specification", 1)
    doc.add_paragraph("The single specification links test conditions, case inputs/expected results, procedure order and requirements. Its 35-row RTM covers all 35 planned requirement IDs by design; a link is not a Pass result.")
    table(doc, ["Black-box technique", "Designed cases", "Typical DSIMS condition"], [
        ["Equivalence partitioning", "53", "Valid/invalid identity, scope and field classes"],
        ["Boundary value analysis", "57", "Lengths, values and time limits"],
        ["Robustness", "25", "Unexpected types and invalid references"],
        ["Worst-case", "70", "Combined boundary inputs"],
        ["Decision tables", "57", "Role, feedback and eligibility rule combinations"],
        ["State transitions", "62", "Issue lifecycle and account changes"],
    ])
    doc.add_paragraph("The 324 function-wise tables give one column per exact input field and end with the expected result. Approved FR-F01 uses an inclusive 336-hour feedback cutoff from the latest successful handling event; FR-A08 requires an eight-character student password. TC-170's replay identity is unresolved and remains Pending.")
    source(doc, "Consolidated design, ordered procedures and 35-ID RTM", "testing/specifications/Test-Specification.md")
    source(doc, "Exact inputs and expected outcome for TC-01 through TC-324", "testing/black-box-testing/Black-Box-Test-Cases.md")
    table(doc, ["Procedure", "Execution order and comparison"], [
        ["P-API-READ", "Record revision/profile; authenticate synthetic actor; send exact request; compare status, body and scoped IDs."],
        ["P-API-WRITE", "Restore fixture; capture before-state; send exact request; compare response and after-state; guard restoration."],
        ["P-TIME", "Prepare exact controlled clock/token/handling event; keep unrelated edits separate; compare boundary result."],
        ["P-MOCK-U / P-MOCK-F", "Load fresh exact mock vector; call real controller with mocked collaborators; compare response and calls."],
        ["P-UI / P-UI-DBLCLICK", "Sign in locally; perform stated browser action; compare UI and authorized API/database observation."],
    ])
    doc.add_paragraph("Selected white-box functions: updateIssueStatus() (normal-flow cyclomatic complexity 15) and submitFeedback() (14). Their source excerpts, numbered control-flow nodes, connection matrices, independent paths and 60 mock vectors are in the linked design; one theoretical status path is marked infeasible.")
    source(doc, "Two-function white-box design and structural case specification", "testing/white-box-testing/White-Box-Test-Design.md")

    doc.add_heading("C. Test Data and Test Environment Information", 1)
    doc.add_paragraph("Local-only services: API 127.0.0.1:5000, React 127.0.0.1:5173, MongoDB dsims_csc422_test at 127.0.0.1:27018 in the dsims-csc422-local replica set. The private data path and process-local secret isolate tests from Azure, production data and any MongoDB service on 27017. ENV-01–ENV-18 passed at the recorded Phase 1 readiness checkpoint; this is a historical readiness result, not a claim that services are running now.")
    table(doc, ["Synthetic profile", "Fixture counts", "Purpose"], [
        ["core", "2 campuses, 4 departments, 15 students, 11 admins, 35 issues, 4 feedback, 8 notices", "Known before/after state for functional cases"],
        ["reporting", "Same account counts, 10 issues, no feedback/notices", "Known report totals and campus scope"],
        ["performance", "Same account counts, 1,000 issues, no feedback/notices", "Local read measurements"],
    ])
    doc.add_paragraph("Fixtures were loaded and restored by guarded scripts. A login can change last_login, so verification after login must account for that recorded side effect. Private credentials, tokens and MongoDB files remain under ignored testing/.local/ and are not in this report or Git.")
    source(doc, "Data definitions, ownership and guarded reset", "testing/fixtures/Synthetic-Test-Data.md")
    source(doc, "18 readiness checks, setup commands and actual observations", "testing/environment/Test-Data-and-Readiness.md")
    picture(doc, "testing/evidence/environment/screenshots/phase-1-backend-health.png", "Actual local environment readiness screenshot")

    doc.add_heading("D. Test Execution Log", 1)
    doc.add_paragraph("The append-only black-box log has 304 run rows for 300 unique attempted IDs. The latest 324-row index gives each case's final status, UTC date/run, recorded reason and actual evidence path. Historic retries are retained; their earlier verdicts do not replace the latest case status.")
    technique_order = ["Equivalence Partitioning", "Boundary Value Analysis", "Robustness Testing", "Worst-Case Testing", "Decision Table Testing", "State Transition Testing"]
    technique_rows = []
    for name in technique_order:
        subset = [r for r in cases if name in r["Technique"]]
        c = Counter(r["Final Status"] for r in subset)
        technique_rows.append([name, str(len(subset)), str(c["Pass"]), str(c["Fail"]), str(c["Blocked"]), str(c["Not Executed"]), str(c["Pending"])])
    technique_rows.append(["TOTAL", "324", "259", "40", "1", "23", "1"])
    table(doc, ["Technique", "Designed", "Pass", "Fail", "Blocked", "Not Executed", "Pending"], technique_rows, 7.7)
    doc.add_paragraph("Execution rate: 300/324 = 92.59% attempted. Conclusive black-box results: 259 Pass and 40 Fail. The 23 Not Executed IDs retain their setup limitations; TC-168 is Blocked after inconclusive browser timeouts; TC-170 is Pending for an undefined replay procedure. No inferred verdict has been assigned.")
    source(doc, "Per-case latest status, UTC run/date, reason and actual evidence (324 rows)", "testing/black-box-testing/Black-Box-Case-Status.csv")
    source(doc, "Append-only API/browser execution log (304 run rows)", "testing/black-box-testing/Black-Box-Test-Results.csv")
    source(doc, "Run/deviation log DEV-01 through DEV-07", "testing/execution/Execution-Log.md")
    table(doc, ["Other executed record", "Actual result", "Run and evidence"], [
        ["White-box Jest", "60 vectors: 54 Pass, 6 Fail", "wb-20261227-150039; testing/white-box-testing/White-Box-Test-Results.csv"],
        ["updateIssueStatus() coverage", "41/42 statements 97.62%; 46/48 branches 95.83%; 27/28 decisions 96.43%", "testing/white-box-testing/White-Box-Coverage.csv"],
        ["submitFeedback() coverage", "42/42 statements, 42/42 branches, 26/26 decisions = 100% for selected function", "testing/white-box-testing/White-Box-Coverage.csv"],
        ["Local QP-NFR01", "Pass: 30 measured reads after 5 warmups, p95 16.268 ms vs 1,000 ms, zero errors", "nfr-20261227-162239; testing/non-functional/NFR-Results.csv"],
        ["Local QP-NFR03", "Pass: 20/20 correctly scoped concurrent reads, zero server/transport/scope errors", "nfr-20261227-162542; testing/non-functional/NFR-Results.csv"],
        ["AC-TRACK-01", "Pass: real own-issue UI title/status matched authorized API; unchanged DB state", "ui-20261227-163146; testing/black-box-testing/System-Acceptance-Results.csv"],
    ], 7.4)
    doc.add_paragraph("The following is a real browser screenshot from AC-TRACK-01. It is a team observation, not representative-user usability testing.")
    picture(doc, "testing/black-box-testing/results/ui-20261227-163146/AC-TRACK-01/own-issue-detail.png", "Actual DSIMS application screenshot — synthetic student's issue detail")

    doc.add_heading("E. Incident Reports", 1)
    doc.add_paragraph("All 40 latest black-box Fail IDs are linked to 19 Open incident groups. INC-020 is a separate Open white-box unit observation awaiting API confirmation. Several cases can expose one incident. Each repository record gives reproduction steps, expected/actual result, provisional severity/priority, status and exact evidence; the table below is the location index. No fix is available in this baseline, so correction retesting and post-fix regression are Not Executed.")
    table(doc, ["ID", "Summary", "Linked case(s)", "Severity / priority", "Status", "Detailed record"], incident_rows(), 6.9)
    doc.add_paragraph("The versioned Markdown incident files in Git are the current defect records. Separate GitHub Issues entries have not been created; do not imply that an external issue tracker was used. INC-001 shows a rejection mismatch without observed foreign-campus data disclosure. INC-020 is unit-only, not a confirmed API/database defect.")
    picture(doc, "testing/black-box-testing/results/bb-20261227-161123/TC-174/api-response.png", "Rendered API response evidence for INC-002 / TC-174 (not an application UI screenshot)", max_h=2.8)

    doc.add_heading("F. Test Completion Report and SUT Quality Evaluation", 1)
    doc.add_paragraph("Testing performed: 48 static findings (14 requirements, 8 design, 18 source, 8 schema); 324 black-box case designs with 300 unique attempts; 60 latest white-box vectors; one selected browser tracking observation; and two bounded local non-functional measurements. Static corrections are documented but not implemented. No new SUT test was executed for this report.")
    doc.add_paragraph("Traceability: all 35 Test Plan requirement IDs have planned links in the specification. A minimum-evidence join shows 30/35 with at least one attempted linked black-box TC and 28/35 with at least one linked Pass. This does not establish complete requirement satisfaction. NFR-01 has an independent measured QP result. Coverage figures apply only to the two mocked controller functions, not the whole application.")
    doc.add_paragraph("Strengths: many attempted API cases met the approved oracle; synthetic fixtures made state comparisons repeatable; the real tracking UI matched authorized API data; and the two narrow local read criteria passed. Weaknesses: 40 Fail IDs and nine provisional High/P1 incident groups include role/scope, lifecycle, reset-token and escalation-recipient problems. Invalid input sometimes returned HTTP 500. High structural coverage did not prevent six white-box oracle failures.")
    doc.add_paragraph("Deviations and limits: 23 cases Not Executed, TC-168 Blocked, TC-170 Pending; full browser/representative-user acceptance, competing writes, restart recovery, broad security and Azure performance were not measured. No application correction was made, so there is no post-fix confirmation or regression result. The two local NFR Passes must not be generalized to deployed performance.")
    doc.add_paragraph("Quality judgement: the observed functionality has useful strengths, but unresolved high-priority authorization/state/notification incidents and incomplete planned coverage create high residual risk. The approved Test Plan exit criteria are not met; this evidence does not justify declaring DSIMS fully accepted or release-ready for the tested scope.")
    table(doc, ["Priority", "Practical improvement and later evidence needed"], [
        ["1", "Correct high-priority role, scope, lifecycle, token eligibility and escalation-recipient behavior against approved oracles; record a new source revision."],
        ["2", "Validate invalid types/domains with controlled 4xx and no mutation; confirm feedback time window at API/database level."],
        ["3", "After approved fixes, rerun each original reproducer and relevant regression cases on a fresh isolated fixture; retain before/after evidence."],
        ["4", "Complete or explicitly waive remaining timed/replay/UI cases and representative-user/recovery/concurrent-write checks before final acceptance."],
    ])
    source(doc, "Full completion analysis, deviations and residual-risk explanation", "testing/Test-Completion-Report.md")
    doc.add_paragraph("Evidence location: all original screenshots, JSON/logs, raw Jest coverage and NFR measurements are committed under testing/black-box-testing/results/, testing/white-box-testing/results/ and testing/non-functional/results/. The selected screenshots above are previews; their captions point to the full-size originals. No screenshot or metric was fabricated for this document.")

    core = doc.core_properties
    core.title = "DSIMS CSC-422 Concise Test Documentation Package"
    core.subject = "Six Task 5 records, evidence-linked results and SUT completion judgement"
    core.author = "DSIMS CSC-422 project group"
    doc.save(OUT)
    print(f"report={OUT}")
    print(f"bytes={OUT.stat().st_size}; cases={len(cases)}; incidents={len(incident_rows())}; selected_images=3")


if __name__ == "__main__":
    main()
