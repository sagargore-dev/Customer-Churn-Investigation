# Decision Log

| ID | Decision | Reason | Validation / evidence |
|---|---|---|---|
| D-01 | Use IBM Telco Customer Churn sample | Matches the subscription churn scenario | Source links documented in README |
| D-02 | Use VS Code and modular Python scripts | User requested VS Code, and handbook allows reasonable documented alternatives | `python main.py` is the repeatable entry point |
| D-03 | Keep raw and processed data separate | Preserve traceability and avoid overwriting source data | `data/raw/` and `data/processed/` |
| D-04 | Convert `TotalCharges` to numeric | CSV may contain blank strings in this field | Cleaning log and before/after quality reports |
| D-05 | Set blank `TotalCharges` to 0 only for zero-tenure rows | Represents no accumulated billed tenure in this sample; verify condition before applying | Cleaning log records count; validation checks no remaining missing TotalCharges |
| D-06 | Treat findings as descriptive associations | EDA alone cannot establish causation | Limitations and insights report |
| D-07 | Exclude customerID from analytical features | It is an identifier, not a meaningful measured behavior | Data dictionary |
