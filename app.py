from html import escape
from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DIR, REPORTS_DIR, ensure_project_directories
from src.data_cleaning import clean_dataset
from src.data_loader import load_dataset
from src.data_validation import validate_cleaned_data
from src.exploratory_analysis import data_quality_report

# ---------------------------------------------------------------------------
# Design tokens & semantic palette
# ---------------------------------------------------------------------------
CHURN_COLOR = "#D14338"
RETAINED_COLOR = "#475569"
ACCENT_COLOR = "#1D4ED8"
MUTED_SLATE = "#94A3B8"
BORDER_COLOR = "#E5E7EB"
GRID_COLOR = "#EEF2F6"
INK_PRIMARY = "#111827"
INK_SECONDARY = "#4B5563"
INK_MUTED = "#6B7280"
FONT_STACK = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"

SEGMENT_LABELS = {
    "Contract": "Contract Term",
    "TenureGroup": "Tenure Cohort",
    "InternetService": "Internet Service",
    "PaymentMethod": "Payment Method",
    "TechSupport": "Tech Support",
    "OnlineSecurity": "Online Security",
    "PaperlessBilling": "Paperless Billing",
    "Partner": "Partner Status",
    "Dependents": "Dependents",
    "SeniorCitizenLabel": "Senior Citizen",
}

st.set_page_config(
    page_title="Customer Churn Overview · Arrowstack",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');

:root {
  --canvas: #F7F8FA;
  --surface: #FFFFFF;
  --ink: #111827;
  --ink-2: #374151;
  --muted: #6B7280;
  --line: #E5E7EB;
  --line-soft: #F1F5F9;
  --accent: #1D4ED8;
  --churn: #D14338;
  --retained: #475569;
  --ok-bg: #ECFDF5;
  --ok-fg: #047857;
  --warn-bg: #FEF2F2;
  --warn-fg: #B91C1C;
}

html, body, [class*="css"] {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.stApp {
  background: var(--canvas);
  color: var(--ink);
}

/* Remove Streamlit default top accent bar */
[data-testid="stDecoration"] {
  display: none;
}

header[data-testid="stHeader"] {
  background: rgba(247, 248, 250, 0.85);
  backdrop-filter: blur(8px);
}

.block-container {
  max-width: 1400px !important;
  padding: 1.35rem 2.25rem 3rem !important;
}

/* Sidebar refinement */
[data-testid="stSidebar"] {
  background: var(--surface);
  border-right: 1px solid var(--line);
}

[data-testid="stSidebar"] > div:first-child {
  padding: 1.35rem 1.1rem 1.5rem;
}

.sb-brand {
  font-size: 0.68rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 0.15rem;
}

.sb-title {
  font-size: 1.02rem;
  font-weight: 600;
  color: var(--ink);
  letter-spacing: -0.015em;
  margin: 0;
}

.sb-sub {
  font-size: 0.78rem;
  color: var(--muted);
  margin: 0.25rem 0 0.85rem;
  line-height: 1.4;
}

.sb-divider {
  height: 1px;
  background: var(--line);
  margin: 0.9rem 0;
}

.sb-stat-box {
  background: #F9FAFB;
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 0.7rem 0.85rem;
  margin-top: 0.35rem;
}

.sb-stat-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  font-size: 0.78rem;
  color: var(--ink-2);
  padding: 0.14rem 0;
}

.sb-stat-val {
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
}

/* Neutralize loud multiselect tags in sidebar */
[data-testid="stSidebar"] [data-baseweb="tag"] {
  background: #F3F4F6 !important;
  color: #1F2937 !important;
  border: 1px solid #E5E7EB !important;
  border-radius: 5px !important;
  font-size: 0.75rem !important;
}

[data-testid="stSidebar"] [data-baseweb="tag"] svg {
  fill: #6B7280 !important;
}

/* Editorial Top Masthead */
.masthead {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 1.25rem;
  padding-bottom: 1.1rem;
  border-bottom: 1px solid var(--line);
  margin-bottom: 1.25rem;
  flex-wrap: wrap;
}

.masthead-kicker {
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 0.3rem;
}

.masthead-title {
  font-size: 1.65rem;
  font-weight: 700;
  letter-spacing: -0.03em;
  line-height: 1.18;
  color: var(--ink);
  margin: 0;
}

.masthead-desc {
  font-size: 0.875rem;
  color: var(--muted);
  margin-top: 0.3rem;
  line-height: 1.45;
}

.masthead-meta {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  flex-wrap: wrap;
}

.meta-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 999px;
  padding: 0.34rem 0.75rem;
  font-size: 0.76rem;
  font-weight: 500;
  color: var(--ink-2);
  font-variant-numeric: tabular-nums;
}

.meta-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #10B981;
  display: inline-block;
}

.meta-dot.filtered {
  background: var(--accent);
}

/* Executive KPI Grid */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 0.85rem;
  margin-bottom: 1.25rem;
}

.kpi-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 0.95rem 1.05rem 0.9rem;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 108px;
}

.kpi-card.is-alert {
  border-top: 2px solid var(--churn);
}

.kpi-label {
  font-size: 0.71rem;
  font-weight: 600;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 0.42rem;
}

.kpi-value {
  font-size: 1.55rem;
  font-weight: 700;
  letter-spacing: -0.025em;
  line-height: 1.15;
  color: var(--ink);
  font-variant-numeric: tabular-nums;
}

.kpi-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.4rem;
  margin-top: 0.5rem;
  font-size: 0.75rem;
  color: var(--muted);
  font-variant-numeric: tabular-nums;
}

.kpi-badge {
  display: inline-block;
  font-size: 0.7rem;
  font-weight: 600;
  padding: 0.1rem 0.42rem;
  border-radius: 4px;
  font-variant-numeric: tabular-nums;
}

.kpi-badge.warn {
  background: var(--warn-bg);
  color: var(--warn-fg);
}

.kpi-badge.ok {
  background: var(--ok-bg);
  color: var(--ok-fg);
}

.kpi-badge.neutral {
  background: #F3F4F6;
  color: #4B5563;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
  gap: 1.65rem;
  border-bottom: 1px solid var(--line);
  margin-bottom: 1.1rem;
}

.stTabs [data-baseweb="tab"] {
  height: 2.65rem;
  padding: 0 0.1rem;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--muted);
  background: transparent;
}

.stTabs [aria-selected="true"] {
  color: var(--ink) !important;
  font-weight: 600 !important;
  border-bottom-color: var(--accent) !important;
}

