#!/usr/bin/env python3
"""Reproduce the SWYNEX Task 02 fictional network-log analysis."""
from pathlib import Path
import csv
from collections import Counter

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "input_practice-data.csv"
BASELINE = ROOT / "baseline_asset_register_task01.csv"
FIELDS = ["event_id", "asset", "service", "severity", "event_type", "decision"]
SEVERITIES = {"low", "medium", "high"}


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)


def write_csv(path, fieldnames, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def validate_rows(fieldnames, rows):
    if not rows:
        return False, "Rejected: input is empty or missing."
    missing_columns = [field for field in FIELDS if field not in (fieldnames or [])]
    if missing_columns:
        return False, "Rejected: missing required columns: " + ", ".join(missing_columns) + "."
    seen = set()
    for row_number, row in enumerate(rows, start=2):
        for field in FIELDS:
            if row.get(field) is None or str(row.get(field, "")).strip() == "":
                return False, f'Rejected: blank required field "{field}" at CSV row {row_number}.'
        event_id = row["event_id"].strip()
        if event_id in seen:
            return False, f'Rejected: duplicate event_id "{event_id}" at CSV row {row_number}.'
        seen.add(event_id)
    invalid = sorted({r["severity"].strip() for r in rows if r["severity"].strip() not in SEVERITIES})
    if invalid:
        return False, "Rejected: severity outside observed source values (low, medium, high): " + ", ".join(invalid) + "."
    return True, f'Accepted: {len(rows)} records; {len({r["asset"].strip() for r in rows})} distinct assets.'


def triage(row):
    severity = row["severity"].strip().lower()
    decision = row["decision"].strip().lower()
    if severity == "high":
        return {
            "triage_status": "High-priority investigation",
            "false_positive_assessment": "Not confirmed; investigate",
            "triage_priority": "High",
            "analysis_reason": "High severity in the supplied record. Investigate before dismissing; the decision field does not override severity.",
        }
    if decision == "review":
        return {
            "triage_status": "Analyst review required",
            "false_positive_assessment": "Undetermined",
            "triage_priority": "Medium",
            "analysis_reason": "The supplied decision is review. The dataset does not provide an investigation outcome, so the alert remains unresolved.",
        }
    if severity == "low" and decision == "allow":
        return {
            "triage_status": "Potential false-positive candidate (unconfirmed)",
            "false_positive_assessment": "Candidate only - unconfirmed",
            "triage_priority": "Review before closure",
            "analysis_reason": "Screening heuristic only: low severity plus decision=allow. The decision field is undefined in the data dictionary; verify expected activity and context before closing as a false positive.",
        }
    return {
        "triage_status": "Monitor / retain",
        "false_positive_assessment": "Not established from supplied fields",
        "triage_priority": "Routine",
        "analysis_reason": "The supplied fields do not establish benign activity or a false positive. Retain the record; use additional context if available.",
    }


def main():
    input_fields, data = read_csv(INPUT)
    valid, message = validate_rows(input_fields, data)
    if not valid:
        raise SystemExit(message)

    baseline = []
    if BASELINE.exists():
        _, baseline = read_csv(BASELINE)
    baseline_counts = {row.get("asset_id", ""): row.get("event_record_count", "Not available") for row in baseline}

    fields_out = FIELDS + ["triage_status", "false_positive_assessment", "triage_priority", "analysis_reason"]
    analysis = []
    for row in data:
        analysis.append({**{f: row[f] for f in FIELDS}, **triage(row)})
    analysis.sort(key=lambda row: (row["asset"], row["event_id"]))
    write_csv(ROOT / "log_analysis.csv", fields_out, analysis)

    summaries = []
    for asset in sorted({row["asset"] for row in analysis}):
        group = [row for row in analysis if row["asset"] == asset]
        count = lambda field, value: sum(1 for row in group if row[field] == value)
        summaries.append({
            "asset_id": asset,
            "task01_baseline_event_count": baseline_counts.get(asset, "Not available"),
            "task02_alert_count": len(group),
            "high_severity_count": count("severity", "high"),
            "medium_severity_count": count("severity", "medium"),
            "low_severity_count": count("severity", "low"),
            "decision_allow_count": count("decision", "allow"),
            "decision_deny_count": count("decision", "deny"),
            "decision_review_count": count("decision", "review"),
            "high_priority_investigation_count": count("triage_status", "High-priority investigation"),
            "analyst_review_required_count": count("triage_status", "Analyst review required"),
            "potential_false_positive_candidate_count": count("triage_status", "Potential false-positive candidate (unconfirmed)"),
            "monitor_retain_count": count("triage_status", "Monitor / retain"),
            "owner": "Not provided in source data",
        })
    write_csv(ROOT / "asset_alert_summary.csv", list(summaries[0]), summaries)

    candidates = [row for row in analysis if row["triage_status"] == "Potential false-positive candidate (unconfirmed)"]
    write_csv(ROOT / "potential_false_positive_candidates.csv", fields_out, candidates)
    asset_dir = ROOT / "alerts_by_asset"
    asset_dir.mkdir(exist_ok=True)
    for asset in sorted({row["asset"] for row in analysis}):
        write_csv(asset_dir / f"{asset}_alerts.csv", fields_out, [row for row in analysis if row["asset"] == asset])

    normal_ok, normal_msg = validate_rows(input_fields, data)
    empty_ok, empty_msg = validate_rows(FIELDS, [])
    test_row = [dict(data[0])]
    test_row[0]["severity"] = "urgent"
    bad_ok, bad_msg = validate_rows(input_fields, test_row)
    tests = [
        {"test_id": "T01", "test_case": "Normal input", "expected": "Accept 24 records and identify 3 distinct assets.", "observed": normal_msg, "pass_fail": "PASS" if normal_ok and len(data) == 24 and len({r['asset'] for r in data}) == 3 else "FAIL", "evidence": "evidence/validation_log.txt — T01; input_practice-data.csv"},
        {"test_id": "T02", "test_case": "Missing or empty input", "expected": "Reject an empty input; do not create an analysis output from it.", "observed": empty_msg, "pass_fail": "PASS" if not empty_ok and "empty" in empty_msg.lower() else "FAIL", "evidence": "evidence/validation_log.txt — T02; empty test dataset"},
        {"test_id": "T03", "test_case": "Constraint violation", "expected": "Reject a severity value outside the observed source categories low, medium, high.", "observed": bad_msg, "pass_fail": "PASS" if not bad_ok and "urgent" in bad_msg else "FAIL", "evidence": "evidence/validation_log.txt — T03; controlled test row with severity=urgent"},
    ]
    template_fields = ["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"]
    write_csv(ROOT / "validation_results.csv", template_fields, tests)
    write_csv(ROOT / "completed_validation_template.csv", template_fields, tests)

    evidence = [
        "SWYNEX Task 02 — Validation Evidence",
        "Project: Analyze supplied network logs",
        "Input: input_practice-data.csv (fictional practice data)",
        "Validation rule: required columns/values, unique event IDs, severity limited to values observed in the supplied dataset.",
        "",
    ]
    for test in tests:
        evidence.extend([test["test_id"] + " — " + test["test_case"], "Expected: " + test["expected"], "Observed: " + test["observed"], "Result: " + test["pass_fail"], "Evidence: " + test["evidence"], ""])
    evidence.append("Note: Triage labels are screening outcomes based on supplied fields, not proof of malicious or benign activity.")
    (ROOT / "evidence" / "validation_log.txt").write_text("\n".join(evidence) + "\n", encoding="utf-8")

    runlog = [
        "Reproduction command: python3 run_analysis.py",
        "Observed: " + message,
        f"Generated log_analysis.csv with {len(analysis)} alert rows.",
        f"Generated asset_alert_summary.csv with {len(summaries)} asset groups.",
        f"Potential false-positive candidates for verification: {len(candidates)} (unconfirmed).",
        "Validation outcomes: " + ", ".join(test["test_id"] + "=" + test["pass_fail"] for test in tests),
    ]
    (ROOT / "evidence" / "analysis_run.txt").write_text("\n".join(runlog) + "\n", encoding="utf-8")
    print(message)
    print(f"Potential false-positive candidates (unconfirmed): {len(candidates)}")
    print("Validation: " + ", ".join(test["test_id"] + "=" + test["pass_fail"] for test in tests))
    print("Generated: log_analysis.csv, asset_alert_summary.csv, potential_false_positive_candidates.csv, validation_results.csv")


if __name__ == "__main__":
    main()
