def create_insights_text(df, segment_summaries):
    churn_rate = df["ChurnFlag"].mean() * 100
    lines = [
        "CUSTOMER CHURN INVESTIGATION — GENERATED FINDINGS",
        "",
        f"Overall observed churn rate: {churn_rate:.2f}%",
        "",
        "Highest-churn segment in each examined category (descriptive association only):"
    ]
    for column, summary in segment_summaries.items():
        if not summary.empty:
            row = summary.iloc[0]
            lines.append(
                f"- {column}: {row.name} — {row['churn_rate_percent']:.2f}% "
                f"churn rate ({int(row['customers'])} customers)"
            )

    means = df.groupby("Churn")[["tenure", "MonthlyCharges", "TotalCharges"]].mean().round(2)
    lines += [
        "",
        "Mean numeric values by churn label:",
        means.to_string(),
        "",
        "Interpretation and limitations:",
        "- These are descriptive associations; they do not prove causation.",
        "- The sample is a snapshot and does not establish future churn behavior.",
        "- Validate proposed retention actions with controlled experiments and operational data.",
        "",
        "Suggested next steps:",
        "- Investigate onboarding and first-bill experience for early-tenure customers.",
        "- Review service quality and support experience in segments with elevated churn.",
        "- Test transparent retention interventions and measure outcomes before scaling."
    ]
    return "\n".join(lines)
