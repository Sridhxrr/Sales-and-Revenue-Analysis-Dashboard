from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st


REQUIRED_COLUMNS = [
    "Order ID",
    "Order Date",
    "Product Name",
    "Category",
    "Customer Name",
    "Region",
    "Sales Amount",
    "Quantity Sold",
    "Profit",
    "Discount",
]


def _coerce_types(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Order Date
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    if df["Order Date"].isna().any():
        # Drop rows with invalid dates
        df = df.dropna(subset=["Order Date"])

    # Numeric columns
    for col in ["Sales Amount", "Quantity Sold", "Profit", "Discount"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["Sales Amount", "Quantity Sold", "Profit", "Discount"])

    return df


def validate_columns(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return df[REQUIRED_COLUMNS].copy()


@st.cache_data(show_spinner=False)
def load_default_dataset() -> pd.DataFrame:
    path = Path(__file__).resolve().parents[1] / "data" / "sample_sales.csv"
    if not path.exists():
        raise FileNotFoundError(
            "Default dataset not found. Run generate_dataset.py to create data/sample_sales.csv"
        )
    df = pd.read_csv(path)
    df = validate_columns(df)
    return _coerce_types(df)


def load_uploaded_dataset(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()
    raw = uploaded_file.getvalue()

    if name.endswith(".csv"):
        df = pd.read_csv(BytesIO(raw))
    elif name.endswith(".xlsx") or name.endswith(".xls"):
        df = pd.read_excel(BytesIO(raw))
    else:
        raise ValueError("Unsupported file type. Upload CSV or Excel.")

    df = validate_columns(df)
    return _coerce_types(df)

