from pathlib import Path
import os
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / "electricity_bills.db"

PALETTE = {
    "bg": "#F8FAFC",
    "surface": "#FFFFFF",
    "border": "#E2E8F0",
    "text": "#0F172A",
    "muted": "#64748B",
    "primary": "#2563EB",
    "sky": "#0284C7",
    "teal": "#0D9488",
    "paid_on_time": "#10B981",
    "paid_late": "#F59E0B",
    "unpaid": "#EF4444",
}

st.set_page_config(
    page_title="Electricity Bill Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_custom_css() -> None:
    """Apply modern light-theme styling, typography, and elevated cards."""
    st.markdown(
        f"""
        <style>
            .stApp {{
                background-color: {PALETTE["bg"]};
                color: {PALETTE["text"]};
            }}
            .block-container {{
                padding-top: 1.75rem;
                padding-bottom: 2.5rem;
                max-width: 1380px;
            }}
            section[data-testid="stSidebar"] {{
                background-color: {PALETTE["surface"]};
                border-right: 1px solid {PALETTE["border"]};
            }}
            .hero-card {{
                background: linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 100%);
                border: 1px solid #DBEAFE;
                border-radius: 16px;
                padding: 1.35rem 1.6rem;
                margin-bottom: 1.25rem;
                box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            }}
            .hero-badge {{
                display: inline-block;
                background-color: #DBEAFE;
                color: #1D4ED8;
                font-size: 0.75rem;
                font-weight: 600;
                letter-spacing: 0.03em;
                text-transform: uppercase;
                padding: 0.25rem 0.65rem;
                border-radius: 999px;
                margin-bottom: 0.55rem;
            }}
            .hero-title {{
                font-size: 1.85rem;
                font-weight: 700;
                color: {PALETTE["text"]};
                margin: 0 0 0.25rem 0;
                line-height: 1.2;
            }}
            .hero-subtitle {{
                font-size: 0.96rem;
                color: {PALETTE["muted"]};
                margin: 0;
            }}
            div[data-testid="stMetric"] {{
                background-color: {PALETTE["surface"]};
                border: 1px solid {PALETTE["border"]};
                border-top: 3px solid {PALETTE["primary"]};
                border-radius: 14px;
                padding: 1rem 1.15rem;
                box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
            }}
            div[data-testid="stMetricLabel"] p {{
                font-size: 0.82rem;
                font-weight: 600;
                color: {PALETTE["muted"]};
                text-transform: uppercase;
                letter-spacing: 0.03em;
            }}
            div[data-testid="stMetricValue"] {{
                font-size: 1.65rem;
                font-weight: 700;
                color: {PALETTE["text"]};
            }}
            div[data-testid="stVerticalBlockBorderWrapper"] {{
                background-color: {PALETTE["surface"]};
                border: 1px solid {PALETTE["border"]};
                border-radius: 16px;
                padding: 0.35rem 0.5rem;
                box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            }}
            .chart-title {{
                font-size: 1.05rem;
                font-weight: 650;
                color: {PALETTE["text"]};
                margin: 0;
            }}
            .chart-subtitle {{
                font-size: 0.83rem;
                color: {PALETTE["muted"]};
                margin: 0.1rem 0 0.5rem 0;
            }}
            .stDownloadButton button {{
                background-color: {PALETTE["primary"]};
                color: #FFFFFF;
                border: none;
                border-radius: 10px;
                font-weight: 600;
                padding: 0.45rem 1rem;
            }}
            .stDownloadButton button:hover {{
                background-color: #1D4ED8;
                color: #FFFFFF;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_chart(fig, height: int = 340, show_legend: bool = False):
    """Apply consistent light-theme styling across all Plotly figures."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=12, r=28, t=24, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=PALETTE["text"], size=12),
        showlegend=show_legend,
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor=PALETTE["border"],
            font=dict(color=PALETTE["text"], size=12),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=PALETTE["border"],
        tickfont=dict(color=PALETTE["muted"]),
        title_font=dict(color=PALETTE["muted"], size=12),
    )
    fig.update_yaxes(
        gridcolor="#F1F5F9",
        zerolinecolor=PALETTE["border"],
        tickfont=dict(color=PALETTE["muted"]),
        title_font=dict(color=PALETTE["muted"], size=12),
    )
    return fig


def get_supabase_credentials() -> tuple[str | None, str | None]:
    """Read Supabase URL and key from Streamlit secrets or environment/.env."""
    try:
        from dotenv import load_dotenv
        load_dotenv(BASE_DIR / ".env")
    except ImportError:
        pass

    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    try:
        url = st.secrets.get("SUPABASE_URL", url)
        key = st.secrets.get("SUPABASE_KEY", key)
    except Exception:
        pass
    return url, key


@st.cache_data(ttl=60)
def load_data() -> tuple[pd.DataFrame, str]:
    """Load bills from Supabase when available, falling back to local SQLite."""
    url, key = get_supabase_credentials()
    if url and key:
        try:
            from supabase import create_client
            client = create_client(url, key)
            rows: list[dict] = []
            batch_size = 1000
            start = 0
            while True:
                res = (
                    client.table("electricity_bills")
                    .select("*")
                    .range(start, start + batch_size - 1)
                    .execute()
                )
                batch = res.data or []
                rows.extend(batch)
                if len(batch) < batch_size:
                    break
                start += batch_size
            if rows:
                return pd.DataFrame(rows), "Supabase (PostgreSQL)"
        except Exception:
            pass

    with sqlite3.connect(DB_FILE) as conn:
        df = pd.read_sql_query("SELECT * FROM electricity_bills", conn)
    source = "Local SQLite (Supabase fallback)" if url and key else "Local SQLite"
    return df, source


inject_custom_css()

df, data_source = load_data()
if df.empty:
    st.error("No records found. Run data_cleaning.py first.")
    st.stop()

df["units_kwh"] = pd.to_numeric(df["units_kwh"], errors="coerce")
df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")
df["days_late"] = pd.to_numeric(df["days_late"], errors="coerce")
df["bill_month"] = df["bill_month"].astype(str)

st.sidebar.markdown("### Filters")
st.sidebar.caption("Refine the dashboard by billing cycle, area, or consumer segment.")

months = sorted(df["bill_month"].dropna().unique())
selected_months = st.sidebar.multiselect("Billing month", months, default=months)
areas = sorted(df["area"].dropna().unique())
selected_areas = st.sidebar.multiselect("Area", areas, default=areas)
types = sorted(df["consumer_type"].dropna().unique())
selected_types = st.sidebar.multiselect("Consumer type", types, default=types)

filtered = df[
    df["bill_month"].isin(selected_months)
    & df["area"].isin(selected_areas)
    & df["consumer_type"].isin(selected_types)
].copy()

st.sidebar.divider()
st.sidebar.info(
    f"Showing **{len(filtered):,}** of **{len(df):,}** cleaned bills "
    f"across **{filtered['consumer_no'].nunique()}** consumers."
)
st.sidebar.caption(f"Data source: **{data_source}**")

st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">Electricity Analytics · Jun–Oct 2026</div>
        <h1 class="hero-title">⚡ Electricity Bill Dashboard</h1>
        <p class="hero-subtitle">
            Monitor billing totals, power consumption across areas, and payment timeliness.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if filtered.empty:
    st.warning("No bill records match the selected filters. Adjust the sidebar filters to view data.")
    st.stop()

total_bills = len(filtered)
total_billed = filtered["amount_inr"].sum()
total_units = filtered["units_kwh"].sum()
unpaid = int((filtered["payment_status"] == "Unpaid").sum())
late = int((filtered["payment_status"] == "Paid Late").sum())

c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Total amount billed",
    f"₹{total_billed:,.0f}",
    f"Avg ₹{filtered['amount_inr'].mean():,.0f} / bill",
    delta_color="off",
)
c2.metric(
    "Total units consumed",
    f"{total_units:,.0f} kWh",
    f"{filtered['units_kwh'].notna().sum():,} valid readings",
    delta_color="off",
)
c3.metric(
    "Paid late",
    f"{late:,}",
    f"{(100 * late / total_bills):.1f}% of filtered bills",
    delta_color="off",
)
c4.metric(
    "Unpaid bills",
    f"{unpaid:,}",
    f"{(100 * unpaid / total_bills):.1f}% of filtered bills",
    delta_color="off",
)

