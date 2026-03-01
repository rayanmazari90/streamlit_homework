"""
Streamlit Homework: Sales Dashboard
Run with: streamlit run dashboard.py

Build a complete sales dashboard with:
- Sidebar filters (date range, category, region, status)
- KPI metrics row
- Multiple chart tabs (Overview, By Category, By Region, Data)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --- Page Config ---
st.set_page_config(page_title="Sales Dashboard", page_icon="📊", layout="wide")

# =====================================================================
# CSS Styling
# =====================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* ---------- Global ---------- */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* ---------- Sidebar branding ---------- */
    section[data-testid="stSidebar"] > div:first-child {
        padding-top: 1rem;
    }
    .sidebar-brand {
        text-align: center;
        padding: 0.8rem 0 1.2rem;
        border-bottom: 1px solid rgba(255,255,255,0.08);
        margin-bottom: 1rem;
    }
    .sidebar-brand h2 {
        margin: 0;
        font-size: 1.15rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        background: linear-gradient(135deg, #6366f1, #a78bfa, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sidebar-brand p {
        margin: 0.2rem 0 0 0;
        font-size: 0.72rem;
        opacity: 0.55;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }

    /* ---------- KPI metric cards ---------- */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg,
            rgba(99,102,241,0.08) 0%,
            rgba(139,92,246,0.05) 100%);
        border: 1px solid rgba(99,102,241,0.15);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        box-shadow: 0 2px 12px rgba(99,102,241,0.06);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(99,102,241,0.12);
    }
    div[data-testid="stMetric"] label {
        font-weight: 600;
        font-size: 0.78rem;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        opacity: 0.7;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-weight: 700;
        font-size: 1.55rem;
    }

    /* ---------- Tabs ---------- */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.4rem;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 0.55rem 1.2rem;
        font-weight: 600;
        font-size: 0.85rem;
        letter-spacing: 0.01em;
    }

    /* ---------- Download button ---------- */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #6366f1, #818cf8);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.55rem 1.5rem;
        transition: opacity 0.2s;
    }
    .stDownloadButton > button:hover {
        opacity: 0.88;
        color: white;
    }

    /* ---------- Footer ---------- */
    .footer {
        text-align: center;
        padding: 2rem 0 1rem;
        opacity: 0.35;
        font-size: 0.75rem;
        letter-spacing: 0.03em;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Plotly palette ---
COLORS = ["#6366f1", "#a78bfa", "#818cf8", "#c4b5fd", "#4f46e5", "#7c3aed", "#8b5cf6", "#5b21b6"]

# --- Load Data ---
DATA_PATH = Path(__file__).parent / "data" / "sales_dashboard.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["revenue"] = df["quantity"] * df["unit_price"]
    return df


df = load_data()

st.title("📊 Sales Dashboard")

# =====================================================================
# TODO 1: Sidebar Filters
# =====================================================================
st.sidebar.markdown(
    '<div class="sidebar-brand"><h2>📊 Sales Dashboard</h2><p>Interactive Analytics</p></div>',
    unsafe_allow_html=True,
)
st.sidebar.header("Filters")

# --- Date range ---
min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()

start_date = st.sidebar.date_input(
    "Start date", value=min_date, min_value=min_date, max_value=max_date
)
end_date = st.sidebar.date_input(
    "End date", value=max_date, min_value=min_date, max_value=max_date
)

# --- Category ---
all_categories = df["category"].unique().tolist()
selected_categories = st.sidebar.multiselect(
    "Categories:",
    options=all_categories,
    default=all_categories,
)

# --- Region ---
all_regions = df["region"].unique().tolist()
selected_regions = st.sidebar.multiselect(
    "Regions:",
    options=all_regions,
    default=all_regions,
)

# --- Status ---
all_statuses = df["status"].unique().tolist()
selected_statuses = st.sidebar.multiselect(
    "Status:",
    options=all_statuses,
    default=all_statuses,
)

# --- Extra: Sales Rep filter ---
all_reps = sorted(df["sales_rep"].unique().tolist())
selected_reps = st.sidebar.multiselect(
    "Sales Reps:",
    options=all_reps,
    default=all_reps,
)

# --- Extra: Reset Filters button ---
if st.sidebar.button("🔄 Reset Filters"):
    st.rerun()


# =====================================================================
# TODO 2: Apply Filters
# =====================================================================
filtered = df[
    (df["order_date"].dt.date >= start_date)
    & (df["order_date"].dt.date <= end_date)
    & (df["category"].isin(selected_categories))
    & (df["region"].isin(selected_regions))
    & (df["status"].isin(selected_statuses))
    & (df["sales_rep"].isin(selected_reps))
]

st.caption(f"Showing **{len(filtered):,}** of **{len(df):,}** orders")


# =====================================================================
# TODO 3: KPI Metrics Row
# =====================================================================
col1, col2, col3, col4 = st.columns(4)

total_revenue = filtered["revenue"].sum()
total_orders = len(filtered)
avg_order_value = filtered["revenue"].mean() if total_orders > 0 else 0
top_category = (
    filtered.groupby("category")["revenue"].sum().idxmax()
    if total_orders > 0
    else "—"
)

# Deltas vs full dataset (extra polish)
all_revenue = df["revenue"].sum()
all_avg = df["revenue"].mean()

revenue_delta = ((total_revenue / all_revenue) * 100 - 100) if all_revenue else 0
avg_delta = ((avg_order_value / all_avg) * 100 - 100) if all_avg else 0

col1.metric(
    "Total Revenue",
    f"${total_revenue:,.2f}",
    delta=f"{revenue_delta:+.1f}% vs all" if total_orders > 0 and total_orders != len(df) else None,
)
col2.metric(
    "Total Orders",
    f"{total_orders:,}",
    delta=f"{total_orders - len(df):+,} vs all" if total_orders != len(df) else None,
)
col3.metric(
    "Avg Order Value",
    f"${avg_order_value:,.2f}",
    delta=f"{avg_delta:+.1f}% vs all" if total_orders > 0 and total_orders != len(df) else None,
)
col4.metric("Top Category", top_category)


# =====================================================================
# TODO 4: Visualization Tabs
# =====================================================================
tab_overview, tab_category, tab_region, tab_reps, tab_trends, tab_data = st.tabs(
    ["📈 Overview", "📦 By Category", "🌍 By Region", "👤 Sales Reps", "📊 Trends", "🗂 Data"]
)

# ---------- Helper: common Plotly layout ----------
def _apply_layout(fig, title=""):
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, family="Inter")),
        font=dict(family="Inter"),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=40, r=40, t=60, b=40),
        colorway=COLORS,
        legend=dict(
            orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5
        ),
    )
    return fig

# ---- Overview Tab ----
with tab_overview:
    if len(filtered) > 0:
        monthly = (
            filtered.groupby(filtered["order_date"].dt.to_period("M"))["revenue"]
            .sum()
            .reset_index()
        )
        monthly["order_date"] = monthly["order_date"].astype(str)

        fig = px.line(
            monthly,
            x="order_date",
            y="revenue",
            markers=True,
            labels={"order_date": "Month", "revenue": "Revenue ($)"},
        )
        fig.update_traces(
            line=dict(width=3, color=COLORS[0]),
            marker=dict(size=8, color=COLORS[1]),
            fill="tozeroy",
            fillcolor="rgba(99,102,241,0.08)",
        )
        _apply_layout(fig, "Monthly Revenue")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data to display.")

# ---- By Category Tab ----
with tab_category:
    if len(filtered) > 0:
        category_df = (
            filtered.groupby("category")["revenue"]
            .sum()
            .reset_index()
            .sort_values("revenue", ascending=True)
        )

        fig = px.bar(
            category_df,
            x="revenue",
            y="category",
            orientation="h",
            color="category",
            labels={"revenue": "Revenue ($)", "category": "Category"},
            color_discrete_sequence=COLORS,
        )
        fig.update_traces(marker_line_width=0, opacity=0.92)
        _apply_layout(fig, "Revenue by Category")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data to display.")

# ---- By Region Tab ----
with tab_region:
    if len(filtered) > 0:
        region_df = (
            filtered.groupby("region")["revenue"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            region_df,
            values="revenue",
            names="region",
            hole=0.45,
            color_discrete_sequence=COLORS,
        )
        fig.update_traces(
            textposition="inside",
            textinfo="percent+label",
            marker=dict(line=dict(width=2, color="rgba(0,0,0,0.1)")),
        )
        _apply_layout(fig, "Revenue by Region")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data to display.")

# ---- Sales Reps Tab (BONUS) ----
with tab_reps:
    if len(filtered) > 0:
        rep_df = (
            filtered.groupby("sales_rep")
            .agg(revenue=("revenue", "sum"), orders=("order_id", "count"))
            .reset_index()
            .sort_values("revenue", ascending=True)
        )

        fig = px.bar(
            rep_df,
            x="revenue",
            y="sales_rep",
            orientation="h",
            color="revenue",
            color_continuous_scale=["#c4b5fd", "#6366f1"],
            labels={"revenue": "Revenue ($)", "sales_rep": "Sales Rep"},
        )
        fig.update_traces(marker_line_width=0)
        _apply_layout(fig, "Revenue by Sales Rep")
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

        # Leaderboard table
        st.subheader("🏆 Leaderboard")
        leaderboard = rep_df.sort_values("revenue", ascending=False).reset_index(drop=True)
        leaderboard.index += 1
        leaderboard.columns = ["Sales Rep", "Revenue ($)", "Orders"]
        leaderboard["Revenue ($)"] = leaderboard["Revenue ($)"].apply(lambda x: f"${x:,.2f}")
        st.dataframe(leaderboard, use_container_width=True)
    else:
        st.info("No data to display.")

# ---- Trends Tab (BONUS) ----
with tab_trends:
    if len(filtered) > 0:
        daily = (
            filtered.groupby(filtered["order_date"].dt.date)["revenue"]
            .sum()
            .reset_index()
        )
        daily.columns = ["date", "revenue"]

        fig = px.area(
            daily,
            x="date",
            y="revenue",
            labels={"date": "Date", "revenue": "Daily Revenue ($)"},
            color_discrete_sequence=[COLORS[0]],
        )

        # Add a 7-day rolling average trendline
        if len(daily) >= 7:
            daily["rolling_avg"] = daily["revenue"].rolling(7, min_periods=1).mean()
            fig.add_scatter(
                x=daily["date"],
                y=daily["rolling_avg"],
                mode="lines",
                name="7-day Moving Avg",
                line=dict(width=3, dash="dash", color=COLORS[5]),
            )

        fig.update_traces(selector=dict(type="scatter", fill="tozeroy"), opacity=0.35)
        _apply_layout(fig, "Daily Revenue & Trend")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data to display.")

# ---- Data Tab ----
with tab_data:
    if len(filtered) > 0:
        st.dataframe(filtered, use_container_width=True)

        csv_data = filtered.to_csv(index=False)
        st.download_button(
            label="⬇️ Download as CSV",
            data=csv_data,
            file_name="filtered_sales_data.csv",
            mime="text/csv",
        )
    else:
        st.info("No data to display.")


# =====================================================================
# Footer
# =====================================================================
st.markdown(
    '<div class="footer">Built with Streamlit · Sales Dashboard Homework</div>',
    unsafe_allow_html=True,
)
