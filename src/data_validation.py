import pandas as pd
from src.config import EXPECTED_COLUMNS

def validate_required_columns(df):
    missing = sorted(set(EXPECTED_COLUMNS) - set(df.columns))
    if missing:
        raise ValueError(f"Dataset is missing required columns: {missing}")
    return True

def validate_customer_ids(df):
    if "customerID" not in df.columns:
        raise ValueError("customerID column is required.")
    if df["customerID"].isna().any():
        raise ValueError("customerID contains missing values.")
    if df["customerID"].duplicated().any():
        raise ValueError("customerID contains duplicate identifiers.")
    return True

def validate_churn_labels(df):
    if "Churn" not in df.columns:
        raise ValueError("Churn column is required.")
    valid = {"Yes", "No"}
    observed = set(df["Churn"].dropna().unique())
    if not observed.issubset(valid) or df["Churn"].isna().any():
        raise ValueError(f"Unexpected or missing churn labels: {observed}")
    return True

def validate_cleaned_data(df):
    validate_required_columns(df)
    validate_customer_ids(df)
    validate_churn_labels(df)
    if df["TotalCharges"].isna().any():
        raise ValueError("TotalCharges still contains missing values.")
    if (df["tenure"] < 0).any():
        raise ValueError("tenure contains negative values.")
    if (df["MonthlyCharges"] < 0).any():
        raise ValueError("MonthlyCharges contains negative values.")
    return True
