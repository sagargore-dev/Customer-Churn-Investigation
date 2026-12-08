# Methodology and Business Questions

## Demand analysis
1. What is the recorded sales revenue and number of orders by month?
2. Which products contribute most to recorded sales revenue and units?
3. Which countries contribute most to revenue and orders?
4. How does order value vary across invoices?

## Market basket analysis
- Basket = unique product codes on one invoice.
- Frequent itemsets are mined with Apriori.
- Support = share of baskets containing the itemset.
- Confidence = share of baskets containing antecedent that also contain consequent.
- Lift = confidence divided by consequent support.
- Lift above 1 indicates positive co-occurrence relative to independence, not causation.

## Financial interpretation
Line revenue is quantity multiplied by unit price. Costs, discounts beyond recorded price, shipping and overhead are not available, so profit and margin cannot be calculated.

## Returns and cancellations
The primary positive-sales view excludes cancellation invoices, non-positive quantities and non-positive prices. Exclusion counts are retained in the cleaning log. A future extension may create a separate returns/cancellations analysis.
