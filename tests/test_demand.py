import pandas as pd
from src.demand_analysis import calculate_kpis, monthly_demand

def test_kpis_and_monthly():
    df=pd.DataFrame({
        "InvoiceNo":["1","1","2"],"CustomerID":[10,10,11],
        "StockCode":["A","B","A"],"Quantity":[2,1,3],
        "Revenue":[4.0,3.0,6.0],"YearMonth":["2011-01"]*3
    })
    k=calculate_kpis(df)
    assert k["orders"] == 2
    assert k["revenue"] == 13.0
    assert k["aov"] == 6.5
    assert monthly_demand(df)["Orders"].iloc[0] == 2
