import pandas as pd

def validate_transactions(df: pd.DataFrame) -> dict:
    checks = [
        ("Required columns present", all(c in df.columns for c in
         ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "Country"])),
        ("No missing invoice IDs", not df["InvoiceNo"].isna().any()),
        ("No missing product codes", not df["StockCode"].isna().any()),
        ("Positive quantities", bool((df["Quantity"] > 0).all())),
        ("Positive unit prices", bool((df["UnitPrice"] > 0).all())),
        ("Non-negative calculated revenue", bool((df["Revenue"] >= 0).all())),
        ("No exact duplicate rows", not df.duplicated().any()),
    ]
    results = pd.DataFrame([{"check": n, "passed": bool(ok)} for n, ok in checks])
    return {"passed": int(results["passed"].sum()), "total": len(results),
            "all_passed": bool(results["passed"].all()), "results": results}

def profile_raw_data(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "column": df.columns,
        "dtype": [str(x) for x in df.dtypes],
        "missing": [int(x) for x in df.isna().sum()],
        "missing_pct": [(float(x) / len(df) * 100 if len(df) else 0) for x in df.isna().sum()],
        "unique_values": [int(df[c].nunique(dropna=True)) for c in df.columns]
    })