st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

monthly = (
    filtered.groupby("bill_month", as_index=False)
    .agg(total_amount=("amount_inr", "sum"), total_units=("units_kwh", "sum"))
    .sort_values("bill_month")
)

left, right = st.columns(2, gap="medium")
with left:
    with st.container(border=True):
        st.markdown('<p class="chart-title">Monthly billing amount</p>', unsafe_allow_html=True)
        st.markdown('<p class="chart-subtitle">Total billed revenue (INR) per month</p>', unsafe_allow_html=True)
        fig = px.bar(
            monthly,
            x="bill_month",
            y="total_amount",
            color="total_amount",
            color_continuous_scale=["#93C5FD", "#3B82F6", "#1D4ED8"],
            labels={"bill_month": "Month", "total_amount": "Amount (₹)"},
            text_auto=".3s",
        )
        fig.update_traces(
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0,
            hovertemplate="<b>%{x}</b><br>Total Billed: ₹%{y:,.0f}<extra></extra>",
        )
        fig.update_coloraxes(showscale=False)
        style_chart(fig)
        fig.update_yaxes(rangemode="tozero")
        st.plotly_chart(fig, width="stretch")

with right:
    with st.container(border=True):
        st.markdown('<p class="chart-title">Monthly electricity consumption</p>', unsafe_allow_html=True)
        st.markdown('<p class="chart-subtitle">Total valid kWh usage trend across months</p>', unsafe_allow_html=True)
        fig = px.area(
            monthly,
            x="bill_month",
            y="total_units",
            markers=True,
            labels={"bill_month": "Month", "total_units": "Units (kWh)"},
        )
        fig.update_traces(
            line=dict(color=PALETTE["sky"], width=3),
            fillcolor="rgba(14, 165, 233, 0.12)",
            marker=dict(size=9, color=PALETTE["primary"], line=dict(width=2, color="#FFFFFF")),
            hovertemplate="<b>%{x}</b><br>Consumption: %{y:,.0f} kWh<extra></extra>",
        )
        style_chart(fig)
        st.plotly_chart(fig, width="stretch")

