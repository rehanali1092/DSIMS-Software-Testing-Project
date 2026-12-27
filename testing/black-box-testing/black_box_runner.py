"""One-case-at-a-time DSIMS black-box API runner. No network call on import/describe.

This runner records actual responses and a browser screenshot of a *labelled API
evidence page*. It does not claim that page is an application UI screenshot.
Complex business oracles need the specified before/after database observation;
an HTTP-only response is therefore never automatically recorded as Pass.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import subprocess
import sys
import unittest
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote, urlparse

from black_box_catalog import MISSING, ROOT, literal, read_cases

REPO = ROOT.parent
LOCAL = ROOT / ".local"
RESULTS = Path(__file__).resolve().parent / "results"
RESULT_LOG = Path(__file__).resolve().parent / "Black-Box-Test-Results.csv"
ISSUE_OBSERVER = Path(__file__).resolve().parent / "observe_issue_state.cjs"
STUDENT_OBSERVER = Path(__file__).resolve().parent / "observe_student_state.cjs"
ADMIN_OBSERVER = Path(__file__).resolve().parent / "observe_admin_state.cjs"
FEEDBACK_OBSERVER = Path(__file__).resolve().parent / "observe_feedback_state.cjs"
BODY_FIELDS = {
    "registerStudent": {"Email": "email", "Student ID": "student_id", "Name": "name", "Password": "password", "Campus ID": "campus_id", "Department ID": "department_id", "Semester": "semester", "Contact No.": "contact_no"},
    "loginUser": {"Email": "email", "Password": "password"},
    "createIssue": {"Title": "title", "Description": "description", "Primary Category": "primary_category", "Subcategory": "subcategory", "Priority": "priority", "Department ID": "department_id", "Anonymous": "is_anonymous"},
    "createAdmin": {"Name": "name", "New Email": "email", "Password": "password", "Role": "role", "Campus ID": "campus_id", "Department ID": "department_id"},
    "updateIssueStatus": {"New Status": "new_status", "Resolution Summary": "resolution_summary", "Rejection Reason": "message"},
    "reopenIssue": {"Reason": "reason"},
    "submitFeedback": {"Rating": "rating", "Review Flag": "flag_for_review", "Actually Resolved": "was_actually_resolved", "Comment": "comment"},
    "resetPassword": {"New Password": "new_password"},
    "adminEditIssue": {"Title": "title", "Description": "description", "Edit Reason": "edit_reason"},
    "updateOwnIssue": {"Title": "title", "Description": "description"},
    "superAdminDeleteIssue": {"Delete Reason": "delete_reason"},
    "reviewFeedback": {"Review Notes": "super_admin_notes"},
    "updateAdminStatus": {"New Status": "new_status", "Reason": "reason"},
    "rejectStudent": {"Rejection Reason": "reject_reason"},
    "forgotPassword": {"Email": "email"},
}
PARAM_FIELDS = {"issue_id": "Issue ID", "feedback_id": "Feedback ID", "admin_id": "Target Admin ID", "student_id": "Student DB ID", "id": "Notification ID", "token": "Token Reference"}
SPECIAL = {"TC-168": "Use ui_case_168.py; one filled form and one double-click.",
           "TC-170": "Pending: same-operation API replay identity is not approved."}


class Blocked(RuntimeError):
    pass


def loopback(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost"} or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise Blocked("Only an HTTP loopback URL is allowed")
    if parsed.port not in {5000, 5173}:
        raise Blocked("Use the dedicated local backend on port 5000 or frontend on 5173")
    return url.rstrip("/")


def private_file(path: Path) -> Path:
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(LOCAL.resolve()):
        raise Blocked("Credentials and tokens must remain under ignored testing/.local/")
    return resolved


def value(raw: str, credentials: dict, reference: datetime):
    text = raw.strip().strip("`")
    if text == "credentialFile#/password":
        return credentials["password"]
    if text.startswith("credentialFile#/tokens/"):
        parts = text.split("/")
        if len(parts) != 4 or parts[3] != "value":
            raise Blocked(f"Unsupported private token reference: {text}")
        return credentials["tokens"][parts[2]]["value"]
    match = re.fullmatch(r"ISO\(T([+-])(\d+)([dhs])\)", text)
    if match:
        unit = {"d": "days", "h": "hours", "s": "seconds"}[match.group(3)]
        delta = timedelta(**{unit: int(match.group(2))})
        return (reference + (delta if match.group(1) == "+" else -delta)).isoformat().replace("+00:00", "Z")
    return literal(raw)


def build(case, credentials: dict, reference: datetime):
    """Build exactly one HTTP request from the selected approved table row."""
    if case.case_id in SPECIAL:
        raise Blocked(SPECIAL[case.case_id])
    function = case.function.split("(", 1)[0]
    route = re.search(r"`(GET|POST|PATCH|DELETE) ([^`]+)`", case.route_note)
    if not route:
        raise Blocked("No unambiguous route in case table")
    method, path = route.groups()
    if function == "protect":
        operation = case.inputs.get("Operation", "")
        m = re.search(r"(GET|POST) (/[^ ]+)", operation)
        if not m:
            raise Blocked("Protected-operation route requires its exact row operation")
        method, path = m.groups()
    if case.case_id == "TC-169":
        raise Blocked("Two separate submissions require a dedicated multi-operation procedure; no single-request assertion is valid")
    for param, label in PARAM_FIELDS.items():
        if f":{param}" in path:
            raw = case.inputs.get(label)
            if raw is None:
                raise Blocked(f"Missing route parameter {label}")
            parsed = value(raw, credentials, reference)
            if parsed is MISSING:
                raise Blocked(f"Unresolved route parameter {label}")
            path = path.replace(f":{param}", quote(str(parsed), safe=""))
    body = {}
    for label, key in BODY_FIELDS.get(function, {}).items():
        if label in case.inputs:
            parsed = value(case.inputs[label], credentials, reference)
            if parsed is not MISSING:
                body[key] = parsed
    query = {}
    if function == "getIssueCountByStatus":
        for label, key in {"Campus Filter": "campus_id", "From": "from", "To": "to"}.items():
            parsed = value(case.inputs[label], credentials, reference)
            if parsed is not MISSING:
                query[key] = parsed
    actor = literal(case.inputs.get("Actor Email", "Omitted"))
    if function == "loginUser" or (function == "protect" and method == "POST"):
        actor = MISSING
        if function == "protect":
            body = {"email": value(case.inputs["Actor Email"], credentials, reference),
                    "password": value(case.inputs["Password"], credentials, reference)}
    if function == "getMyNotifications":
        parsed = value(case.inputs.get("Unread Only", "true"), credentials, reference)
        query["unread"] = str(parsed).lower()
    if function == "resetPassword" and "token" not in path:
        raise Blocked("Reset route token missing")
    return {"function": function, "method": method, "path": path.split(" ")[0].split("?")[0], "body": body,
            "query": query, "actor": None if actor is MISSING else actor}


class HttpPrecheck(unittest.TestCase):
    """A narrow unittest assertion; it is never the full business oracle."""

    def __init__(self, desired: str, status: int):
        super().__init__(methodName="runTest")
        self.desired, self.status = desired, status

    def runTest(self):
        if self.desired == "deny":
            self.assertGreaterEqual(self.status, 400)
            self.assertLess(self.status, 500)
        elif self.desired == "allow":
            self.assertGreaterEqual(self.status, 200)
            self.assertLess(self.status, 300)


def assess_read_only(case, request: dict, status_code: int, body, credentials: dict):
    """Return a full verdict only for exact, observable read/auth oracles."""
    number = int(case.case_id[3:])
    if not (5 <= number <= 18 or 23 <= number <= 35 or 44 <= number <= 48 or number in {297, 298}):
        return None
    if number in {1, 2, 3, 4}:
        return None
    valid_login_roles = {5: "student", 6: "department_admin", 7: "management", 8: "super_admin"}
    if number in valid_login_roles:
        good = (status_code == 200 and isinstance(body, dict) and isinstance(body.get("token"), str)
                and body.get("user", {}).get("email") == request["body"]["email"]
                and body.get("user", {}).get("role") == valid_login_roles[number])
        return ("Pass", "") if good else ("Fail", f"Expected successful {valid_login_roles[number]} login and matching token/user; observed HTTP {status_code}")
    if 9 <= number <= 13 or number == 298:
        good = 400 <= status_code < 500 and isinstance(body, dict) and not body.get("token") and not body.get("user")
        return ("Pass", "") if good else ("Fail", f"Expected denied login with no usable session; observed HTTP {status_code}")
    if number in {14, 16}:
        wanted = literal(case.inputs["Issue ID"])
        good = status_code == 200 and isinstance(body, dict) and body.get("_id") == wanted and body.get("status") == literal(case.inputs["Issue Status"])
        if number == 16:
            student = body.get("student_id", {}) if isinstance(body, dict) else {}
            good = good and isinstance(student, dict) and student.get("name") == "Anonymous" and student.get("student_id") == "HIDDEN" and student.get("_id") is None
        return ("Pass", "") if good else ("Fail", f"Expected scoped issue {wanted} with stated status/privacy; observed HTTP {status_code}")
    if number in {15, 17, 18}:
        good = 400 <= status_code < 500 and isinstance(body, dict) and "_id" not in body
        return ("Pass", "") if good else ("Fail", f"Expected foreign issue denial without issue body; observed HTTP {status_code}")
    expected_reports = {
        23: {"submitted": 1, "under_review": 1, "in_progress": 1, "resolved": 1, "closed": 1, "rejected": 1},
        24: {"submitted": 3, "under_review": 1, "in_progress": 2, "resolved": 2, "closed": 1, "rejected": 1},
        25: {"submitted": 2, "in_progress": 1, "resolved": 1},
        26: {"submitted": 2, "resolved": 2},
    }
    if number in expected_reports:
        actual = {row.get("_id"): row.get("count") for row in body} if isinstance(body, list) else None
        good = status_code == 200 and actual == expected_reports[number]
        return ("Pass", "") if good else ("Fail", f"Expected report counts {expected_reports[number]}, observed HTTP {status_code} and {actual}")
    if number == 27:
        if 400 <= status_code < 500 and isinstance(body, dict) and not any(
            key in body for key in ("counts", "results", "data")
        ):
            return ("Pass", "")
        actual = {row.get("_id"): row.get("count") for row in body} if isinstance(body, list) else None
        if actual is not None:
            own_campus = actual == expected_reports[23]
            detail = ("returned own-campus counts instead of rejecting the filter; no C-B counts observed"
                      if own_campus else f"returned report counts {actual} for a rejected filter")
            return ("Fail", f"Unauthorized foreign-campus filter was not rejected: {detail}; HTTP {status_code}")
        return ("Blocked", f"Foreign-campus filter response needs manual rejection review; HTTP {status_code}")
    if number in {28, 33}:
        good = 400 <= status_code < 500 and isinstance(body, dict) and not any(key in body for key in ("feedbacks", "admins", "issues"))
        return ("Pass", "") if good else ("Fail", f"Expected access denial without report/feedback data; observed HTTP {status_code}")
    if number == 29:
        expected_id = literal(case.inputs["Existing Feedback ID"])
        actual = body.get("feedback", {}) if isinstance(body, dict) else {}
        good = status_code == 200 and isinstance(actual, dict) and actual.get("_id") == expected_id and "super_admin_notes" not in actual
        return ("Pass", "") if good else ("Fail", f"Expected own feedback {expected_id} without super-admin notes; observed HTTP {status_code}")
    if number in {30, 31}:
        good = status_code == 404 and isinstance(body, dict) and "feedback" not in body
        return ("Pass", "") if good else ("Fail", f"Expected no exposed feedback record; observed HTTP {status_code}")
    if number == 32:
        rows = body.get("feedbacks") if isinstance(body, dict) else None
        good = status_code == 200 and isinstance(rows, list) and all(isinstance(row, dict) and row.get("student_id") is None and "super_admin_notes" not in row for row in rows)
        return ("Pass", "") if good else ("Fail", f"Expected admin feedback without student identity/notes; observed HTTP {status_code}")
    if number in {34, 35}:
        names = ["N-A1-1", "N-A1-2"] if number == 34 else ["N-A2-1"]
        expected_ids = {credentials["aliases"][name]["id"] for name in names}
        rows = body.get("notifications") if isinstance(body, dict) else None
        actual_ids = {row.get("_id") for row in rows} if isinstance(rows, list) else None
        good = status_code == 200 and actual_ids == expected_ids and body.get("unread_count") == len(names)
        return ("Pass", "") if good else ("Fail", f"Expected unread notification IDs {sorted(expected_ids)} and count {len(names)}; observed HTTP {status_code} and IDs {actual_ids}")
    if number == 44:
        expected_owner = credentials["aliases"]["S-A1"]["id"]
        rows = body.get("issues") if isinstance(body, dict) else None
        good = status_code == 200 and isinstance(rows, list) and all(row.get("student_id") == expected_owner for row in rows)
        return ("Pass", "") if good else ("Fail", f"Expected only own issues in authenticated list; observed HTTP {status_code}")
    if number in {45, 46, 47, 48, 297}:
        good = 400 <= status_code < 500 and isinstance(body, dict) and "issues" not in body
        return ("Pass", "") if good else ("Fail", f"Expected protected-list denial without issue data; observed HTTP {status_code}")
    return None


def issue_snapshot(credentials: dict) -> dict:
    """Read only the guarded local core fixture; never query a caller-supplied database."""
    try:
        result = subprocess.run(
            ["node", str(ISSUE_OBSERVER), credentials["run_id"], credentials["reference"]],
            cwd=REPO, capture_output=True, text=True, timeout=45, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Blocked(f"Local issue snapshot unavailable ({type(exc).__name__})") from exc
    if result.returncode:
        raise Blocked(result.stderr.strip() or "Local issue snapshot failed")
    try:
        snapshot = json.loads(result.stdout)
        if not isinstance(snapshot["issues"], list) or not isinstance(snapshot["notifications"], list):
            raise ValueError("Missing issue/notification lists")
        return snapshot
    except (ValueError, KeyError) as exc:
        raise Blocked("Local issue snapshot had an invalid format") from exc


def student_snapshot(credentials: dict) -> dict:
    """Read public student fields from the guarded local core fixture only."""
    try:
        result = subprocess.run(
            ["node", str(STUDENT_OBSERVER), credentials["run_id"], credentials["reference"]],
            cwd=REPO, capture_output=True, text=True, timeout=20, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Blocked(f"Local student snapshot unavailable ({type(exc).__name__})") from exc
    if result.returncode:
        raise Blocked("Guarded student snapshot failed")
    try:
        snapshot = json.loads(result.stdout)
        if not isinstance(snapshot["students"], list):
            raise ValueError("Missing students list")
        return snapshot
    except (ValueError, KeyError) as exc:
        raise Blocked("Local student snapshot had an invalid format") from exc


def admin_snapshot(credentials: dict) -> dict:
    """Read public admin fields from the guarded local core fixture only."""
    try:
        result = subprocess.run(
            ["node", str(ADMIN_OBSERVER), credentials["run_id"], credentials["reference"]],
            cwd=REPO, capture_output=True, text=True, timeout=20, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Blocked(f"Local admin snapshot unavailable ({type(exc).__name__})") from exc
    if result.returncode:
        raise Blocked("Guarded admin snapshot failed")
    try:
        snapshot = json.loads(result.stdout)
        if not isinstance(snapshot["admins"], list):
            raise ValueError("Missing admins list")
        return snapshot
    except (ValueError, KeyError) as exc:
        raise Blocked("Local admin snapshot had an invalid format") from exc


def feedback_snapshot(credentials: dict) -> dict:
    """Read feedback records from the guarded local core fixture only."""
    try:
        result = subprocess.run(
            ["node", str(FEEDBACK_OBSERVER), credentials["run_id"], credentials["reference"]],
            cwd=REPO, capture_output=True, text=True, timeout=45, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Blocked(f"Local feedback snapshot unavailable ({type(exc).__name__})") from exc
    if result.returncode:
        raise Blocked("Guarded feedback snapshot failed")
    try:
        snapshot = json.loads(result.stdout)
        if not isinstance(snapshot["feedback"], list):
            raise ValueError("Missing feedback list")
        return snapshot
    except (ValueError, KeyError) as exc:
        raise Blocked("Local feedback snapshot had an invalid format") from exc


def by_id(rows: list[dict]) -> dict[str, dict]:
    mapped = {row["_id"]: row for row in rows}
    if len(mapped) != len(rows):
        raise Blocked("Snapshot contains duplicate record IDs")
    return mapped


def require_create_baseline(snapshot: dict, credentials: dict) -> None:
    for collection in ("issues", "notifications"):
        expected = {entry["id"] for entry in credentials["aliases"].values()
                    if entry["collection"] == collection}
        actual = set(by_id(snapshot[collection]))
        if actual != expected:
            raise Blocked(f"Core {collection} IDs differ from the fixture; restore before a createIssue case")


def require_student_baseline(snapshot: dict, credentials: dict) -> None:
    expected = {entry["id"] for entry in credentials["aliases"].values()
                if entry["collection"] == "students"}
    if set(by_id(snapshot["students"])) != expected:
        raise Blocked("Core student IDs differ from the fixture; restore before registration")


def require_admin_baseline(snapshot: dict, credentials: dict) -> None:
    expected = {entry["id"] for entry in credentials["aliases"].values()
                if entry["collection"] == "admins"}
    if set(by_id(snapshot["admins"])) != expected:
        raise Blocked("Core admin IDs differ from the fixture; restore before admin creation")


def require_feedback_baseline(snapshot: dict, credentials: dict) -> None:
    expected = {entry["id"] for entry in credentials["aliases"].values()
                if entry["collection"] == "feedbacks"}
    if set(by_id(snapshot["feedback"])) != expected:
        raise Blocked("Core feedback IDs differ from the fixture; restore before submission")


def assess_admin_creation(case, request: dict, status_code: int, body,
                          admin_before: dict, admin_after: dict,
                          issue_before: dict, issue_after: dict) -> tuple[tuple[str, str], dict]:
    old_admins, new_admins = by_id(admin_before["admins"]), by_id(admin_after["admins"])
    old_notices, new_notices = by_id(issue_before["notifications"]), by_id(issue_after["notifications"])
    added_admins = sorted(set(new_admins) - set(old_admins))
    added_notices = sorted(set(new_notices) - set(old_notices))
    existing_changed = (set(old_admins) - set(new_admins) or set(old_notices) - set(new_notices) or
                        any(new_admins[key] != value for key, value in old_admins.items()) or
                        any(new_notices[key] != value for key, value in old_notices.items()) or
                        issue_before["issues"] != issue_after["issues"])
    observation = {"admins_before": len(old_admins), "admins_after": len(new_admins),
                   "created_admin_ids": added_admins, "created_notification_ids": added_notices,
                   "existing_records_changed": bool(existing_changed),
                   "created_admin": new_admins[added_admins[0]] if len(added_admins) == 1 else None}
    expected = case.expected.lower().strip()
    reject = expected.startswith(("invalid", "reject", "deny"))
    accept = expected.startswith(("valid", "create", "accept"))
    if not reject and not accept:
        return ("Blocked", "Admin creation outcome is not explicit"), observation
    if reject:
        good = 400 <= status_code < 500 and not added_admins and not added_notices and not existing_changed
        reason = "" if good else f"Expected 4xx and no admin/notification mutation; HTTP {status_code}, new admins={len(added_admins)}, new notices={len(added_notices)}, existing changed={bool(existing_changed)}"
        return ("Pass" if good else "Fail", reason), observation
    created = observation["created_admin"] or {}
    wanted = {key: value for key, value in request["body"].items() if key != "password"}
    wanted["department_id"] = wanted.get("department_id") if wanted.get("role") == "department_admin" else None
    wanted["status"] = "active"
    fields_match = all(created.get(key) == value for key, value in wanted.items())
    returned = body.get("admin", {}) if isinstance(body, dict) else {}
    returned_match = isinstance(returned, dict) and returned.get("_id") in added_admins
    notice_match = len(added_notices) == 1 and new_notices[added_notices[0]].get("recipient_id") in added_admins
    good = status_code == 201 and len(added_admins) == 1 and notice_match and not existing_changed and fields_match and returned_match
    reason = "" if good else f"Expected one correctly scoped active admin and welcome notice; HTTP {status_code}, new admins={len(added_admins)}, new notices={len(added_notices)}, fields match={fields_match}, response matches={returned_match}, notice matches={notice_match}, existing changed={bool(existing_changed)}"
    return ("Pass" if good else "Fail", reason), observation


def assess_registration(case, request: dict, status_code: int, body, credentials: dict,
                        before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    old, new = by_id(before["students"]), by_id(after["students"])
    added = sorted(set(new) - set(old))
    changed = set(old) - set(new) or any(new[key] != value for key, value in old.items())
    observation = {"students_before": len(old), "students_after": len(new),
                   "created_student_ids": added, "existing_records_changed": bool(changed),
                   "created_student": new[added[0]] if len(added) == 1 else None}
    expected = case.expected.lower().strip()
    accept = expected.startswith(("valid", "accept"))
    reject = expected.startswith(("invalid", "reject", "deny"))
    if not accept and not reject:
        return ("Blocked", "Registration outcome is not explicit"), observation
    if reject:
        unchanged = not added and not changed
        good = 400 <= status_code < 500 and unchanged
        reason = "" if good else f"Expected 4xx and unchanged students; HTTP {status_code}, new={len(added)}, existing changed={bool(changed)}"
        return ("Pass" if good else "Fail", reason), observation
    created = observation["created_student"] or {}
    fields = {key: value for key, value in request["body"].items() if key != "password"}
    fields.update({"status": "pending", "is_email_verified": False})
    matches = all(created.get(key) == value for key, value in fields.items())
    good = status_code == 201 and len(added) == 1 and not changed and matches
    reason = "" if good else f"Expected one pending unverified student; HTTP {status_code}, new={len(added)}, fields match={matches}, existing changed={bool(changed)}"
    return ("Pass" if good else "Fail", reason), observation


def assess_email_verification(case, status_code: int, before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    old, new = by_id(before["students"]), by_id(after["students"])
    target_email = literal(case.inputs["Student Email"])
    matches = [row for row in old.values() if row.get("email") == target_email]
    if len(matches) != 1:
        raise Blocked("Specified verification student is absent or ambiguous")
    target_id = matches[0]["_id"]
    prior, current = old[target_id], new.get(target_id)
    others_unchanged = (set(old) == set(new) and
                        all(new[key] == row for key, row in old.items() if key != target_id))
    observation = {"student_id": target_id, "verified_before": prior.get("is_email_verified"),
                   "verified_after": current.get("is_email_verified") if current else None,
                   "token_present_before": prior.get("verification_token_present"),
                   "token_present_after": current.get("verification_token_present") if current else None,
                   "status_before": prior.get("status"),
                   "status_after": current.get("status") if current else None,
                   "other_students_unchanged": others_unchanged,
                   "existing_records_changed": old != new}
    if case.case_id == "TC-42":
        good = (status_code == 200 and others_unchanged and prior.get("is_email_verified") is False and
                prior.get("verification_token_present") is True and current is not None and
                current.get("is_email_verified") is True and current.get("verification_token_present") is False and
                current.get("status") == "pending")
        reason = "" if good else f"Expected valid token to verify pending student and consume token; observed HTTP {status_code} and {observation}"
    else:
        good = 400 <= status_code < 500 and old == new and prior.get("is_email_verified") is False
        reason = "" if good else f"Expected expired token rejection with unchanged student; observed HTTP {status_code} and {observation}"
    return ("Pass" if good else "Fail", reason), observation


def assess_forgot_password(case, request: dict, status_code: int,
                           students_before: dict, students_after: dict,
                           admins_before: dict, admins_after: dict) -> tuple[tuple[str, str], dict]:
    prior_students, current_students = by_id(students_before["students"]), by_id(students_after["students"])
    prior_admins, current_admins = by_id(admins_before["admins"]), by_id(admins_after["admins"])
    email = request["body"]["email"]
    targets = [(kind, key, row) for kind, rows in (("student", prior_students), ("admin", prior_admins))
               for key, row in rows.items() if row.get("email") == email]
    if len(targets) > 1:
        raise Blocked("Recovery account identity is ambiguous")
    unchanged_ids = set(prior_students) == set(current_students) and set(prior_admins) == set(current_admins)
    all_unchanged = prior_students == current_students and prior_admins == current_admins
    target_kind, target_id, prior = targets[0] if targets else (None, None, None)
    current = (current_students if target_kind == "student" else current_admins).get(target_id) if target_id else None
    others_unchanged = (unchanged_ids and
                        all(row == current_students[key] for key, row in prior_students.items() if key != target_id) and
                        all(row == current_admins[key] for key, row in prior_admins.items() if key != target_id))
    rotated = bool(prior and current and current.get("reset_token_fingerprint") and
                   current.get("reset_token_fingerprint") != prior.get("reset_token_fingerprint"))
    expires = current.get("reset_expires") if current else None
    expiry_future = bool(expires and datetime.fromisoformat(expires.replace("Z", "+00:00")) > datetime.now(timezone.utc))
    observation = {"account_kind": target_kind, "account_id": target_id,
                   "reset_token_rotated": rotated, "reset_expiry_future": expiry_future,
                   "all_accounts_unchanged": all_unchanged, "other_accounts_unchanged": others_unchanged,
                   "existing_records_changed": not all_unchanged}
    accept = case.case_id in {"TC-49", "TC-50"}
    good = (status_code == 200 and rotated and expiry_future and others_unchanged) if accept else (
        400 <= status_code < 500 and all_unchanged)
    wanted = "new private reset token and future expiry" if accept else "controlled rejection with no reset token change"
    reason = "" if good else f"Expected {wanted}; HTTP {status_code}, token rotated={rotated}, expiry future={expiry_future}, accounts unchanged={all_unchanged}"
    return ("Pass" if good else "Fail", reason), observation


def assess_create_issue(case, request: dict, status_code: int, body, credentials: dict,
                        before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    old_issues, new_issues = by_id(before["issues"]), by_id(after["issues"])
    old_notices, new_notices = by_id(before["notifications"]), by_id(after["notifications"])
    added_issues = sorted(set(new_issues) - set(old_issues))
    added_notices = sorted(set(new_notices) - set(old_notices))
    changed_existing = (set(old_issues) - set(new_issues) or set(old_notices) - set(new_notices) or
                        any(new_issues[key] != value for key, value in old_issues.items()) or
                        any(new_notices[key] != value for key, value in old_notices.items()))
    observation = {
        "issues_before": len(old_issues), "issues_after": len(new_issues),
        "notifications_before": len(old_notices), "notifications_after": len(new_notices),
        "created_issue_ids": added_issues, "created_notification_ids": added_notices,
        "existing_records_changed": bool(changed_existing),
        "created_issue": new_issues[added_issues[0]] if len(added_issues) == 1 else None,
    }
    expected = case.expected.lower().strip()
    reject_case = expected.startswith(("reject", "invalid", "deny"))
    accept_case = expected.startswith(("accept", "valid", "create", "save"))
    if not reject_case and not accept_case:
        return (("Blocked", "Creation outcome is not explicit enough for the single-request state oracle"), observation)
    if reject_case:
        good = 400 <= status_code < 500 and not added_issues and not added_notices and not changed_existing
        reason = ("" if good else f"Expected 4xx rejection and no database changes; observed HTTP {status_code}, "
                  f"{len(added_issues)} new issues, {len(added_notices)} new notifications, "
                  f"existing records changed={bool(changed_existing)}")
        return (("Pass" if good else "Fail", reason), observation)

    created = observation["created_issue"] or {}
    returned = body.get("issue", {}) if isinstance(body, dict) else {}
    if request["actor"] != "test26f980001@namal.edu.pk":
        return (("Blocked", "Positive createIssue owner is not mapped by this state oracle"), observation)
    expected_fields = {key: value for key, value in request["body"].items()
                       if key in {"title", "description", "primary_category", "subcategory", "priority",
                                  "department_id", "is_anonymous"}}
    expected_fields.update({"student_id": credentials["aliases"]["S-A1"]["id"],
                            "campus_id": credentials["aliases"]["C-A"]["id"], "status": "submitted"})
    fields_match = all(created.get(key) == value for key, value in expected_fields.items())
    response_matches = isinstance(returned, dict) and returned.get("_id") in added_issues
    good = (status_code == 201 and len(added_issues) == 1 and not changed_existing and
            fields_match and response_matches)
    reason = ("" if good else f"Expected HTTP 201 and exactly one correctly scoped Submitted issue; "
              f"observed HTTP {status_code}, {len(added_issues)} new issues, "
              f"fields match={fields_match}, response ID matches={response_matches}, "
              f"existing records changed={bool(changed_existing)}")
    return (("Pass" if good else "Fail", reason), observation)


def assess_status_rejection(case, request: dict, status_code: int,
                            before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    """Full state oracle for the two approved denied status transitions."""
    old_issues, new_issues = by_id(before["issues"]), by_id(after["issues"])
    old_notices, new_notices = by_id(before["notifications"]), by_id(after["notifications"])
    issue_id = case.inputs["Issue ID"].strip("`")
    prior = old_issues.get(issue_id)
    current = new_issues.get(issue_id)
    if prior is None:
        raise Blocked("Specified issue is absent from the core fixture")
    added_issues = sorted(set(new_issues) - set(old_issues))
    added_notices = sorted(set(new_notices) - set(old_notices))
    unchanged = old_issues == new_issues and old_notices == new_notices
    observation = {
        "issue_id": issue_id, "status_before": prior.get("status"),
        "status_after": current.get("status") if current else None,
        "history_events_before": len(prior.get("updates", [])),
        "history_events_after": len(current.get("updates", [])) if current else None,
        "issues_before": len(old_issues), "issues_after": len(new_issues),
        "notifications_before": len(old_notices), "notifications_after": len(new_notices),
        "created_issue_ids": added_issues, "created_notification_ids": added_notices,
        "existing_records_changed": not unchanged,
    }
    if 400 <= status_code < 500 and unchanged:
        return (("Pass", ""), observation)
    return (("Fail", f"Expected denied transition with unchanged issue/history/notifications; "
             f"observed HTTP {status_code}, status {observation['status_before']} -> "
             f"{observation['status_after']}, history {observation['history_events_before']} -> "
             f"{observation['history_events_after']}, {len(added_notices)} new notifications"), observation)


def assess_own_delete(case, status_code: int, body: object,
                      before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    old_issues, new_issues = by_id(before["issues"]), by_id(after["issues"])
    old_notices, new_notices = by_id(before["notifications"]), by_id(after["notifications"])
    target = literal(case.inputs["Issue ID"])
    if target not in old_issues:
        raise Blocked("Specified deletion target is absent from core fixture")
    removed_issues = set(old_issues) - set(new_issues)
    removed_notices = set(old_notices) - set(new_notices)
    added_issues = sorted(set(new_issues) - set(old_issues))
    added_notices = sorted(set(new_notices) - set(old_notices))
    other_issues_unchanged = all(new_issues.get(key) == value for key, value in old_issues.items() if key != target)
    other_notices_unchanged = all(new_notices.get(key) == value for key, value in old_notices.items()
                                  if value.get("issue_id") != target)
    linked_notices = {key for key, value in old_notices.items() if value.get("issue_id") == target}
    observation = {"issue_id": target, "removed_issue_ids": sorted(removed_issues),
                   "removed_notification_ids": sorted(removed_notices),
                   "created_issue_ids": added_issues, "created_notification_ids": added_notices,
                   "other_issues_unchanged": other_issues_unchanged,
                   "other_notifications_unchanged": other_notices_unchanged,
                   "existing_records_changed": before != after, "cleanup_allowlist": None}
    if case.case_id == "TC-200":
        good = (status_code == 200 and isinstance(body, dict) and body.get("deleted_issue_id") == target and
                removed_issues == {target} and removed_notices == linked_notices and
                not added_issues and not added_notices and other_issues_unchanged and other_notices_unchanged)
        reason = "" if good else f"Expected removal of own Submitted issue and linked notices only; HTTP {status_code}, issue removed={sorted(removed_issues)}, notices removed={sorted(removed_notices)}"
    else:
        good = 400 <= status_code < 500 and before == after
        reason = "" if good else f"Expected denied deletion with unchanged issue/notifications; HTTP {status_code}, state unchanged={before == after}"
    return ("Pass" if good else "Fail", reason), observation


def assess_own_edit(case, request: dict, status_code: int, body: object,
                    credentials: dict, before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    old_issues, new_issues = by_id(before["issues"]), by_id(after["issues"])
    old_notices, new_notices = by_id(before["notifications"]), by_id(after["notifications"])
    target = literal(case.inputs["Issue ID"])
    prior = old_issues.get(target)
    if not prior or prior.get("status") != literal(case.inputs["Current Status"]):
        raise Blocked("Specified issue or starting status differs from core fixture")
    owner_id = credentials["aliases"]["S-A1"]["id"]
    if prior.get("student_id") != owner_id:
        raise Blocked("Specified edit target is not owned by the synthetic S-A1 account")
    added_issues = sorted(set(new_issues) - set(old_issues))
    added_notices = sorted(set(new_notices) - set(old_notices))
    unchanged_other_issues = (set(old_issues) - set(new_issues) <= {target} and
                              all(new_issues.get(key) == value for key, value in old_issues.items() if key != target))
    notices_unchanged = old_notices == new_notices
    current = new_issues.get(target)
    observation = {"issue_id": target, "status_before": prior.get("status"),
                   "status_after": current.get("status") if current else None,
                   "history_before": len(prior.get("updates", [])),
                   "history_after": len(current.get("updates", [])) if current else None,
                   "created_issue_ids": added_issues, "created_notification_ids": added_notices,
                   "other_issues_unchanged": unchanged_other_issues,
                   "notifications_unchanged": notices_unchanged,
                   "existing_records_changed": before != after}
    reject = case.case_id in {"TC-198", "TC-199"}
    if reject:
        good = 400 <= status_code < 500 and before == after
        reason = "" if good else f"Expected denied owner edit and unchanged issue/notifications; HTTP {status_code}, state unchanged={before == after}"
        return ("Pass" if good else "Fail", reason), observation
    desired_fields = {key: value for key, value in request["body"].items() if key in {"title", "description"}}
    if not desired_fields or not current:
        return ("Fail", f"Expected saved edit, but target issue absent or no edit fields; HTTP {status_code}"), observation
    actual_other = {key: value for key, value in prior.items() if key not in {"title", "description", "updates", "updatedAt"}}
    current_other = {key: value for key, value in current.items() if key not in {"title", "description", "updates", "updatedAt"}}
    history = current.get("updates", [])
    prior_history = prior.get("updates", [])
    appended = (isinstance(history, list) and history[:len(prior_history)] == prior_history and
                len(history) == len(prior_history) + 1 and
                history[-1].get("updated_by") == owner_id and
                history[-1].get("updater_role") == "student" and
                history[-1].get("old_status") == "submitted" and
                history[-1].get("new_status") == "submitted")
    returned = body.get("issue", {}) if isinstance(body, dict) else {}
    response_matches = isinstance(returned, dict) and returned.get("_id") == target and all(
        returned.get(key) == value for key, value in desired_fields.items())
    fields_match = all(current.get(key) == value for key, value in desired_fields.items())
    preserved_description = "description" in desired_fields or current.get("description") == prior.get("description")
    good = (status_code == 200 and not added_issues and notices_unchanged and unchanged_other_issues and
            actual_other == current_other and current.get("status") == "submitted" and
            fields_match and preserved_description and appended and response_matches)
    reason = "" if good else (f"Expected saved owner edit with one history event and unchanged scope/status; "
                              f"HTTP {status_code}, fields match={fields_match}, history appended={appended}, "
                              f"response matches={response_matches}, other issue data preserved={actual_other == current_other}, "
                              f"other issues unchanged={unchanged_other_issues}, notices unchanged={notices_unchanged}")
    return ("Pass" if good else "Fail", reason), observation


def assess_admin_edit(case, request: dict, status_code: int, body: object,
                      credentials: dict, before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    old_issues, new_issues = by_id(before["issues"]), by_id(after["issues"])
    old_notices, new_notices = by_id(before["notifications"]), by_id(after["notifications"])
    target = literal(case.inputs["Issue ID"])
    prior, current = old_issues.get(target), new_issues.get(target)
    if not prior:
        raise Blocked("Specified admin-edit issue is absent from core fixture")
    added_issues = sorted(set(new_issues) - set(old_issues))
    added_notices = sorted(set(new_notices) - set(old_notices))
    others_unchanged = (set(old_issues) - set(new_issues) <= {target} and
                        all(new_issues.get(key) == value for key, value in old_issues.items() if key != target) and
                        all(new_notices.get(key) == value for key, value in old_notices.items()))
    observation = {"issue_id": target, "status_before": prior.get("status"),
                   "status_after": current.get("status") if current else None,
                   "history_before": len(prior.get("updates", [])),
                   "history_after": len(current.get("updates", [])) if current else None,
                   "created_issue_ids": added_issues, "created_notification_ids": added_notices,
                   "other_records_unchanged": others_unchanged,
                   "existing_records_changed": before != after}
    if case.case_id == "TC-94":
        good = 400 <= status_code < 500 and before == after
        reason = "" if good else f"Expected 4xx and unchanged issue/history/notifications; HTTP {status_code}, state unchanged={before == after}"
        return ("Pass" if good else "Fail", reason), observation
    wanted = {key: value for key, value in request["body"].items() if key in {"title", "description"}}
    old_history = prior.get("updates", [])
    history = current.get("updates", []) if current else []
    admin_id = credentials["aliases"]["DA-A1"]["id"]
    reason_text = request["body"].get("edit_reason", "")
    history_ok = (len(history) == len(old_history) + 1 and history[:len(old_history)] == old_history and
                  history[-1].get("updated_by") == admin_id and
                  history[-1].get("updater_role") == "department_admin" and
                  history[-1].get("old_status") == prior.get("status") and
                  history[-1].get("new_status") == prior.get("status") and
                  reason_text in history[-1].get("message", ""))
    notice = new_notices[added_notices[0]] if len(added_notices) == 1 else {}
    notice_ok = (len(added_notices) == 1 and notice.get("issue_id") == target and
                 notice.get("recipient_id") == prior.get("student_id") and
                 notice.get("recipient_role") == "student")
    returned = body.get("issue", {}) if isinstance(body, dict) else {}
    response_ok = isinstance(returned, dict) and returned.get("_id") == target and all(
        returned.get(key) == value for key, value in wanted.items())
    other_fields = {key: value for key, value in prior.items() if key not in {"title", "description", "updates", "updatedAt"}}
    new_other = {key: value for key, value in current.items() if key not in {"title", "description", "updates", "updatedAt"}} if current else {}
    fields_ok = bool(wanted) and current is not None and all(current.get(key) == value for key, value in wanted.items())
    if current and "description" not in wanted:
        fields_ok = fields_ok and current.get("description") == prior.get("description")
    good = (status_code == 200 and not added_issues and others_unchanged and
            other_fields == new_other and fields_ok and history_ok and notice_ok and response_ok)
    reason = "" if good else (f"Expected scoped admin edit, one history event and one student notice; HTTP {status_code}, "
                              f"fields match={fields_ok}, status/scope preserved={other_fields == new_other}, "
                              f"history correct={history_ok}, notice correct={notice_ok}, response correct={response_ok}, "
                              f"other records unchanged={others_unchanged}")
    return ("Pass" if good else "Fail", reason), observation


def assess_reopen(case, request: dict, status_code: int, body: object,
                  credentials: dict, before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    old_issues, new_issues = by_id(before["issues"]), by_id(after["issues"])
    old_notices, new_notices = by_id(before["notifications"]), by_id(after["notifications"])
    target = literal(case.inputs["Issue ID"])
    prior, current = old_issues.get(target), new_issues.get(target)
    if not prior or prior.get("status") != literal(case.inputs["Current Status"]):
        raise Blocked("Specified reopen issue or starting status differs from core fixture")
    old_history = prior.get("updates", [])
    successful_reopens = sum(1 for event in old_history if event.get("old_status") == "resolved" and
                             event.get("new_status") == "in_progress" and event.get("updater_role") == "student")
    if successful_reopens != literal(case.inputs["Prior Reopens"]):
        raise Blocked("Fixture successful-reopen count differs from specified setup")
    added_issues = sorted(set(new_issues) - set(old_issues))
    added_notices = sorted(set(new_notices) - set(old_notices))
    other_issues_unchanged = (set(old_issues) - set(new_issues) <= {target} and
                              all(new_issues.get(key) == value for key, value in old_issues.items() if key != target))
    old_notices_preserved = all(new_notices.get(key) == value for key, value in old_notices.items())
    observation = {"issue_id": target, "status_before": prior.get("status"),
                   "status_after": current.get("status") if current else None,
                   "successful_reopens_before": successful_reopens,
                   "history_before": len(old_history),
                   "history_after": len(current.get("updates", [])) if current else None,
                   "created_issue_ids": added_issues, "created_notification_ids": added_notices,
                   "other_issues_unchanged": other_issues_unchanged,
                   "existing_records_changed": before != after}
    positive_ids = {"TC-78", "TC-79", "TC-187", "TC-188", "TC-190"}
    if case.case_id not in positive_ids:
        good = 400 <= status_code < 500 and before == after
        reason = "" if good else f"Expected denied reopen with unchanged issue/notifications; HTTP {status_code}, state unchanged={before == after}"
        return ("Pass" if good else "Fail", reason), observation
    history = current.get("updates", []) if current else []
    owner_id = credentials["aliases"]["S-A1"]["id"]
    wanted_reason = request["body"].get("reason", "").strip()
    history_ok = (len(history) == len(old_history) + 1 and history[:len(old_history)] == old_history and
                  history[-1].get("updated_by") == owner_id and history[-1].get("updater_role") == "student" and
                  history[-1].get("old_status") == "resolved" and
                  history[-1].get("new_status") == "in_progress" and
                  wanted_reason in history[-1].get("message", ""))
    notice = new_notices[added_notices[0]] if len(added_notices) == 1 else {}
    notice_ok = (len(added_notices) == 1 and notice.get("issue_id") == target and
                 notice.get("recipient_id") == prior.get("assigned_to_admin_id") and
                 notice.get("recipient_role") == "department_admin")
    preserved = ({key: value for key, value in prior.items() if key not in {"status", "updates", "updatedAt"}} ==
                 {key: value for key, value in current.items() if key not in {"status", "updates", "updatedAt"}}) if current else False
    returned = body.get("issue", {}) if isinstance(body, dict) else {}
    response_ok = isinstance(returned, dict) and returned.get("_id") == target and returned.get("status") == "in_progress"
    good = (status_code == 200 and current is not None and current.get("status") == "in_progress" and
            not added_issues and other_issues_unchanged and old_notices_preserved and
            history_ok and notice_ok and preserved and response_ok)
    reason = "" if good else (f"Expected one successful reopen and scoped admin notice; HTTP {status_code}, "
                              f"status={current.get('status') if current else None}, history correct={history_ok}, "
                              f"notice correct={notice_ok}, other fields preserved={preserved}, response correct={response_ok}")
    return ("Pass" if good else "Fail", reason), observation


def feedback_precondition(case, credentials: dict, issues: dict, feedback: dict) -> None:
    issue_id = literal(case.inputs["Issue ID"])
    issue = by_id(issues["issues"]).get(issue_id)
    if not issue or issue.get("status") != literal(case.inputs["Issue Status"]):
        raise Blocked("Feedback case issue or starting status differs from core fixture")
    existing = [row for row in feedback["feedback"] if row.get("issue_id") == issue_id]
    expected_feedback = literal(case.inputs["Existing Feedback ID"])
    if expected_feedback is MISSING:
        if existing:
            raise Blocked("Feedback already exists where the case requires none")
    elif len(existing) != 1 or existing[0].get("_id") != expected_feedback:
        raise Blocked("Expected existing feedback differs from the core fixture")
    event_times = [event.get("timestamp") for event in issue.get("updates", [])
                   if event.get("new_status") in {"resolved", "rejected"} and
                   event.get("old_status") != event.get("new_status")]
    handling = literal(case.inputs["Handling Time"])
    if handling is MISSING:
        if event_times:
            raise Blocked("Unexpected successful handling event in unhandled feedback case")
        return
    if handling != "T-345600000ms":
        raise Blocked("Time-boundary feedback case needs a separately controlled clock/setup")
    expected_time = (datetime.fromisoformat(credentials["reference"].replace("Z", "+00:00")) -
                     timedelta(milliseconds=345600000))
    try:
        parsed_events = [datetime.fromisoformat(stamp.replace("Z", "+00:00")) for stamp in event_times]
    except (AttributeError, ValueError) as exc:
        raise Blocked("Feedback handling event has an invalid timestamp") from exc
    if expected_time not in parsed_events:
        raise Blocked("Successful handling event differs from the specified fixture time")
    age = datetime.now(timezone.utc) - expected_time
    if age < timedelta(0) or age >= timedelta(days=13):
        raise Blocked("Feedback handling window is too close to cutoff; refresh the core fixture anchor")


def assess_feedback_submission(case, request: dict, status_code: int, body: object,
                               credentials: dict, issues_before: dict, issues_after: dict,
                               feedback_before: dict, feedback_after: dict) -> tuple[tuple[str, str], dict]:
    old_feedback, new_feedback = by_id(feedback_before["feedback"]), by_id(feedback_after["feedback"])
    old_notices, new_notices = by_id(issues_before["notifications"]), by_id(issues_after["notifications"])
    added_feedback = sorted(set(new_feedback) - set(old_feedback))
    added_notices = sorted(set(new_notices) - set(old_notices))
    unchanged_existing = (issues_before["issues"] == issues_after["issues"] and
                          set(old_feedback) <= set(new_feedback) and
                          all(new_feedback.get(key) == value for key, value in old_feedback.items()) and
                          set(old_notices) <= set(new_notices) and
                          all(new_notices.get(key) == value for key, value in old_notices.items()))
    issue_id = literal(case.inputs["Issue ID"])
    issue = by_id(issues_before["issues"])[issue_id]
    created = new_feedback[added_feedback[0]] if len(added_feedback) == 1 else {}
    observation = {"issue_id": issue_id, "feedback_before": len(old_feedback),
                   "feedback_after": len(new_feedback), "notifications_before": len(old_notices),
                   "notifications_after": len(new_notices), "created_feedback_ids": added_feedback,
                   "created_notification_ids": added_notices,
                   "existing_records_changed": not unchanged_existing,
                   "created_feedback": created if created else None}
    expected = case.expected.lower().strip()
    reject = expected.startswith(("reject", "deny"))
    accept = expected.startswith(("accept", "save"))
    if not reject and not accept:
        return ("Blocked", "Feedback outcome is not explicit"), observation
    if reject:
        good = (400 <= status_code < 500 and not added_feedback and not added_notices and
                issues_before == issues_after and feedback_before == feedback_after)
        reason = "" if good else (f"Expected controlled feedback rejection and unchanged data; HTTP {status_code}, "
                                    f"new feedback={len(added_feedback)}, new notices={len(added_notices)}, "
                                    f"existing changed={not unchanged_existing}")
        return ("Pass" if good else "Fail", reason), observation
    rating = request["body"].get("rating")
    flag = request["body"].get("flag_for_review", False)
    resolved = request["body"].get("was_actually_resolved")
    comment = request["body"].get("comment")
    expected_escalation = (isinstance(rating, int) and not isinstance(rating, bool) and rating <= 2) or (
        flag is True) or (resolved is False and issue["status"] == "resolved")
    expected_fields = {"issue_id": issue_id, "student_id": credentials["aliases"]["S-A1"]["id"],
                       "admin_id": issue.get("assigned_to_admin_id"),
                       "issue_final_status": issue["status"], "rating": rating,
                       "was_actually_resolved": resolved, "comment": comment.strip() if comment else None,
                       "flag_for_review": flag is True,
                       "requires_super_admin_attention": bool(expected_escalation),
                       "campus_id": issue["campus_id"], "department_id": issue["department_id"]}
    fields_match = bool(created) and all(created.get(key) == value for key, value in expected_fields.items())
    new_rows = [new_notices[key] for key in added_notices]
    admin_notice = [row for row in new_rows if row.get("recipient_role") == "department_admin" and
                    row.get("recipient_id") == issue.get("assigned_to_admin_id") and row.get("issue_id") == issue_id]
    super_ids = {credentials["aliases"][name]["id"] for name in ("SA-1", "SA-2")}
    super_notice = [row for row in new_rows if row.get("recipient_role") == "super_admin" and
                    row.get("recipient_id") in super_ids and row.get("issue_id") == issue_id]
    notices_match = (len(admin_notice) == 1 and len(added_notices) == (2 if expected_escalation else 1) and
                     len(super_notice) == (1 if expected_escalation else 0))
    returned = body.get("feedback", {}) if isinstance(body, dict) else {}
    response_match = (isinstance(returned, dict) and returned.get("_id") in added_feedback and
                      returned.get("rating") == rating and body.get("escalated") == bool(expected_escalation))
    good = (status_code == 201 and len(added_feedback) == 1 and unchanged_existing and
            fields_match and notices_match and response_match)
    reason = "" if good else (f"Expected one correctly scoped feedback with approved escalation and notices; "
                              f"HTTP {status_code}, new feedback={len(added_feedback)}, fields match={fields_match}, "
                              f"notices match={notices_match}, response match={response_match}, "
                              f"existing records preserved={unchanged_existing}")
    return ("Pass" if good else "Fail", reason), observation


def assess_status_transition(case, request: dict, status_code: int, body: object,
                             before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    old_issues, new_issues = by_id(before["issues"]), by_id(after["issues"])
    old_notices, new_notices = by_id(before["notifications"]), by_id(after["notifications"])
    issue_id = literal(case.inputs["Issue ID"])
    added_issues = sorted(set(new_issues) - set(old_issues))
    added_notices = sorted(set(new_notices) - set(old_notices))
    removed_notices = sorted(set(old_notices) - set(new_notices))
    observation = {"issue_id": issue_id, "created_issue_ids": added_issues,
                   "created_notification_ids": added_notices,
                   "removed_notification_ids": removed_notices,
                   "status_before": old_issues.get(issue_id, {}).get("status"),
                   "status_after": new_issues.get(issue_id, {}).get("status")}
    expected = case.expected.lower().strip()
    reject = expected.startswith(("reject", "deny"))
    accept = expected.startswith(("save", "resolve"))
    if not reject and not accept:
        return ("Blocked", "Status outcome is not explicit"), observation
    if reject:
        good = 400 <= status_code < 500 and before == after
        reason = "" if good else (f"Expected 4xx denial and unchanged issues/notifications; "
                                    f"HTTP {status_code}, database unchanged={before == after}")
        return ("Pass" if good else "Fail", reason), observation
    old_issue, new_issue = old_issues.get(issue_id), new_issues.get(issue_id)
    if not old_issue or not new_issue:
        return ("Fail", f"Expected a saved status transition; HTTP {status_code}, target issue missing"), observation
    wanted = request["body"].get("new_status")
    old_history = old_issue.get("updates", [])
    new_history = new_issue.get("updates", [])
    last = new_history[-1] if new_history else {}
    history_ok = (len(new_history) == len(old_history) + 1 and
                  new_history[:-1] == old_history and last.get("old_status") == old_issue["status"] and
                  last.get("new_status") == wanted)
    message = request["body"].get("message")
    if message:
        history_ok = history_ok and last.get("message") == message.strip()
    notice = new_notices[added_notices[0]] if len(added_notices) == 1 else {}
    notice_ok = (len(added_notices) == 1 and not removed_notices and
                 notice.get("recipient_role") == "student" and
                 notice.get("recipient_id") == old_issue.get("student_id") and
                 notice.get("issue_id") == issue_id and
                 all(new_notices.get(key) == value for key, value in old_notices.items()))
    changed = {key for key in old_issue if old_issue.get(key) != new_issue.get(key)}
    allowed_changes = {"status", "updates", "updatedAt"}
    if wanted == "resolved":
        allowed_changes.add("resolution_summary")
    preserved = (set(old_issues) == set(new_issues) and
                 all(new_issues[key] == value for key, value in old_issues.items() if key != issue_id) and
                 changed <= allowed_changes)
    summary_ok = (wanted != "resolved" or
                  new_issue.get("resolution_summary") == request["body"].get("resolution_summary", "").strip())
    returned = body.get("issue", {}) if isinstance(body, dict) else {}
    response_ok = isinstance(returned, dict) and returned.get("_id") == issue_id and returned.get("status") == wanted
    good = (status_code == 200 and new_issue.get("status") == wanted and history_ok and
            notice_ok and preserved and summary_ok and response_ok and not added_issues)
    reason = "" if good else (f"Expected saved {wanted} transition and one student notice; HTTP {status_code}, "
                                f"history correct={history_ok}, notice correct={notice_ok}, "
                                f"fields preserved={preserved}, summary correct={summary_ok}, response correct={response_ok}")
    return ("Pass" if good else "Fail", reason), observation


def assess_student_decision(case, request: dict, status_code: int, body: object,
                            students_before: dict, students_after: dict,
                            issues_before: dict, issues_after: dict) -> tuple[tuple[str, str], dict]:
    old_students, new_students = by_id(students_before["students"]), by_id(students_after["students"])
    old_notices, new_notices = by_id(issues_before["notifications"]), by_id(issues_after["notifications"])
    student_id = literal(case.inputs["Student DB ID"])
    old_student, new_student = old_students.get(student_id), new_students.get(student_id)
    added_notices = sorted(set(new_notices) - set(old_notices))
    observation = {"student_id": student_id, "status_before": old_student.get("status") if old_student else None,
                   "status_after": new_student.get("status") if new_student else None,
                   "created_notification_ids": added_notices, "created_issue_ids": []}
    positive = case.case_id in {"TC-148", "TC-165"}
    if not positive:
        good = 400 <= status_code < 500 and students_before == students_after and issues_before == issues_after
        reason = "" if good else (f"Expected denied student decision and unchanged students/notices; "
                                    f"HTTP {status_code}, students unchanged={students_before == students_after}, "
                                    f"notices unchanged={issues_before == issues_after}")
        return ("Pass" if good else "Fail", reason), observation
    wanted = "active" if case.case_id == "TC-148" else "suspended"
    changed = {key for key in old_student if old_student.get(key) != new_student.get(key)} if old_student and new_student else set()
    student_ok = (bool(old_student and new_student) and new_student.get("status") == wanted and
                  changed == {"status"} and set(old_students) == set(new_students) and
                  all(new_students[key] == value for key, value in old_students.items() if key != student_id))
    notice = new_notices[added_notices[0]] if len(added_notices) == 1 else {}
    notice_ok = (len(added_notices) == 1 and set(old_notices) <= set(new_notices) and
                 all(new_notices.get(key) == value for key, value in old_notices.items()) and
                 notice.get("recipient_id") == student_id and notice.get("recipient_role") == "student" and
                 notice.get("issue_id") is None)
    response_ok = (isinstance(body, dict) and
                   ((body.get("student", {}).get("_id") == student_id and
                     body.get("student", {}).get("status") == wanted) if case.case_id == "TC-148"
                    else body.get("student_id") == student_id and body.get("reason") == request["body"].get("reject_reason")))
    good = status_code == 200 and student_ok and notice_ok and response_ok and issues_before["issues"] == issues_after["issues"]
    reason = "" if good else (f"Expected {wanted} student status and one student notice; HTTP {status_code}, "
                                f"student correct={student_ok}, notice correct={notice_ok}, response correct={response_ok}")
    return ("Pass" if good else "Fail", reason), observation


def assess_assignment(case, request: dict, status_code: int, body: object,
                      credentials: dict, before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    issue_id = literal(case.inputs["Issue ID"])
    old_issues, new_issues = by_id(before["issues"]), by_id(after["issues"])
    old_notices, new_notices = by_id(before["notifications"]), by_id(after["notifications"])
    added_notices = sorted(set(new_notices) - set(old_notices))
    observation = {"issue_id": issue_id, "created_issue_ids": [], "created_notification_ids": added_notices,
                   "status_before": old_issues[issue_id]["status"], "status_after": new_issues.get(issue_id, {}).get("status")}
    if case.case_id != "TC-171":
        good = 400 <= status_code < 500 and before == after
        return ("Pass" if good else "Fail", "" if good else
                f"Expected denied assignment and unchanged state; HTTP {status_code}, unchanged={before == after}"), observation
    old_issue, current = old_issues[issue_id], new_issues.get(issue_id, {})
    actor_id = credentials["aliases"]["DA-A1"]["id"]
    old_updates, new_updates = old_issue.get("updates", []), current.get("updates", [])
    last = new_updates[-1] if new_updates else {}
    notice = new_notices[added_notices[0]] if len(added_notices) == 1 else {}
    preserved_fields = {key for key in old_issue if old_issue.get(key) != current.get(key)} <= {
        "status", "assigned_to_admin_id", "updates", "updatedAt"}
    good = (status_code == 200 and current.get("status") == "under_review" and
            current.get("assigned_to_admin_id") == actor_id and preserved_fields and
            len(new_updates) == len(old_updates) + 1 and new_updates[:-1] == old_updates and
            last.get("old_status") == "submitted" and last.get("new_status") == "under_review" and
            last.get("updated_by") == actor_id and
            set(old_issues) == set(new_issues) and
            all(new_issues[key] == value for key, value in old_issues.items() if key != issue_id) and
            len(added_notices) == 1 and set(old_notices) <= set(new_notices) and
            all(new_notices.get(key) == value for key, value in old_notices.items()) and
            notice.get("recipient_id") == old_issue.get("student_id") and
            notice.get("recipient_role") == "student" and notice.get("issue_id") == issue_id and
            isinstance(body, dict) and body.get("issue", {}).get("_id") == issue_id and
            body["issue"].get("status") == "under_review")
    reason = "" if good else f"Expected scoped assignment, one history event and one notice; HTTP {status_code}"
    return ("Pass" if good else "Fail", reason), observation


def assess_admin_status(case, request: dict, status_code: int, body: object,
                        admins_before: dict, admins_after: dict,
                        issues_before: dict, issues_after: dict) -> tuple[tuple[str, str], dict]:
    admin_id = literal(case.inputs["Target Admin ID"])
    old_admins, new_admins = by_id(admins_before["admins"]), by_id(admins_after["admins"])
    old_notices, new_notices = by_id(issues_before["notifications"]), by_id(issues_after["notifications"])
    added_notices = sorted(set(new_notices) - set(old_notices))
    observation = {"admin_id": admin_id, "status_before": old_admins[admin_id]["status"],
                   "status_after": new_admins.get(admin_id, {}).get("status"),
                   "created_issue_ids": [], "created_notification_ids": added_notices}
    if case.case_id == "TC-196":
        good = 400 <= status_code < 500 and admins_before == admins_after and issues_before == issues_after
        return ("Pass" if good else "Fail", "" if good else
                f"Expected role denial with unchanged admin/notices; HTTP {status_code}"), observation
    old_admin, current = old_admins[admin_id], new_admins.get(admin_id, {})
    wanted = request["body"].get("new_status")
    notice = new_notices[added_notices[0]] if len(added_notices) == 1 else {}
    changed = {key for key in old_admin if old_admin.get(key) != current.get(key)}
    good = (status_code == 200 and current.get("status") == wanted and changed == {"status"} and
            set(old_admins) == set(new_admins) and
            all(new_admins[key] == value for key, value in old_admins.items() if key != admin_id) and
            issues_before["issues"] == issues_after["issues"] and
            len(added_notices) == 1 and set(old_notices) <= set(new_notices) and
            all(new_notices.get(key) == value for key, value in old_notices.items()) and
            notice.get("recipient_id") == admin_id and notice.get("recipient_role") == old_admin.get("role") and
            notice.get("issue_id") is None and isinstance(body, dict) and
            isinstance(body.get("admin"), dict) and body["admin"].get("_id") == admin_id and
            body["admin"].get("status") == wanted and body.get("reason") == request["body"].get("reason"))
    return ("Pass" if good else "Fail", "" if good else
            f"Expected scoped admin status {wanted} and one notice; HTTP {status_code}"), observation


def assess_feedback_review(case, request: dict, status_code: int, body: object,
                           feedback_before: dict, feedback_after: dict,
                           issues_before: dict, issues_after: dict,
                           credentials: dict) -> tuple[tuple[str, str], dict]:
    feedback_id = literal(case.inputs["Feedback ID"])
    old_feedback, new_feedback = by_id(feedback_before["feedback"]), by_id(feedback_after["feedback"])
    old_notices, new_notices = by_id(issues_before["notifications"]), by_id(issues_after["notifications"])
    added_notices = sorted(set(new_notices) - set(old_notices))
    observation = {"feedback_id": feedback_id, "created_issue_ids": [],
                   "created_notification_ids": added_notices}
    if case.case_id not in {"TC-144", "TC-217"}:
        good = (400 <= status_code < 500 and feedback_before == feedback_after and
                issues_before == issues_after)
        return ("Pass" if good else "Fail", "" if good else
                f"Expected denied feedback review and unchanged records; HTTP {status_code}"), observation
    old_row, row = old_feedback[feedback_id], new_feedback.get(feedback_id, {})
    changed = {key for key in old_row if old_row.get(key) != row.get(key)}
    notice = new_notices[added_notices[0]] if len(added_notices) == 1 else {}
    returned = body.get("feedback") if isinstance(body, dict) else None
    good = (status_code == 200 and row.get("super_admin_reviewed") is True and
            row.get("super_admin_reviewed_by") == credentials["aliases"]["SA-1"]["id"] and
            row.get("super_admin_notes") == request["body"].get("super_admin_notes") and
            changed <= {"super_admin_reviewed", "super_admin_reviewed_by", "super_admin_notes"} and
            set(old_feedback) == set(new_feedback) and
            all(new_feedback[key] == value for key, value in old_feedback.items() if key != feedback_id) and
            issues_before["issues"] == issues_after["issues"] and len(added_notices) == 1 and
            set(old_notices) <= set(new_notices) and
            all(new_notices.get(key) == value for key, value in old_notices.items()) and
            notice.get("recipient_id") == old_row.get("admin_id") and
            notice.get("recipient_role") == "department_admin" and
            notice.get("issue_id") == old_row.get("issue_id") and
            isinstance(returned, dict) and returned.get("_id") == feedback_id)
    return ("Pass" if good else "Fail", "" if good else
            f"Expected persisted review and one anonymous admin notice; HTTP {status_code}"), observation


def assess_super_delete(case, request: dict, status_code: int, body: object,
                        credentials: dict, before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    issue_id = literal(case.inputs["Issue ID"])
    old_issues, new_issues = by_id(before["issues"]), by_id(after["issues"])
    old_notices, new_notices = by_id(before["notifications"]), by_id(after["notifications"])
    added_notices = sorted(set(new_notices) - set(old_notices))
    removed_notices = sorted(set(old_notices) - set(new_notices))
    observation = {"issue_id": issue_id, "created_issue_ids": [],
                   "created_notification_ids": added_notices, "removed_notification_ids": removed_notices}
    if case.case_id not in {"TC-154", "TC-155", "TC-216"}:
        good = 400 <= status_code < 500 and before == after
        return ("Pass" if good else "Fail", "" if good else
                f"Expected denied deletion and unchanged records; HTTP {status_code}"), observation
    old_issue = old_issues[issue_id]
    removed_ok = (set(new_issues) == set(old_issues) - {issue_id} and
                  all(new_issues[key] == value for key, value in old_issues.items() if key != issue_id) and
                  set(removed_notices) == {key for key, value in old_notices.items() if value.get("issue_id") == issue_id} and
                  all(new_notices.get(key) == value for key, value in old_notices.items() if key not in removed_notices))
    audit_notice = new_notices[added_notices[0]] if len(added_notices) == 1 else {}
    audit = body.get("audit") if isinstance(body, dict) else None
    audit_ok = (isinstance(audit, dict) and audit.get("title") == old_issue.get("title") and
                audit.get("student_id") == old_issue.get("student_id") and
                audit.get("campus_id") == old_issue.get("campus_id") and
                audit.get("department_id") == old_issue.get("department_id") and
                audit.get("final_status") == old_issue.get("status") and
                audit.get("deleted_by") == credentials["aliases"]["SA-1"]["id"] and
                audit.get("delete_reason") == request["body"].get("delete_reason"))
    notice_ok = (len(added_notices) == 1 and audit_notice.get("recipient_id") == credentials["aliases"]["SA-1"]["id"] and
                 audit_notice.get("recipient_role") == "super_admin" and audit_notice.get("issue_id") is None)
    good = status_code == 200 and removed_ok and audit_ok and notice_ok
    return ("Pass" if good else "Fail", "" if good else
            f"Expected eligible issue deletion with audit and one super-admin notice; HTTP {status_code}, "
            f"deletion correct={removed_ok}, audit correct={audit_ok}, notice correct={notice_ok}"), observation


def assess_notification_read(case, status_code: int, body: object, credentials: dict,
                             before: dict, after: dict) -> tuple[tuple[str, str], dict]:
    old_notices, new_notices = by_id(before["notifications"]), by_id(after["notifications"])
    observation = {"created_issue_ids": [], "created_notification_ids": [],
                   "own_unread_before": sum(not row.get("is_read") and row.get("recipient_id") == credentials["aliases"]["S-A1"]["id"] for row in old_notices.values()),
                   "own_unread_after": sum(not row.get("is_read") and row.get("recipient_id") == credentials["aliases"]["S-A1"]["id"] for row in new_notices.values())}
    if case.case_id == "TC-160":
        good = 400 <= status_code < 500 and before == after
        return ("Pass" if good else "Fail", "" if good else
                f"Expected foreign-notification denial and unchanged state; HTTP {status_code}"), observation
    own_id = credentials["aliases"]["S-A1"]["id"]
    target_ids = ({literal(case.inputs["Notification ID"])} if case.case_id == "TC-159" else
                  {key for key, row in old_notices.items() if row.get("recipient_id") == own_id and not row.get("is_read")})
    changes_ok = (set(old_notices) == set(new_notices) and before["issues"] == after["issues"] and
                  all((new_notices[key].get("is_read") is True and
                       {field: value for field, value in new_notices[key].items() if field != "is_read"} ==
                       {field: value for field, value in old_notices[key].items() if field != "is_read"})
                      if key in target_ids else new_notices[key] == old_notices[key]
                      for key in old_notices))
    response_ok = (isinstance(body, dict) and
                   (body.get("notification", {}).get("_id") in target_ids and
                    body.get("notification", {}).get("is_read") is True if case.case_id == "TC-159"
                    else body.get("modified_count") == len(target_ids)))
    good = (status_code == 200 and changes_ok and response_ok and
            observation["own_unread_before"] == 2 and
            observation["own_unread_after"] == (1 if case.case_id == "TC-159" else 0))
    return ("Pass" if good else "Fail", "" if good else
            f"Expected only own unread notices marked read; HTTP {status_code}, changes correct={changes_ok}"), observation


def write_cleanup_allowlist(case_id: str, run_id: str, credentials: dict,
                            observation: dict) -> str | None:
    issue_ids = observation.get("created_issue_ids", [])
    notice_ids = observation.get("created_notification_ids", [])
    feedback_ids = observation.get("created_feedback_ids", [])
    if not issue_ids and not notice_ids and not feedback_ids:
        return None
    directory = LOCAL / "fixtures"
    directory.mkdir(parents=True, exist_ok=True)
    destination = directory / f"cleanup-{run_id}-{case_id}.json"
    payload = {"run_id": credentials["run_id"],
               "records": {"issues": issue_ids, "notifications": notice_ids, "feedbacks": feedback_ids}}
    with destination.open("x", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")
    return str(destination)


def redact(obj, secrets: list[str]):
    if isinstance(obj, dict):
        return {key: "[REDACTED]" if re.search(r"password|token|authorization|secret", key, re.I)
                else redact(val, secrets) for key, val in obj.items()}
    if isinstance(obj, list):
        return [redact(item, secrets) for item in obj]
    if isinstance(obj, str):
        result = obj
        for secret in secrets:
            if secret:
                result = result.replace(secret, "[REDACTED]")
        return result
    return obj


def screenshot_api_record(record: dict, destination: Path) -> None:
    """Capture the actual response rendered as an API evidence page, not SUT UI."""
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service

    driver_path = LOCAL / "tools" / "chromedriver-win64" / "chromedriver.exe"
    if not driver_path.exists():
        raise Blocked("ChromeDriver is absent; screenshot evidence cannot be captured")
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    options.add_argument("--no-first-run")
    options.add_argument("--proxy-server=http://127.0.0.1:9")
    options.add_argument("--proxy-bypass-list=localhost;127.0.0.1")
    driver = webdriver.Chrome(service=Service(str(driver_path)), options=options)
    try:
        title = html.escape(f"{record['case_id']} — actual API response")
        content = html.escape(json.dumps(record, indent=2, ensure_ascii=False)[:14000])
        page = f"<html><meta charset='utf-8'><style>body{{font:16px Arial;margin:24px}}pre{{font:13px Consolas;white-space:pre-wrap;word-break:break-word}}</style><h1>{title}</h1><p>Captured API evidence rendering; this is not an application screen.</p><pre>{content}</pre></html>"
        driver.get("data:text/html;charset=utf-8," + quote(page))
        driver.set_window_size(1280, min(4000, max(900, driver.execute_script("return document.body.scrollHeight") + 70)))
        if not driver.save_screenshot(str(destination)):
            raise Blocked("Browser did not save API evidence screenshot")
    finally:
        driver.quit()


def run_case(case, request, args, credentials, reference):
    import requests

    if not args.ack_setup:
        raise Blocked("Read the exact case Setup and restore/prepare it, then pass --ack-setup")
    required_profile = "reporting" if 23 <= int(case.case_id[3:]) <= 28 else "core"
    if args.profile != required_profile or credentials.get("profile") != required_profile:
        raise Blocked(f"{case.case_id} requires the {required_profile} fixture profile")
    if reference.tzinfo is None:
        raise Blocked("Fixture reference must carry a timezone")
    base = loopback(args.api_url)
    if urlparse(base).port != 5000:
        raise Blocked("API runner requires the local backend on port 5000")
    output = RESULTS / args.run_id / case.case_id
    if output.exists():
        raise Blocked(f"Evidence directory already exists for {case.case_id}; use a new run ID")
    session = requests.Session()
    secrets = [credentials["password"]]
    secrets += [item["value"] for item in credentials.get("tokens", {}).values()]
    headers = {}
    auth_note = case.inputs.get("Authorization Header", "")
    if request["actor"] and auth_note not in {"Missing", "Omitted"}:
        if auth_note in {"Expired local JWT", "Logged-out local JWT", "Pre-suspension local JWT"}:
            if not args.special_token_file:
                raise Blocked("This case needs its privately prepared JWT via --special-token-file")
            token = private_file(args.special_token_file).read_text(encoding="utf-8").strip()
        elif auth_note.strip("`") == "not-a-dsims-jwt":
            token = "not-a-dsims-jwt"
        else:
            try:
                login = session.post(base + "/auth/login", json={"email": request["actor"], "password": credentials["password"]}, timeout=15, allow_redirects=False)
            except requests.RequestException as exc:
                raise Blocked(f"Local actor login did not complete ({type(exc).__name__})") from exc
            if login.status_code != 200 or not login.json().get("token"):
                raise Blocked(f"Synthetic actor login unavailable (HTTP {login.status_code})")
            token = login.json()["token"]
        secrets.append(token)
        headers["Authorization"] = "Bearer " + token
    if auth_note == "Missing":
        headers = {}
    create_case = request["function"] == "createIssue"
    registration_case = request["function"] == "registerStudent"
    verification_case = request["function"] == "verifyEmail"
    forgot_case = request["function"] == "forgotPassword"
    admin_case = request["function"] == "createAdmin"
    delete_case = request["function"] == "deleteOwnIssue"
    edit_case = request["function"] == "updateOwnIssue"
    admin_edit_case = request["function"] == "adminEditIssue"
    reopen_case = request["function"] == "reopenIssue"
    feedback_case = request["function"] == "submitFeedback"
    status_case = request["function"] == "updateIssueStatus"
    student_decision_case = request["function"] in {"approveStudent", "rejectStudent"}
    assignment_case = request["function"] == "assignIssueToAdmin"
    admin_status_case = request["function"] == "updateAdminStatus"
    feedback_review_case = request["function"] == "reviewFeedback"
    super_delete_case = request["function"] == "superAdminDeleteIssue"
    notification_read_case = request["function"] in {"markAsRead", "markAllAsRead"}
    before = issue_snapshot(credentials) if create_case or status_case or admin_case or delete_case or edit_case or admin_edit_case or reopen_case or feedback_case or student_decision_case or assignment_case or admin_status_case or feedback_review_case or super_delete_case or notification_read_case else None
    if before is not None:
        require_create_baseline(before, credentials)
    student_before = student_snapshot(credentials) if registration_case or verification_case or forgot_case or student_decision_case else None
    if student_before is not None:
        require_student_baseline(student_before, credentials)
    admin_before = admin_snapshot(credentials) if admin_case or forgot_case or admin_status_case else None
    if admin_before is not None:
        require_admin_baseline(admin_before, credentials)
    feedback_before = feedback_snapshot(credentials) if feedback_case or feedback_review_case else None
    if feedback_before is not None:
        require_feedback_baseline(feedback_before, credentials)
        if feedback_case:
            feedback_precondition(case, credentials, before, feedback_before)
    if feedback_review_case:
        feedback_id = literal(case.inputs["Feedback ID"])
        feedback_row = by_id(feedback_before["feedback"]).get(feedback_id)
        if (not feedback_row or
                feedback_row.get("requires_super_admin_attention") != literal(case.inputs["Escalated Before"]) or
                feedback_row.get("super_admin_reviewed") != literal(case.inputs["Reviewed Before"])):
            raise Blocked("Feedback review setup differs from the approved core fixture")
    if student_decision_case:
        student_id = literal(case.inputs["Student DB ID"])
        student = by_id(student_before["students"]).get(student_id)
        if (not student or student.get("email") != literal(case.inputs["Student Email"]) or
                student.get("status") != literal(case.inputs["Account Status"]) or
                student.get("is_email_verified") != literal(case.inputs["Verified"])):
            raise Blocked("Student decision setup differs from the approved core fixture")
    if assignment_case:
        issue_id = literal(case.inputs["Issue ID"])
        issue = by_id(before["issues"]).get(issue_id)
        assignee = literal(case.inputs["Assigned Admin ID"])
        expected_assignee = credentials["aliases"][assignee]["id"] if isinstance(assignee, str) else None
        if (not issue or issue.get("status") != literal(case.inputs["Current Status"]) or
                issue.get("assigned_to_admin_id") != expected_assignee):
            raise Blocked("Assignment case status or assignee differs from the core fixture")
    if admin_status_case:
        admin_id = literal(case.inputs["Target Admin ID"])
        admin = by_id(admin_before["admins"]).get(admin_id)
        if (not admin or admin.get("email") != literal(case.inputs["Target Email"]) or
                admin.get("status") != literal(case.inputs["Current Status"])):
            raise Blocked("Admin status setup differs from the approved core fixture")
    if super_delete_case:
        issue_id = literal(case.inputs["Issue ID"])
        issue = by_id(before["issues"]).get(issue_id)
        if not issue or issue.get("status") != literal(case.inputs["Issue Status"]):
            raise Blocked("Super-admin deletion setup differs from the approved core fixture")
    if notification_read_case and case.case_id in {"TC-159", "TC-160"}:
        notice = by_id(before["notifications"]).get(literal(case.inputs["Notification ID"]))
        if not notice or notice.get("is_read") != literal(case.inputs["Read Before"]):
            raise Blocked("Notification read setup differs from the approved core fixture")
    if status_case and case.case_id != "TC-108":
        issue_id = literal(case.inputs["Issue ID"])
        current_issue = by_id(before["issues"]).get(issue_id)
        expected_status = literal(case.inputs["Current Status"])
        assignee_label = literal(case.inputs["Assigned Admin ID"])
        expected_assignee = (credentials["aliases"][assignee_label]["id"]
                             if isinstance(assignee_label, str) else None)
        if (not current_issue or current_issue.get("status") != expected_status or
                current_issue.get("assigned_to_admin_id") != expected_assignee):
            raise Blocked("Status case's current status or assignee differs from its specified setup; restore core")
    try:
        response = session.request(request["method"], base + request["path"], params=request["query"],
                                   json=request["body"] if request["method"] in {"POST", "PATCH", "DELETE"} else None,
                                   headers=headers, timeout=20, allow_redirects=False)
    except requests.RequestException as exc:
        raise Blocked(f"Local API request did not complete ({type(exc).__name__})") from exc
    try:
        body = response.json()
    except ValueError:
        body = response.text[:14000]
    expected = case.expected.lower()
    desired = "deny" if expected.startswith(("invalid", "reject", "deny", "pending")) else "allow" if expected.startswith(("valid", "accept", "allow", "create", "return", "reset", "change", "mark", "update")) else "review"
    check_result = unittest.TestResult()
    HttpPrecheck(desired, response.status_code).run(check_result)
    http_check = "No generic HTTP oracle; full review needed" if desired == "review" else (
        "Mismatch" if not check_result.wasSuccessful() else "HTTP precheck matched; needs full oracle review")
    if response.status_code == 429:
        http_check = "Blocked by rate limit; repeat after isolated setup"
    output.mkdir(parents=True, exist_ok=False)
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    source_state = subprocess.check_output(["git", "status", "--short", "--", "backend", "frontend"], cwd=REPO, text=True).strip()
    state_observation = None
    if create_case or status_case:
        try:
            after = issue_snapshot(credentials)
            if create_case:
                assessed, state_observation = assess_create_issue(
                    case, request, response.status_code, body, credentials, before, after)
            else:
                assessed, state_observation = assess_status_transition(
                    case, request, response.status_code, body, before, after)
            state_observation["cleanup_allowlist"] = write_cleanup_allowlist(
                case.case_id, args.run_id, credentials, state_observation)
        except Blocked as exc:
            assessed = ("Blocked", f"API response captured; state observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif registration_case:
        try:
            student_after = student_snapshot(credentials)
            assessed, state_observation = assess_registration(
                case, request, response.status_code, body, credentials, student_before, student_after)
            added_students = state_observation["created_student_ids"]
            if added_students:
                destination = LOCAL / "fixtures" / f"cleanup-{args.run_id}-{case.case_id}.json"
                with destination.open("x", encoding="utf-8") as handle:
                    json.dump({"run_id": credentials["run_id"],
                               "records": {"students": added_students}}, handle, indent=2)
                    handle.write("\n")
                state_observation["cleanup_allowlist"] = str(destination)
            else:
                state_observation["cleanup_allowlist"] = None
        except Blocked as exc:
            assessed = ("Blocked", f"Registration response captured; student observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif verification_case:
        try:
            student_after = student_snapshot(credentials)
            assessed, state_observation = assess_email_verification(
                case, response.status_code, student_before, student_after)
        except Blocked as exc:
            assessed = ("Blocked", f"Verification response captured; student observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif forgot_case:
        try:
            student_after = student_snapshot(credentials)
            admin_after = admin_snapshot(credentials)
            assessed, state_observation = assess_forgot_password(
                case, request, response.status_code, student_before, student_after, admin_before, admin_after)
        except Blocked as exc:
            assessed = ("Blocked", f"Recovery response captured; account observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif delete_case:
        try:
            after = issue_snapshot(credentials)
            assessed, state_observation = assess_own_delete(case, response.status_code, body, before, after)
        except Blocked as exc:
            assessed = ("Blocked", f"Deletion response captured; issue observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif edit_case:
        try:
            after = issue_snapshot(credentials)
            assessed, state_observation = assess_own_edit(
                case, request, response.status_code, body, credentials, before, after)
            state_observation["cleanup_allowlist"] = write_cleanup_allowlist(
                case.case_id, args.run_id, credentials, state_observation)
        except Blocked as exc:
            assessed = ("Blocked", f"Edit response captured; issue observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif admin_edit_case:
        try:
            after = issue_snapshot(credentials)
            assessed, state_observation = assess_admin_edit(
                case, request, response.status_code, body, credentials, before, after)
            state_observation["cleanup_allowlist"] = write_cleanup_allowlist(
                case.case_id, args.run_id, credentials, state_observation)
        except Blocked as exc:
            assessed = ("Blocked", f"Admin edit response captured; issue observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif reopen_case:
        try:
            after = issue_snapshot(credentials)
            assessed, state_observation = assess_reopen(
                case, request, response.status_code, body, credentials, before, after)
            state_observation["cleanup_allowlist"] = write_cleanup_allowlist(
                case.case_id, args.run_id, credentials, state_observation)
        except Blocked as exc:
            assessed = ("Blocked", f"Reopen response captured; issue observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif feedback_case:
        try:
            after = issue_snapshot(credentials)
            feedback_after = feedback_snapshot(credentials)
            assessed, state_observation = assess_feedback_submission(
                case, request, response.status_code, body, credentials,
                before, after, feedback_before, feedback_after)
            state_observation["cleanup_allowlist"] = write_cleanup_allowlist(
                case.case_id, args.run_id, credentials, state_observation)
        except Blocked as exc:
            assessed = ("Blocked", f"Feedback response captured; state observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif student_decision_case:
        try:
            student_after = student_snapshot(credentials)
            after = issue_snapshot(credentials)
            assessed, state_observation = assess_student_decision(
                case, request, response.status_code, body, student_before, student_after, before, after)
            state_observation["cleanup_allowlist"] = write_cleanup_allowlist(
                case.case_id, args.run_id, credentials, state_observation)
        except Blocked as exc:
            assessed = ("Blocked", f"Student decision response captured; state observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif assignment_case:
        try:
            after = issue_snapshot(credentials)
            assessed, state_observation = assess_assignment(
                case, request, response.status_code, body, credentials, before, after)
            state_observation["cleanup_allowlist"] = write_cleanup_allowlist(
                case.case_id, args.run_id, credentials, state_observation)
        except Blocked as exc:
            assessed = ("Blocked", f"Assignment response captured; state observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif admin_status_case:
        try:
            admin_after = admin_snapshot(credentials)
            after = issue_snapshot(credentials)
            assessed, state_observation = assess_admin_status(
                case, request, response.status_code, body, admin_before, admin_after, before, after)
            state_observation["cleanup_allowlist"] = write_cleanup_allowlist(
                case.case_id, args.run_id, credentials, state_observation)
        except Blocked as exc:
            assessed = ("Blocked", f"Admin status response captured; state observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif feedback_review_case:
        try:
            feedback_after = feedback_snapshot(credentials)
            after = issue_snapshot(credentials)
            assessed, state_observation = assess_feedback_review(
                case, request, response.status_code, body, feedback_before, feedback_after,
                before, after, credentials)
            state_observation["cleanup_allowlist"] = write_cleanup_allowlist(
                case.case_id, args.run_id, credentials, state_observation)
        except Blocked as exc:
            assessed = ("Blocked", f"Feedback review response captured; state observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif super_delete_case:
        try:
            after = issue_snapshot(credentials)
            assessed, state_observation = assess_super_delete(
                case, request, response.status_code, body, credentials, before, after)
            state_observation["cleanup_allowlist"] = write_cleanup_allowlist(
                case.case_id, args.run_id, credentials, state_observation)
        except Blocked as exc:
            assessed = ("Blocked", f"Super-admin deletion response captured; state observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif notification_read_case:
        try:
            after = issue_snapshot(credentials)
            assessed, state_observation = assess_notification_read(
                case, response.status_code, body, credentials, before, after)
        except Blocked as exc:
            assessed = ("Blocked", f"Notification response captured; state observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    elif admin_case:
        try:
            after = issue_snapshot(credentials)
            admin_after = admin_snapshot(credentials)
            assessed, state_observation = assess_admin_creation(
                case, request, response.status_code, body, admin_before, admin_after, before, after)
            added_admins = state_observation["created_admin_ids"]
            added_notices = state_observation["created_notification_ids"]
            if added_admins or added_notices:
                destination = LOCAL / "fixtures" / f"cleanup-{args.run_id}-{case.case_id}.json"
                with destination.open("x", encoding="utf-8") as handle:
                    json.dump({"run_id": credentials["run_id"],
                               "records": {"admins": added_admins, "notifications": added_notices}}, handle, indent=2)
                    handle.write("\n")
                state_observation["cleanup_allowlist"] = str(destination)
            else:
                state_observation["cleanup_allowlist"] = None
        except Blocked as exc:
            assessed = ("Blocked", f"Admin response captured; state observation unavailable: {exc}")
            state_observation = {"observation_error": str(exc)}
    else:
        assessed = assess_read_only(case, request, response.status_code, body, credentials)
    status = assessed[0] if assessed else "Fail" if http_check == "Mismatch" else "Blocked"
    reason = assessed[1] if assessed else (f"Expected {desired} response, observed HTTP {response.status_code}" if status == "Fail"
              else "Full expected result needs the specified state/body comparison before Pass can be assigned")
    if response.status_code == 429:
        status = "Blocked"
        reason = "Local rate limiter prevented this case; restore setup and retry later"
    record = {"case_id": case.case_id, "source_specification": "testing/black-box-testing/Black-Box-Test-Cases.md",
              "technique": case.technique, "function": case.function, "requirements": case.requirements,
              "captured_at_utc": datetime.now(timezone.utc).isoformat(),
              "source_revision": revision, "source_worktree_state": source_state or "clean", "fixture_run_id": credentials["run_id"], "profile": args.profile,
              "reference": credentials["reference"], "method": request["method"],
              "path": redact(request["path"], secrets), "request_body": redact(request["body"], secrets),
              "query": request["query"], "expected": case.expected, "http_status": response.status_code,
              "actual_response": redact(body, secrets), "http_precheck": http_check,
              "state_observation": state_observation,
              "status": status, "failure_or_block_reason": reason}
    (output / "api-evidence.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    screenshot_api_record(record, output / "api-response.png")
    with RESULT_LOG.open("a", encoding="utf-8", newline="") as handle:
        csv.writer(handle).writerow([args.run_id, case.case_id, case.technique, case.function,
                                     case.requirements, record["captured_at_utc"], revision,
                                     args.profile, credentials["reference"], response.status_code,
                                     status, reason, str(output / "api-evidence.json"),
                                     str(output / "api-response.png")])
    return output, status, reason


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True)
    parser.add_argument("--describe", action="store_true", help="Show selected case without contacting SUT")
    parser.add_argument("--run", action="store_true", help="Execute exactly the named case")
    parser.add_argument("--ack-setup", action="store_true", help="Attest exact row setup is prepared")
    parser.add_argument("--api-url", default="http://127.0.0.1:5000")
    parser.add_argument("--profile", choices=["core", "reporting"], default="core")
    parser.add_argument("--credential-file", type=Path)
    parser.add_argument("--special-token-file", type=Path)
    parser.add_argument("--run-id", help="Unique local evidence directory name")
    args = parser.parse_args()
    try:
        case = read_cases()[args.case]
        if args.describe:
            print(json.dumps(asdict(case), indent=2, ensure_ascii=False))
            return 0
        if not args.run or not args.credential_file or not args.run_id or not re.fullmatch(r"[A-Za-z0-9_-]{3,60}", args.run_id):
            raise Blocked("Execution requires --run, --credential-file and a simple --run-id")
        credentials = json.loads(private_file(args.credential_file).read_text(encoding="utf-8"))
        reference = datetime.fromisoformat(credentials["reference"].replace("Z", "+00:00"))
        request = build(case, credentials, reference)
        output, status, reason = run_case(case, request, args, credentials, reference)
        print(f"{case.case_id}: {status}; {reason}; evidence in {output}")
        return 0 if status == "Pass" else 1 if status == "Fail" else 2
    except (Blocked, KeyError, ValueError, OSError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
