"""After an authorized Jest run, calculate selected-function coverage and screenshot it."""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

TESTING = Path(__file__).resolve().parent.parent
LOCAL = TESTING / ".local"
RESULTS = Path(__file__).resolve().parent / "results"
CASE_LOG = Path(__file__).resolve().parent / "White-Box-Test-Results.csv"
COVERAGE_LOG = Path(__file__).resolve().parent / "White-Box-Coverage.csv"

TARGETS = {
    "issues.controller.js": ("updateIssueStatus()", 286, 391, [292, 296, 300, 305, 307, 316, 321, 327, 333, 334, 342, 343, 350, 356]),
    "feedback.controller.js": ("submitFeedback()", 11, 150, [23, 27, 31, 37, 42, 43, 51, 54, 61, 68, 77, 85, 120]),
}


def counts(file: dict, start: int, end: int, decision_lines: list[int]) -> dict:
    statements = [int(value) for key, value in file["s"].items()
                  if start <= file["statementMap"][key]["start"]["line"] <= end]
    branches = [int(hit) for key, values in file["b"].items()
                if start <= file["branchMap"][key]["loc"]["start"]["line"] <= end
                for hit in values]
    sc = sum(hit > 0 for hit in statements)
    bc = sum(hit > 0 for hit in branches)
    decisions = {}
    for key, meta in file["branchMap"].items():
        line = meta["loc"]["start"]["line"]
        if meta.get("type") == "if" and line in decision_lines and len(file["b"][key]) == 2:
            decisions[line] = [int(hit) for hit in file["b"][key]]
    missing = sorted(set(decision_lines) - set(decisions))
    dc = sum(hit > 0 for outcomes in decisions.values() for hit in outcomes)
    dt = 2 * len(decision_lines)
    return {"statements_covered": sc, "statements_total": len(statements),
            "statement_coverage_pct": round(100 * sc / len(statements), 2) if statements else None,
            "branches_covered": bc, "branches_total": len(branches),
            "branch_coverage_pct": round(100 * bc / len(branches), 2) if branches else None,
            "decision_outcomes_covered": dc if not missing else None,
            "decision_outcomes_total": dt if not missing else None,
            "decision_coverage_pct": round(100 * dc / dt, 2) if not missing else None,
            "unmapped_decision_lines": missing}


