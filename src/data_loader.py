from pathlib import Path
import pandas as pd
from .config import RAW_DIR, EXPECTED_COLUMNS

ALIASES = {
    "invoiceno": "InvoiceNo", "invoice": "InvoiceNo",
    "stockcode": "StockCode", "stock_code": "StockCode",
    "description": "Description", "product": "Description",
    "quantity": "Quantity", "invoicedate": "InvoiceDate",
    "invoice_date": "InvoiceDate", "unitprice": "UnitPrice",
    "unit_price": "UnitPrice", "customerid": "CustomerID",
    "customer_id": "CustomerID", "country": "Country"
}

def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename = {}
    for col in df.columns:
        key = str(col).strip().lower().replace(" ", "").replace("-", "_")
        rename[col] = ALIASES.get(key, str(col).strip())
    return df.rename(columns=rename)

def load_file(file_or_path) -> pd.DataFrame:
    name = getattr(file_or_path, "name", str(file_or_path)).lower()
    if name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(file_or_path)
    elif name.endswith(".csv"):
        try:
            df = pd.read_csv(file_or_path, encoding="utf-8-sig")
        except UnicodeDecodeError:
            if hasattr(file_or_path, "seek"):
                file_or_path.seek(0)
            df = pd.read_csv(file_or_path, encoding="latin-1")
    else:
        raise ValueError("Unsupported file. Upload a CSV or Excel (.xlsx) file.")
    df = normalize_columns(df)
    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    return df[EXPECTED_COLUMNS].copy()

def find_default_dataset():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    candidates = list(RAW_DIR.glob("*.csv")) + list(RAW_DIR.glob("*.xlsx"))
    return candidates[0] if candidates else None
