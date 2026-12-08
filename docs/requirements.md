# Requirements and Acceptance Criteria

## Stakeholder
Primary: retail owner / commercial manager. Secondary: merchandising analyst.

## Decisions supported
- Identify products and periods associated with higher recorded sales.
- Review order values and basket composition.
- Explore products frequently appearing together to generate cross-selling hypotheses.

## Inputs
Historical transaction-level file with invoice, product, quantity, date, unit price and country fields.

## Outputs
Validated transaction table, demand metrics, monthly/product/country summaries, basket matrix, association rules and an interactive dashboard.

## Constraints
Historical observational data; source currency is GBP; no cost, inventory, promotions or customer demographics; large datasets may require sampling or higher support thresholds for basket mining.

## Success measures
- Required fields are validated before analysis.
- Cleaning actions are logged and reproducible.
- Demand KPIs reconcile to cleaned transaction rows.
- Association rules include support, confidence and lift.
- Dashboard filters update the analysis.
- Tests pass and a mentor can reproduce the workflow from README instructions.

## Acceptance checklist
- [ ] Data dictionary and source record complete
- [ ] Data cleaning and quality checks documented
- [ ] EDA answers explicit business questions
- [ ] Evidence-based insights and caveats included
- [ ] Limitations and next steps documented
- [ ] Tests and validation evidence captured
- [ ] README, dashboard demo and presentation complete