/* Card Typography inside st.container(border=True) */
.card-title {
  font-size: 0.94rem;
  font-weight: 600;
  color: var(--ink);
  letter-spacing: -0.01em;
  margin: 0;
  line-height: 1.3;
}

.card-sub {
  font-size: 0.78rem;
  color: var(--muted);
  margin: 0.18rem 0 0.55rem;
  line-height: 1.4;
}

/* Split summary micro-table */
.mini-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8rem;
  margin-top: 0.35rem;
  font-variant-numeric: tabular-nums;
}

.mini-table th {
  text-align: left;
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--muted);
  padding: 0.45rem 0.4rem;
  border-bottom: 1px solid var(--line);
}

.mini-table th.num, .mini-table td.num {
  text-align: right;
}

.mini-table td {
  padding: 0.5rem 0.4rem;
  border-bottom: 1px solid var(--line-soft);
  color: var(--ink-2);
}

.mini-table tr:last-child td {
  border-bottom: 0;
}

.swatch {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 2px;
  margin-right: 0.45rem;
  vertical-align: middle;
}

/* Insights & Actions cards */
.action-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.85rem;
  margin-top: 0.5rem;
}

.action-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 1rem 1.1rem;
}

.action-num {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.7rem;
  font-weight: 500;
  color: var(--accent);
  margin-bottom: 0.25rem;
}

.action-title {
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--ink);
  margin-bottom: 0.3rem;
}

.action-body {
  font-size: 0.82rem;
  color: var(--ink-2);
  line-height: 1.5;
  margin: 0;
}

.guardrail-note {
  background: #F9FAFB;
  border: 1px solid var(--line);
  border-left: 3px solid #64748B;
  border-radius: 8px;
  padding: 0.85rem 1rem;
  margin-top: 1rem;
  font-size: 0.82rem;
  color: var(--ink-2);
  line-height: 1.5;
}

.guardrail-note strong {
  color: var(--ink);
}

/* Footer */
.app-footer {
  margin-top: 2rem;
  padding-top: 0.9rem;
  border-top: 1px solid var(--line);
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.5rem;
  font-size: 0.75rem;
  color: var(--muted);
}

@media (max-width: 1120px) {
  .kpi-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .block-container {
    padding: 1rem 1rem 2rem !important;
  }
  .kpi-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .action-grid {
    grid-template-columns: 1fr;
  }
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Data loading & evidence persistence
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading customer dataset...")
def get_data():
    ensure_project_directories()
    raw = load_dataset()
    clean, cleaning_log = clean_dataset(raw)
    validate_cleaned_data(clean)

    quality_before = data_quality_report(raw)
    quality_after = data_quality_report(clean)
    quality_before.to_csv(REPORTS_DIR / "dashboard_quality_before.csv")
    quality_after.to_csv(REPORTS_DIR / "dashboard_quality_after.csv")
    cleaning_log.to_csv(REPORTS_DIR / "dashboard_cleaning_log.csv", index=False)
    clean.to_csv(PROCESSED_DIR / "telco_churn_cleaned.csv", index=False)
    return raw, clean, cleaning_log, quality_before, quality_after


# ---------------------------------------------------------------------------
# UI & Chart helpers
# ---------------------------------------------------------------------------
def apply_chart_theme(
    fig,
    *,
    height: int = 330,
    xaxis_title: str = "",
    yaxis_title: str = "",
    showlegend: bool = True,
    margin: dict | None = None,
):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        font=dict(family=FONT_STACK, color=INK_SECONDARY, size=12),
        margin=margin or dict(t=24, b=36, l=46, r=18),
        showlegend=showlegend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
            title_text="",
            font=dict(size=11, color=INK_SECONDARY),
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor=BORDER_COLOR,
            font=dict(family=FONT_STACK, size=12, color=INK_PRIMARY),
        ),
        xaxis=dict(
            title=dict(text=xaxis_title, font=dict(size=11, color=INK_MUTED)),
            showgrid=False,
            linecolor=BORDER_COLOR,
            tickfont=dict(size=11, color=INK_MUTED),
            zeroline=False,
        ),
        yaxis=dict(
            title=dict(text=yaxis_title, font=dict(size=11, color=INK_MUTED)),
            gridcolor=GRID_COLOR,
            gridwidth=1,
            zeroline=False,
            linecolor="rgba(0,0,0,0)",
            tickfont=dict(size=11, color=INK_MUTED),
        ),
    )
    return fig


def card_header(title: str, subtitle: str):
    st.markdown(
        f'<div class="card-title">{escape(title)}</div>'
        f'<div class="card-sub">{escape(subtitle)}</div>',
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: str,
    meta: str,
    badge_text: str = "",
    badge_tone: str = "neutral",
    alert: bool = False,
) -> str:
    card_cls = "kpi-card is-alert" if alert else "kpi-card"
    badge_html = (
        f'<span class="kpi-badge {badge_tone}">{escape(badge_text)}</span>'
        if badge_text
        else ""
    )
    return (
        f'<div class="{card_cls}">'
        f'<div>'
        f'<div class="kpi-label">{escape(label)}</div>'
        f'<div class="kpi-value">{escape(value)}</div>'
        f'</div>'
        f'<div class="kpi-foot"><span>{escape(meta)}</span>{badge_html}</div>'
        f'</div>'
    )


try:
    raw_df, df, cleaning_log, quality_before, quality_after = get_data()
except Exception as exc:
    st.error(f"Unable to load or validate the dataset: {exc}")
    st.info(
        "Check your internet connection, or place the IBM/Kaggle CSV at "
        "`data/raw/Telco-Customer-Churn.csv`, then refresh the page."
    )
    st.stop()


# ---------------------------------------------------------------------------
# Filter state & Sidebar
# ---------------------------------------------------------------------------
contract_options = sorted(df["Contract"].dropna().unique().tolist())
internet_options = sorted(df["InternetService"].dropna().unique().tolist())
payment_options = sorted(df["PaymentMethod"].dropna().unique().tolist())
tenure_min = int(df["tenure"].min())
tenure_max = int(df["tenure"].max())

if "flt_churn" not in st.session_state:
    st.session_state["flt_churn"] = "All"
if "flt_contracts" not in st.session_state:
    st.session_state["flt_contracts"] = contract_options
if "flt_internet" not in st.session_state:
    st.session_state["flt_internet"] = internet_options
if "flt_payments" not in st.session_state:
    st.session_state["flt_payments"] = payment_options
