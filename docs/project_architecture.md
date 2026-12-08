# Project Architecture

1. **Input:** CSV/XLSX upload or local file in `data/raw/`.
2. **Loading:** normalize column aliases and validate required schema.
3. **Cleaning:** parse types; log exclusions; remove cancellations, returns, invalid prices, missing key fields and exact duplicates from positive-sales analysis.
4. **Analysis:** demand aggregation and invoice-level basket construction.
5. **Association:** Apriori frequent itemsets and confidence/lift-based rules.
6. **Presentation:** Streamlit dashboard, CSV exports and evidence.
7. **Quality:** pytest unit tests plus validation report.

Raw files are not overwritten. Processed data and generated outputs are excluded from Git by default.
