import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="AI UK Cost of Living Intelligence Dashboard",
    layout="wide"
)

st.title("AI Based UK Cost of Living Intelligence Dashboard")
st.write("Machine learning based regional stress prediction, risk classification, and future cost of living forecasting.")

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data_processed"

PREDICTIONS_FILE = PROCESSED_DIR / "ai_cost_of_living_predictions.csv"
FEATURES_FILE = PROCESSED_DIR / "ai_feature_importance.csv"
SNAPSHOT_FILE = PROCESSED_DIR / "ai_latest_snapshot.csv"
FUTURE_REGION_FILE = PROCESSED_DIR / "ai_future_predictions_by_region.csv"
FUTURE_UK_FILE = PROCESSED_DIR / "ai_future_predictions_uk_summary.csv"


@st.cache_data
def load_data():
    predictions = pd.read_csv(PREDICTIONS_FILE)
    features = pd.read_csv(FEATURES_FILE)
    snapshot = pd.read_csv(SNAPSHOT_FILE)
    future_region = pd.read_csv(FUTURE_REGION_FILE)
    future_uk = pd.read_csv(FUTURE_UK_FILE)

    predictions.columns = predictions.columns.str.strip().str.lower()
    features.columns = features.columns.str.strip().str.lower()
    snapshot.columns = snapshot.columns.str.strip().str.lower()
    future_region.columns = future_region.columns.str.strip().str.lower()
    future_uk.columns = future_uk.columns.str.strip().str.lower()

    predictions["date"] = pd.to_datetime(predictions["date"], errors="coerce")
    snapshot["date"] = pd.to_datetime(snapshot["date"], errors="coerce")
    future_region["date"] = pd.to_datetime(future_region["date"], errors="coerce")
    future_uk["date"] = pd.to_datetime(future_uk["date"], errors="coerce")

    return predictions, features, snapshot, future_region, future_uk


predictions_df, features_df, snapshot_df, future_region_df, future_uk_df = load_data()

st.sidebar.header("Filters")

available_regions = sorted(predictions_df["region"].dropna().unique().tolist())

selected_regions = st.sidebar.multiselect(
    "Select regions",
    options=available_regions,
    default=available_regions
)

min_date = predictions_df["date"].min()
max_date = predictions_df["date"].max()

date_range = st.sidebar.date_input(
    "Select historical date range",
    value=(min_date.date(), max_date.date()),
    min_value=min_date.date(),
    max_value=max_date.date()
)

if len(date_range) != 2:
    st.error("Please select a valid start date and end date.")
    st.stop()

start_date = pd.to_datetime(date_range[0])
end_date = pd.to_datetime(date_range[1])

filtered_df = predictions_df[
    (predictions_df["region"].isin(selected_regions)) &
    (predictions_df["date"] >= start_date) &
    (predictions_df["date"] <= end_date)
].copy()

future_filtered_df = future_region_df[
    future_region_df["region"].isin(selected_regions)
].copy()

snapshot_filtered_df = snapshot_df[
    snapshot_df["region"].isin(selected_regions)
].copy()

if filtered_df.empty:
    st.warning("No historical data available for the selected filters.")
    st.stop()

latest_hist_date = filtered_df["date"].max()
latest_hist_snapshot = filtered_df[filtered_df["date"] == latest_hist_date].copy()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Regions", len(filtered_df["region"].unique()))
col2.metric("Latest Historical Quarter", latest_hist_date.strftime("%Y-%m-%d"))
col3.metric("Average Predicted Stress", round(filtered_df["predicted_stress"].mean(), 3))
col4.metric("Predicted High Risk Records", int((filtered_df["predicted_risk"] == "High Risk").sum()))

st.markdown("---")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Overview",
    "Historical AI Predictions",
    "Feature Importance",
    "Latest Snapshot",
    "Future Regional Forecasts",
    "UK Future Outlook"
])

with tab1:
    st.subheader("Historical Average Predicted Stress")

    avg_predicted = filtered_df.groupby("date", as_index=False)["predicted_stress"].mean()

    fig_avg_pred = px.line(
        avg_predicted,
        x="date",
        y="predicted_stress",
        markers=True,
        title="Average Predicted Stress Across Selected Regions"
    )
    fig_avg_pred.update_layout(
        xaxis_title="Date",
        yaxis_title="Average Predicted Stress"
    )
    st.plotly_chart(fig_avg_pred, use_container_width=True)

    st.subheader("Historical Predicted Risk Distribution")

    risk_counts = pd.crosstab(filtered_df["region"], filtered_df["predicted_risk"]).reset_index()
    risk_melt = risk_counts.melt(id_vars="region", var_name="predicted_risk", value_name="count")

    fig_risk_stack = px.bar(
        risk_melt,
        x="region",
        y="count",
        color="predicted_risk",
        barmode="stack",
        title="Predicted Risk Counts by Region"
    )
    fig_risk_stack.update_layout(
        xaxis_title="Region",
        yaxis_title="Count"
    )
    st.plotly_chart(fig_risk_stack, use_container_width=True)

    st.subheader("Average Predicted Stress by Region")

    regional_avg = (
        filtered_df.groupby("region", as_index=False)["predicted_stress"]
        .mean()
        .sort_values("predicted_stress", ascending=False)
    )

    fig_regional_avg = px.bar(
        regional_avg,
        x="region",
        y="predicted_stress",
        text_auto=".2f",
        title="Average Predicted Stress by Region"
    )
    fig_regional_avg.update_layout(
        xaxis_title="Region",
        yaxis_title="Average Predicted Stress"
    )
    st.plotly_chart(fig_regional_avg, use_container_width=True)