if "flt_tenure" not in st.session_state:
    st.session_state["flt_tenure"] = (tenure_min, tenure_max)


def reset_all_filters():
    st.session_state["flt_churn"] = "All"
    st.session_state["flt_contracts"] = contract_options
    st.session_state["flt_internet"] = internet_options
    st.session_state["flt_payments"] = payment_options
    st.session_state["flt_tenure"] = (tenure_min, tenure_max)


with st.sidebar:
    sb_head_l, sb_head_r = st.columns([2.2, 1], vertical_alignment="center")
    with sb_head_l:
        st.markdown(
            '<div class="sb-brand">Arrowstack Analytics</div>'
            '<div class="sb-title">Cohort Filters</div>',
            unsafe_allow_html=True,
        )
    with sb_head_r:
        st.button("Reset", on_click=reset_all_filters, width="stretch")

    st.markdown(
        '<div class="sb-sub">Slice the customer population. All KPIs, charts, and summaries update together.</div>',
        unsafe_allow_html=True,
    )

    churn_choice = st.segmented_control(
        "Churn status",
        options=["All", "Retained", "Churned"],
        key="flt_churn",
        width="stretch",
    )
    if churn_choice is None:
        churn_choice = "All"

    selected_contracts = st.pills(
        "Contract type",
        options=contract_options,
        selection_mode="multi",
        key="flt_contracts",
    )

    selected_internet = st.pills(
        "Internet service",
        options=internet_options,
        selection_mode="multi",
        key="flt_internet",
    )

    selected_payments = st.multiselect(
        "Payment method",
        options=payment_options,
        key="flt_payments",
    )

    tenure_range = st.slider(
        "Customer tenure (months)",
        min_value=tenure_min,
        max_value=tenure_max,
        key="flt_tenure",
    )

churn_map = {"All": ["No", "Yes"], "Retained": ["No"], "Churned": ["Yes"]}
selected_churn = churn_map[churn_choice]

filtered = df[
    df["Contract"].isin(selected_contracts)
    & df["InternetService"].isin(selected_internet)
    & df["PaymentMethod"].isin(selected_payments)
    & df["Churn"].isin(selected_churn)
    & df["tenure"].between(tenure_range[0], tenure_range[1])
].copy()

is_filtered = len(filtered) != len(df)
coverage_pct = (len(filtered) / len(df) * 100) if len(df) else 0.0

with st.sidebar:
    st.markdown('<div class="sb-divider"></div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="sb-stat-box">'
        f'<div class="sb-stat-row"><span>Matched accounts</span><span class="sb-stat-val">{len(filtered):,} / {len(df):,}</span></div>'
        f'<div class="sb-stat-row"><span>Population share</span><span class="sb-stat-val">{coverage_pct:.1f}%</span></div>'
        f'<div class="sb-stat-row"><span>Tenure window</span><span class="sb-stat-val">{tenure_range[0]}–{tenure_range[1]} mos</span></div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="sb-divider"></div>', unsafe_allow_html=True)
    st.caption("Export active cohort")
    st.download_button(
        "Download customer data (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_customer_churn.csv",
        mime="text/csv",
        width="stretch",
        disabled=filtered.empty,
    )
    contract_export = (
        filtered.groupby("Contract", observed=False)
        .agg(customers=("ChurnFlag", "size"), churned=("ChurnFlag", "sum"), churn_rate=("ChurnFlag", "mean"))
        .reset_index()
        if not filtered.empty
        else pd.DataFrame(columns=["Contract", "customers", "churned", "churn_rate"])
    )
    st.download_button(
        "Download contract summary (CSV)",
        data=contract_export.to_csv(index=False).encode("utf-8"),
        file_name="contract_churn_summary.csv",
        mime="text/csv",
        width="stretch",
        disabled=filtered.empty,
    )


# ---------------------------------------------------------------------------
# Masthead
# ---------------------------------------------------------------------------
dot_cls = "meta-dot filtered" if is_filtered else "meta-dot"
scope_label = (
    f"Filtered: {len(filtered):,} of {len(df):,} ({coverage_pct:.1f}%)"
    if is_filtered
    else f"Full sample: {len(df):,} accounts"
)

st.markdown(
    f'<div class="masthead">'
    f'<div>'
    f'<div class="masthead-kicker">Arrowstack Telecom · Retention Investigation</div>'
    f'<h1 class="masthead-title">Customer Churn Overview</h1>'
    f'<div class="masthead-desc">Descriptive retention performance across contract terms, tenure cohorts, service tiers, and billing behavior.</div>'
    f'</div>'
    f'<div class="masthead-meta">'
    f'<span class="meta-pill"><span class="{dot_cls}"></span>{escape(scope_label)}</span>'
    f'<span class="meta-pill">Exploratory · Non-causal</span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True,
)

if filtered.empty:
    with st.container(border=True):
        st.markdown("#### No customer records match the current filters")
        st.write(
            "One or more filter groups have no active selections or the combination returned zero accounts."
        )
        st.button("Reset all filters", type="primary", on_click=reset_all_filters)
    st.stop()


# ---------------------------------------------------------------------------
# Baseline & Filtered KPIs
# ---------------------------------------------------------------------------
base_rate = df["ChurnFlag"].mean()
base_monthly = df["MonthlyCharges"].mean()
base_tenure = df["tenure"].mean()

total = len(filtered)
churned = int(filtered["ChurnFlag"].sum())
retained = total - churned
rate = churned / total
total_mrr = float(filtered["MonthlyCharges"].sum())
churned_mrr = float(filtered.loc[filtered["ChurnFlag"] == 1, "MonthlyCharges"].sum())
mrr_share = (churned_mrr / total_mrr * 100) if total_mrr > 0 else 0.0
avg_monthly = float(filtered["MonthlyCharges"].mean())
avg_tenure = float(filtered["tenure"].mean())
median_tenure = float(filtered["tenure"].median())

rate_diff_pp = (rate - base_rate) * 100
monthly_diff = avg_monthly - base_monthly
tenure_diff = avg_tenure - base_tenure

if is_filtered:
    rate_badge = f"{rate_diff_pp:+.1f} pp vs base"
    rate_tone = "warn" if rate_diff_pp > 0.5 else ("ok" if rate_diff_pp < -0.5 else "neutral")
    charge_badge = f"{monthly_diff:+.2f} vs base"
    tenure_badge = f"{tenure_diff:+.1f}m vs base"
else:
    rate_badge = f"{churned:,} accounts"
    rate_tone = "warn"
    charge_badge = f"Median ${filtered['MonthlyCharges'].median():,.2f}"
    tenure_badge = f"Median {median_tenure:.0f} mos"

