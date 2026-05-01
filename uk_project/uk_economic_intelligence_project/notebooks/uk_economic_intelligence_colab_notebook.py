# -*- coding: utf-8 -*-
"""
UK Economic Intelligence Platform
Colab Ready Python Notebook Script

Author: Student Submission
Purpose:
This script builds a clean and structured workflow for:
1. Loading UK macroeconomic datasets
2. Cleaning national and regional data
3. Creating final analysis-ready datasets
4. Producing exploratory analysis outputs
5. Preparing regional comparison data for dashboard use

How to use in Google Colab:
1. Upload this .py file
2. Upload your data files into the Colab session
3. Update RAW_DIR and PROCESSED_DIR if needed
4. Run cells section by section

Recommended folder structure:
data_raw/
    house_pricing_monthly.xlsx
    inflation_monthly.csv
    unemployment_monthly.csv
    wages_monthly.xls
    wages_regional.xls
    regionalunemploymentbyage.xlsx

data_processed/
    uk_macro_dataset_final.csv
    uk_regional_dataset_final.csv
"""

# =========================================================
# 1. INSTALLS AND IMPORTS
# =========================================================

# Uncomment only if a package is missing in Colab
# !pip install openpyxl xlrd statsmodels plotly

import os
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Optional advanced analysis
try:
    import plotly.express as px
except Exception:
    px = None

warnings.filterwarnings("ignore")
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

# =========================================================
# 2. PATH SETUP
# =========================================================

RAW_DIR = Path("data_raw")
PROCESSED_DIR = Path("data_processed")
PROCESSED_DIR.mkdir(exist_ok=True)

NATIONAL_OUTPUT = PROCESSED_DIR / "uk_macro_dataset_final.csv"
REGIONAL_OUTPUT = PROCESSED_DIR / "uk_regional_dataset_final.csv"

# =========================================================
# 3. HELPER FUNCTIONS
# =========================================================

def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace(r"[^a-z0-9_]+", "", regex=True)
    )
    return df


def parse_date_column(series: pd.Series) -> pd.Series:
    """
    Safer datetime parsing to avoid inconsistent parsing warnings.
    Adjust format logic here if your files use one fixed format.
    """
    return pd.to_datetime(series, errors="coerce", infer_datetime_format=True)


def month_start(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series).dt.to_period("M").dt.to_timestamp()


def detect_value_column(df: pd.DataFrame, exclude=None):
    """
    Try to infer the main numeric value column.
    """
    if exclude is None:
        exclude = []

    numeric_cols = [c for c in df.columns if c not in exclude and pd.api.types.is_numeric_dtype(df[c])]
    if len(numeric_cols) == 1:
        return numeric_cols[0]

    for candidate in ["value", "obs_value", "amount", "index", "price", "rate"]:
        if candidate in df.columns:
            return candidate

    if numeric_cols:
        return numeric_cols[0]

    return None


def first_existing_column(df: pd.DataFrame, candidates):
    for col in candidates:
        if col in df.columns:
            return col
    return None


def standardize_region_name(region: str) -> str:
    if pd.isna(region):
        return region

    region = str(region).strip()

    region_map = {
        "north east": "North East",
        "north west": "North West",
        "yorkshire and the humber": "Yorkshire and The Humber",
        "east midlands": "East Midlands",
        "west midlands": "West Midlands",
        "east of england": "East of England",
        "london": "London",
        "south east": "South East",
        "south west": "South West",
        "wales": "Wales",
        "scotland": "Scotland",
        "northern ireland": "Northern Ireland",
    }

    key = region.lower()
    return region_map.get(key, region.title())


