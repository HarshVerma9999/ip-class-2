"""
Streamlit Dashboard for Lulu UAE — Hierarchical Drilldown Heatmaps & Gender Split
Compatible with Streamlit Cloud (no Plotly dependencies)
"""

import streamlit as st
import pandas as pd
import altair as alt
from pathlib import Path

# Path to your data file
DATA_PATH = "lulu_uae_master_2000.csv"

# --- Load Data ---
@st.cache_data
def load_data(path=DATA_PATH):
    df = pd.read_csv(path)
    return df

df = load_data()

# --- Column mappings ---
# Adjust below if your column names differ
col_city = "city"
col_store = "store_format"
col_dept = "department"
col_brand = "brand"
col_gender = "gender"

# Numeric measure used for heatmap intensity
measure_col = "quantity" if "quantity" in df.columns else None

# --- Sidebar Filters ---
st.sidebar.title("🔍 Filter Options (Drilldown Order)")
city = st.sidebar.selectbox("Select City", sorted(df[col_city].dropna().unique()))
df_city = df[df[col_city] == city]

store = st.sidebar.selectbox("Select Store Format", sorted(df_city[col_store].dropna().unique()))
df_store = df_city[df_city[col_store] == store]

dept = st.sidebar.selectbox("Select Department", sorted(df_store[col_dept].dropna().unique()))
df_dept = df_store[df_store[col_dept] == dept]

brand = st.sidebar.selectbox("Select Brand", sorted(df_dept[col_brand].dropna().unique()))
df_brand = df_dept[df_dept[col_brand] == brand]

# --- Dashboard Header ---
st.title("📊 Lulu Hypermarket UAE Sales Dashboard")
st.markdown(f"### City → {city} → {store} → {dept} → {brand}")

# --- Heatmap 1: Store Format × Department ---
st.subheader("1️⃣ City-Level Heatmap (Store Format × Department)")

if measure_col:
    df_city_heat = df_city.groupby([col_store, col_dept])[measure_col].sum().reset_index()
else:
    df_city_heat = df_city.groupby([col_store, col_dept]).size().reset_index(name="count")
    measure_col = "count"

chart1 = (
    alt.Chart(df_city_heat)
    .mark_rect()
    .encode(
        x=alt.X(f"{col_dept}:O", title="Department"),
        y=alt.Y(f"{col_store}:O", title="Store Format"),
        color=alt.Color(f"{measure_col}:Q", title="Sales / Quantity", scale=alt.Scale(scheme="blues")),
        tooltip=[col_store, col_dept, measure_col],
    )
    .properties(height=400)
)

st.altair_chart(chart1, use_container_width=True)

# --- Heatmap 2: Department × Brand ---
st.subheader("2️⃣ Store-Level Heatmap (Department × Brand)")

if measure_col:
    df_store_heat = df_store.groupby([col_dept, col_brand])[measure_col].sum().reset_index()
else:
    df_store_heat = df_store.groupby([col_dept, col_brand]).size().reset_index(name="count")
    measure_col = "count"

chart2 = (
    alt.Chart(df_store_heat)
    .mark_rect()
    .encode(
        x=alt.X(f"{col_brand}:O", title="Brand"),
        y=alt.Y(f"{col_dept}:O", title="Department"),
        color=alt.Color(f"{measure_col}:Q", title="Sales / Quantity", scale=alt.Scale(scheme="greens")),
        tooltip=[col_dept, col_brand, measure_col],
    )
    .properties(height=400)
)

st.altair_chart(chart2, use_container_width=True)

# --- Bar Chart: Gender Split for Selected Brand ---
st.subheader("3️⃣ Gender Distribution — Selected Brand")

if measure_col:
    gender_split = df_brand.groupby(col_gender)[measure_col].sum().reset_index()
else:
    gender_split = df_brand.groupby(col_gender).size().reset_index(name="count")
    measure_col = "count"

chart3 = (
    alt.Chart(gender_split)
    .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8)
    .encode(
        x=alt.X(f"{col_gender}:O", title="Gender"),
        y=alt.Y(f"{measure_col}:Q", title="Total Quantity / Sales"),
        color=alt.Color(f"{col_gender}:N", legend=None),
        tooltip=[col_gender, measure_col],
    )
    .properties(height=400)
)

st.altair_chart(chart3, use_container_width=True)

# --- Notes Section ---
st.markdown("""
---
### Notes:
- Charts are powered by **Altair**, fully supported on Streamlit Cloud.
- Each heatmap updates automatically as you drill down.
- If you see empty visuals, ensure the selected combination exists in the data.
- You can easily change the measure column by editing the variable `measure_col` at the top.
""")
