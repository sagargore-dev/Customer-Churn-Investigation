# Retail Demand & Basket Analysis — Arrowstack Task 2

A reproducible Python and Streamlit project for retail demand analysis and market-basket analysis.

## 1. Dataset

Selected Kaggle dataset: [Online Retail Transactions Dataset](https://www.kaggle.com/datasets/abhishekrp1517/online-retail-transactions-dataset).

Expected columns:
`InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`.

The source describes a UK online retailer's historical transactions. Invoice identifiers beginning with `C` indicate cancellations; negative quantities can represent returns. The dataset does not contain cost of goods, so this project calculates **sales revenue**, not profit.

Download the CSV or Excel file from Kaggle and place it in `data/raw/`. The original data is intentionally excluded from Git.

## 2. Environment (Windows CMD)

```bash
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 3. Run

Place the Kaggle file in `data/raw/` or upload it in the dashboard.

```bash
python -m streamlit run dashboard/app.py
```

## 4. Tests

```bash
python -m pytest -q
```

## 5. Analysis methodology

- Preserve raw data; clean into a separate in-memory/processed layer.
- Exclude cancellation invoices, non-positive quantities, non-positive prices, missing invoice/product identifiers, and invalid timestamps from the **positive-sales analysis**. Retain counts in the quality report so exclusions remain auditable.
- Revenue = `Quantity × UnitPrice`; currency is GBP (£), based on the dataset's UnitPrice field.
- Demand metrics include order count, units, sales revenue, average order value, time trends and product rankings.
- Basket analysis treats each invoice as a basket and uses unique product codes per invoice. Association rules report support, confidence and lift.
- Rules indicate co-occurrence, not causation or guaranteed incremental sales.

## 6. Project structure

- `src/`: reusable data, cleaning, validation and analysis logic
- `dashboard/`: Streamlit user interface
- `tests/`: automated tests
- `docs/`: requirements, architecture, methodology, decisions, validation, limitations and roadmap
- `outputs/`: generated evidence and reports (not committed by default)

## 7. Reproducibility and data responsibility

Record the dataset download date and source version in `docs/dataset_record.md`. Do not upload private customer information. This public historical dataset contains customer IDs; use them only for aggregated analysis and do not attempt re-identification.

## 8. Current project status

This repository contains the initial implementation scaffold. Run it against the downloaded Kaggle file, inspect the validation report, execute tests, and capture genuine dashboard evidence before final submission.