def basic_monthly_finalize(df: pd.DataFrame, date_col: str, value_col: str, new_value_name: str) -> pd.DataFrame:
    out = df.copy()
    out[date_col] = parse_date_column(out[date_col])
    out = out.dropna(subset=[date_col])
    out[date_col] = month_start(out[date_col])
    out = out[[date_col, value_col]].rename(columns={date_col: "date", value_col: new_value_name})
    out = out.groupby("date", as_index=False)[new_value_name].mean()
    out = out.sort_values("date").drop_duplicates(subset=["date"]).reset_index(drop=True)
    return out


# =========================================================
# 4. LOAD NATIONAL DATASETS
# =========================================================

print("Loading national datasets...")

inflation_path = RAW_DIR / "inflation_monthly.csv"
unemployment_path = RAW_DIR / "unemployment_monthly.csv"
wages_path = RAW_DIR / "wages_monthly.xls"
housing_path = RAW_DIR / "house_pricing_monthly.xlsx"

inflation_raw = pd.read_csv(inflation_path)
unemployment_raw = pd.read_csv(unemployment_path)
wages_raw = pd.read_excel(wages_path)
housing_raw = pd.read_excel(housing_path)

inflation_raw = clean_column_names(inflation_raw)
unemployment_raw = clean_column_names(unemployment_raw)
wages_raw = clean_column_names(wages_raw)
housing_raw = clean_column_names(housing_raw)

print("National datasets loaded.")
print("Inflation columns:", inflation_raw.columns.tolist())
print("Unemployment columns:", unemployment_raw.columns.tolist())
print("Wages columns:", wages_raw.columns.tolist())
print("Housing columns:", housing_raw.columns.tolist())

# =========================================================
# 5. CLEAN NATIONAL DATASETS
# =========================================================

print("\nCleaning national datasets...")

# Inflation
infl_date = first_existing_column(inflation_raw, ["date", "month", "time", "period"])
infl_val = detect_value_column(inflation_raw, exclude=[infl_date] if infl_date else [])
inflation = basic_monthly_finalize(inflation_raw, infl_date, infl_val, "inflation")

# Unemployment
unemp_date = first_existing_column(unemployment_raw, ["date", "month", "time", "period"])
unemp_val = detect_value_column(unemployment_raw, exclude=[unemp_date] if unemp_date else [])
unemployment = basic_monthly_finalize(unemployment_raw, unemp_date, unemp_val, "unemployment")

# Wages
wages_date = first_existing_column(wages_raw, ["date", "month", "time", "period"])
wages_val = detect_value_column(wages_raw, exclude=[wages_date] if wages_date else [])
wages = basic_monthly_finalize(wages_raw, wages_date, wages_val, "wages")

# Housing
housing_date = first_existing_column(housing_raw, ["date", "month", "time", "period"])
housing_val = detect_value_column(housing_raw, exclude=[housing_date] if housing_date else [])
housing = basic_monthly_finalize(housing_raw, housing_date, housing_val, "housing")

print("National datasets cleaned.")

# =========================================================
# 6. BUILD NATIONAL MACRO DATASET
# =========================================================

print("\nBuilding national macro dataset...")

uk_macro = (
    unemployment
    .merge(inflation, on="date", how="outer")
    .merge(wages, on="date", how="outer")
    .merge(housing, on="date", how="outer")
    .sort_values("date")
    .reset_index(drop=True)
)

uk_macro = uk_macro[(uk_macro["date"] >= "2011-01-01") & (uk_macro["date"] <= "2024-12-31")]
uk_macro = uk_macro.drop_duplicates(subset=["date"]).reset_index(drop=True)

uk_macro.to_csv(NATIONAL_OUTPUT, index=False)

print("National dataset saved to:", NATIONAL_OUTPUT)
print(uk_macro.head())
print(uk_macro.info())

# =========================================================
# 7. LOAD REGIONAL DATASETS
# =========================================================

print("\nLoading regional datasets...")

regional_unemp_path = RAW_DIR / "regionalunemploymentbyage.xlsx"
regional_wages_path = RAW_DIR / "wages_regional.xls"
regional_housing_path = RAW_DIR / "house_pricing_monthly.xlsx"

