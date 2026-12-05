# Streamlit Dashboard Guide

## Start
```bash
streamlit run app.py
```

Streamlit opens the local dashboard in your browser. Keep the terminal process running while using the dashboard.

## Dashboard sections
- Overview: churn mix, customer counts and monthly-charge distribution.
- Segment Analysis: select a segment and compare customer counts and churn rates.
- Customer & Charges: compare tenure and monthly charges and inspect customer rows.
- Data Quality: review cleaning decisions and before/after quality reports.
- Insights & Actions: view filter-aware segment findings and recommended follow-up actions.

## Filters
Use the sidebar to filter contract type, internet service, payment method, churn status and tenure range. KPIs and charts respond to the selected population.

## Exports
Use sidebar buttons to download filtered customer rows and a contract summary as CSV.

## Interpretation
All metrics describe the selected dataset sample. Segment differences are not causal explanations and should be validated with business experiments.
