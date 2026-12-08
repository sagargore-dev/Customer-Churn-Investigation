import pandas as pd


def _parse_invoice_dates(series: pd.Series) -> pd.Series:
    """Parse ISO-8601 timestamps first, falling back to day-first parsing for regional formats."""
    if pd.api.types.is_datetime64_any_dtype(series):
        return pd.to_datetime(series, errors="coerce")
    text = series.astype("string").str.strip()
    parsed = pd.to_datetime(text, errors="coerce", format="ISO8601")
    missing = parsed.isna() & text.notna() & text.ne("")
    if missing.any():
        parsed.loc[missing] = pd.to_datetime(
            text.loc[missing], errors="coerce", format="mixed", dayfirst=True
        )
    return parsed


def clean_transactions(raw: pd.DataFrame):
    df = raw.copy()
    initial_rows = len(df)
    log = []

    df["InvoiceNo"] = df["InvoiceNo"].astype("string").str.strip()
    df["StockCode"] = df["StockCode"].astype("string").str.strip()
    df["Description"] = df["Description"].astype("string").str.strip()
    df["Country"] = df["Country"].astype("string").str.strip()
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
    df["InvoiceDate"] = _parse_invoice_dates(df["InvoiceDate"])
    df["CustomerID"] = pd.to_numeric(df["CustomerID"], errors="coerce")

    def exclude(mask, reason):
        nonlocal df
        count = int(mask.sum())
        log.append({"check": reason, "rows_removed": count})
        df = df.loc[~mask].copy()

    exclude(df["InvoiceNo"].isna() | df["InvoiceNo"].eq(""), "Missing invoice number")
    exclude(df["StockCode"].isna() | df["StockCode"].eq(""), "Missing product code")
    exclude(df["Description"].isna() | df["Description"].eq(""), "Missing description")
    exclude(df["InvoiceDate"].isna(), "Invalid invoice date")
    exclude(df["Quantity"].isna() | df["UnitPrice"].isna(), "Invalid numeric quantity/price")
    exclude(df["InvoiceNo"].str.upper().str.startswith("C", na=False), "Cancellation invoices")
    exclude(df["Quantity"] <= 0, "Non-positive quantities / returns")
    exclude(df["UnitPrice"] <= 0, "Non-positive unit prices")

    before_dedup = len(df)
    df = df.drop_duplicates().copy()
    log.append({"check": "Exact duplicate rows", "rows_removed": before_dedup - len(df)})

    df["Revenue"] = (df["Quantity"] * df["UnitPrice"]).round(2)
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["OrderDate"] = df["InvoiceDate"].dt.date
    df["YearMonth"] = df["InvoiceDate"].dt.to_period("M").astype(str)
    df["DayOfWeek"] = df["InvoiceDate"].dt.day_name()
    df["Hour"] = df["InvoiceDate"].dt.hour

    summary = {
        "input_rows": initial_rows,
        "clean_rows": len(df),
        "removed_rows": initial_rows - len(df),
        "retention_pct": round((len(df) / initial_rows * 100), 2) if initial_rows else 0,
        "cleaning_log": pd.DataFrame(log)
    }
    return df.reset_index(drop=True), summary