regional_unemp_book = pd.ExcelFile(regional_unemp_path)
regional_wages_raw = pd.read_excel(regional_wages_path)
regional_housing_raw = pd.read_excel(regional_housing_path)

regional_wages_raw = clean_column_names(regional_wages_raw)
regional_housing_raw = clean_column_names(regional_housing_raw)

print("Regional unemployment sheets:", regional_unemp_book.sheet_names)
print("Regional wages columns:", regional_wages_raw.columns.tolist())
print("Regional housing columns:", regional_housing_raw.columns.tolist())

# =========================================================
# 8. EXTRACT REGIONAL UNEMPLOYMENT
# =========================================================

print("\nExtracting regional unemployment from persons sheets ending with _p ...")

regional_unemp_frames = []

for sheet in regional_unemp_book.sheet_names:
    if not sheet.lower().endswith("_p"):
        continue

    temp = pd.read_excel(regional_unemp_path, sheet_name=sheet)
    temp = clean_column_names(temp)

    date_col = first_existing_column(temp, ["date", "month", "time", "period"])
    region_col = first_existing_column(temp, ["region", "area", "name"])
    value_col = detect_value_column(temp, exclude=[c for c in [date_col, region_col] if c])

    # Fallback if region is not a column
    if region_col is None:
        inferred_region = sheet[:-2]
        temp["region"] = inferred_region
        region_col = "region"

    if date_col is None or value_col is None:
        print(f"Skipped sheet due to missing structure: {sheet}")
        continue

    temp = temp[[date_col, region_col, value_col]].copy()
    temp[date_col] = parse_date_column(temp[date_col])
    temp = temp.dropna(subset=[date_col])
    temp["date"] = month_start(temp[date_col])
    temp["region"] = temp[region_col].apply(standardize_region_name)
    temp["unemployment"] = pd.to_numeric(temp[value_col], errors="coerce")
    temp = temp[["date", "region", "unemployment"]]
    temp = temp.dropna(subset=["date", "region"])
    temp = temp.groupby(["date", "region"], as_index=False)["unemployment"].mean()

    regional_unemp_frames.append(temp)

if regional_unemp_frames:
    regional_unemployment = pd.concat(regional_unemp_frames, ignore_index=True)
    regional_unemployment = regional_unemployment.drop_duplicates(subset=["date", "region"]).reset_index(drop=True)
else:
    regional_unemployment = pd.DataFrame(columns=["date", "region", "unemployment"])

print("Regional unemployment shape:", regional_unemployment.shape)
print(regional_unemployment.head())

# =========================================================
# 9. CLEAN REGIONAL WAGES
# =========================================================

print("\nCleaning regional wages...")

# Try to identify long format first
reg_w_date = first_existing_column(regional_wages_raw, ["date", "month", "time", "period"])
reg_w_region = first_existing_column(regional_wages_raw, ["region", "area", "name"])
reg_w_value = detect_value_column(regional_wages_raw, exclude=[c for c in [reg_w_date, reg_w_region] if c])

if reg_w_date and reg_w_region and reg_w_value:
    regional_wages = regional_wages_raw[[reg_w_date, reg_w_region, reg_w_value]].copy()
    regional_wages["date"] = month_start(parse_date_column(regional_wages[reg_w_date]))
    regional_wages["region"] = regional_wages[reg_w_region].apply(standardize_region_name)
    regional_wages["wages"] = pd.to_numeric(regional_wages[reg_w_value], errors="coerce")
    regional_wages = regional_wages[["date", "region", "wages"]]
    regional_wages = regional_wages.groupby(["date", "region"], as_index=False)["wages"].mean()
