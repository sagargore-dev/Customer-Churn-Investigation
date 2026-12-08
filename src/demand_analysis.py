import pandas as pd

def calculate_kpis(df: pd.DataFrame) -> dict:
    orders = int(df["InvoiceNo"].nunique())
    revenue = float(df["Revenue"].sum())
    return {
        "revenue": revenue,
        "orders": orders,
        "customers": int(df["CustomerID"].nunique()),
        "products": int(df["StockCode"].nunique()),
        "units": int(df["Quantity"].sum()),
        "aov": revenue / orders if orders else 0,
        "avg_basket_units": float(df.groupby("InvoiceNo")["Quantity"].sum().mean()) if orders else 0
    }

def monthly_demand(df):
    return (df.groupby("YearMonth", as_index=False)
            .agg(Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"),
                 Units=("Quantity", "sum")).sort_values("YearMonth"))

def top_products(df, metric="Revenue", n=15):
    return (df.groupby(["StockCode", "Description"], as_index=False)
            .agg(Revenue=("Revenue", "sum"), Units=("Quantity", "sum"),
                 Orders=("InvoiceNo", "nunique"))
            .sort_values(metric, ascending=False).head(n))

def country_performance(df, n=15):
    return (df.groupby("Country", as_index=False)
            .agg(Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"),
                 Customers=("CustomerID", "nunique"), Units=("Quantity", "sum"))
            .sort_values("Revenue", ascending=False).head(n))

def order_summary(df):
    return (df.groupby("InvoiceNo", as_index=False)
            .agg(OrderDate=("InvoiceDate", "min"), Country=("Country", "first"),
                 CustomerID=("CustomerID", "first"), BasketUnits=("Quantity", "sum"),
                 BasketValue=("Revenue", "sum"), UniqueProducts=("StockCode", "nunique")))
