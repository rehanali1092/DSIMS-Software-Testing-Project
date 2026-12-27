"""Owner-run P-UI tracking scenario linked to TC-14/FR-I03; real UI screenshots.

This is a team-run system/acceptance observation, not representative-user usability.
It reads a synthetic student's own issue and never sends a mutation request.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from black_box_catalog import ROOT
from black_box_runner import (Blocked, LOCAL, RESULTS, by_id, issue_snapshot,
                              loopback, private_file, require_create_baseline)


CASE_ID = "AC-TRACK-01"
REGISTER = Path(__file__).resolve().parent / "System-Acceptance-Results.csv"
STATUS_LABELS = {"submitted": "Submitted", "under_review": "Under Review",
                 "in_progress": "In Progress", "resolved": "Resolved",
                 "closed": "Closed", "rejected": "Rejected"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--ack-setup", action="store_true")
    parser.add_argument("--credential-file", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        if not args.run or not args.ack_setup or not re.fullmatch(r"[A-Za-z0-9_-]{3,60}", args.run_id):
            raise Blocked("Use --run --ack-setup and a unique simple --run-id")
        output = RESULTS / args.run_id / CASE_ID
        if output.exists():
            raise Blocked("Evidence directory exists; use a new run ID")
        credentials = json.loads(private_file(args.credential_file).read_text(encoding="utf-8"))
        if credentials.get("profile") != "core":
            raise Blocked("Tracking scenario requires the isolated core fixture")
        before_state = issue_snapshot(credentials)
        require_create_baseline(before_state, credentials)
        import requests
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.support.ui import WebDriverWait

        frontend = loopback("http://localhost:5173")
        backend = loopback("http://127.0.0.1:5000")
        actor = "test26f980001@namal.edu.pk"
        owner_id = credentials["aliases"]["S-A1"]["id"]
        api = requests.Session()
        try:
            login = api.post(backend + "/auth/login", json={
                "email": actor, "password": credentials["password"]
            }, timeout=15, allow_redirects=False)
        except requests.RequestException as exc:
            raise Blocked(f"Local API login unavailable ({type(exc).__name__})") from exc
        if login.status_code != 200 or not login.json().get("token"):
            raise Blocked(f"Local API login returned HTTP {login.status_code}")
        api.headers["Authorization"] = "Bearer " + login.json()["token"]
        response = api.get(backend + "/issues/my", params={"page": 1, "limit": 10},
                           timeout=15, allow_redirects=False)
        if response.status_code != 200:
            raise Blocked(f"Local owner list returned HTTP {response.status_code}")
        rows = response.json().get("issues")
        if not isinstance(rows, list) or not rows:
            raise Blocked("Synthetic owner has no first-page issue to track")
        selected_id = rows[0]["_id"]
        detail = api.get(backend + f"/issues/{selected_id}", timeout=15, allow_redirects=False)
        if detail.status_code != 200:
            raise Blocked(f"Selected local issue detail returned HTTP {detail.status_code}")
        expected = detail.json()
        observed_owner = expected.get("student_id")
        if isinstance(observed_owner, dict):
            observed_owner = observed_owner.get("_id")
        if expected.get("_id") != selected_id or observed_owner != owner_id:
            raise Blocked("Selected API detail does not match the synthetic owner")

        driver_path = LOCAL / "tools" / "chromedriver-win64" / "chromedriver.exe"
        if not driver_path.exists():
            raise Blocked("Local ChromeDriver is absent")
        output.mkdir(parents=True, exist_ok=False)
        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1365,950")
        options.add_argument("--no-first-run")
        options.add_argument("--proxy-server=http://127.0.0.1:9")
        options.add_argument("--proxy-bypass-list=localhost;127.0.0.1")
        driver = webdriver.Chrome(service=Service(str(driver_path)), options=options)
        ui_error = None
        observed_title = observed_status = None
        stage = "login"
        try:
            wait = WebDriverWait(driver, 15)
            driver.get(frontend + "/login")
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="email"]'))).send_keys(actor)
            driver.find_element(By.CSS_SELECTOR, 'input[type="password"]').send_keys(credentials["password"])
            driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()
            wait.until(lambda d: "/student" in urlparse(d.current_url).path)
            stage = "own issue list"
            driver.get(frontend + "/student/issues")
            link = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR,
                f'a[href="/student/issues/{selected_id}"]')))
            driver.save_screenshot(str(output / "own-issues-list.png"))
            stage = "own issue detail"
            link.click()
            wait.until(lambda d: urlparse(d.current_url).path == f"/student/issues/{selected_id}")
            title = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".card h1")))
            observed_title = title.text
            observed_status = driver.find_element(By.CSS_SELECTOR, ".card .badge").text
            driver.save_screenshot(str(output / "own-issue-detail.png"))
        except Exception as exc:
            ui_error = f"{type(exc).__name__} at {stage}; path={urlparse(driver.current_url).path}"
            try:
                driver.save_screenshot(str(output / "blocked-screen.png"))
            except Exception:
                pass
        finally:
            driver.quit()

        after_state = issue_snapshot(credentials)
        unchanged = (by_id(before_state["issues"]) == by_id(after_state["issues"]) and
                     by_id(before_state["notifications"]) == by_id(after_state["notifications"]))
        expected_status = STATUS_LABELS.get(expected.get("status"))
        verdict = ("Blocked" if ui_error else "Pass" if observed_title == expected.get("title") and
                   observed_status == expected_status and unchanged else "Fail")
        if verdict == "Blocked":
            reason = ui_error or "Browser operation did not complete"
        elif verdict == "Fail":
            reason = f"UI title/status or read-only state mismatch; state unchanged={unchanged}"
        else:
            reason = ""
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT.parent, text=True).strip()
        source_state = subprocess.check_output(
            ["git", "status", "--short", "--", "backend", "frontend"], cwd=ROOT.parent, text=True).strip()
        record = {
            "scenario_id": CASE_ID, "level": "system and team-run acceptance observation",
            "basis": "P-UI; TC-14; FR-I03", "status": verdict, "reason": reason,
            "captured_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_revision": revision, "source_worktree_state": source_state or "clean",
            "fixture_run_id": credentials["run_id"], "fixture_reference": credentials["reference"],
            "actor_email": actor, "selected_issue_id": selected_id,
            "expected_title": expected.get("title"), "actual_ui_title": observed_title,
            "expected_status_label": expected_status, "actual_ui_status_label": observed_status,
            "issue_and_notification_state_unchanged": unchanged,
            "screenshots": sorted(path.name for path in output.glob("*.png")),
        }
        (output / "ui-evidence.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        with REGISTER.open("a", encoding="utf-8", newline="") as handle:
            csv.writer(handle).writerow([
                args.run_id, CASE_ID, verdict, record["captured_at_utc"], revision,
                credentials["reference"], selected_id, reason,
                str(output / "ui-evidence.json"),
                "; ".join(str(output / name) for name in record["screenshots"]),
            ])
        print(f"{CASE_ID}: {verdict}; {reason}; actual UI screenshots and record in {output}")
        return 0 if verdict == "Pass" else 1 if verdict == "Fail" else 2
    except (Blocked, KeyError, ValueError, OSError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
