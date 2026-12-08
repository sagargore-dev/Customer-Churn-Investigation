# Data Dictionary

| Field | Meaning | Type | Notes |
|---|---|---|---|
| InvoiceNo | Invoice identifier | String | Prefix `C` indicates cancellation |
| StockCode | Product identifier | String | Treat as categorical identifier |
| Description | Product description | String | May be missing or inconsistent |
| Quantity | Units on invoice line | Numeric | Negative values can indicate returns |
| InvoiceDate | Invoice timestamp | Datetime | Parsed with day-first handling |
| UnitPrice | Price per unit | Numeric | Source currency is GBP (£) |
| CustomerID | Customer identifier | Numeric / nullable | Missing IDs do not prevent invoice-level analysis |
| Country | Customer country | String | Used for geographic grouping |
| Revenue | Calculated line sales | Numeric | `Quantity × UnitPrice`; not profit |

Confirm exact source schema and any additional fields against the downloaded Kaggle file.