else:
    # Wide format fallback
    temp = regional_wages_raw.copy()
    possible_date = first_existing_column(temp, ["date", "month", "time", "period"])
    if possible_date is None:
        raise ValueError("Regional wages date column could not be found.")

    temp[possible_date] = month_start(parse_date_column(temp[possible_date]))
    value_cols = [c for c in temp.columns if c != possible_date]
    regional_wages = temp.melt(id_vars=[possible_date], value_vars=value_cols, var_name="region", value_name="wages")
    regional_wages = regional_wages.rename(columns={possible_date: "date"})
    regional_wages["region"] = regional_wages["region"].apply(standardize_region_name)
    regional_wages["wages"] = pd.to_numeric(regional_wages["wages"], errors="coerce")
    regional_wages = regional_wages.groupby(["date", "region"], as_index=False)["wages"].mean()

print("Regional wages shape:", regional_wages.shape)
print(regional_wages.head())

# =========================================================
# 10. CLEAN REGIONAL HOUSING
# =========================================================

print("\nCleaning regional housing...")

reg_h_date = first_existing_column(regional_housing_raw, ["date", "month", "time", "period"])
reg_h_region = first_existing_column(regional_housing_raw, ["region", "area", "name"])
reg_h_value = detect_value_column(regional_housing_raw, exclude=[c for c in [reg_h_date, reg_h_region] if c])

if reg_h_date and reg_h_region and reg_h_value:
    regional_housing = regional_housing_raw[[reg_h_date, reg_h_region, reg_h_value]].copy()
    regional_housing["date"] = month_start(parse_date_column(regional_housing[reg_h_date]))
    regional_housing["region"] = regional_housing[reg_h_region].apply(standardize_region_name)
    regional_housing["housing"] = pd.to_numeric(regional_housing[reg_h_value], errors="coerce")
    regional_housing = regional_housing[["date", "region", "housing"]]
    regional_housing = regional_housing.groupby(["date", "region"], as_index=False)["housing"].mean()
else:
    temp = regional_housing_raw.copy()
    if reg_h_date is None:
        raise ValueError("Regional housing date column could not be found.")

    temp[reg_h_date] = month_start(parse_date_column(temp[reg_h_date]))
    value_cols = [c for c in temp.columns if c != reg_h_date]
    regional_housing = temp.melt(id_vars=[reg_h_date], value_vars=value_cols, var_name="region", value_name="housing")
    regional_housing = regional_housing.rename(columns={reg_h_date: "date"})
    regional_housing["region"] = regional_housing["region"].apply(standardize_region_name)
    regional_housing["housing"] = pd.to_numeric(regional_housing["housing"], errors="coerce")
    regional_housing = regional_housing.groupby(["date", "region"], as_index=False)["housing"].mean()

print("Regional housing shape:", regional_housing.shape)
print(regional_housing.head())

# =========================================================
# 11. BUILD FINAL REGIONAL DATASET
# =========================================================

print("\nBuilding final regional dataset...")

uk_regional = (
    regional_unemployment
    .merge(regional_wages, on=["date", "region"], how="outer")
    .merge(regional_housing, on=["date", "region"], how="outer")
    .sort_values(["date", "region"])
    .reset_index(drop=True)
)

uk_regional = uk_regional[(uk_regional["date"] >= "2011-01-01") & (uk_regional["date"] <= "2024-12-31")]
uk_regional = uk_regional.drop_duplicates(subset=["date", "region"]).reset_index(drop=True)

uk_regional.to_csv(REGIONAL_OUTPUT, index=False)

print("Regional dataset saved to:", REGIONAL_OUTPUT)
print(uk_regional.head())
print(uk_regional.info())

# =========================================================
# 12. DATA QUALITY CHECKS
# =========================================================

print("\nRunning data quality checks...")

print("\nMissing values in national dataset:")
print(uk_macro.isna().sum())

print("\nMissing values in regional dataset:")
print(uk_regional.isna().sum())

print("\nNational date range:")
print(uk_macro["date"].min(), "to", uk_macro["date"].max())

print("\nRegional date range:")
print(uk_regional["date"].min(), "to", uk_regional["date"].max())

