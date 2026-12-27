"""TC-168/169 browser operations and actual UI screenshots; runs only with --run."""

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

from black_box_catalog import ROOT, literal, read_cases
from black_box_runner import (Blocked, LOCAL, RESULTS, RESULT_LOG, by_id,
                              issue_snapshot, loopback, private_file,
                              require_create_baseline, write_cleanup_allowlist)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=["TC-168", "TC-169"], default="TC-168")
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--ack-setup", action="store_true")
    parser.add_argument("--frontend-url", default="http://localhost:5173")
    parser.add_argument("--api-url", default="http://127.0.0.1:5000")
    parser.add_argument("--credential-file", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        if not args.run or not args.ack_setup:
            raise Blocked("Browser case requires --run and --ack-setup after core restoration")
        if not re.fullmatch(r"[A-Za-z0-9_-]{3,60}", args.run_id):
            raise Blocked("Use a simple unique run ID")
        frontend = loopback(args.frontend_url)
        backend = loopback(args.api_url)
        if urlparse(frontend).port != 5173 or urlparse(backend).port != 5000:
            raise Blocked("Browser cases require local frontend 5173 and backend 5000")
        credentials = json.loads(private_file(args.credential_file).read_text(encoding="utf-8"))
        if credentials.get("profile") != "core":
            raise Blocked("Browser cases require the isolated core profile")
        output = RESULTS / args.run_id / args.case
        if output.exists():
            raise Blocked(f"Evidence directory already exists for {args.case}; use a new run ID")
        case = read_cases()[args.case]
        row = case.inputs
        import requests
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.common.action_chains import ActionChains
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.support.ui import Select, WebDriverWait

        actor = literal(row["Actor Email"])
        api = requests.Session()
        try:
            login = api.post(backend + "/auth/login", json={"email": actor, "password": credentials["password"]}, timeout=15, allow_redirects=False)
        except requests.RequestException as exc:
            raise Blocked(f"Local student login did not complete ({type(exc).__name__})") from exc
        if login.status_code != 200 or not login.json().get("token"):
            raise Blocked("Synthetic student login unavailable")
        token = login.json()["token"]
        api.headers["Authorization"] = "Bearer " + token

        def own_issues():
            response = api.get(backend + "/issues/my", params={"page": 1, "limit": 100}, timeout=15, allow_redirects=False)
            response.raise_for_status()
            return response.json()["issues"]

        before = own_issues()
        before_state = issue_snapshot(credentials)
        require_create_baseline(before_state, credentials)
        title = literal(row["Title"])
        prior_ids = {item["_id"] for item in before}
        driver_path = LOCAL / "tools" / "chromedriver-win64" / "chromedriver.exe"
        if not driver_path.exists():
            raise Blocked("ChromeDriver is absent")
        output.mkdir(parents=True, exist_ok=False)
        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1365,950")
        options.add_argument("--no-first-run")
        # Any non-loopback request must fail through this deliberately closed proxy.
        options.add_argument("--proxy-server=http://127.0.0.1:9")
        options.add_argument("--proxy-bypass-list=localhost;127.0.0.1")
        driver = webdriver.Chrome(service=Service(str(driver_path)), options=options)
        action_error = None
        issue_post_statuses = []
        stage = "opening login page"
        try:
            wait = WebDriverWait(driver, 15)
            driver.get(frontend + "/login")
            stage = "filling login form"
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="email"]'))).send_keys(actor)
            driver.find_element(By.CSS_SELECTOR, 'input[type="password"]').send_keys(credentials["password"])
            stage = "waiting for student dashboard after login"
            driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()
            wait.until(lambda d: "/student" in d.current_url)
            submissions = 1 if args.case == "TC-168" else 2
            for step in range(1, submissions + 1):
                stage = f"loading issue form for submission {step}"
                driver.get(frontend + "/student/issues/new")
                department_value = literal(row["Department ID"])
                wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, f'select[name="department_id"] option[value="{department_value}"]'))
                stage = f"filling issue form for submission {step}"
                for name, column in {"title": "Title", "description": "Description"}.items():
                    driver.find_element(By.CSS_SELECTOR, f'[name="{name}"]').send_keys(literal(row[column]))
                for name, column in {"primary_category": "Primary Category", "subcategory": "Subcategory", "priority": "Priority", "department_id": "Department ID"}.items():
                    if name == "subcategory":
                        sub_value = literal(row[column])
                        wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, f'select[name="subcategory"] option[value="{sub_value}"]'))
                    Select(driver.find_element(By.CSS_SELECTOR, f'select[name="{name}"]')).select_by_value(literal(row[column]))
                checkbox = driver.find_element(By.CSS_SELECTOR, 'input[name="is_anonymous"]')
                if checkbox.is_selected() != literal(row["Anonymous"]):
                    checkbox.click()
                driver.save_screenshot(str(output / f"before-submit-{step}.png"))
                button = driver.find_element(By.CSS_SELECTOR, 'form button[type="submit"]')
                driver.execute_script("""
                  window.__ccpIssuePostStatuses = [];
                  if (!window.__ccpIssuePostObserver) {
                    const originalOpen = XMLHttpRequest.prototype.open;
                    const originalSend = XMLHttpRequest.prototype.send;
                    XMLHttpRequest.prototype.open = function(method, url, ...rest) {
                      this.__ccpMethod = method;
                      this.__ccpPath = new URL(url, location.href).pathname;
                      return originalOpen.call(this, method, url, ...rest);
                    };
                    XMLHttpRequest.prototype.send = function(...args) {
                      this.addEventListener('loadend', function() {
                        if (this.__ccpMethod === 'POST' && this.__ccpPath === '/issues') {
                          window.__ccpIssuePostStatuses.push(this.status);
                        }
                      });
                      return originalSend.apply(this, args);
                    };
                    window.__ccpIssuePostObserver = true;
                  }
                """)
                stage = f"waiting for submission {step} result"
                if args.case == "TC-168":
                    ActionChains(driver).double_click(button).perform()
                else:
                    button.click()
                wait.until(lambda d: urlparse(d.current_url).path == "/student/issues" or "Failed to submit issue" in d.page_source)
                issue_post_statuses.extend(driver.execute_script("return window.__ccpIssuePostStatuses || []"))
                driver.save_screenshot(str(output / f"after-submit-{step}.png"))
        except Exception as exc:
            try:
                issue_post_statuses.extend(driver.execute_script("return window.__ccpIssuePostStatuses || []"))
            except Exception:
                pass
            action_error = (f"{type(exc).__name__} while {stage}; "
                            f"current path={urlparse(driver.current_url).path}; "
                            f"POST /issues statuses={issue_post_statuses}")
        finally:
            try:
                driver.save_screenshot(str(output / "final-screen.png"))
            except Exception as exc:
                action_error = action_error or f"Final screenshot failed ({type(exc).__name__})"
            driver.quit()
        try:
            after = own_issues()
        except Exception as exc:
            after = []
            action_error = action_error or f"Post-action owner list unavailable ({type(exc).__name__})"
        state_observation = None
        try:
            after_state = issue_snapshot(credentials)
            added_issues = sorted(set(by_id(after_state["issues"])) - set(by_id(before_state["issues"])))
            added_notices = sorted(set(by_id(after_state["notifications"])) - set(by_id(before_state["notifications"])))
            state_observation = {"issues_before": len(before_state["issues"]),
                                 "issues_after": len(after_state["issues"]),
                                 "notifications_before": len(before_state["notifications"]),
                                 "notifications_after": len(after_state["notifications"]),
                                 "created_issue_ids": added_issues,
                                 "created_notification_ids": added_notices}
            state_observation["cleanup_allowlist"] = write_cleanup_allowlist(
                args.case, args.run_id, credentials, state_observation)
        except (Blocked, OSError) as exc:
            action_error = action_error or f"Post-action fixture observation unavailable ({exc})"
            state_observation = {"observation_error": str(exc)}
        new_matching = [item for item in after if item.get("_id") not in prior_ids and item.get("title") == title]
        expected_new = 1 if args.case == "TC-168" else 2
        verdict = "Blocked" if action_error else (
            "Pass" if len(new_matching) == expected_new and len(after) - len(before) == expected_new and
            len(state_observation["created_issue_ids"]) == expected_new else "Fail")
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT.parent, text=True).strip()
        source_state = subprocess.check_output(["git", "status", "--short", "--", "backend", "frontend"], cwd=ROOT.parent, text=True).strip()
        reason = ("Browser action or setup did not complete: " + action_error if action_error else
                  f"Expected {expected_new} new owner issue(s); observed {len(new_matching)} matching and {len(after) - len(before)} total new" if verdict == "Fail" else "")
        record = {"case_id": args.case, "source_specification": "testing/black-box-testing/Black-Box-Test-Cases.md",
                  "technique": case.technique, "function": case.function, "requirements": case.requirements,
                  "captured_at_utc": datetime.now(timezone.utc).isoformat(),
                  "source_revision": revision, "source_worktree_state": source_state or "clean", "fixture_run_id": credentials["run_id"],
                  "reference": credentials["reference"], "before_count": len(before), "after_count": len(after),
                  "new_matching_issue_ids": [item["_id"] for item in new_matching],
                  "state_observation": state_observation,
                  "issue_post_statuses": issue_post_statuses,
                  "action_error": action_error, "status": verdict, "failure_or_block_reason": reason,
                  "screenshots": sorted(item.name for item in output.glob("*.png"))}
        (output / "ui-evidence.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
        with RESULT_LOG.open("a", encoding="utf-8", newline="") as handle:
            csv.writer(handle).writerow([args.run_id, args.case, case.technique, case.function,
                                         case.requirements, record["captured_at_utc"], revision,
                                         "core", credentials["reference"], "browser", verdict, reason,
                                         str(output / "ui-evidence.json"), "; ".join(str(output / name) for name in record["screenshots"])])
        print(f"{args.case}: {verdict}; {reason}; actual UI screenshots and record in {output}")
        return 0 if verdict == "Pass" else 2 if verdict == "Blocked" else 1
    except (Blocked, KeyError, ValueError, OSError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
