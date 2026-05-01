import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="UK Cost of Living Early Warning Dashboard",
    layout="wide"
)

st.title("UK Cost of Living Early Warning Dashboard")
st.markdown("A data driven prototype for detecting regional cost of living stress across UK regions.")

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data_processed"

stress_file = PROCESSED_DIR / "cost_of_living_stress_dataset.csv"
snapshot_file = PROCESSED_DIR / "cost_of_living_latest_snapshot.csv"
forecast_file = PROCESSED_DIR / "cost_of_living_stress_forecast.csv"

@st.cache_data
def load_data():
    stress_df = pd.read_csv(stress_file)
    snapshot_df = pd.read_csv(snapshot_file)

    if forecast_file.exists():
        forecast_df = pd.read_csv(forecast_file)
    else:
        forecast_df = pd.DataFrame()

    stress_df.columns = stress_df.columns.str.strip().str.lower()
    snapshot_df.columns = snapshot_df.columns.str.strip().str.lower()

    if not forecast_df.empty:
        forecast_df.columns = forecast_df.columns.str.strip().str.lower()

    stress_df["date"] = pd.to_datetime(stress_df["date"], errors="coerce")
    snapshot_df["date"] = pd.to_datetime(snapshot_df["date"], errors="coerce")

    if not forecast_df.empty and "date" in forecast_df.columns:
        forecast_df["date"] = pd.to_datetime(forecast_df["date"], errors="coerce")

    return stress_df, snapshot_df, forecast_df

stress_df, snapshot_df, forecast_df = load_data()

st.sidebar.header("Dashboard Filters")

all_regions = sorted(stress_df["region"].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect(
    "Select regions",
    options=all_regions,
    default=all_regions
)

min_date = stress_df["date"].min()
max_date = stress_df["date"].max()

date_range = st.sidebar.date_input(
    "Select date range",
    value=(min_date.date(), max_date.date()),
    min_value=min_date.date(),
    max_value=max_date.date()
)

if len(date_range) != 2:
    st.error("Please select a valid start and end date.")
    st.stop()

start_date = pd.to_datetime(date_range[0])
end_date = pd.to_datetime(date_range[1])

filtered_df = stress_df[
    (stress_df["region"].isin(selected_regions)) &
    (stress_df["date"] >= start_date) &
    (stress_df["date"] <= end_date)
].copy()

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

latest_filtered_date = filtered_df["date"].max()
latest_filtered_snapshot = filtered_df[filtered_df["date"] == latest_filtered_date].copy()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Regions", len(filtered_df["region"].unique()))
col2.metric("Latest Quarter", latest_filtered_date.strftime("%Y-%m-%d"))
col3.metric("Average Stress", round(filtered_df["cost_stress_index"].mean(), 3))
col4.metric("High Risk Records", int((filtered_df["risk_level"] == "High Risk").sum()))

st.markdown("---")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Stress Trends",
    "Regional Comparison",
    "Risk Analysis",
    "Latest Snapshot",
    "Forecast"
])

with tab1:
    st.subheader("Stress Index Over Time")

    fig_trend = px.line(
        filtered_df,
        x="date",
        y="cost_stress_index",
        color="region",
        markers=True,
        title="Regional Cost of Living Stress Over Time"
    )
    fig_trend.update_layout(
        xaxis_title="Date",
        yaxis_title="Stress Index",
        legend_title="Region"
    )
    st.plotly_chart(fig_trend, use_container_width=True)

    st.subheader("Average Stress Over Time")

    avg_stress_time = filtered_df.groupby("date", as_index=False)["cost_stress_index"].mean()

    fig_avg = px.line(
        avg_stress_time,
        x="date",
        y="cost_stress_index",
        markers=True,
        title="Average Cost of Living Stress Across Selected Regions"
    )
    fig_avg.update_layout(
        xaxis_title="Date",
        yaxis_title="Average Stress Index"
    )
    st.plotly_chart(fig_avg, use_container_width=True)