print("\nRegions in final dataset:")
print(sorted(uk_regional["region"].dropna().unique().tolist()))

# =========================================================
# 13. EXPLORATORY DATA ANALYSIS
# =========================================================

print("\nCreating exploratory analysis plots...")

# National trends
plt.figure(figsize=(12, 5))
plt.plot(uk_macro["date"], uk_macro["unemployment"])
plt.title("UK Unemployment Over Time")
plt.xlabel("Date")
plt.ylabel("Unemployment")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

plt.figure(figsize=(12, 5))
plt.plot(uk_macro["date"], uk_macro["inflation"])
plt.title("UK Inflation Over Time")
plt.xlabel("Date")
plt.ylabel("Inflation")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

plt.figure(figsize=(12, 5))
plt.plot(uk_macro["date"], uk_macro["wages"])
plt.title("UK Wages Over Time")
plt.xlabel("Date")
plt.ylabel("Wages")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

plt.figure(figsize=(12, 5))
plt.plot(uk_macro["date"], uk_macro["housing"])
plt.title("UK Housing Prices Over Time")
plt.xlabel("Date")
plt.ylabel("Housing")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# Correlation matrix
corr = uk_macro[["unemployment", "inflation", "wages", "housing"]].corr()
print("\nCorrelation matrix:")
print(corr)

# =========================================================
# 14. REGIONAL COMPARISON OUTPUTS
# =========================================================

print("\nBuilding regional comparison tables...")

latest_date = uk_regional["date"].max()
latest_regional = uk_regional[uk_regional["date"] == latest_date].copy()

print("\nLatest regional snapshot:")
print(latest_regional.sort_values("housing", ascending=False).head(15))

# Average by region across full period
regional_summary = (
    uk_regional.groupby("region", as_index=False)[["unemployment", "wages", "housing"]]
    .mean()
    .sort_values("wages", ascending=False)
)

print("\nRegional average summary:")
print(regional_summary)

# Heatmap ready pivot example
housing_heatmap = uk_regional.pivot_table(index="region", columns="date", values="housing")
print("\nHousing heatmap matrix shape:", housing_heatmap.shape)

# Optional interactive chart
if px is not None:
    fig = px.line(
        uk_regional,
        x="date",
        y="housing",
        color="region",
        title="Regional Housing Trends"
    )
    fig.show()

# =========================================================
# 15. OPTIONAL FORECASTING SECTION
# =========================================================

# You can activate this section later if forecasting is required.
# Example framework only.

"""
from statsmodels.tsa.statespace.sarimax import SARIMAX
from sklearn.metrics import mean_absolute_error, mean_squared_error

forecast_df = uk_macro[["date", "unemployment"]].dropna().copy()
forecast_df = forecast_df.set_index("date").asfreq("MS")

train = forecast_df.iloc[:-12]
test = forecast_df.iloc[-12:]

model = SARIMAX(train["unemployment"], order=(1,1,1), seasonal_order=(1,1,1,12))
result = model.fit(disp=False)

pred = result.forecast(steps=len(test))

mae = mean_absolute_error(test["unemployment"], pred)
rmse = mean_squared_error(test["unemployment"], pred, squared=False)

print("MAE:", mae)
print("RMSE:", rmse)

plt.figure(figsize=(12, 5))
plt.plot(train.index, train["unemployment"], label="Train")
plt.plot(test.index, test["unemployment"], label="Test")
plt.plot(test.index, pred, label="Forecast")
plt.legend()
plt.title("Unemployment Forecast")
plt.tight_layout()
plt.show()
"""

# =========================================================
# 16. EXPORT SUMMARY TABLES
# =========================================================

regional_summary.to_csv(PROCESSED_DIR / "regional_summary.csv", index=False)
latest_regional.to_csv(PROCESSED_DIR / "regional_latest_snapshot.csv", index=False)

print("\nAdditional summary files saved.")
print("Done.")
