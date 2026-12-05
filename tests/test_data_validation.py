import pandas as pd
import pytest

from src.data_validation import (
    validate_required_columns, validate_customer_ids, validate_churn_labels
)
from src.data_cleaning import clean_dataset
from src.exploratory_analysis import build_data_dictionary

def sample_data():
    return pd.DataFrame({
        "customerID": ["A1", "A2"],
        "gender": ["Female", "Male"],
        "SeniorCitizen": [0, 1],
        "Partner": ["Yes", "No"],
        "Dependents": ["No", "No"],
        "tenure": [0, 12],
        "PhoneService": ["No", "Yes"],
        "MultipleLines": ["No phone service", "No"],
        "InternetService": ["DSL", "Fiber optic"],
        "OnlineSecurity": ["Yes", "No"],
        "OnlineBackup": ["No", "Yes"],
        "DeviceProtection": ["Yes", "No"],
        "TechSupport": ["No", "No"],
        "StreamingTV": ["No", "Yes"],
        "StreamingMovies": ["No", "Yes"],
        "Contract": ["Month-to-month", "One year"],
        "PaperlessBilling": ["Yes", "No"],
        "PaymentMethod": ["Electronic check", "Mailed check"],
        "MonthlyCharges": [29.85, 70.0],
        "TotalCharges": ["", "840.0"],
        "Churn": ["No", "Yes"]
    })

def test_required_columns_pass():
    assert validate_required_columns(sample_data()) is True

def test_duplicate_customer_ids_fail():
    df = sample_data()
    df.loc[1, "customerID"] = "A1"
    with pytest.raises(ValueError):
        validate_customer_ids(df)

def test_invalid_churn_label_fails():
    df = sample_data()
    df.loc[0, "Churn"] = "Maybe"
    with pytest.raises(ValueError):
        validate_churn_labels(df)

def test_zero_tenure_blank_total_charges_cleaned_to_zero():
    cleaned, log = clean_dataset(sample_data())
    assert cleaned.loc[0, "TotalCharges"] == 0.0
    assert cleaned["TotalCharges"].isna().sum() == 0

def test_data_dictionary_has_all_original_columns():
    dictionary = build_data_dictionary()
    assert len(dictionary) == 21
    assert "customerID" in dictionary["column"].values