kpi_html = "".join([
    '<div class="kpi-grid">',
    render_kpi_card(
        "Active Population",
        f"{total:,}",
        f"{retained:,} retained · {churned:,} churned",
        f"{coverage_pct:.0f}% of total" if is_filtered else "100% sample",
        "neutral",
    ),
    render_kpi_card(
        "Observed Churn Rate",
        f"{rate:.1%}",
        f"Baseline {base_rate:.1%}" if is_filtered else f"{retained:,} retained",
        rate_badge,
        rate_tone,
        alert=True,
    ),
    render_kpi_card(
        "Monthly Revenue at Risk",
        f"${churned_mrr:,.0f}",
        f"of ${total_mrr:,.0f} cohort MRR",
        f"{mrr_share:.1f}% MRR",
        "warn" if churned_mrr > 0 else "neutral",
    ),
    render_kpi_card(
        "Avg. Monthly Charge",
        f"${avg_monthly:,.2f}",
        f"Baseline ${base_monthly:,.2f}" if is_filtered else "Per customer / mo",
        charge_badge,
        "neutral",
    ),
    render_kpi_card(
        "Avg. Customer Tenure",
        f"{avg_tenure:.1f} mos",
        f"Baseline {base_tenure:.1f} mos" if is_filtered else "Time on network",
        tenure_badge,
        "neutral",
    ),
    "</div>",
])
st.markdown(kpi_html, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Navigation Tabs
# ---------------------------------------------------------------------------
overview_tab, segments_tab, customer_tab, quality_tab, findings_tab = st.tabs([
    "Overview",
    "Segment Analysis",
    "Customer & Charges",
    "Data Quality",
    "Insights & Actions",
])


# ===========================================================================
# TAB 1: OVERVIEW
# ===========================================================================
with overview_tab:
    col_l, col_r = st.columns([1.35, 1], gap="medium")

    with col_l:
        with st.container(border=True):
            card_header(
                "Churn rate by tenure cohort",
                "Early-tenure accounts show sharply higher attrition than established customers.",
            )
            tenure_cohort = (
                filtered.groupby("TenureGroup", observed=False)
                .agg(
                    customers=("ChurnFlag", "size"),
                    churned=("ChurnFlag", "sum"),
                    churn_rate=("ChurnFlag", "mean"),
                )
                .reset_index()
            )
            tenure_cohort = tenure_cohort[tenure_cohort["customers"] > 0].copy()
            tenure_cohort["churn_pct"] = tenure_cohort["churn_rate"] * 100
            tenure_cohort["bar_color"] = tenure_cohort["churn_rate"].map(
                lambda v: CHURN_COLOR if v > rate else RETAINED_COLOR
            )

            fig_cohort = go.Figure()
            fig_cohort.add_trace(
                go.Bar(
                    x=tenure_cohort["TenureGroup"].astype(str),
                    y=tenure_cohort["churn_pct"],
                    marker_color=tenure_cohort["bar_color"],
                    marker_line_width=0,
                    width=0.52,
                    text=tenure_cohort["churn_pct"].map(lambda v: f"{v:.1f}%"),
                    textposition="outside",
                    textfont=dict(size=12, color=INK_PRIMARY, family=FONT_STACK),
                    customdata=tenure_cohort[["customers", "churned"]].to_numpy(),
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        "Churn rate: %{y:.1f}%<br>"
                        "Churned: %{customdata[1]:,} of %{customdata[0]:,} accounts"
                        "<extra></extra>"
                    ),
                )
            )
            fig_cohort.add_hline(
                y=rate * 100,
                line_dash="dot",
                line_color=INK_MUTED,
                line_width=1.3,
                annotation_text=f"Cohort avg {rate:.1%}",
                annotation_position="top right",
                annotation_font=dict(size=11, color=INK_MUTED),
            )
            max_y = max(tenure_cohort["churn_pct"].max() * 1.2, 10)
            apply_chart_theme(
                fig_cohort,
                height=310,
                yaxis_title="Churn rate (%)",
                showlegend=False,
                margin=dict(t=24, b=32, l=46, r=18),
            )
            fig_cohort.update_yaxes(range=[0, min(max_y, 105)], ticksuffix="%")
            st.plotly_chart(fig_cohort, theme=None, width="stretch", config={"displayModeBar": False})

    with col_r:
        with st.container(border=True):
            card_header(
                "Account vs. revenue share",
                "Comparing headcount share against monthly recurring revenue exposure.",
            )
            split_df = (
                filtered.groupby("Churn", as_index=False)
                .agg(
                    accounts=("customerID", "count"),
                    mrr=("MonthlyCharges", "sum"),
                    avg_charge=("MonthlyCharges", "mean"),
                )
            )
            split_df["label"] = split_df["Churn"].map({"No": "Retained", "Yes": "Churned"})
            split_df["acct_pct"] = split_df["accounts"] / total * 100
            split_df["mrr_pct"] = (split_df["mrr"] / total_mrr * 100) if total_mrr > 0 else 0.0
            split_df = split_df.set_index("Churn").reindex(["No", "Yes"]).dropna(how="all").reset_index()

            fig_split = go.Figure()
            for _, r in split_df.iterrows():
                color = RETAINED_COLOR if r["Churn"] == "No" else CHURN_COLOR
                fig_split.add_trace(
                    go.Bar(
                        y=["Monthly Revenue", "Accounts"],
                        x=[r["mrr_pct"], r["acct_pct"]],
                        name=r["label"],
                        orientation="h",
                        marker_color=color,
                        marker_line_width=0,
                        width=0.46,
                        text=[f"{r['mrr_pct']:.1f}%", f"{r['acct_pct']:.1f}%"],
                        textposition="inside",
                        insidetextanchor="middle",
                        textfont=dict(color="#FFFFFF", size=11, family=FONT_STACK),
                        hovertemplate=f"<b>{r['label']}</b><br>%{{y}}: %{{x:.1f}}%<extra></extra>",
                    )
                )
            apply_chart_theme(
                fig_split,
                height=165,
                showlegend=True,
                margin=dict(t=32, b=16, l=106, r=12),
            )
            fig_split.update_layout(barmode="stack")
            fig_split.update_xaxes(range=[0, 100], ticksuffix="%", showgrid=False, showticklabels=False)
            fig_split.update_yaxes(showgrid=False, tickfont=dict(size=11.5, color=INK_PRIMARY))
            st.plotly_chart(fig_split, theme=None, width="stretch", config={"displayModeBar": False})

            rows_html = []
            for _, r in split_df.iterrows():
                dot_c = RETAINED_COLOR if r["Churn"] == "No" else CHURN_COLOR
                rows_html.append(
                    f'<tr>'
                    f'<td><span class="swatch" style="background:{dot_c};"></span>{escape(r["label"])}</td>'
                    f'<td class="num">{int(r["accounts"]):,}</td>'
                    f'<td class="num">${r["mrr"]:,.0f}</td>'
                    f'<td class="num">${r["avg_charge"]:,.2f}</td>'
                    f'</tr>'
                )
            st.markdown(
                '<table class="mini-table">'
                '<thead><tr><th>Status</th><th class="num">Accounts</th><th class="num">MRR</th><th class="num">Avg/mo</th></tr></thead>'
                f'<tbody>{"".join(rows_html)}</tbody>'
                '</table>',
                unsafe_allow_html=True,
            )

    with st.container(border=True):
        card_header(
            "Monthly charge distribution by churn status",
            "Dashed vertical markers indicate median monthly charge for each group.",
        )
        fig_hist = go.Figure()
        for status_val, label, color, opacity in [
            ("No", "Retained", RETAINED_COLOR, 0.45),
            ("Yes", "Churned", CHURN_COLOR, 0.58),
        ]:
            subset = filtered.loc[filtered["Churn"] == status_val, "MonthlyCharges"]
            if subset.empty:
                continue
            fig_hist.add_trace(
                go.Histogram(
                    x=subset,
                    name=label,
                    nbinsx=35,
                    marker_color=color,
                    opacity=opacity,
                    hovertemplate=f"<b>{label}</b><br>Monthly charge: $%{{x:.0f}}<br>Accounts: %{{y:,}}<extra></extra>",
                )
            )
            med_val = float(subset.median())
            fig_hist.add_vline(
                x=med_val,
                line_dash="dash",
                line_color=color,
                line_width=1.5,
                annotation_text=f"{label} med ${med_val:.0f}",
                annotation_position="top right" if status_val == "Yes" else "top left",
                annotation_font=dict(size=11, color=color),
            )
        apply_chart_theme(
            fig_hist,
            height=300,
            xaxis_title="Monthly charges ($)",
            yaxis_title="Customer count",
            showlegend=True,
            margin=dict(t=32, b=40, l=50, r=18),
        )
        fig_hist.update_layout(barmode="overlay")
        fig_hist.update_xaxes(tickprefix="$")
        st.plotly_chart(fig_hist, theme=None, width="stretch", config={"displayModeBar": False})


