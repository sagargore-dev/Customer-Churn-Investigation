import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def create_visualizations(df, figures_dir):
    sns.set_theme(style="whitegrid", palette="Set2")
    figures_dir.mkdir(parents=True, exist_ok=True)

    # 1. Churn distribution
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.countplot(data=df, x="Churn", order=["No", "Yes"], ax=ax)
    ax.set(title="Customer Churn Distribution", xlabel="Churn", ylabel="Customers")
    fig.tight_layout()
    fig.savefig(figures_dir / "01_churn_distribution.png", dpi=160)
    plt.close(fig)

    # 2. Numeric distributions
    numeric = ["tenure", "MonthlyCharges", "TotalCharges"]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    for column, ax in zip(numeric, axes):
        sns.histplot(data=df, x=column, kde=True, ax=ax)
        ax.set_title(f"Distribution of {column}")
    fig.tight_layout()
    fig.savefig(figures_dir / "02_numeric_distributions.png", dpi=160)
    plt.close(fig)

    # 3. Churn rate by key segments
    segments = ["Contract", "TenureGroup", "InternetService", "PaymentMethod", "TechSupport"]
    fig, axes = plt.subplots(3, 2, figsize=(15, 14))
    for column, ax in zip(segments, axes.flatten()):
        order = (
            df.groupby(column, observed=False)["ChurnFlag"]
              .mean().sort_values(ascending=False).index
        )
        sns.barplot(
            data=df, x=column, y="ChurnFlag", order=order,
            estimator=np.mean, errorbar=None, ax=ax
        )
        ax.set_title(f"Churn Rate by {column}")
        ax.set_ylabel("Churn rate")
        ax.tick_params(axis="x", rotation=25)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f"{y:.0%}"))
    axes.flatten()[-1].axis("off")
    fig.tight_layout()
    fig.savefig(figures_dir / "03_churn_by_segments.png", dpi=160)
    plt.close(fig)

    # 4. Numeric values by churn status
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    sns.boxplot(data=df, x="Churn", y="tenure", order=["No", "Yes"], ax=axes[0])
    axes[0].set_title("Tenure by Churn Status")
    sns.boxplot(data=df, x="Churn", y="MonthlyCharges", order=["No", "Yes"], ax=axes[1])
    axes[1].set_title("Monthly Charges by Churn Status")
    fig.tight_layout()
    fig.savefig(figures_dir / "04_numeric_by_churn.png", dpi=160)
    plt.close(fig)

    # 5. Correlation heatmap
    columns = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen", "ChurnFlag"]
    corr = df[columns].corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", center=0, ax=ax)
    ax.set_title("Correlation Matrix")
    fig.tight_layout()
    fig.savefig(figures_dir / "05_correlation_matrix.png", dpi=160)
    plt.close(fig)
    return corr
