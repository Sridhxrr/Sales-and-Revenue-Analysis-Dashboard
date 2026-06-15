import streamlit as st

from src.dashboard import render_dashboard
from src.data import load_default_dataset, load_uploaded_dataset


def main():
    st.set_page_config(
        page_title="Sales & Revenue Analysis Dashboard",
        page_icon="📈",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Theme (also used by dashboard)
    if "theme" not in st.session_state:
        st.session_state.theme = "light"

    st.sidebar.title("Settings")
    st.session_state.theme = st.sidebar.radio(
        "Theme",
        options=["light", "dark"],
        index=0 if st.session_state.theme == "light" else 1,
        horizontal=False,
    )

    st.sidebar.markdown("---")
    st.sidebar.caption("Upload CSV/Excel to override default dataset")

    uploaded = st.sidebar.file_uploader(
        "Upload dataset",
        type=["csv", "xlsx"],
        accept_multiple_files=False,
        help="Dataset must contain required columns.",
    )

    try:
        if uploaded is None:
            df = load_default_dataset()
        else:
            df = load_uploaded_dataset(uploaded)

        render_dashboard(df, theme=st.session_state.theme)

    except Exception as e:
        st.error(f"Failed to load data or render dashboard: {e}")
        st.stop()


if __name__ == "__main__":
    main()

