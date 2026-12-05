import pandas as pd

from src.data_validation import validate_required_columns, validate_customer_ids, validate_churn_labels

def clean_dataset(raw_df):
    """
    Return a cleaned copy and a cleaning log.
    Blank TotalCharges values are set to zero only when tenure is zero,
    after verifying that relationship. Other unresolved missing values
    are reported rather than silently imputed.
    """
    validate_required_columns(raw_df)
    df = raw_df.copy()
    log = []

    original_rows = len(df)
    exact_duplicates = int(df.duplicated().sum())
    if exact_duplicates:
        df = df.drop_duplicates().copy()
    log.append({
        "check": "Exact duplicate rows",
        "observed": exact_duplicates,
        "action": "Removed exact duplicate rows" if exact_duplicates else "No action required"
    })

    validate_customer_ids(df)
    validate_churn_labels(df)

    # Normalize text fields by trimming surrounding whitespace.
    text_columns = df.select_dtypes(include="object").columns
    for col in text_columns:
        df[col] = df[col].map(lambda value: value.strip() if isinstance(value, str) else value)

    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    missing_total = df["TotalCharges"].isna()
    zero_tenure_missing = missing_total & df["tenure"].eq(0)
    count_zero_tenure = int(zero_tenure_missing.sum())
    df.loc[zero_tenure_missing, "TotalCharges"] = 0.0

    unresolved_total = int(df["TotalCharges"].isna().sum())
    log.append({
        "check": "Missing TotalCharges",
        "observed": int(missing_total.sum()),
        "action": (
            f"Set {count_zero_tenure} blank values to 0 for zero-tenure customers; "
            f"{unresolved_total} unresolved"
        )
    })

    # Preserve remaining missing values; expose them in the quality report.
    df["SeniorCitizenLabel"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
    df["TenureGroup"] = pd.cut(
        df["tenure"],
        bins=[-1, 12, 24, 48, 72],
        labels=["0–12 months", "13–24 months", "25–48 months", "49–72 months"]
    )
    df["ChurnFlag"] = df["Churn"].map({"No": 0, "Yes": 1})

    log.append({
        "check": "Rows",
        "observed": original_rows,
        "action": f"{len(df)} rows retained after cleaning"
    })
    return df, pd.DataFrame(log)