# ===========================================================================
# TAB 2: SEGMENT ANALYSIS
# ===========================================================================
with segments_tab:
    with st.container(border=True):
        card_header(
            "Cross-dimension risk ranking",
            "Top sub-segments ranked by observed churn rate across key account attributes (minimum 20 accounts).",
        )
        risk_rows = []
        for dim in ["Contract", "TenureGroup", "InternetService", "PaymentMethod", "TechSupport", "OnlineSecurity"]:
            grp = (
                filtered.groupby(dim, dropna=False, observed=False)
                .agg(customers=("ChurnFlag", "size"), churned=("ChurnFlag", "sum"), churn_rate=("ChurnFlag", "mean"))
                .reset_index()
            )
            for _, row in grp.iterrows():
                if row["customers"] >= 20:
                    risk_rows.append({
                        "dimension": SEGMENT_LABELS.get(dim, dim),
                        "segment": f"{SEGMENT_LABELS.get(dim, dim)} · {row[dim]}",
                        "customers": int(row["customers"]),
                        "churned": int(row["churned"]),
                        "churn_pct": float(row["churn_rate"] * 100),
                    })
        risk_df = pd.DataFrame(risk_rows)
        if not risk_df.empty:
            top_risk = risk_df.sort_values("churn_pct", ascending=False).head(10).iloc[::-1]
            top_risk["bar_color"] = top_risk["churn_pct"].map(
                lambda v: CHURN_COLOR if v > rate * 100 else RETAINED_COLOR
            )
            fig_risk = go.Figure(
                go.Bar(
                    x=top_risk["churn_pct"],
                    y=top_risk["segment"],
                    orientation="h",
                    marker_color=top_risk["bar_color"],
                    marker_line_width=0,
                    width=0.6,
                    text=top_risk.apply(lambda r: f"{r['churn_pct']:.1f}%  (n={r['customers']:,})", axis=1),
                    textposition="outside",
                    textfont=dict(size=11, color=INK_SECONDARY, family=FONT_STACK),
                    customdata=top_risk[["customers", "churned"]].to_numpy(),
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Churn rate: %{x:.1f}%<br>"
                        "Churned: %{customdata[1]:,} of %{customdata[0]:,}"
                        "<extra></extra>"
                    ),
                )
            )
            fig_risk.add_vline(
                x=rate * 100,
                line_dash="dot",
                line_color=INK_MUTED,
                line_width=1.3,
                annotation_text=f"Cohort avg {rate:.1%}",
                annotation_position="top right",
                annotation_font=dict(size=11, color=INK_MUTED),
            )
            apply_chart_theme(
                fig_risk,
                height=340,
                xaxis_title="Churn rate (%)",
                showlegend=False,
                margin=dict(t=26, b=36, l=220, r=84),
            )
            fig_risk.update_xaxes(range=[0, min(top_risk["churn_pct"].max() * 1.28, 108)], ticksuffix="%", showgrid=True, gridcolor=GRID_COLOR)
            fig_risk.update_yaxes(showgrid=False, tickfont=dict(size=11.5, color=INK_PRIMARY))
            st.plotly_chart(fig_risk, theme=None, width="stretch", config={"displayModeBar": False})
        else:
            st.info("Adjust filters to view segments with at least 20 accounts.")

    st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)
    dim_col, _ = st.columns([1.2, 2])
    with dim_col:
        segment_col = st.selectbox(
            "Inspect customer dimension",
            options=list(SEGMENT_LABELS.keys()),
            format_func=lambda k: SEGMENT_LABELS.get(k, k),
        )

    segment = (
        filtered.groupby(segment_col, dropna=False, observed=False)
        .agg(
            customers=("ChurnFlag", "size"),
            churned=("ChurnFlag", "sum"),
            churn_rate=("ChurnFlag", "mean"),
            mrr_at_risk=("MonthlyCharges", lambda s: float(s[filtered.loc[s.index, "ChurnFlag"] == 1].sum())),
        )
        .reset_index()
    )
    segment = segment[segment["customers"] > 0].copy()
    segment["churn_rate_percent"] = segment["churn_rate"] * 100
    segment = segment.sort_values("churn_rate_percent", ascending=False)

    seg_l, seg_r = st.columns([1.25, 1], gap="medium")
    with seg_l:
        with st.container(border=True):
            card_header(
                f"Churn rate by {SEGMENT_LABELS.get(segment_col, segment_col).lower()}",
                "Bars highlighted in red exceed the active cohort average.",
            )
            seg_plot = segment.iloc[::-1].copy()
            seg_plot["bar_color"] = seg_plot["churn_rate_percent"].map(
                lambda v: CHURN_COLOR if v > rate * 100 else RETAINED_COLOR
            )
            fig_seg = go.Figure(
                go.Bar(
                    x=seg_plot["churn_rate_percent"],
                    y=seg_plot[segment_col].astype(str),
                    orientation="h",
                    marker_color=seg_plot["bar_color"],
                    marker_line_width=0,
                    width=0.52,
                    text=seg_plot["churn_rate_percent"].map(lambda v: f"{v:.1f}%"),
                    textposition="outside",
                    textfont=dict(size=11.5, color=INK_PRIMARY, family=FONT_STACK),
                    customdata=seg_plot[["customers", "churned", "mrr_at_risk"]].to_numpy(),
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Churn rate: %{x:.1f}%<br>"
                        "Churned: %{customdata[1]:,} / %{customdata[0]:,}<br>"
                        "MRR at risk: $%{customdata[2]:,.0f}"
                        "<extra></extra>"
                    ),
                )
            )
            fig_seg.add_vline(
                x=rate * 100,
                line_dash="dot",
                line_color=INK_MUTED,
                line_width=1.3,
                annotation_text=f"Avg {rate:.1%}",
                annotation_position="top right",
                annotation_font=dict(size=11, color=INK_MUTED),
            )
            apply_chart_theme(
                fig_seg,
                height=max(240, 64 * len(seg_plot)),
                xaxis_title="Churn rate (%)",
                showlegend=False,
                margin=dict(t=24, b=34, l=165, r=54),
            )
            fig_seg.update_xaxes(
                range=[0, min(max(seg_plot["churn_rate_percent"].max() * 1.24, 15), 108)],
                ticksuffix="%",
                showgrid=True,
                gridcolor=GRID_COLOR,
            )
            fig_seg.update_yaxes(showgrid=False, tickfont=dict(size=11.5, color=INK_PRIMARY))
            st.plotly_chart(fig_seg, theme=None, width="stretch", config={"displayModeBar": False})

    with seg_r:
        with st.container(border=True):
            card_header(
                "Segment breakdown",
                "Exact account counts, churn share, and monthly revenue exposure.",
            )
            display_table = segment[[segment_col, "customers", "churned", "churn_rate_percent", "mrr_at_risk"]].copy()
            display_table[segment_col] = display_table[segment_col].astype(str)
            st.dataframe(
                display_table,
                width="stretch",
                hide_index=True,
                column_config={
                    segment_col: st.column_config.TextColumn(SEGMENT_LABELS.get(segment_col, segment_col)),
                    "customers": st.column_config.NumberColumn("Accounts", format="%d"),
                    "churned": st.column_config.NumberColumn("Churned", format="%d"),
                    "churn_rate_percent": st.column_config.ProgressColumn(
                        "Churn Rate",
                        min_value=0,
                        max_value=100,
                        format="%.1f%%",
                    ),
                    "mrr_at_risk": st.column_config.NumberColumn("MRR at Risk", format="$%,.0f"),
                },
            )
            st.caption("Segment differences reflect descriptive associations in this snapshot, not causal proof.")


