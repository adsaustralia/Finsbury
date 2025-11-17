import numpy as np
import pandas as pd
import streamlit as st


# ---------- Helpers ----------

def parse_area_m2(dimensions: str):
    """Convert '841mm x 1189mm' → m²"""
    if pd.isna(dimensions):
        return np.nan

    s = str(dimensions).lower().replace(" ", "").replace("mm", "").replace("×", "x")
    parts = s.split("x")
    if len(parts) != 2:
        return np.nan

    try:
        w = float(parts[0])
        h = float(parts[1])
    except:
        return np.nan

    return (w * h) / 1_000_000.0


def extract_stock_name(spec: str):
    if pd.isna(spec):
        return ""
    return str(spec).split(",")[0].strip()


def detect_sides(spec: str):
    """
    Detect single/double sided
    Default to Single Sided unless clearly told otherwise
    """
    if pd.isna(spec) or str(spec).strip() == "":
        return "Single Sided"

    s = str(spec).lower()
    if "double" in s:
        return "Double Sided"
    return "Single Sided"


# ---------- Streamlit App ----------

st.set_page_config(page_title="BP Tender SQM Calculator", layout="wide")
st.title("BP Tender – Square Metre Price Calculator")

uploaded_file = st.file_uploader("Upload the tender Excel file", type=["xlsx", "xls"])

if not uploaded_file:
    st.info("Upload the Excel file to continue.")
    st.stop()

df = pd.read_excel(uploaded_file)

required = ["Dimensions", "Print/Stock Specifications", "Total Annual Volume"]
missing = [c for c in required if c not in df.columns]
if missing:
    st.error(f"Missing required columns: {missing}")
    st.stop()

# Processing
data = df.copy()
data["Area m² (each)"] = data["Dimensions"].apply(parse_area_m2)
data["Stock Name"] = data["Print/Stock Specifications"].apply(extract_stock_name)
data["Sided"] = data["Print/Stock Specifications"].apply(detect_sides)
data["Is Double Sided"] = data["Sided"] == "Double Sided"
data["Quantity"] = data["Total Annual Volume"]
data["Total Area m²"] = data["Area m² (each)"] * data["Quantity"]

st.subheader("Preview – Extracted Tender Data")
st.dataframe(data, use_container_width=True)

# ----- Sidebar Pricing -----
st.sidebar.header("Pricing Settings")

double_loading_pct = st.sidebar.number_input(
    "Double-sided loading (%)", min_value=0.0, value=25.0, step=1.0
)

unique_stocks = sorted(x for x in data["Stock Name"].unique() if str(x).strip())
price_dict = {}

st.sidebar.subheader("Price per m² for each stock")
for stock in unique_stocks:
    price_dict[stock] = st.sidebar.number_input(
        stock, min_value=0.0, value=0.0, step=0.1
    )

data["Price per m²"] = data["Stock Name"].map(price_dict).fillna(0)
multiplier = 1 + double_loading_pct / 100
data["Sided Multiplier"] = np.where(data["Is Double Sided"], multiplier, 1.0)

data["Line Value (ex GST)"] = (
    data["Total Area m²"] * data["Price per m²"] * data["Sided Multiplier"]
)

st.subheader("Preview – Calculated Pricing")
st.dataframe(data, use_container_width=True)

# ---- Final Excel Preview ----
st.subheader("Preview – Final Excel Output (Before Download)")
preview_df = data.copy()
st.dataframe(preview_df, use_container_width=True)

# ---- Excel Download ----
output_filename = "bp_tender_priced.xlsx"

with pd.ExcelWriter(output_filename, engine="xlsxwriter") as writer:
    preview_df.to_excel(writer, index=False, sheet_name="Priced Tender")

with open(output_filename, "rb") as f:
    st.download_button(
        "Download Final Priced Excel",
        data=f,
        file_name=output_filename,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
