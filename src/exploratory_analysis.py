import pandas as pd

def build_data_dictionary():
    rows = [
        ("customerID", "Unique customer identifier", "Identifier"),
        ("gender", "Customer gender category", "Categorical"),
        ("SeniorCitizen", "Senior citizen flag (1 = yes, 0 = no)", "Binary"),
        ("Partner", "Whether the customer has a partner", "Categorical"),
        ("Dependents", "Whether the customer has dependents", "Categorical"),
        ("tenure", "Number of months the customer has stayed", "Numeric"),
        ("PhoneService", "Whether phone service is subscribed", "Categorical"),
        ("MultipleLines", "Multiple phone lines status", "Categorical"),
        ("InternetService", "Internet service type", "Categorical"),
        ("OnlineSecurity", "Online security add-on status", "Categorical"),
        ("OnlineBackup", "Online backup add-on status", "Categorical"),
        ("DeviceProtection", "Device protection add-on status", "Categorical"),
        ("TechSupport", "Technical support add-on status", "Categorical"),
        ("StreamingTV", "Streaming TV add-on status", "Categorical"),
        ("StreamingMovies", "Streaming movies add-on status", "Categorical"),
        ("Contract", "Contract term", "Categorical"),
        ("PaperlessBilling", "Paperless billing status", "Categorical"),
        ("PaymentMethod", "Customer payment method", "Categorical"),
        ("MonthlyCharges", "Current monthly amount charged", "Numeric"),
        ("TotalCharges", "Total amount charged to date", "Numeric after cleaning"),
        ("Churn", "Whether the customer left", "Target label")
    ]
    return pd.DataFrame(rows, columns=["column", "description", "type"])

def data_quality_report(df):
    report = pd.DataFrame({
        "dtype": df.dtypes.astype(str),
        "missing_count": df.isna().sum(),
        "missing_percent": (df.isna().mean() * 100).round(2),
        "unique_values": df.nunique(dropna=True)
    })
    return report

def churn_summary(df, column):
    summary = (
        df.groupby(column, dropna=False, observed=False)
          .agg(customers=("ChurnFlag", "size"),
               churned=("ChurnFlag", "sum"),
               churn_rate=("ChurnFlag", "mean"))
          .sort_values("churn_rate", ascending=False)
    )
    summary["churn_rate_percent"] = (summary["churn_rate"] * 100).round(2)
    return summary

def business_question_answers(df):
    """Create reproducible summary tables for the project's business questions."""
    segment_columns = [
        "Contract", "TenureGroup", "InternetService", "PaymentMethod",
        "OnlineSecurity", "TechSupport", "PaperlessBilling",
        "Partner", "Dependents", "SeniorCitizenLabel"
    ]
    return {column: churn_summary(df, column) for column in segment_columns}