# ===========================================================================
# TAB 3: CUSTOMER & CHARGES
# ===========================================================================
with customer_tab:
    c1, c2 = st.columns(2, gap="medium")
    box_df = filtered.copy()
    box_df["ChurnLabel"] = box_df["Churn"].map({"No": "Retained", "Yes": "Churned"})

    with c1:
        with st.container(border=True):
            card_header(
                "Tenure distribution by churn status",
                "Median and interquartile range in months on network.",
            )
            fig_ten = px.box(
                box_df,
                x="ChurnLabel",
                y="tenure",
                color="ChurnLabel",
                category_orders={"ChurnLabel": ["Retained", "Churned"]},
                color_discrete_map={"Retained": RETAINED_COLOR, "Churned": CHURN_COLOR},
            )
            fig_ten.update_traces(width=0.42, line_width=1.6, marker_size=4)
            apply_chart_theme(fig_ten, height=300, yaxis_title="Tenure (months)", showlegend=False)
            fig_ten.update_xaxes(tickfont=dict(size=12, color=INK_PRIMARY))
            st.plotly_chart(fig_ten, theme=None, width="stretch", config={"displayModeBar": False})

    with c2:
        with st.container(border=True):
            card_header(
                "Monthly charges by churn status",
                "Comparing recurring monthly billing levels between groups.",
            )
            fig_chg = px.box(
                box_df,
                x="ChurnLabel",
                y="MonthlyCharges",
                color="ChurnLabel",
                category_orders={"ChurnLabel": ["Retained", "Churned"]},
                color_discrete_map={"Retained": RETAINED_COLOR, "Churned": CHURN_COLOR},
            )
            fig_chg.update_traces(width=0.42, line_width=1.6, marker_size=4)
            apply_chart_theme(fig_chg, height=300, yaxis_title="Monthly charges ($)", showlegend=False)
            fig_chg.update_yaxes(tickprefix="$")
            fig_chg.update_xaxes(tickfont=dict(size=12, color=INK_PRIMARY))
            st.plotly_chart(fig_chg, theme=None, width="stretch", config={"displayModeBar": False})

    with st.container(border=True):
        card_header(
            "Contract term × internet service churn matrix",
            "Combined view showing how contract commitment interacts with service tier.",
        )
        heat_grp = (
            filtered.groupby(["Contract", "InternetService"], observed=False)
            .agg(customers=("ChurnFlag", "size"), churn_rate=("ChurnFlag", "mean"))
            .reset_index()
        )
        pivot_rate = heat_grp.pivot(index="Contract", columns="InternetService", values="churn_rate") * 100
        pivot_cnt = heat_grp.pivot(index="Contract", columns="InternetService", values="customers")
        text_matrix = []
        for idx in pivot_rate.index:
            row_txt = []
            for col in pivot_rate.columns:
                val = pivot_rate.loc[idx, col]
                cnt = pivot_cnt.loc[idx, col]
                if pd.isna(val) or pd.isna(cnt):
                    row_txt.append("—")
                else:
                    row_txt.append(f"{val:.1f}%<br>(n={int(cnt):,})")
            text_matrix.append(row_txt)

        fig_heat = go.Figure(
            go.Heatmap(
                z=pivot_rate.values,
                x=pivot_rate.columns.tolist(),
                y=pivot_rate.index.tolist(),
                text=text_matrix,
                texttemplate="%{text}",
                textfont=dict(size=12, family=FONT_STACK),
                colorscale=[[0.0, "#F8FAFC"], [0.5, "#F5C2BE"], [1.0, "#D14338"]],
                zmin=0,
                zmax=max(float(pivot_rate.max().max()), 50.0),
                colorbar=dict(title=dict(text="Churn %", font=dict(size=11)), ticksuffix="%", thickness=12),
                hovertemplate="<b>%{y} · %{x}</b><br>Churn rate: %{z:.1f}%<extra></extra>",
            )
        )
        apply_chart_theme(
            fig_heat,
            height=250,
            xaxis_title="Internet service",
            yaxis_title="",
            showlegend=False,
            margin=dict(t=16, b=40, l=140, r=24),
        )
        fig_heat.update_xaxes(tickfont=dict(size=11.5, color=INK_PRIMARY))
        fig_heat.update_yaxes(showgrid=False, tickfont=dict(size=11.5, color=INK_PRIMARY))
        st.plotly_chart(fig_heat, theme=None, width="stretch", config={"displayModeBar": False})

    with st.container(border=True):
        card_header(
            "Customer-level explorer",
            "Inspect up to 500 matching accounts with formatted billing and tenure fields.",
        )
        srch_col, sort_col = st.columns([1.4, 1])
        with srch_col:
            search_id = st.text_input("Search by customer ID", placeholder="e.g. 7590-VHVEG")
        with sort_col:
            sort_choice = st.selectbox(
                "Sort order",
                ["Highest monthly charge", "Lowest tenure", "Highest total charges", "Customer ID"],
            )

        explorer_df = filtered.copy()
        if search_id.strip():
            explorer_df = explorer_df[
                explorer_df["customerID"].str.contains(search_id.strip(), case=False, na=False)
            ]

        if sort_choice == "Highest monthly charge":
            explorer_df = explorer_df.sort_values("MonthlyCharges", ascending=False)
        elif sort_choice == "Lowest tenure":
            explorer_df = explorer_df.sort_values("tenure", ascending=True)
        elif sort_choice == "Highest total charges":
            explorer_df = explorer_df.sort_values("TotalCharges", ascending=False)
        else:
            explorer_df = explorer_df.sort_values("customerID", ascending=True)

        display_columns = [
            "customerID", "tenure", "Contract", "InternetService",
            "PaymentMethod", "MonthlyCharges", "TotalCharges", "Churn",
        ]
        st.dataframe(
            explorer_df[display_columns].head(500),
            width="stretch",
            hide_index=True,
            column_config={
                "customerID": st.column_config.TextColumn("Customer ID"),
                "tenure": st.column_config.NumberColumn("Tenure", format="%d mos"),
                "Contract": st.column_config.TextColumn("Contract"),
                "InternetService": st.column_config.TextColumn("Internet"),
                "PaymentMethod": st.column_config.TextColumn("Payment Method"),
                "MonthlyCharges": st.column_config.NumberColumn("Monthly", format="$%.2f"),
                "TotalCharges": st.column_config.NumberColumn("Total Billed", format="$%,.2f"),
                "Churn": st.column_config.TextColumn("Churned"),
            },
        )
        st.caption(f"Displaying {min(len(explorer_df), 500):,} of {len(explorer_df):,} matching accounts (capped at 500 rows).")


