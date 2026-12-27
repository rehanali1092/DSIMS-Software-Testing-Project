"""Build the single CSC-422 Word report from checked-in DSIMS test records.

This script reads documentation and recorded evidence only. It never starts the SUT,
changes a fixture, or executes a test. Install python-docx in the ignored
testing/.local/report-tools directory before running it.
"""

from __future__ import annotations

import csv
import html
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTING = ROOT / "testing"
sys.path.insert(0, str(TESTING / ".local" / "report-tools"))

from PIL import Image  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.section import WD_ORIENT  # noqa: E402
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402

OUT = TESTING / "DSIMS_CSC422_Integrated_Test_Report.docx"
REPO_URL = "https://github.com/rehanali1092/DSIMS-Software-Testing-Project"
TESTED_REVISION = "22bb9da6d4b90c398989d33385b854019c8e219e"


def clean(s: str) -> str:
    s = html.unescape(s.replace("<br>", "; ").replace("<br/>", "; "))
    s = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"\1 [\2]", s)
    s = s.replace("**", "").replace("`", "").replace("\\_", "_")
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff]", "", s).strip()


def set_repeat_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    flag = OxmlElement("w:tblHeader")
    flag.set(qn("w:val"), "true")
    tr_pr.append(flag)


def add_table(doc: Document, headers: list[str], records: list[list[str]], font_pt=7.2) -> None:
    if not headers:
        return
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for i, value in enumerate(headers):
        table.rows[0].cells[i].text = clean(str(value))
    set_repeat_header(table.rows[0])
    for record in records:
        cells = table.add_row().cells
        for i in range(len(headers)):
            cells[i].text = clean(str(record[i])) if i < len(record) else ""
    for row_idx, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(1)
                for run in p.runs:
                    run.font.size = Pt(font_pt)
                    if row_idx == 0:
                        run.bold = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def split_table_row(line: str) -> list[str]:
    line = line.strip().strip("|")
    line = line.replace("\\|", "&#124;")
    return [clean(part) for part in line.split("|")]


def add_markdown(doc: Document, path: Path, heading_base=2, text_override=None) -> None:
    """Render existing Markdown, preserving separate input columns and code blocks."""
    lines = (text_override if text_override is not None else path.read_text(encoding="utf-8-sig")).splitlines()
    i = 0
    prose: list[str] = []

    def flush() -> None:
        if prose:
            doc.add_paragraph(clean(" ".join(prose)))
            prose.clear()

    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            flush()
            i += 1
            continue
        if line.lstrip().startswith("```"):
            flush()
            lang = line.strip()[3:]
            code = []
            i += 1
            while i < len(lines) and not lines[i].lstrip().startswith("```"):
                code.append(lines[i])
                i += 1
            if lang:
                doc.add_paragraph(f"Code: {lang}", style="Caption")
            p = doc.add_paragraph(style="Code Block")
            p.add_run("\n".join(code))
            i += 1
            continue
        if line.startswith("|"):
            flush()
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            if len(block) >= 2:
                headers = split_table_row(block[0])
                records = [split_table_row(x) for x in block[2:]]
                add_table(doc, headers, records, 6.8 if len(headers) > 7 else 7.2)
            continue
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            flush()
            level = min(4, heading_base + len(m.group(1)) - 1)
            doc.add_heading(clean(m.group(2)), level=level)
            i += 1
            continue
        if line.startswith("- ") or line.startswith("* "):
            flush()
            doc.add_paragraph(clean(line[2:]), style="List Bullet")
            i += 1
            continue
        m = re.match(r"^\d+\.\s+(.*)", line)
        if m:
            flush()
            doc.add_paragraph(clean(m.group(1)), style="List Number")
            i += 1
            continue
        prose.append(line.strip())
        i += 1
    flush()


def add_picture(doc: Document, path: Path, caption: str, max_w=9.7, max_h=6.7) -> None:
    with Image.open(path) as im:
        w, h = im.size
        im.verify()
    scale = min(max_w / (w / 96), max_h / (h / 96))
    width = min(max_w, (w / 96) * scale)
    height = min(max_h, (h / 96) * scale)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(width), height=Inches(height))
    c = doc.add_paragraph(caption, style="Caption")
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def para(doc: Document, text: str, style=None) -> None:
    doc.add_paragraph(text, style=style)


def csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def relative_evidence(value: str) -> str:
    if not value:
        return ""
    s = value.replace("\\", "/")
    marker = "/testing/"
    if marker in s:
        return "testing/" + s.split(marker, 1)[1]
    if s.startswith("testing/"):
        return s
    return s


def source_picture_paths() -> list[Path]:
    dirs = [
        TESTING / "evidence" / "environment" / "screenshots",
        TESTING / "black-box-testing" / "results",
        TESTING / "white-box-testing" / "results",
        TESTING / "non-functional" / "results",
    ]
    found = [p for folder in dirs if folder.exists() for p in folder.rglob("*.png")]
    return sorted(p for p in found if p.name not in {"favicon.png", "sort-arrow-sprite.png"})


def add_page_field(paragraph) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, end])


def main() -> None:
    statuses = csv_rows(TESTING / "black-box-testing" / "Black-Box-Case-Status.csv")
    bb_runs = csv_rows(TESTING / "black-box-testing" / "Black-Box-Test-Results.csv")
    wb_runs = csv_rows(TESTING / "white-box-testing" / "White-Box-Test-Results.csv")
    coverage = csv_rows(TESTING / "white-box-testing" / "White-Box-Coverage.csv")
    nfr = csv_rows(TESTING / "non-functional" / "NFR-Results.csv")
    acceptance = csv_rows(TESTING / "black-box-testing" / "System-Acceptance-Results.csv")
    rtm_text = (TESTING / "specifications" / "Test-Specification.md").read_text(encoding="utf-8")
    static_text = (TESTING / "static-testing" / "Static-Testing-Report.md").read_text(encoding="utf-8")
    incident_files = sorted((TESTING / "incidents").glob("INC-*.md"))
    incident_ids = set(re.findall(r"INC-\d{3}", "\n".join(p.read_text(encoding="utf-8") for p in incident_files)))
    static_ids = set(re.findall(r"\b(?:SR|DE|SC|DB)-\d{2}\b", static_text))
    req_ids = set(re.findall(r"^\| ((?:FR|DR|NFR)-[A-Z]?\d\d) \|", rtm_text, re.M))
    pictures = source_picture_paths()
    assert len(statuses) == 324 and len({r["Case ID"] for r in statuses}) == 324
    assert len(bb_runs) == 304 and len({r["Case ID"] for r in bb_runs}) == 300
    latest_wb = [r for r in wb_runs if r["Run ID"] == "wb-20261227-150039"]
    assert len(latest_wb) == 60
    assert len(req_ids) == 35 and len(incident_ids) == 20 and len(static_ids) == 48
    assert len(pictures) == 313, f"Expected 313 actual evidence images, found {len(pictures)}"
    for image in pictures:
        with Image.open(image) as im:
            im.verify()

    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = Inches(11.69), Inches(8.27)
    section.top_margin = Inches(0.63)
    section.bottom_margin = Inches(0.62)
    section.left_margin = Inches(0.70)
    section.right_margin = Inches(0.70)
    styles = doc.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(9.5)
    styles["Normal"].paragraph_format.space_after = Pt(4)
    for name, size in [("Title", 24), ("Heading 1", 16), ("Heading 2", 12), ("Heading 3", 10)]:
        styles[name].font.name = "Aptos Display"
        styles[name].font.size = Pt(size)
        styles[name].font.color.rgb = RGBColor(25, 54, 95)
    if "Code Block" not in styles:
        code = styles.add_style("Code Block", 1)
        code.font.name = "Consolas"
        code.font.size = Pt(7)
        code.paragraph_format.space_after = Pt(3)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.add_run("DSIMS CSC-422 | Evidence-based test report | Page ")
    add_page_field(footer)

    doc.add_heading("DSIMS Software Testing Project", 0)
    para(doc, "Integrated Test Documentation, Execution Results and SUT Quality Evaluation")
    add_table(doc, ["Document control", "Value"], [
        ["Document ID / version", "DSIMS-CSC422-REPORT-01 / 1.0"],
        ["Course / institution", "CSC-422 Software Testing / Namal University, Mianwali"],
        ["Group", "Rehan Ali; Muhammad Yasir"],
        ["Reporting checkpoint", "27 December 2026; based on the latest recorded owner-run batch"],
        ["Tested source revision", TESTED_REVISION],
        ["Approved plan SUT baseline", "5a7bed38b15f005bcc971c1848d5f8ddbd7f8448"],
        ["Repository", REPO_URL],
        ["Change history", "Version 1.0: initial integrated report compiled from existing recorded evidence; no SUT execution or verdict change."],
        ["Approval authority", "CSC-422 course reviewer/instructor; approval not recorded in this repository."],
        ["Status / approval", "Evidence-based checkpoint; Test Plan exit criteria not met; academic review pending"],
    ], 8.5)
    para(doc, "This report consolidates the six project document types required by the CCP in one Word file. Existing repository records remain the authoritative detailed sources for exact inputs, run logs and evidence. The ISO/IEC/IEEE 29119-3:2013 document structure is used for identification, scope, design, procedure, execution, incident and completion information; no standard text is reproduced.")
    para(doc, "Read every Pass/Fail against its approved expected result. No test was executed to create this Word file; all numerical outcomes below come from existing CSV/JSON evidence. Historical design-time 'not started' statements in reproduced source documents are superseded by the latest status registers.")
    doc.add_page_break()

    doc.add_heading("1. Navigation and evidence sources", 1)
    add_table(doc, ["Required record", "Repository source used in this report"], [
        ["Project Test Plan", "testing/Test-Plan.md"],
        ["Consolidated Test Specification and RTM", "testing/specifications/Test-Specification.md; testing/black-box-testing/Black-Box-Test-Cases.md; testing/white-box-testing/White-Box-Test-Design.md"],
        ["Test data and environment", "testing/fixtures/Synthetic-Test-Data.md; testing/environment/Test-Data-and-Readiness.md"],
        ["Test Execution Log", "testing/execution/Execution-Log.md; Black-Box-Test-Results.csv; Black-Box-Case-Status.csv; White-Box-Test-Results.csv; NFR-Results.csv"],
        ["Incident Reports", "testing/incidents/INC-001...INC-020 Markdown records"],
        ["Test Completion Report and quality evaluation", "testing/Test-Completion-Report.md"],
        ["Static review and proof", "testing/static-testing/Static-Testing-Report.md; three testing results/ folders; testing/evidence/environment/"],
    ])
    para(doc, "Basis documents reviewed: Project CSC-422 CCP Description.pdf (6 pages), ISO-IEC-IEEE-29119-3.pdf (2013 edition, 138 PDF pages), DSIMS_CSC422_SRS_v2.docx, Project_Report.docx, and the finalized integrated Test Plan. The PDF requirements control this report structure; the approved plan and clarified requirements control expected results. Original SRS v1.2 and a historical Postman export were not available. The basis PDFs/DOCX reside in the local basis folder, outside the public repository.")
    doc.add_heading("1.1 Executive result", 2)
    counts = Counter(r["Final Status"] for r in statuses)
    add_table(doc, ["Measure", "Recorded outcome"], [
        ["Black-box design and execution", f"324 designed; {counts['Pass']} Pass; {counts['Fail']} Fail; {counts['Blocked']} Blocked; {counts['Not Executed']} Not Executed; {counts['Pending']} Pending; 300 distinct attempted IDs, 304 run rows"],
        ["Static review", "48 findings: 14 requirements, 8 design, 18 source, 8 schema. Proposed corrections are documented, not implemented."],
        ["White-box", "60 latest mock-unit vectors: 54 Pass, 6 Fail; coverage shown in Section 8."],
        ["Incidents", "19 Open API incident groups for 40 Fail IDs; 1 separate Open unit-level observation. No post-fix retest/regression."],
        ["Non-functional", "Two bounded local checks Pass: QP-NFR01 p95 16.268 ms/1,000 ms limit; QP-NFR03 20/20 correct concurrent reads."],
        ["Quality judgement", "Useful verified behavior exists, but high-priority access/state/notification incidents and incomplete planned work prevent full acceptance."],
    ])

    doc.add_page_break()
    doc.add_heading("2. Project-level Test Plan", 1)
    para(doc, "The following is the approved plan's full repository text rendered into this single report. It defines objectives, scope, test items, approach/levels, roles, schedule, resources, risks, environment, entry/exit and deliverables. Its original wording is preserved even where later execution was partial.")
    add_markdown(doc, TESTING / "Test-Plan.md", 2)

    doc.add_page_break()
    doc.add_heading("3. Consolidated Test Specification and traceability", 1)
    para(doc, "This section contains the consolidated design/procedure specification and all exact-input black-box case tables. Separate columns for each specified input and the expected result are retained from the approved Markdown tables. Latest actual verdicts are in Section 8, never inferred from the design text.")
    add_markdown(doc, TESTING / "specifications" / "Test-Specification.md", 2)
    doc.add_heading("3.1 All 324 black-box case definitions", 2)
    add_markdown(doc, TESTING / "black-box-testing" / "Black-Box-Test-Cases.md", 3)

    doc.add_page_break()
    doc.add_heading("4. White-box Test Design Specification", 1)
    para(doc, "The two selected functions are updateIssueStatus() and submitFeedback(). The following approved design includes source code with line references, control-flow diagrams/connection matrices, complexity, independent paths, mocks and structural cases. Achieved coverage appears later with actual run evidence.")
    add_markdown(doc, TESTING / "white-box-testing" / "White-Box-Test-Design.md", 2)

    doc.add_page_break()
    doc.add_heading("5. Test data and test environment requirements", 1)
    para(doc, "All dynamic observations were from disposable local MongoDB dsims_csc422_test at 127.0.0.1:27018, with local backend/frontend on ports 5000/5173. The separate replica set supports guarded transactions and protects the existing database and live Azure deployment. Only synthetic accounts/issues were used. Runtime credentials and database files are private under testing/.local/ and are not report evidence.")
    add_table(doc, ["Fixture profile", "Known counts", "Reason for separate profile"], [
        ["core", "2 campuses; 4 departments; 15 students; 11 admins; 35 issues; 4 feedback; 8 notifications", "Known baseline for most case oracles and before/after state checks."],
        ["reporting", "Same account counts; 10 issues; 0 feedback/notifications", "Independent expected report totals and campus scope."],
        ["performance", "Same account counts; 1,000 issues; 0 feedback/notifications", "Bounded local p95 and concurrent-read measurements without changing core cases."],
    ])
    para(doc, "The following Phase 1 record is a historical readiness snapshot. Its statement that scenario fixture loading was then pending does not override the later owner-run fixture evidence and results.")
    add_markdown(doc, TESTING / "environment" / "Test-Data-and-Readiness.md", 2)
    doc.add_heading("5.1 Synthetic data definitions and reset rules", 2)
    add_markdown(doc, TESTING / "fixtures" / "Synthetic-Test-Data.md", 3)
    for p in sorted((TESTING / "evidence" / "environment" / "screenshots").glob("*.png")):
        add_picture(doc, p, "Actual local readiness screenshot: " + p.relative_to(ROOT).as_posix())

    doc.add_page_break()
    doc.add_heading("6. Static testing and review findings", 1)
    para(doc, "The 48 findings were produced without running the application. Finding identification and correction documentation are complete; correction implementation and dynamic confirmation are not. The report below retains original requirements/design/source/schema evidence and proposed correction text. These static IDs are separate from dynamic incident IDs.")
    add_markdown(doc, TESTING / "static-testing" / "Static-Testing-Report.md", 2)

    doc.add_page_break()
    doc.add_heading("7. Test execution log and deviations (Task 3)", 1)
    add_markdown(doc, TESTING / "execution" / "Execution-Log.md", 2)
    doc.add_heading("7.1 Latest status and actual observation for every black-box case", 2)
    para(doc, "Each row comes from the latest 324-case index joined to the append-only owner-run register. 'Observed HTTP/browser' is the recorded raw response marker. Blank failure reason on a Pass is not a fabricated observation; the linked JSON and image contain the actual details. Not Executed/Pending cases have no invented result.")
    run_index = {(r["Case ID"], r["Run ID"]): r for r in bb_runs}
    case_rows = []
    for r in statuses:
        run = run_index.get((r["Case ID"], r["Latest Run ID"]), {})
        case_rows.append([
            r["Case ID"], r["Technique"].split(". ", 1)[-1], r["Function"],
            r["Requirement IDs"], r["Final Status"], r["Latest Run ID"],
            r["Latest Run Date UTC"], run.get("HTTP Status or Browser", ""),
            r["Reason"] or "See recorded response/state", relative_evidence(r["Actual Result Evidence"]),
        ])
    add_table(doc, ["Case", "Technique", "Function", "Requirement(s)", "Status", "Run", "UTC date", "Observed HTTP / browser", "Recorded reason", "Evidence path"], case_rows, 6.1)

    doc.add_heading("7.2 White-box execution and selected-function coverage", 2)
    add_table(doc, ["Vector", "Function", "Status", "Failure reason", "Run", "Evidence"], [
        [r["Vector ID"], r["Function"], r["Status"], r["Failure Reason"] or "See Jest result",
         r["Run ID"], relative_evidence(r["Raw Result Evidence"])] for r in latest_wb
    ], 7.2)
    add_table(doc, ["Function", "Statements", "Branches", "Decision outcomes", "Raw coverage"], [
        [r["Function"], f"{r['Statements Covered']}/{r['Statements Total']} ({r['Statement Coverage Percent']}%)",
         f"{r['Branches Covered']}/{r['Branches Total']} ({r['Branch Coverage Percent']}%)",
         f"{r['Decision Outcomes Covered']}/{r['Decision Outcomes Total']} ({r['Decision Coverage Percent']}%)",
         relative_evidence(r["Raw Coverage Evidence"])]
        for r in coverage if r["Run ID"] == "wb-20261227-150039"
    ])
    for name in ["white-box-cases.png", "white-box-coverage.png"]:
        p = TESTING / "white-box-testing" / "results" / "wb-20261227-150039" / name
        add_picture(doc, p, "Actual latest Jest evidence: " + p.relative_to(ROOT).as_posix())

    doc.add_heading("7.3 Acceptance observation and non-functional measurements", 2)
    add_table(doc, ["ID", "Status", "Run / measured fact", "Evidence"], [
        [r.get("Check ID", ""), r["Status"],
         f"{r['Measured Samples']} measured samples; p95={r['p95 ms'] or 'not a criterion'} ms; threshold={r['Threshold ms'] or 'not defined'} ms",
         relative_evidence(r["Summary Evidence"])] for r in nfr
    ])
    if acceptance:
        add_table(doc, list(acceptance[0]), [[r.get(k, "") for k in acceptance[0]] for r in acceptance], 6.8)
    para(doc, "The two QP results apply only to their local synthetic measurements. AC-TRACK-01 is one team-run actual-browser tracking observation and is outside the 324 black-box IDs; it is not representative-user usability evidence.")

    doc.add_page_break()
    doc.add_heading("8. Incident reports and defect management (Task 3)", 1)
    para(doc, "Forty latest black-box Fail IDs are grouped into 19 Open API incident records; INC-020 is a separate Open unit observation awaiting API confirmation. The following records preserve unique ID, summary, reproduction, expected/actual result, provisional severity/priority, status and evidence. No application fix was made; confirmation retest and post-fix regression are Not Executed. Earlier case reruns are verdict clarifications, not post-fix retests.")
    for p in incident_files:
        doc.add_heading("Source: " + p.relative_to(ROOT).as_posix(), 2)
        add_markdown(doc, p, 3)

    doc.add_page_break()
    doc.add_heading("9. SUT Quality Evaluation (Task 4)", 1)
    completion = (TESTING / "Test-Completion-Report.md").read_text(encoding="utf-8")
    before_quality, quality = completion.split("## SUT quality evaluation (Task 4)", 1)
    add_markdown(doc, TESTING / "Test-Completion-Report.md", 2, quality)
    doc.add_heading("9.1 Requirement-to-execution evidence", 2)
    para(doc, "A requirement is counted below only if it appears in the black-box status CSV and has at least one attempted linked TC. This is a minimal trace indicator, not full requirement satisfaction. Other structural/QP evidence is stated separately.")
    rtm_ids = re.findall(r"^\| ((?:FR|DR|NFR)-[A-Z]?\d\d) \|", rtm_text, re.M)
    req_rows = []
    for req in rtm_ids:
        linked = [r for r in statuses if req in r["Requirement IDs"]]
        attempted = [r for r in linked if r["Final Status"] in {"Pass", "Fail", "Blocked"}]
        passed = [r for r in linked if r["Final Status"] == "Pass"]
        req_rows.append([req, str(len(linked)), str(len(attempted)), str(len(passed)),
                         "Partial linked evidence" if attempted else "No attempted linked TC"])
    add_table(doc, ["Requirement ID", "Linked TC", "Attempted TC", "Pass TC", "Interpretation"], req_rows)

    doc.add_page_break()
    doc.add_heading("10. Test Completion Report (Task 5)", 1)
    para(doc, "This section follows the ISO/IEC/IEEE 29119-3 completion-report topics: testing performed, plan deviations, completion evaluation, blockers, measures, residual risks, deliverables, reusable assets and lessons. It is the same incomplete checkpoint used by the repository, with no claim of full exit or sign-off.")
    add_markdown(doc, TESTING / "Test-Completion-Report.md", 2, before_quality)
    doc.add_heading("10.1 Deliverables and reusable assets", 2)
    para(doc, "Reusable assets: isolated fixture generator and guarded seed/verify/reset scripts; 324 exact-input case definitions; 35-ID RTM; two white-box mock vector sets and Jest harness; local API/browser runners; raw evidence and result indexes. The basis documents and private credential/database material are not part of the public repository. Incident Markdown records are the repository's versioned defect register; no separate external issue-tracker entries are claimed.")
    doc.add_heading("10.2 Lessons and outstanding decision", 2)
    para(doc, "Rate limits, fixture side effects such as last_login, clock-sensitive feedback rules and UI timeouts require controlled setup and precise evidence. API-response renderings must be labelled separately from real browser screenshots. The final acceptance decision remains open because the plan's exit criteria and planned levels/quality checks are incomplete and high-priority incidents remain unresolved.")

    doc.add_page_break()
    doc.add_heading("11. Actual screenshot evidence annex", 1)
    para(doc, f"This annex embeds all {len(pictures)} substantive existing PNG evidence images: environment/browser screenshots, labelled API-response renderings, and white-box result/coverage screenshots. Six small HTML coverage-site icons are excluded because they are interface assets, not test evidence. Every caption preserves the repository-relative path. Earlier run images remain historical evidence; current verdicts are in Section 7. The original full-resolution PNG can be opened from the same repository path.")
    for idx, picture in enumerate(pictures, 1):
        rel = picture.relative_to(ROOT).as_posix()
        if "evidence/environment/" in rel or "/ui-" in rel or "/TC-168/" in rel:
            kind = "Actual application/environment screenshot"
        elif "white-box-testing/" in rel:
            kind = "Actual Jest result or coverage screenshot"
        else:
            kind = "Rendered API evidence (not an application UI screenshot)"
        add_picture(doc, picture, f"E-{idx:03d} | {kind} | {rel}")
        if idx != len(pictures):
            doc.add_page_break()

    core = doc.core_properties
    core.title = "DSIMS CSC-422 Integrated Test Report"
    core.subject = "Test plan, specification, environment, execution, incidents, quality evaluation and evidence"
    core.author = "DSIMS CSC-422 project group"
    core.keywords = "DSIMS, CSC-422, ISO/IEC/IEEE 29119-3, testing"
    core.comments = "Compiled from recorded repository evidence; no test was executed by this generator."
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"Report: {OUT}")
    print(f"Black-box cases: {len(statuses)}; latest white-box vectors: {len(latest_wb)}; requirements: {len(req_ids)}")
    print(f"Static findings: {len(static_ids)}; incident IDs: {len(incident_ids)}; embedded actual evidence PNGs: {len(pictures)}")
    print(f"Bytes: {OUT.stat().st_size}")


if __name__ == "__main__":
    main()
