# Project Requirements — Customer Churn Investigation

## Source alignment
This document operationalizes Arrowstack Data Science Internship handbook, Project 1: Customer Churn Investigation (PDF pages 2–4).

## Business scenario
Analyze a simulated subscription dataset to identify churn patterns, segment customers and propose retention actions.

## Stakeholder
Primary stakeholder: Customer Retention / Business Analytics team.

## Decision enabled
Identify customer groups with elevated observed churn rates so the business can prioritize investigation and evaluate retention initiatives.

## Scope
### In scope
- Dataset loading and documentation
- Data dictionary
- Data cleaning and quality checks
- Exploratory analysis organized around business questions
- Evidence-based insights
- Limitations and next-step recommendations
- Validation tests and reproducible outputs

### Out of scope
- Training or deploying a churn prediction model
- Claiming causal churn drivers
- Contacting real customers or changing customer accounts
- Using private customer data

## Inputs
Public IBM Telco Customer Churn sample CSV, sourced through the Kaggle dataset page and IBM public sample-data mirror.

## Outputs
- Cleaned CSV
- Data dictionary and data quality reports
- Churn segment summaries
- EDA visualizations
- Business insight report
- Validation/test evidence

## Business questions
1. What is the observed overall churn rate?
2. How does churn rate vary by contract type?
3. How does churn vary across customer tenure groups?
4. How does churn vary by internet service, payment method and support add-ons?
5. How do tenure and monthly charges compare between churned and retained customers?

## Success measures / acceptance criteria
- All required source columns are present.
- Customer identifiers are non-null and unique.
- Churn labels are limited to Yes/No.
- Numeric charges are converted and unresolved missing values are disclosed.
- Analysis outputs are reproducible by running `python main.py`.
- Automated validation tests pass.
- Findings are generated from the loaded dataset, not manually fabricated.
- Limitations and recommendations are documented.