# ===========================================================================
# TAB 4: DATA QUALITY
# ===========================================================================
with quality_tab:
    q_kpi_html = "".join([
        '<div class="kpi-grid" style="grid-template-columns: repeat(3, minmax(0, 1fr));">',
        render_kpi_card("Raw Input Rows", f"{len(raw_df):,}", "Source CSV records", "Validated", "ok"),
        render_kpi_card("Cleaned Rows Retained", f"{len(df):,}", "100% row retention", "0 dropped", "ok"),
        render_kpi_card(
            "Remaining Missing Cells",
            f"{int(df.isna().sum().sum()):,}",
            f"Across {df.shape[1]} columns",
            "Clean" if int(df.isna().sum().sum()) == 0 else "Review",
            "ok" if int(df.isna().sum().sum()) == 0 else "warn",
        ),
        "</div>",
    ])
    st.markdown(q_kpi_html, unsafe_allow_html=True)

    with st.container(border=True):
        card_header(
            "Cleaning audit log",
            "Automated validation and transformation steps applied prior to analysis.",
        )
        st.dataframe(
            cleaning_log,
            width="stretch",
            hide_index=True,
            column_config={
                "check": st.column_config.TextColumn("Validation Check"),
                "observed": st.column_config.NumberColumn("Records Observed", format="%d"),
                "action": st.column_config.TextColumn("Resolution"),
            },
        )

    with st.container(border=True):
        card_header(
            "Missing value audit",
            "Verification of null cells after TotalCharges coercion and whitespace normalization.",
        )
        missing = df.isna().sum().rename("missing_count").reset_index()
        missing.columns = ["column", "missing_count"]
        missing = missing[missing["missing_count"] > 0].sort_values("missing_count", ascending=False)
        if missing.empty:
            st.success("Zero missing values remain across all columns in the cleaned dataset.")
        else:
            st.dataframe(missing, width="stretch", hide_index=True)

    q_left, q_right = st.columns(2, gap="medium")
    with q_left:
        with st.expander("Before-cleaning schema & quality report"):
            st.dataframe(
                quality_before.reset_index(names="column"),
                width="stretch",
                hide_index=True,
                column_config={
                    "column": st.column_config.TextColumn("Column"),
                    "dtype": st.column_config.TextColumn("Type"),
                    "missing_count": st.column_config.NumberColumn("Missing", format="%d"),
                    "missing_percent": st.column_config.NumberColumn("Missing %", format="%.2f%%"),
                    "unique_values": st.column_config.NumberColumn("Unique", format="%d"),
                },
            )
    with q_right:
        with st.expander("After-cleaning schema & quality report"):
            st.dataframe(
                quality_after.reset_index(names="column"),
                width="stretch",
                hide_index=True,
                column_config={
                    "column": st.column_config.TextColumn("Column"),
                    "dtype": st.column_config.TextColumn("Type"),
                    "missing_count": st.column_config.NumberColumn("Missing", format="%d"),
                    "missing_percent": st.column_config.NumberColumn("Missing %", format="%.2f%%"),
                    "unique_values": st.column_config.NumberColumn("Unique", format="%d"),
                },
            )


