# Decision Log

| Date | Decision | Rationale | Trade-off |
|---|---|---|---|
| 2026-12-08 | Use Kaggle Online Retail Transactions schema | Supports invoice-level demand and basket analysis | Dataset version must be recorded after download |
| 2026-12-08 | Use Streamlit dashboard | Fast, reproducible Python-first delivery | Less frontend customization than a separate web app |
| 2026-12-08 | Use invoice as basket | Invoice is the transaction unit in the source schema | Does not represent customer sessions outside invoice boundaries |
| 2026-12-08 | Exclude cancellations, returns and invalid positive-sales lines from main sales view | Prevents negative/invalid lines distorting positive-sales metrics | Return behaviour needs a separate analysis |
