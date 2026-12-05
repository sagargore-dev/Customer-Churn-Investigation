from src.config import (
    PROCESSED_DIR, REPORTS_DIR, SUMMARIES_DIR, FIGURES_DIR,
    ensure_project_directories
)
from src.data_loader import load_dataset
from src.data_cleaning import clean_dataset
from src.data_validation import validate_cleaned_data
from src.exploratory_analysis import (
    build_data_dictionary, data_quality_report, business_question_answers
)
from src.visualizations import create_visualizations
from src.insights import create_insights_text

def main():
    ensure_project_directories()
    print("=" * 78)
    print("ARROWSTACK TASK 1 — CUSTOMER CHURN INVESTIGATION")
    print("=" * 78)

    raw_df = load_dataset()
    print(f"\nRaw dataset shape: {raw_df.shape}")
    print("\nFirst five records:")
    print(raw_df.head().to_string(index=False))

    dictionary = build_data_dictionary()
    dictionary.to_csv(REPORTS_DIR / "data_dictionary.csv", index=False)

    raw_quality = data_quality_report(raw_df)
    raw_quality.to_csv(REPORTS_DIR / "data_quality_before_cleaning.csv")

    cleaned_df, cleaning_log = clean_dataset(raw_df)
    cleaning_log.to_csv(REPORTS_DIR / "cleaning_log.csv", index=False)
    validate_cleaned_data(cleaned_df)

    final_quality = data_quality_report(cleaned_df)
    final_quality.to_csv(REPORTS_DIR / "data_quality_after_cleaning.csv")
    cleaned_df.to_csv(PROCESSED_DIR / "telco_churn_cleaned.csv", index=False)

    print("\nCleaned dataset shape:", cleaned_df.shape)
    print("\nPost-cleaning quality report:")
    print(final_quality.to_string())

    churn_rate = cleaned_df["ChurnFlag"].mean() * 100
    print(f"\nOverall churn rate: {churn_rate:.2f}%")
    print("\nChurn counts:")
    print(cleaned_df["Churn"].value_counts().to_string())

    summaries = business_question_answers(cleaned_df)
    for column, summary in summaries.items():
        print(f"\nChurn by {column}:")
        print(summary.to_string())
        summary.to_csv(SUMMARIES_DIR / f"churn_by_{column.lower()}.csv")

    corr = create_visualizations(cleaned_df, FIGURES_DIR)
    corr.to_csv(SUMMARIES_DIR / "numeric_correlation_matrix.csv")

    insights = create_insights_text(cleaned_df, summaries)
    (REPORTS_DIR / "business_insights.txt").write_text(insights, encoding="utf-8")

    # A concise machine-readable headline summary for evidence/review.
    summary = {
        "total_customers": len(cleaned_df),
        "churned_customers": int(cleaned_df["ChurnFlag"].sum()),
        "retained_customers": int((cleaned_df["ChurnFlag"] == 0).sum()),
        "overall_churn_rate_percent": round(churn_rate, 2),
        "missing_values_after_cleaning": int(cleaned_df.isna().sum().sum()),
        "duplicate_customer_ids": int(cleaned_df["customerID"].duplicated().sum())
    }
    import pandas as pd
    pd.DataFrame([summary]).to_csv(REPORTS_DIR / "project_summary.csv", index=False)

    print("\n" + insights)
    print("\nValidation passed.")
    print(f"Charts: {FIGURES_DIR}")
    print(f"Reports: {REPORTS_DIR}")
    print(f"Summaries: {SUMMARIES_DIR}")
    print("\nProject execution completed.")

if __name__ == "__main__":
    main()
