
import sys
from pathlib import Path

print("\n========== DASHBOARD DIAGNOSTICS ==========")
print("APP FILE:", Path(__file__).resolve())
print("PYTHON:", sys.executable)

import importlib.util

print("DUCKDB SPEC:", importlib.util.find_spec("duckdb"))

import duckdb

print("DUCKDB VERSION:", duckdb.__version__)
print("DUCKDB IMPORT SUCCESSFUL")
print("===========================================\n")

import pandas as pd
import plotly.express as px
import requests
import streamlit as st



# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DataInsight AI",
    page_icon="ðŸŒ",
    layout="wide"
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

GOLD_PATH = PROJECT_ROOT / "data" / "processed" / "gold_air_quality_clean"

PARQUET_PATH = (GOLD_PATH / "**" / "*.parquet").as_posix()

API_URL = "http://127.0.0.1:8000"


# --------------------------------------------------
# 2. LOAD GOLD DATA USING DUCKDB
# --------------------------------------------------

@st.cache_data
def load_data():

    if not GOLD_PATH.exists():
        raise FileNotFoundError(
            f"Gold data folder not found: {GOLD_PATH}"
        )

    with duckdb.connect(database=":memory:") as con:

        df = con.execute(
            """
            SELECT *
            FROM read_parquet(
                ?,
                hive_partitioning = true
            )
            """,
            [PARQUET_PATH]
        ).fetchdf()

    df["measurement_date"] = pd.to_datetime(
        df["measurement_date"]
    )

    return df


# --------------------------------------------------
# 3. DASHBOARD HEADER
# --------------------------------------------------

st.title("ðŸŒ DataInsight AI")

st.subheader("Air Quality Analytics Dashboard")

st.write(
    "Explore PM2.5 air quality measurements "
    "and ask natural-language questions using AI."
)


# --------------------------------------------------
# 4. CHECK BACKEND CONNECTION
# --------------------------------------------------

st.sidebar.header("Backend Status")

try:

    response = requests.get(
        f"{API_URL}/health",
        timeout=5
    )

    response.raise_for_status()

    st.sidebar.success("FastAPI Connected")

except requests.exceptions.RequestException:

    st.sidebar.error("FastAPI Not Connected")


# --------------------------------------------------
# 5. LOAD DATA
# --------------------------------------------------

try:

    df = load_data()

except Exception as error:

    st.error(f"Unable to load Gold data: {error}")

    st.stop()


# --------------------------------------------------
# 6. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

stations = sorted(
    df["location_name"].dropna().unique()
)

selected_stations = st.sidebar.multiselect(
    "Select Monitoring Stations",
    stations,
    default=stations
)

filtered_df = df[
    df["location_name"].isin(selected_stations)
].copy()

if filtered_df.empty:

    st.warning("Please select at least one monitoring station.")

    st.stop()


# --------------------------------------------------
# 7. CALCULATE KPIs
# --------------------------------------------------

total_stations = filtered_df["location_name"].nunique()

total_records = len(filtered_df)

total_measurements = int(
    filtered_df["measurement_count"].sum()
)

if total_measurements > 0:

    weighted_average = (
        filtered_df["avg_pm25"]
        * filtered_df["measurement_count"]
    ).sum() / total_measurements

else:

    weighted_average = 0

latest_date = filtered_df["measurement_date"].max()


# --------------------------------------------------
# 8. DISPLAY KPI CARDS
# --------------------------------------------------

st.divider()

st.header("ðŸ“Š Analytics Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Monitoring Stations",
    total_stations
)

col2.metric(
    "Daily Records",
    total_records
)

col3.metric(
    "Total Measurements",
    f"{total_measurements:,}"
)

col4.metric(
    "Weighted Average PM2.5",
    f"{weighted_average:.2f}"
)

st.caption(
    f"Latest available observation date: "
    f"{latest_date.strftime('%Y-%m-%d')}"
)


# --------------------------------------------------
# 9. DAILY PM2.5 TREND
# --------------------------------------------------

st.divider()

st.header("ðŸ“ˆ Daily PM2.5 Trend")

daily_data = filtered_df.assign(
    weighted_sum=(
        filtered_df["avg_pm25"]
        * filtered_df["measurement_count"]
    )
)

daily_df = (
    daily_data
    .groupby("measurement_date", as_index=False)
    .agg(
        weighted_sum=("weighted_sum", "sum"),
        measurement_count=("measurement_count", "sum")
    )
)

daily_df["avg_pm25"] = (
    daily_df["weighted_sum"]
    / daily_df["measurement_count"]
)

fig = px.line(
    daily_df,
    x="measurement_date",
    y="avg_pm25",
    markers=True,
    title="Daily Average PM2.5"
)

fig.update_layout(
    xaxis_title="Date",
    yaxis_title="Average PM2.5",
    hovermode="x unified"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# --------------------------------------------------
# 10. STATION COMPARISON
# --------------------------------------------------

st.divider()

st.header("ðŸ­ Monitoring Station Comparison")

station_data = filtered_df.assign(
    weighted_sum=(
        filtered_df["avg_pm25"]
        * filtered_df["measurement_count"]
    )
)

station_df = (
    station_data
    .groupby("location_name", as_index=False)
    .agg(
        weighted_sum=("weighted_sum", "sum"),
        measurement_count=("measurement_count", "sum")
    )
)

station_df["weighted_avg_pm25"] = (
    station_df["weighted_sum"]
    / station_df["measurement_count"]
)

station_df = station_df.sort_values(
    "weighted_avg_pm25",
    ascending=False
)

fig = px.bar(
    station_df,
    x="location_name",
    y="weighted_avg_pm25",
    title="Weighted Average PM2.5 by Station",
    text_auto=".2f"
)

fig.update_layout(
    xaxis_title="Monitoring Station",
    yaxis_title="Weighted Average PM2.5"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# --------------------------------------------------
# 11. VIEW GOLD DATA
# --------------------------------------------------

st.divider()

with st.expander("View Gold Analytics Data"):

    st.dataframe(
        filtered_df,
        use_container_width=True
    )


# --------------------------------------------------
# 12. AI QUESTION ANSWERING
# --------------------------------------------------

st.divider()

st.header("ðŸ¤– Ask DataInsight AI")

st.write(
    "Ask questions about the PM2.5 data "
    "using natural language."
)

question = st.text_input(
    "Enter your question",
    placeholder=(
        "Which monitoring station recorded "
        "the highest average PM2.5?"
    )
)

if st.button("Ask AI"):

    if not question.strip():

        st.warning("Please enter a question.")

    else:

        try:

            with st.spinner("AI is analyzing your question..."):

                response = requests.post(
                    f"{API_URL}/ask",
                    json={"q": question},
                    timeout=150
                )

                response.raise_for_status()

                result = response.json()

            st.subheader("ðŸ’¡ AI Answer")

            st.write(result["answer"])

            st.subheader("ðŸ“š Sources")

            st.json(result["sources"])

            st.metric(
                "Confidence Score",
                f'{result["confidence"]:.2f}'
            )

        except requests.exceptions.RequestException as error:

            st.error(
                f"Could not communicate with FastAPI: {error}"
            )

        except (KeyError, ValueError) as error:

            st.error(
                f"Unexpected API response: {error}"
            )


# --------------------------------------------------
# 13. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "DataInsight AI | PySpark | Delta Lake | "
    "DuckDB | FAISS | E5 Embeddings | "
    "FastAPI | Streamlit"
)
