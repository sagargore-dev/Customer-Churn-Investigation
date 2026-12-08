import io
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import plotly.express as px
import streamlit as st
from src.data_loader import load_file, find_default_dataset
from src.data_cleaning import clean_transactions
from src.data_validation import validate_transactions, profile_raw_data
from src.demand_analysis import calculate_kpis, monthly_demand, top_products, country_performance, order_summary
from src.basket_analysis import mine_association_rules
from src.business_insights import generate_insights

st.set_page_config(page_title="Retail Intelligence", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp{background:#f4f6fa;color:#1d2d44}
.block-container{max-width:1500px;padding-top:1.6rem;padding-bottom:2rem}
[data-testid="stSidebar"]{background:#172b4d}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,[data-testid="stSidebar"] label,[data-testid="stSidebar"] .stCaption{color:#e8eef7}
[data-testid="stMetric"]{background:#fff;border:1px solid #e5eaf1;border-radius:9px;padding:15px 17px;box-shadow:0 2px 8px #1b304f08}
[data-testid="stMetricLabel"] p{color:#77869a;font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.05em}
[data-testid="stMetricValue"]{color:#172b4d;font-weight:700}
[data-testid="stPlotlyChart"]{background:#fff;border:1px solid #e5eaf1;border-radius:9px;padding:8px}
h1,h2,h3{color:#172b4d}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def _load_and_prepare_from_path(path_str: str, mtime: float):
    raw = load_file(Path(path_str))
    clean, cleaning = clean_transactions(raw)
    validation = validate_transactions(clean)
    raw_profile = profile_raw_data(raw)
    return clean, cleaning, validation, raw_profile


@st.cache_data(show_spinner=False)
def _load_and_prepare_from_bytes(data: bytes, filename: str):
    buf = io.BytesIO(data)
    buf.name = filename
    raw = load_file(buf)
    clean, cleaning = clean_transactions(raw)
    validation = validate_transactions(clean)
    raw_profile = profile_raw_data(raw)
    return clean, cleaning, validation, raw_profile


@st.cache_data(show_spinner=False)
def _cached_mine_rules(
    _filtered_df: pd.DataFrame,
    data_key: str,
    countries_key: tuple[str, ...],
    date_key: tuple[str, str],
    min_support: float,
    min_confidence: float,
    min_lift: float,
):
    itemsets, rules, basket_matrix = mine_association_rules(
        _filtered_df,
        min_support=min_support,
        min_confidence=min_confidence,
        min_lift=min_lift,
    )
    return itemsets, rules, basket_matrix.shape


def _build_code_lookup(filtered: pd.DataFrame, rules_subset: pd.DataFrame) -> dict[str, str]:
    used_codes = {
        code.strip()
        for col in ("antecedents", "consequents")
        for val in rules_subset[col].astype(str)
        for code in val.split(",")
        if code.strip()
    }
    if not used_codes:
        return {}
    sub = filtered[filtered["StockCode"].astype(str).isin(used_codes)]
    if sub.empty:
        return {}
    counts = (
        sub.groupby(["StockCode", "Description"], sort=False)
        .size()
        .reset_index(name="n")
        .sort_values("n", ascending=False)
        .drop_duplicates("StockCode")
    )
    return dict(zip(counts["StockCode"].astype(str), counts["Description"].astype(str)))


def _map_codes_to_names(codes_series: pd.Series, code_lookup: dict[str, str]) -> pd.Series:
    return codes_series.astype(str).apply(
        lambda val: ", ".join(code_lookup.get(code.strip(), code.strip()) for code in val.split(",") if code.strip())
    )


st.sidebar.title("Retail Intelligence")
st.sidebar.caption("Arrowstack · Data Science · Project 02")
uploaded = st.sidebar.file_uploader("Upload Kaggle dataset", type=["csv", "xlsx"])
default_source = None if uploaded is not None else find_default_dataset()
if uploaded is None and default_source is None:
    st.title("Retail Demand & Basket Analysis")
    st.info("Upload your Kaggle CSV/Excel file using the sidebar, or place it in `data/raw/`.")
    st.markdown("**Expected columns:** InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country")
    st.stop()

try:
    if uploaded is not None:
        raw_bytes = uploaded.getvalue()
        data_key = f"upload:{uploaded.name}:{len(raw_bytes)}"
        clean, cleaning, validation, raw_profile = _load_and_prepare_from_bytes(
            raw_bytes, uploaded.name
        )
    else:
        mtime = default_source.stat().st_mtime
        data_key = f"file:{default_source}:{mtime}"
        clean, cleaning, validation, raw_profile = _load_and_prepare_from_path(
            str(default_source), mtime
        )
except Exception as exc:
    st.error(f"Could not load or clean the dataset: {exc}")
    st.stop()

if clean.empty:
    st.error("No valid positive-sales records remain after cleaning. Review the data-quality report and source file.")
    st.stop()

countries_by_rev = (
    clean.groupby("Country", as_index=False)["Revenue"]
    .sum()
    .sort_values("Revenue", ascending=False)["Country"]
    .astype(str)
    .tolist()
)
countries = sorted(countries_by_rev)
include_all_countries = st.sidebar.checkbox("Include all countries", value=True)
if include_all_countries:
    selected_countries = countries
    st.sidebar.caption(f"Showing all {len(countries)} countries.")
else:
    selected_countries = st.sidebar.multiselect(
        "Country",
        countries,
        default=countries_by_rev[:min(8, len(countries_by_rev))],
    )

date_min, date_max = clean["InvoiceDate"].min().date(), clean["InvoiceDate"].max().date()
date_range = st.sidebar.date_input("Invoice date range", value=(date_min, date_max), min_value=date_min, max_value=date_max)
filtered = clean[clean["Country"].astype(str).isin(selected_countries)] if selected_countries else clean.iloc[0:0]
if isinstance(date_range, (tuple, list)):
    if len(date_range) == 2:
        filtered = filtered[filtered["InvoiceDate"].dt.date.between(date_range[0], date_range[1])]
    elif len(date_range) == 1:
        filtered = filtered[filtered["InvoiceDate"].dt.date >= date_range[0]]

st.markdown("#### ARROWSTACK  /  DATA SCIENCE  /  PROJECT 02")
st.title("Retail demand & basket analysis")
st.caption("A decision-support dashboard for retail demand patterns, product performance and product associations.")
if filtered.empty:
    st.warning("No transactions match the selected filters. Change the country or date filters.")
    st.stop()

k = calculate_kpis(filtered)
m = monthly_demand(filtered)
products = top_products(filtered)
orders = order_summary(filtered)
rules = pd.DataFrame(columns=["antecedents", "consequents", "support", "confidence", "lift"])

with st.container():
    cols = st.columns(5)
    metrics = [("Sales revenue", f"£{k['revenue']:,.0f}"), ("Orders", f"{k['orders']:,}"),
               ("Customers", f"{k['customers']:,}"), ("Products", f"{k['products']:,}"),
               ("Average order value", f"£{k['aov']:,.2f}")]
    for c, (label, value) in zip(cols, metrics):
        c.metric(label, value)

overview, demand, basket, products_tab, quality, insights_tab = st.tabs(
    ["Overview", "Demand analysis", "Basket analysis", "Product & country", "Data quality", "Business insights"]
)
with overview:
    c1, c2 = st.columns([1.5, 1])
    with c1:
        st.subheader("Monthly sales trend")
        fig = px.line(m, x="YearMonth", y="Revenue", markers=True, template="plotly_white")
        fig.update_layout(xaxis_title="", yaxis_title="Sales revenue (£)", margin=dict(t=20,b=20))
        st.plotly_chart(fig, width="stretch")
    with c2:
        st.subheader("Order value distribution")
        fig = px.histogram(orders, x="BasketValue", nbins=35, template="plotly_white")
        fig.update_layout(xaxis_title="Order value (£)", yaxis_title="Orders", margin=dict(t=20,b=20))
        st.plotly_chart(fig, width="stretch")
    st.subheader("Top products by sales revenue")
    fig = px.bar(products.head(10).sort_values("Revenue"), x="Revenue", y="Description", orientation="h",
                 template="plotly_white", color_discrete_sequence=["#3478c8"])
    fig.update_layout(xaxis_title="Sales revenue (£)", yaxis_title="", margin=dict(t=15,b=20))
    st.plotly_chart(fig, width="stretch")

with demand:
    st.subheader("Demand performance")
    c1,c2 = st.columns(2)
    with c1:
        fig=px.bar(m,x="YearMonth",y="Units",template="plotly_white",color_discrete_sequence=["#239b86"])
        fig.update_layout(xaxis_title="",yaxis_title="Units sold")
        st.plotly_chart(fig,width="stretch")
    with c2:
        fig=px.bar(m,x="YearMonth",y="Orders",template="plotly_white",color_discrete_sequence=["#477fc1"])
        fig.update_layout(xaxis_title="",yaxis_title="Orders")
        st.plotly_chart(fig,width="stretch")
    st.subheader("Order-level summary")
    st.dataframe(orders.sort_values("BasketValue",ascending=False),width="stretch",hide_index=True)

with basket:
    st.subheader("Market basket analysis")
    st.caption("Each invoice is treated as a basket; duplicate product lines within an invoice are counted once.")
    a,b,c = st.columns(3)
    min_support = a.slider("Minimum support",0.001,0.10,0.01,0.001,format="%.3f")
    min_conf = b.slider("Minimum confidence",0.05,1.0,0.20,0.05)
    min_lift = c.slider("Minimum lift",1.0,10.0,1.0,0.25)
    with st.spinner("Mining frequent itemsets and association rules..."):
        date_key = (
            tuple(str(d) for d in date_range)
            if isinstance(date_range, (tuple, list))
            else (str(date_range),)
        )
        itemsets, rules, matrix_shape = _cached_mine_rules(
            filtered,
            data_key=data_key,
            countries_key=tuple(selected_countries),
            date_key=date_key,
            min_support=min_support,
            min_confidence=min_conf,
            min_lift=min_lift,
        )
    st.caption(f"Basket matrix: {matrix_shape[0]:,} invoices × {matrix_shape[1]:,} products.")
    if rules.empty:
        st.warning("No association rules met these thresholds. Lower minimum support/confidence or use a broader dataset.")
    else:
        display_rules = rules[["antecedents", "consequents", "support", "confidence", "lift"]].head(500).copy()
        code_lookup = _build_code_lookup(filtered, display_rules)
        display_rules["antecedent_items"] = _map_codes_to_names(display_rules["antecedents"], code_lookup)
        display_rules["consequent_items"] = _map_codes_to_names(display_rules["consequents"], code_lookup)

        st.metric("Rules found", f"{len(rules):,}")
        st.dataframe(
            display_rules[
                ["antecedents", "antecedent_items", "consequents", "consequent_items", "support", "confidence", "lift"]
            ].head(100),
            width="stretch",
            hide_index=True,
        )
        plot_rules = display_rules.dropna(subset=["support", "confidence", "lift"])
        if len(rules) > 500:
            st.caption(f"Showing top 100 rules in the table and top 500 rules in the chart out of {len(rules):,} found.")
        fig = px.scatter(
            plot_rules,
            x="support",
            y="confidence",
            size="lift",
            color="lift",
            hover_data=["antecedents", "antecedent_items", "consequents", "consequent_items"],
            template="plotly_white",
            color_continuous_scale="Blues",
        )
        st.plotly_chart(fig, width="stretch")
    st.download_button(
        "Download association rules CSV",
        rules.to_csv(index=False).encode("utf-8"),
        "association_rules.csv",
        "text/csv",
        disabled=rules.empty,
    )

with products_tab:
    c1,c2=st.columns(2)
    with c1:
        st.subheader("Product performance")
        st.dataframe(products,width="stretch",hide_index=True)
    with c2:
        st.subheader("Country performance")
        country=country_performance(filtered)
        fig=px.bar(country.head(12).sort_values("Revenue"),x="Revenue",y="Country",orientation="h",
                   template="plotly_white",color_discrete_sequence=["#239b86"])
        fig.update_layout(xaxis_title="Sales revenue (£)",yaxis_title="")
        st.plotly_chart(fig,width="stretch")
    st.subheader("Country summary")
    st.dataframe(country, width="stretch", hide_index=True)

with quality:
    st.subheader("Data quality & validation")
    q1,q2,q3=st.columns(3)
    q1.metric("Raw rows",f"{cleaning['input_rows']:,}")
    q2.metric("Clean rows",f"{cleaning['clean_rows']:,}")
    q3.metric("Rows retained",f"{cleaning['retention_pct']:.1f}%")
    st.markdown("**Cleaning log**")
    st.dataframe(cleaning["cleaning_log"],width="stretch",hide_index=True)
    st.markdown("**Validation checks**")
    st.metric("Checks passed",f"{validation['passed']} / {validation['total']}")
    st.dataframe(validation["results"],width="stretch",hide_index=True)
    st.markdown("**Raw data profile**")
    st.dataframe(raw_profile,width="stretch",hide_index=True)

with insights_tab:
    st.subheader("Evidence-based business observations")
    for item in generate_insights(k, m, products, rules):
        st.markdown(f"- {item}")
    st.warning("These are descriptive findings from historical transactions. Association rules do not establish causation; revenue is not profit.")
    st.markdown("**Recommended next steps**")
    st.markdown("- Test product bundles or cross-sell placements as controlled experiments.")
    st.markdown("- Compare demand patterns across additional periods before making seasonal inventory decisions.")
    st.markdown("- Add product cost, stock availability and promotion data before estimating margin or inventory optimization.")

st.divider()
st.caption("Arrowstack Task 2 · Retail Demand & Basket Analysis · Revenue shown in GBP (£) as recorded in source UnitPrice.")
