# Production / Research Readiness Roadmap

## Security and privacy
Keep raw data access-controlled; avoid publishing customer-level exports; use aggregated dashboard outputs; never commit secrets.

## Scalability
Move from in-memory CSV processing to Parquet/SQL or a warehouse for larger volumes; use scheduled batch processing; cache repeatable aggregates; constrain basket mining to selected periods/categories.

## Governance
Version datasets and code; record source URL, download date, schema, checksum and cleaning policy; maintain lineage and decision logs.

## Maintainability
Add structured logging, configuration management, typed interfaces, CI tests, dependency pinning and monitoring for schema drift.

## Business validation
Pilot cross-sell hypotheses with controlled experiments and measure incremental conversion/revenue before claiming impact.
