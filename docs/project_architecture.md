# Project Architecture

## Execution flow

```text
Public CSV / data/raw/
        |
        v
src/data_loader.py
        |
        v
src/data_cleaning.py
        |
        +------> src/data_validation.py
        |
        v
src/exploratory_analysis.py
        |
        +------> src/visualizations.py
        |
        +------> src/insights.py
        |
        v
outputs/
  figures/
  reports/
  summaries/
data/processed/
```

## Module responsibilities
- `config.py`: paths, dataset source and directory setup.
- `data_loader.py`: local dataset loading and optional download.
- `data_cleaning.py`: documented cleaning and feature preparation.
- `data_validation.py`: schema, identifier, target and numeric quality checks.
- `exploratory_analysis.py`: data dictionary, quality report and segment summaries.
- `visualizations.py`: reusable chart generation.
- `insights.py`: dataset-derived summary text and cautious recommendations.
- `main.py`: orchestrates the end-to-end workflow.

## Design principles
- Separate loading, cleaning, analysis, visualization and reporting.
- Keep raw data separate from processed data.
- Save generated outputs in predictable folders.
- Validate assumptions explicitly.
- Avoid causal claims from descriptive analysis.
