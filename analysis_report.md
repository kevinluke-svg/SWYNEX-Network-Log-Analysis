# Task 02 — Network Log Analysis Report

## 1. Executive summary

This simulated authorized practice exercise analyzes **24 fictional alert records** across **3 assets**. The records are grouped by asset, then screened using the severity and decision fields. The analysis identifies **3 potential false-positive candidates for verification**: EVENT-0001, EVENT-0010, EVENT-0015. These are candidates only, not confirmed false positives.

No confirmed false positive can be established from this dataset alone because it contains no analyst-confirmed outcome, event timestamp, source/destination address, user identity, expected-activity baseline, or definition of the `decision` field.

## 2. Scope and supplied inputs

- `input_practice-data.csv`: 24 rows and six fields (`event_id`, `asset`, `service`, `severity`, `event_type`, `decision`).
- `input_data-dictionary.csv`: supplied field descriptions; `event_id` is documented as a synthetic identifier to preserve as text.
- `baseline_asset_register_task01.csv`: preceding task output, used to cross-check the asset IDs and prior event counts.
- `input_validation-template.csv`: original blank test template.

The source represents a fictional practice case, not a real client engagement. No real accounts or production systems were accessed.

## 3. Dataset profile

| Field | Observed values / count |
|---|---|
| Records | 24 |
| Assets | LAB-01, LAB-02, LAB-03 |
| Severity | high: 10, medium: 4, low: 10 |
| Event types | access_denied: 8, configuration_change: 11, login: 5 |
| Decisions | allow: 7, deny: 5, review: 12 |

## 4. Method and triage rules

The source data has no explicit false-positive label. To avoid inventing ground truth, the analysis uses a conservative, documented screening method:

1. **High severity** → `High-priority investigation`, regardless of the decision value. High severity should not be dismissed without investigation.
2. Otherwise, **decision = review** → `Analyst review required`; the source has not provided a resolved outcome.
3. Otherwise, **severity = low AND decision = allow** → `Potential false-positive candidate (unconfirmed)`. This is only a review queue heuristic. The data dictionary does not define what `decision` means, so this is not sufficient to close an alert as a false positive.
4. All other records → `Monitor / retain`; the supplied fields do not prove benign activity or a false positive.

These rules are transparent screening criteria for this small exercise, not a production SOC detection rule and not a substitute for analyst investigation.

## 5. Asset-wise findings

| Asset | Alerts | High severity | Review decision | Potential FP candidates (unconfirmed) |
|---|---:|---:|---:|---:|
| LAB-01 | 8 | 3 | 5 | 0 |
| LAB-02 | 10 | 4 | 4 | 3 |
| LAB-03 | 6 | 3 | 3 | 0 |


Detailed asset-level counts are in `asset_alert_summary.csv`. Individual records are in `log_analysis.csv` and the `alerts_by_asset/` folder.

## 6. Potential false-positive candidates

| Event ID | Asset | Service | Severity | Event type | Decision | Why it was queued |
|---|---|---|---|---|---|---|
| EVENT-0001 | LAB-02 | Installation | low | access_denied | allow | Low severity + allow; requires independent context confirmation. |
| EVENT-0010 | LAB-02 | Installation | low | configuration_change | allow | Low severity + allow; requires independent context confirmation. |
| EVENT-0015 | LAB-02 | Consultation | low | configuration_change | allow | Low severity + allow; requires independent context confirmation. |


**Important:** The three rows above must not be described as confirmed false positives. A reviewer would need context such as whether the activity was authorized/expected, asset owner confirmation, timestamps, source/destination details, and a verified disposition. With the current input, the defensible conclusion is “potential candidates for review.”

## 7. Validation

Three validation cases were executed and recorded in `validation_results.csv`, `completed_validation_template.csv`, and `evidence/validation_log.txt`:

- **T01 Normal input:** checks the original 24 records and three distinct assets.
- **T02 Empty input:** checks that an empty dataset is rejected.
- **T03 Constraint violation:** checks that an unsupported severity value (`urgent`) is rejected. This test row is synthetic and is not added to the source dataset.

## 8. Assumptions and limitations

- The asset IDs and event fields are treated exactly as supplied.
- The prior Task 01 register is used as a baseline for the same three assets; the event counts are cross-checked, not treated as independent proof of ownership.
- No asset owner is supplied; owner identity is not guessed.
- The data dictionary provides descriptions but does not define the semantics of `decision` or list a full formal schema. The low-severity + allow combination is therefore only a documented screening heuristic.
- No timestamps, IP addresses, hostnames, usernames, packet data, expected-behavior baseline, or analyst-confirmed outcomes are supplied.
- No event is called malicious, benign, or a confirmed false positive solely from this limited data.
- Severity values used for the validation constraint (`low`, `medium`, `high`) are the values observed in this supplied practice dataset; this does not claim to define all valid values in another environment.

## 9. Tools and reproduction

- Python 3 (standard library only; no third-party package required).
- CSV files can be viewed in spreadsheet software or a text editor.

From this folder, run:

```bash
python3 run_analysis.py
```

The script regenerates `log_analysis.csv`, `asset_alert_summary.csv`, candidate and per-asset CSVs, validation outputs, and evidence logs from the preserved input. It does not modify the original input CSV.

## 10. Conclusion

The supplied alerts have been grouped across three fictional assets and screened into high-priority investigation, analyst review, monitor/retain, and potential false-positive candidate queues. Three possible false-positive candidates were identified for additional verification. **No confirmed false-positive determination is supportable from the supplied fields alone.**