def case_outcome(item: dict) -> tuple[str, str]:
    status = {"passed": "Pass", "failed": "Fail", "pending": "Not Executed"}.get(item.get("status"), "Blocked")
    reason = " | ".join(item.get("failureMessages", [])) if status == "Fail" else ""
    if "Unknown fixture override" in reason:
        return "Blocked", "Test harness could not prepare the vector: " + reason
    return status, reason


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]{3,60}", args.run_id):
        raise SystemExit("Invalid run ID")
    output = (RESULTS / args.run_id).resolve()
    if not output.is_relative_to(RESULTS.resolve()):
        raise SystemExit("Run path outside testing/white-box-testing/results")
    coverage = json.loads((output / "coverage" / "coverage-final.json").read_text(encoding="utf-8"))
    result = json.loads((output / "jest-results.json").read_text(encoding="utf-8"))
    revision = (output / "source-revision.txt").read_text(encoding="utf-8").strip()
    source_state_path = output / "source-worktree.txt"
    source_state = (source_state_path.read_text(encoding="utf-8").strip() or "clean") if source_state_path.exists() else "unrecorded (legacy wrapper)"
    selected = {}
    for filename, (name, start, end, decision_lines) in TARGETS.items():
        matches = [item for key, item in coverage.items() if key.replace("\\", "/").endswith("/backend/controllers/" + filename)]
        if len(matches) != 1:
            raise SystemExit(f"Expected one coverage entry for {filename}; found {len(matches)}")
        selected[name] = counts(matches[0], start, end, decision_lines)
    record = {"run_id": args.run_id, "captured_at_utc": datetime.now(timezone.utc).isoformat(),
              "source_revision": revision, "source_worktree_state": source_state,
              "num_total_tests": result.get("numTotalTests"), "num_passed_tests": result.get("numPassedTests"),
              "num_failed_tests": result.get("numFailedTests"), "selected_functions": selected,
              "method": "Istanbul statement/branch counters within selected handler lines; decision coverage counts both outcomes of the 14 U or 13 F if nodes when each source line maps uniquely. U8 true is infeasible and remains in the theoretical denominator. Unmapped lines produce no decision percentage."}
    (output / "selected-coverage.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    with COVERAGE_LOG.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        for name, entry in selected.items():
            writer.writerow([args.run_id, revision, name, entry["statements_covered"],
                             entry["statements_total"], entry["statement_coverage_pct"],
                             entry["branches_covered"], entry["branches_total"],
                             entry["branch_coverage_pct"], entry["decision_outcomes_covered"],
                             entry["decision_outcomes_total"], entry["decision_coverage_pct"],
                             ";".join(map(str, entry["unmapped_decision_lines"])),
                             str(output / "coverage" / "coverage-final.json")])
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service

    driver_path = LOCAL / "tools" / "chromedriver-win64" / "chromedriver.exe"
    if not driver_path.exists():
        raise SystemExit("ChromeDriver absent; coverage screenshot was not captured")
    rows = "".join(f"<tr><td>{html.escape(name)}</td><td>{entry['statements_covered']}/{entry['statements_total']} ({entry['statement_coverage_pct']}%)</td><td>{entry['branches_covered']}/{entry['branches_total']} ({entry['branch_coverage_pct']}%)</td><td>{entry['decision_outcomes_covered']}/{entry['decision_outcomes_total']} ({entry['decision_coverage_pct']}%)</td></tr>" for name, entry in selected.items())
    page = f"<html><meta charset='utf-8'><style>body{{font:18px Arial;margin:30px}}td,th{{border:1px solid #aaa;padding:10px}}table{{border-collapse:collapse}}</style><h1>DSIMS actual white-box run {html.escape(args.run_id)}</h1><p>Source: {html.escape(revision)} ({html.escape(source_state)})</p><p>Jest: {record['num_passed_tests']} passed, {record['num_failed_tests']} failed, {record['num_total_tests']} total.</p><table><tr><th>Selected function</th><th>Statements</th><th>Branches</th><th>Decision outcomes</th></tr>{rows}</table><p>{html.escape(record['method'])}</p></html>"
    assertions = [item for suite in result.get("testResults", []) for item in suite.get("assertionResults", [])]
    case_rows = "".join(
        f"<tr><td>{html.escape(item.get('title', '').split(':', 1)[0])}</td>"
        f"<td>{html.escape(case_outcome(item)[0])}</td>"
        f"<td>{html.escape(case_outcome(item)[1][:180])}</td></tr>"
        for item in assertions
    )
    cases_page = f"<html><meta charset='utf-8'><style>body{{font:14px Arial;margin:20px}}td,th{{border:1px solid #aaa;padding:5px;vertical-align:top}}table{{border-collapse:collapse;width:100%}}</style><h1>Actual Jest case results — {html.escape(args.run_id)}</h1><p>Source: {html.escape(revision)}. Raw output: jest-results.json.</p><table><tr><th>Vector ID</th><th>Status</th><th>Failure excerpt, if any</th></tr>{case_rows}</table></html>"
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1400,950")
    options.add_argument("--proxy-server=http://127.0.0.1:9")
    options.add_argument("--proxy-bypass-list=localhost;127.0.0.1")
    browser = webdriver.Chrome(service=Service(str(driver_path)), options=options)
    try:
        browser.get("data:text/html;charset=utf-8," + quote(page))
        if not browser.save_screenshot(str(output / "white-box-coverage.png")):
            raise SystemExit("Coverage browser screenshot was not saved")
        browser.get("data:text/html;charset=utf-8," + quote(cases_page))
        browser.set_window_size(1500, min(8000, max(950, browser.execute_script("return document.body.scrollHeight") + 80)))
        if not browser.save_screenshot(str(output / "white-box-cases.png")):
            raise SystemExit("Case-result browser screenshot was not saved")
    finally:
        browser.quit()
    with CASE_LOG.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        for item in assertions:
            vector_id = item.get("title", "").split(":", 1)[0]
            status, reason = case_outcome(item)
            function = "updateIssueStatus()" if vector_id.startswith("WI-") else "submitFeedback()" if vector_id.startswith("WF-") else "Unknown"
            fixture = "../fixtures/white-box-fixtures/update-issue-status.json" if vector_id.startswith("WI-") else "../fixtures/white-box-fixtures/submit-feedback.json"
            writer.writerow([args.run_id, vector_id, function, fixture, "White-Box-Test-Design.md",
                             record["captured_at_utc"], revision, status, reason,
                             str(output / "jest-results.json"), str(output / "white-box-cases.png")])
    print(f"Captured actual selected-function coverage and case-result screenshots in {output}")


if __name__ == "__main__":
    main()