# ===========================================================================
# TAB 5: INSIGHTS & ACTIONS
# ===========================================================================
with findings_tab:
    col_ins_l, col_ins_r = st.columns([1.25, 1], gap="medium")

    with col_ins_l:
        with st.container(border=True):
            card_header(
                "Highest-churn segment per dimension",
                f"Peak attrition segment in each attribute compared against the {rate:.1%} cohort average.",
            )
            summary_rows_html = []
            for col in ["Contract", "TenureGroup", "InternetService", "PaymentMethod", "TechSupport", "OnlineSecurity"]:
                tab = (
                    filtered.groupby(col, dropna=False, observed=False)
                    .agg(customers=("ChurnFlag", "size"), churn_rate=("ChurnFlag", "mean"))
                    .reset_index()
                )
                tab = tab[tab["customers"] > 0].sort_values("churn_rate", ascending=False)
                if not tab.empty:
                    top_r = tab.iloc[0]
                    gap_pp = (top_r["churn_rate"] - rate) * 100
                    gap_str = f"{gap_pp:+.1f} pp"
                    summary_rows_html.append(
                        f'<tr>'
                        f'<td>{escape(SEGMENT_LABELS.get(col, col))}</td>'
                        f'<td><strong>{escape(str(top_r[col]))}</strong></td>'
                        f'<td class="num">{top_r["churn_rate"]:.1%}</td>'
                        f'<td class="num">{escape(gap_str)}</td>'
                        f'<td class="num">{int(top_r["customers"]):,}</td>'
                        f'</tr>'
                    )
            st.markdown(
                '<table class="mini-table">'
                '<thead><tr><th>Dimension</th><th>Peak Segment</th><th class="num">Churn</th><th class="num">vs Avg</th><th class="num">Accounts</th></tr></thead>'
                f'<tbody>{"".join(summary_rows_html)}</tbody>'
                '</table>',
                unsafe_allow_html=True,
            )

    with col_ins_r:
        with st.container(border=True):
            card_header(
                "Churned vs. retained profile",
                "Median and mean tenure and billing comparison for the active cohort.",
            )
            ret_sub = filtered[filtered["Churn"] == "No"]
            chu_sub = filtered[filtered["Churn"] == "Yes"]

            def fmt_stat(series, kind="float"):
                if series.empty:
                    return "—"
                val = series.median() if kind == "median" else series.mean()
                return val

            profile_specs = [
                ("Tenure (months)", "tenure", "{:.1f} mos"),
                ("Monthly Charges", "MonthlyCharges", "${:,.2f}"),
                ("Total Charges", "TotalCharges", "${:,.0f}"),
            ]
            prof_rows = []
            for label_txt, col_name, fmt_str in profile_specs:
                r_mean = fmt_stat(ret_sub[col_name], "mean")
                c_mean = fmt_stat(chu_sub[col_name], "mean")
                r_med = fmt_stat(ret_sub[col_name], "median")
                c_med = fmt_stat(chu_sub[col_name], "median")
                prof_rows.append(
                    f'<tr>'
                    f'<td>{escape(label_txt)}</td>'
                    f'<td class="num">{fmt_str.format(r_mean) if isinstance(r_mean, (int, float)) else "—"}</td>'
                    f'<td class="num">{fmt_str.format(c_mean) if isinstance(c_mean, (int, float)) else "—"}</td>'
                    f'<td class="num">{fmt_str.format(r_med) if isinstance(r_med, (int, float)) else "—"}</td>'
                    f'<td class="num">{fmt_str.format(c_med) if isinstance(c_med, (int, float)) else "—"}</td>'
                    f'</tr>'
                )
            st.markdown(
                '<table class="mini-table">'
                '<thead><tr><th>Metric</th><th class="num">Ret. Mean</th><th class="num">Chu. Mean</th><th class="num">Ret. Med</th><th class="num">Chu. Med</th></tr></thead>'
                f'<tbody>{"".join(prof_rows)}</tbody>'
                '</table>',
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)
    st.markdown(
        '<div class="card-title">Recommended retention experiments</div>'
        '<div class="card-sub">Evidence-grounded follow-up areas prioritized for controlled testing.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="action-grid">'
        '<div class="action-card">'
        '<div class="action-num">01 · ONBOARDING</div>'
        '<div class="action-title">First-90-Day &amp; First-Bill Check-ins</div>'
        '<p class="action-body">Audit onboarding friction and first-cycle bill clarity for 0–12 month accounts, where churn concentrates most heavily.</p>'
        '</div>'
        '<div class="action-card">'
        '<div class="action-num">02 · SERVICE QUALITY</div>'
        '<div class="action-title">Support &amp; Fiber Tier Reliability</div>'
        '<p class="action-body">Investigate ticket volume, service outages, and tech-support adoption across elevated-churn internet and add-on segments.</p>'
        '</div>'
        '<div class="action-card">'
        '<div class="action-num">03 · BILLING FRICTION</div>'
        '<div class="action-title">Payment Experience Review</div>'
        '<p class="action-body">Evaluate failure rates, reminders, and fee clarity for electronic-check payers before altering billing policies.</p>'
        '</div>'
        '<div class="action-card">'
        '<div class="action-num">04 · EXPERIMENTATION</div>'
        '<div class="action-title">Controlled Contract Upgrade Trials</div>'
        '<p class="action-body">Test transparent annual-term incentives with randomized holdout groups to verify incremental retention lift.</p>'
        '</div>'
        '</div>'
        '<div class="guardrail-note">'
        '<strong>Interpretation guardrail:</strong> Exploratory analysis surfaces descriptive associations within this snapshot; '
        'it does not establish causation or score individual future churn risk. Validate all interventions via controlled experiments.'
        '</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="app-footer">'
    '<span>Arrowstack Data Science · Customer Churn Investigation</span>'
    '<span>Exploratory Analytics Layer · IBM Telco Customer Churn Dataset</span>'
    '</div>',
    unsafe_allow_html=True,
)
