# Customer Churn Investigation — Arrowstack Task 1

**Track:** Data Science Intermediate Technical Track  
**Project:** Project 1 — Customer Churn Investigation  
**Development environment:** Visual Studio Code + Python scripts (no Jupyter Notebook required)

## 1. Business objective
Analyze a simulated subscription dataset to identify customer churn patterns, segment customers and propose evidence-based retention actions.

Primary stakeholder: Customer Retention / Business Analytics team.

This project performs exploratory data analysis. It does **not** train a predictive churn model and does not claim causal drivers.

## 2. Dataset
- Kaggle dataset page: https://www.kaggle.com/datasets/blastchar/telco-customer-churn
- Public IBM sample CSV mirror used by the project: https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv

The application downloads the CSV to `data/raw/` on first run. You can also download the CSV manually and place it at `data/raw/Telco-Customer-Churn.csv`.

Please review the dataset page and its terms before redistributing the raw data.

## 3. Requirements
- Python 3.10+
- Visual Studio Code
- VS Code Python extension
- Internet connection for first-time dataset download

## 4. Setup in VS Code (Windows PowerShell)
Open this folder in VS Code, then Terminal → New Terminal.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, use Command Prompt terminal:
```cmd
.venv\Scripts\activate.bat
```

## 5. Run the complete analysis
```bash
python main.py
```

## 6. Run automated tests
```bash
python -m pytest -q
```

## 7. Project structure
```text
Customer-Churn-Investigation/
├── data/
│   ├── raw/
│   └── processed/
├── src/
│   ├── config.py
│   ├── data_loader.py
│   ├── data_cleaning.py
│   ├── data_validation.py
│   ├── exploratory_analysis.py
│   ├── visualizations.py
│   └── insights.py
├── outputs/
│   ├── figures/
│   ├── reports/
│   └── summaries/
├── docs/
├── tests/
├── evidence/
├── main.py
├── requirements.txt
├── PRESENTATION.md
└── README.md
```

## 8. Generated outputs
After a successful run:
- `data/processed/telco_churn_cleaned.csv`
- `outputs/reports/data_dictionary.csv`
- `outputs/reports/data_quality_before_cleaning.csv`
- `outputs/reports/data_quality_after_cleaning.csv`
- `outputs/reports/cleaning_log.csv`
- `outputs/reports/project_summary.csv`
- `outputs/reports/business_insights.txt`
- `outputs/summaries/churn_by_*.csv`
- `outputs/summaries/numeric_correlation_matrix.csv`
- `outputs/figures/*.png`

## 9. Data cleaning notes
`TotalCharges` is converted to numeric. Blank values are set to 0 only for records with zero tenure, after checking that condition. Any other unresolved missing values remain visible in the quality report and cause the final validation to fail rather than being silently imputed.

## 10. Business questions
1. What is the observed overall churn rate?
2. How does churn vary by contract type?
3. How does churn vary across tenure groups?
4. How does churn vary by internet service, payment method and support add-ons?
5. How do tenure and monthly charges compare between churned and retained customers?

## 11. Documentation
See `docs/` for requirements, architecture, data dictionary, decision log, validation plan and limitations. See `PRESENTATION.md` for the final demo outline.

## 12. Responsible interpretation
Results are descriptive associations, not proof of causation. Do not use demographic segments alone to make unfair or exclusionary decisions. Evaluate retention interventions transparently and measure their impact.

## 13. Source alignment
This implementation is designed against Arrowstack's Project 1 requirements: data dictionary, cleaning and quality checks, EDA with business questions, evidence-based insights, limitations, recommendations, repeatable workflow, validation, documentation, README, presentation and version-controlled submission.


## 14. Interactive Streamlit dashboard

This project also includes a Streamlit business dashboard in `app.py`.

Run it from the VS Code terminal:
```bash
streamlit run app.py
```

The dashboard includes:
- Executive KPI cards
- Customer churn distribution
- Interactive filters for contract, internet service, payment method, churn and tenure
- Segment-level churn analysis
- Tenure and monthly-charge comparisons
- Customer-level data explorer
- Data quality and cleaning evidence
- Evidence-led findings and retention recommendations
- CSV downloads

The dashboard reuses the same loading, cleaning and validation modules as the terminal workflow. It is an analytical presentation layer, not a separate or different dataset pipeline.