with tab2:
    st.subheader("Average Stress by Region")

    regional_avg = (
        filtered_df.groupby("region", as_index=False)["cost_stress_index"]
        .mean()
        .sort_values("cost_stress_index", ascending=False)
    )

    fig_bar = px.bar(
        regional_avg,
        x="region",
        y="cost_stress_index",
        title="Average Cost of Living Stress by Region",
        text_auto=".2f"
    )
    fig_bar.update_layout(
        xaxis_title="Region",
        yaxis_title="Average Stress Index"
    )
    st.plotly_chart(fig_bar, use_container_width=True)

    st.subheader("Indicator Comparison by Region")

    compare_metric = st.selectbox(
        "Select metric",
        ["unemployment", "wages", "housing", "inflation", "wages_growth", "housing_growth", "unemployment_change"],
        index=0
    )

    regional_metric = (
        filtered_df.groupby("region", as_index=False)[compare_metric]
        .mean()
        .sort_values(compare_metric, ascending=False)
    )

    fig_metric = px.bar(
        regional_metric,
        x="region",
        y=compare_metric,
        title=f"Average {compare_metric.replace('_', ' ').title()} by Region",
        text_auto=".2f"
    )
    fig_metric.update_layout(
        xaxis_title="Region",
        yaxis_title=compare_metric.replace("_", " ").title()
    )
    st.plotly_chart(fig_metric, use_container_width=True)

with tab3:
    st.subheader("Risk Distribution by Region")

    risk_distribution = pd.crosstab(filtered_df["region"], filtered_df["risk_level"])

    risk_order = ["Low Risk", "Medium Risk", "High Risk"]
    for col in risk_order:
        if col not in risk_distribution.columns:
            risk_distribution[col] = 0
    risk_distribution = risk_distribution[risk_order]

    fig_risk = px.imshow(
        risk_distribution,
        text_auto=True,
        aspect="auto",
        title="Risk Distribution Heatmap"
    )
    fig_risk.update_layout(
        xaxis_title="Risk Level",
        yaxis_title="Region"
    )
    st.plotly_chart(fig_risk, use_container_width=True)

    st.subheader("Risk Proportions")

    risk_prop = risk_distribution.div(risk_distribution.sum(axis=1), axis=0).reset_index()
    risk_prop_melt = risk_prop.melt(id_vars="region", var_name="risk_level", value_name="proportion")

    fig_stack = px.bar(
        risk_prop_melt,
        x="region",
        y="proportion",
        color="risk_level",
        title="Risk Composition by Region"
    )
    fig_stack.update_layout(
        xaxis_title="Region",
        yaxis_title="Proportion"
    )
    st.plotly_chart(fig_stack, use_container_width=True)

with tab4:
    st.subheader("Latest Regional Snapshot")

    latest_filtered_snapshot = latest_filtered_snapshot.sort_values("cost_stress_index", ascending=False)

    display_cols = [
        "date",
        "region",
        "cost_stress_index",
        "risk_level",
        "inflation",
        "unemployment",
        "wages",
        "housing",
        "wages_growth",
        "housing_growth",
        "unemployment_change"
    ]

    available_cols = [c for c in display_cols if c in latest_filtered_snapshot.columns]
    st.dataframe(latest_filtered_snapshot[available_cols], use_container_width=True)

    st.subheader("Latest Stress Ranking")

    fig_latest = px.bar(
        latest_filtered_snapshot,
        x="region",
        y="cost_stress_index",
        color="risk_level",
        title="Latest Quarter Stress Ranking",
        text_auto=".2f"
    )
    fig_latest.update_layout(
        xaxis_title="Region",
        yaxis_title="Stress Index"
    )
    st.plotly_chart(fig_latest, use_container_width=True)

with tab5:
    st.subheader("Forecast View")

    if forecast_df.empty:
        st.info("No forecast file found in data_processed.")
    else:
        if "predicted_stress" not in forecast_df.columns:
            st.warning("Forecast file exists but does not contain 'predicted_stress'.")
        else:
            region_for_forecast = st.selectbox(
                "Select region for forecast comparison",
                selected_regions
            )

            actual_region = filtered_df[filtered_df["region"] == region_for_forecast].copy()

            fig_forecast = go.Figure()

            fig_forecast.add_trace(go.Scatter(
                x=actual_region["date"],
                y=actual_region["cost_stress_index"],
                mode="lines+markers",
                name="Actual"
            ))

            if "region" in forecast_df.columns:
                forecast_region = forecast_df[forecast_df["region"] == region_for_forecast].copy()
            else:
                forecast_region = forecast_df.copy()

            if not forecast_region.empty:
                fig_forecast.add_trace(go.Scatter(
                    x=forecast_region["date"],
                    y=forecast_region["predicted_stress"],
                    mode="lines+markers",
                    name="Forecast"
                ))

            fig_forecast.update_layout(
                title=f"Stress Forecast for {region_for_forecast}",
                xaxis_title="Date",
                yaxis_title="Stress Index"
            )

            st.plotly_chart(fig_forecast, use_container_width=True)

st.markdown("---")
st.caption("Prototype dashboard for regional cost of living early warning analysis.")