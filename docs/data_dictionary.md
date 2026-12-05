# Data Dictionary

The dataset contains 21 original fields. A machine-readable copy is generated at `outputs/reports/data_dictionary.csv` when the project runs.

| Field | Description | Type |
|---|---|---|
| customerID | Unique customer identifier | Identifier |
| gender | Customer gender category | Categorical |
| SeniorCitizen | Senior citizen flag (1/0) | Binary |
| Partner | Whether customer has a partner | Categorical |
| Dependents | Whether customer has dependents | Categorical |
| tenure | Number of months as a customer | Numeric |
| PhoneService | Phone service subscription status | Categorical |
| MultipleLines | Multiple phone lines status | Categorical |
| InternetService | Internet service type | Categorical |
| OnlineSecurity | Online security add-on status | Categorical |
| OnlineBackup | Online backup add-on status | Categorical |
| DeviceProtection | Device protection add-on status | Categorical |
| TechSupport | Technical support add-on status | Categorical |
| StreamingTV | Streaming TV add-on status | Categorical |
| StreamingMovies | Streaming movies add-on status | Categorical |
| Contract | Contract term | Categorical |
| PaperlessBilling | Paperless billing status | Categorical |
| PaymentMethod | Customer payment method | Categorical |
| MonthlyCharges | Current monthly amount charged | Numeric |
| TotalCharges | Total amount charged to date | Numeric after conversion |
| Churn | Whether customer left | Target label |