area_data = (
    filtered.groupby("area", as_index=False)
    .agg(total_units=("units_kwh", "sum"), average_bill=("amount_inr", "mean"))
    .sort_values("total_units", ascending=True)
)

left, right = st.columns(2, gap="medium")
with left:
    with st.container(border=True):
        st.markdown('<p class="chart-title">Consumption by area</p>', unsafe_allow_html=True)
        st.markdown('<p class="chart-subtitle">Ranked total electricity usage (kWh) per locality</p>', unsafe_allow_html=True)
        fig = px.bar(
            area_data,
            x="total_units",
            y="area",
            orientation="h",
            color="total_units",
            color_continuous_scale=["#99F6E4", "#14B8A6", "#0F766E"],
            labels={"area": "", "total_units": "Units (kWh)"},
            text_auto=".3s",
        )
        fig.update_traces(
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0,
            hovertemplate="<b>%{y}</b><br>Consumption: %{x:,.0f} kWh<extra></extra>",
        )
        fig.update_coloraxes(showscale=False)
        style_chart(fig)
        fig.update_xaxes(showgrid=True, gridcolor="#F1F5F9")
        fig.update_yaxes(showgrid=False)
        st.plotly_chart(fig, width="stretch")

with right:
    with st.container(border=True):
        st.markdown('<p class="chart-title">Payment status breakdown</p>', unsafe_allow_html=True)
        st.markdown('<p class="chart-subtitle">Share of bills paid on time, paid late, or unpaid</p>', unsafe_allow_html=True)
        status = (
            filtered["payment_status"]
            .value_counts()
            .rename_axis("status")
            .reset_index(name="bills")
        )
        fig = px.pie(
            status,
            names="status",
            values="bills",
            hole=0.58,
            color="status",
            color_discrete_map={
                "Paid On Time": PALETTE["paid_on_time"],
                "Paid Late": PALETTE["paid_late"],
                "Unpaid": PALETTE["unpaid"],
            },
        )
        fig.update_traces(
            textposition="inside",
            textinfo="percent+value",
            textfont=dict(color="#FFFFFF", size=12),
            marker=dict(line=dict(color="#FFFFFF", width=2)),
            hovertemplate="<b>%{label}</b><br>Bills: %{value:,} (%{percent})<extra></extra>",
        )
        style_chart(fig, show_legend=True)
        fig.update_layout(
            legend=dict(orientation="h", yanchor="bottom", y=-0.12, xanchor="center", x=0.5),
            annotations=[
                dict(
                    text=f"<b>{total_bills}</b><br><span style='font-size:11px;color:#64748B'>Bills</span>",
                    x=0.5,
                    y=0.5,
                    font_size=18,
                    showarrow=False,
                )
            ],
        )
        st.plotly_chart(fig, width="stretch")

st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

with st.container(border=True):
    header_col, btn_col = st.columns([3, 1])
    with header_col:
        st.markdown('<p class="chart-title">Detailed bill records</p>', unsafe_allow_html=True)
        st.markdown('<p class="chart-subtitle">Cleaned records matching your current filters</p>', unsafe_allow_html=True)
    with btn_col:
        st.download_button(
            "Download filtered CSV",
            filtered.to_csv(index=False).encode("utf-8"),
            "filtered_electricity_bills.csv",
            "text/csv",
            width="stretch",
        )

    st.dataframe(
        filtered,
        width="stretch",
        hide_index=True,
        column_config={
            "consumer_no": st.column_config.TextColumn("Consumer No"),
            "consumer_type": st.column_config.TextColumn("Type"),
            "area": st.column_config.TextColumn("Area"),
            "bill_month": st.column_config.TextColumn("Month"),
            "units_kwh": st.column_config.NumberColumn("Units (kWh)", format="%.0f"),
            "amount_inr": st.column_config.NumberColumn("Amount (₹)", format="₹%.2f"),
            "bill_date": st.column_config.TextColumn("Bill Date"),
            "due_date": st.column_config.TextColumn("Due Date"),
            "paid_date": st.column_config.TextColumn("Paid Date"),
            "payment_status": st.column_config.TextColumn("Status"),
            "days_late": st.column_config.NumberColumn("Days Late", format="%d"),
        },
    )

st.caption(
    "Note: Missing or invalid electricity-unit values are kept as NULL and excluded from unit totals. "
    "Bills with no paid_date are treated as Unpaid for this dataset."
)
