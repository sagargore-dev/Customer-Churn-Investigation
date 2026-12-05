# Project 1 — Final Presentation Outline

## Slide 1 — Title
Customer Churn Investigation  
Arrowstack Data Science Internship — Task 1

## Slide 2 — Business Problem
A subscription provider wants to understand churn patterns and prioritize retention investigation.

## Slide 3 — Dataset and Stakeholder
- IBM Telco Customer Churn sample
- Customer Retention / Business Analytics team
- Decision: identify customer segments for investigation

## Slide 4 — Methodology
Data loading → data dictionary → quality checks → cleaning → EDA → validation → findings

## Slide 5 — Data Quality
Show before/after quality reports, duplicate checks and the documented TotalCharges treatment.

## Slide 6 — Churn Overview
Insert `01_churn_distribution.png` and state the observed churn rate from `project_summary.csv`.

## Slide 7 — Segment Analysis
Insert `03_churn_by_segments.png`; discuss contract, tenure, internet service, payment and support patterns.

## Slide 8 — Numeric Analysis
Insert `04_numeric_by_churn.png` and `05_correlation_matrix.png`.

## Slide 9 — Business Insights
Use the generated `business_insights.txt`. Explain evidence and avoid causal claims.

## Slide 10 — Limitations and Recommendations
Discuss sample-data limitations and practical retention experiments.

## Slide 11 — Validation and Deliverables
Show pytest results, validation reports, README and repository structure.

## Slide 12 — Conclusion and Next Steps
Summarize the strongest observed patterns and propose measurable follow-up experiments.


## Live Dashboard Demonstration
Launch with `streamlit run app.py`.
Demonstrate the KPI overview, sidebar filters, segment analysis, data-quality tab, insights tab and CSV export. Explain that all displayed results are generated from the same validated dataset pipeline.
