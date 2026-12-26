# SWYNEX Security Analyst Internship — Task 02
## Analyze supplied network logs

This is a simulated authorized practice project using fictional data supplied for the internship task. It is not a real client audit.

### Main deliverables
- `log_analysis.csv` — event-level triage output for the supplied 24 records.
- `asset_alert_summary.csv` — alerts grouped and summarized by asset.
- `potential_false_positive_candidates.csv` — records queued for additional verification; candidates are **not confirmed false positives**.
- `analysis_report.md` — method, findings, assumptions, limitations, and conclusion.
- `validation_results.csv` — three validation cases with expected and observed results.
- `completed_validation_template.csv` — completed version of the supplied validation template.
- `evidence/` — readable validation and execution logs.
- `run_analysis.py` — reproducible analysis script (Python standard library only).
- `alerts_by_asset/` — separate event-level CSV for each asset.

### Preserved inputs and baseline
- `input_practice-data.csv` — original supplied practice data.
- `input_data-dictionary.csv` — original supplied data dictionary.
- `input_validation-template.csv` — original blank validation template.
- `baseline_asset_register_task01.csv` — Asset Register from Task 01, used as the preceding-task baseline.
- `source_documents/` — supplied Task 02 brief, guide, and checklist PDFs.

### Run the project
Install Python 3 if needed, open a terminal in this folder, then run:

```bash
python3 run_analysis.py
```

No external Python packages are required.

### How triage works
1. High severity → high-priority investigation.
2. Otherwise, decision `review` → analyst review required.
3. Otherwise, severity `low` plus decision `allow` → potential false-positive candidate **for verification only**.
4. Remaining rows → monitor / retain.

The data dictionary does not define the `decision` field, and the dataset lacks timestamps, IP addresses, users, expected activity, and analyst-confirmed outcomes. Therefore, no candidate is labelled a confirmed false positive. See `analysis_report.md` for full reasoning and limitations.

### Validation
The script runs three cases: normal 24-row input, empty input, and a synthetic invalid-severity row (`urgent`). Results are written to `validation_results.csv` and `evidence/validation_log.txt`.

### Data handling
Only supplied fictional data and one clearly documented synthetic validation row are used. Do not add real customer, student, account, or production-system data.
