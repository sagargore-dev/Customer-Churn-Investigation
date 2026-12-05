# Validation Plan and Evidence

## Automated tests
Run:
```bash
python -m pytest -q
```

The test suite checks:
- Required dataset columns
- Duplicate customer ID rejection
- Invalid churn label rejection
- Documented zero-tenure `TotalCharges` cleaning
- Data dictionary completeness

## End-to-end validation
Run:
```bash
python main.py
```

Review generated evidence:
- `outputs/reports/data_quality_before_cleaning.csv`
- `outputs/reports/data_quality_after_cleaning.csv`
- `outputs/reports/cleaning_log.csv`
- `outputs/reports/project_summary.csv`
- `outputs/figures/`

## Acceptance checks
- Dataset loads successfully.
- Required columns are present.
- Customer IDs are unique and non-null.
- Churn values are Yes/No.
- No missing TotalCharges remain after the documented zero-tenure treatment; unresolved cases stop validation.
- Cleaned data and all outputs are saved.
- Tests pass.

## Evidence capture
Save screenshots of the terminal showing successful execution and pytest results in `evidence/` before mentor submission.