with tab2:
    st.subheader("Actual vs Predicted Stress")

    region_choice = st.selectbox(
        "Select region for actual vs predicted comparison",
        selected_regions,
        key="historical_region_select"
    )

    region_df = filtered_df[filtered_df["region"] == region_choice].copy()

    fig_compare = go.Figure()
    fig_compare.add_trace(go.Scatter(
        x=region_df["date"],
        y=region_df["cost_stress_index"],
        mode="lines+markers",
        name="Actual Stress"
    ))
    fig_compare.add_trace(go.Scatter(
        x=region_df["date"],
        y=region_df["predicted_stress"],
        mode="lines+markers",
        name="Predicted Stress"
    ))
    fig_compare.update_layout(
        title=f"Actual vs Predicted Stress for {region_choice}",
        xaxis_title="Date",
        yaxis_title="Stress Index"
    )
    st.plotly_chart(fig_compare, use_container_width=True)

    st.subheader("Historical Prediction Table")

    hist_table = region_df[[
        "date",
        "region",
        "cost_stress_index",
        "predicted_stress",
        "risk_level",
        "predicted_risk"
    ]].copy()

    st.dataframe(hist_table, use_container_width=True)

with tab3:
    st.subheader("Feature Importance")

    fig_features = px.bar(
        features_df,
        x="feature",
        y="importance",
        text_auto=".3f",
        title="Feature Importance for AI Risk Prediction"
    )
    fig_features.update_layout(
        xaxis_title="Feature",
        yaxis_title="Importance"
    )
    st.plotly_chart(fig_features, use_container_width=True)

    st.dataframe(features_df, use_container_width=True)

with tab4:
    st.subheader("Latest AI Snapshot")

    snapshot_filtered_df = snapshot_filtered_df.sort_values("predicted_stress", ascending=False)

    st.dataframe(snapshot_filtered_df, use_container_width=True)

    fig_snapshot = px.bar(
        snapshot_filtered_df,
        x="region",
        y="predicted_stress",
        color="predicted_risk",
        text_auto=".2f",
        title="Latest Predicted Stress by Region"
    )
    fig_snapshot.update_layout(
        xaxis_title="Region",
        yaxis_title="Predicted Stress"
    )
    st.plotly_chart(fig_snapshot, use_container_width=True)

with tab5:
    st.subheader("Future Forecast by Region")

    region_future_choice = st.selectbox(
        "Select region for future forecast",
        sorted(future_filtered_df["region"].unique().tolist()),
        key="future_region_select"
    )

    region_future_df = future_filtered_df[
        future_filtered_df["region"] == region_future_choice
    ].copy()

    fig_future_single = go.Figure()
    fig_future_single.add_trace(go.Scatter(
        x=region_future_df["date"],
        y=region_future_df["predicted_stress"],
        mode="lines+markers",
        name="Predicted Stress"
    ))
    fig_future_single.update_layout(
        title=f"Future Predicted Stress for {region_future_choice}",
        xaxis_title="Date",
        yaxis_title="Predicted Stress"
    )
    st.plotly_chart(fig_future_single, use_container_width=True)

    st.subheader("All Regional Future Forecasts")

    fig_future_all = px.line(
        future_filtered_df,
        x="date",
        y="predicted_stress",
        color="region",
        markers=True,
        title="Future Predicted Stress Across All Selected Regions"
    )
    fig_future_all.update_layout(
        xaxis_title="Date",
        yaxis_title="Predicted Stress",
        legend_title="Region"
    )
    st.plotly_chart(fig_future_all, use_container_width=True)

    st.subheader("Future Predicted Risk Table")

    future_table = future_filtered_df[[
        "date",
        "region",
        "predicted_stress",
        "predicted_risk"
    ]].copy()

    st.dataframe(future_table, use_container_width=True)

    st.subheader("Future Risk Distribution Over Time")

    future_risk_counts = (
        future_filtered_df.groupby(["date", "predicted_risk"])
        .size()
        .reset_index(name="count")
    )

    fig_future_risk = px.bar(
        future_risk_counts,
        x="date",
        y="count",
        color="predicted_risk",
        barmode="stack",
        title="Future Predicted Risk Distribution Over Time"
    )
    fig_future_risk.update_layout(
        xaxis_title="Date",
        yaxis_title="Count"
    )
    st.plotly_chart(fig_future_risk, use_container_width=True)

with tab6:
    st.subheader("UK Future Outlook")

    fig_uk_future = px.line(
        future_uk_df,
        x="date",
        y="uk_average_predicted_stress",
        markers=True,
        title="Future Predicted UK Average Cost of Living Stress"
    )
    fig_uk_future.update_layout(
        xaxis_title="Date",
        yaxis_title="UK Average Predicted Stress"
    )
    st.plotly_chart(fig_uk_future, use_container_width=True)

    st.subheader("UK Dominant Predicted Risk")

    st.dataframe(future_uk_df, use_container_width=True)

    fig_uk_risk = px.bar(
        future_uk_df,
        x="date",
        y="uk_average_predicted_stress",
        color="uk_dominant_predicted_risk",
        text_auto=".2f",
        title="UK Average Predicted Stress with Dominant Risk Level"
    )
    fig_uk_risk.update_layout(
        xaxis_title="Date",
        yaxis_title="UK Average Predicted Stress"
    )
    st.plotly_chart(fig_uk_risk, use_container_width=True)

st.markdown("---")
st.caption("AI based regional economic intelligence prototype with historical prediction and future forecasting.")