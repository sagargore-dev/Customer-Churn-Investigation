import pandas as pd
from src.data_cleaning import clean_transactions

def sample():
    return pd.DataFrame([
        ["1001","A","Tea",2,"01/12/2010 10:00",3.0,10,"UK"],
        ["C1002","B","Coffee",1,"01/12/2010 10:05",4.0,10,"UK"],
        ["1003","C","Cake",-1,"01/12/2010 10:10",2.0,11,"UK"],
        ["1004","D","Milk",1,"01/12/2010 10:15",0.0,11,"UK"],
        ["1005","E","Bread",3,"01/12/2010 10:20",1.5,12,"UK"],
    ],columns=["InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country"])

def test_cleaning_excludes_cancellations_returns_and_zero_price():
    clean, summary = clean_transactions(sample())
    assert len(clean) == 2
    assert set(clean["InvoiceNo"]) == {"1001","1005"}
    assert summary["removed_rows"] == 3
    assert (clean["Revenue"] >= 0).all()

def test_revenue_calculation():
    clean, _ = clean_transactions(sample())
    assert clean.loc[clean.InvoiceNo == "1001","Revenue"].iloc[0] == 6.0


def test_iso_and_dayfirst_dates_both_parse_accurately():
    df = pd.DataFrame([
        ["2001", "A", "Tea", 1, "2010-12-01 08:26:00", 2.0, 1, "UK"],
        ["2002", "B", "Mug", 1, "2010-12-13 09:02:00", 3.0, 1, "UK"],
        ["2003", "C", "Cup", 1, "01/12/2010 10:00", 4.0, 2, "UK"],
        ["2004", "D", "Plate", 1, "13/12/2010 10:00", 5.0, 2, "UK"],
    ], columns=["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"])
    clean, summary = clean_transactions(df)
    assert len(clean) == 4
    assert summary["removed_rows"] == 0
    assert (clean["YearMonth"] == "2010-12").all()
    assert list(clean["InvoiceDate"].dt.day) == [1, 13, 1, 13]
