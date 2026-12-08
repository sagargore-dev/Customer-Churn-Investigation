def generate_insights(kpis, monthly, products, rules):
    insights = []
    if not monthly.empty:
        peak = monthly.loc[monthly["Revenue"].idxmax()]
        insights.append(f"Highest-revenue month in the selected period: {peak['YearMonth']} (£{peak['Revenue']:,.2f}).")
    if not products.empty:
        p = products.iloc[0]
        insights.append(f"Top product by revenue: {p['Description']} (£{p['Revenue']:,.2f}).")
    if not rules.empty:
        r = rules.iloc[0]
        insights.append(
            f"Strongest displayed association by lift: {r['antecedents']} → {r['consequents']} "
            f"(lift {r['lift']:.2f}, confidence {r['confidence']:.1%}, support {r['support']:.1%})."
        )
    insights.append(
        f"Selected data contains {kpis['orders']:,} orders and £{kpis['revenue']:,.2f} in recorded sales revenue. "
        "Association is not proof of causation."
    )
    return insights
