# Sales & Revenue Analysis Dashboard (Streamlit)

A professional Streamlit dashboard for sales & revenue analysis with interactive filters, KPI cards, multiple Plotly charts, automated insights, CSV export, and light/dark theme.

## Folder Structure
```
sales_revenue_dashboard/
  app.py
  requirements.txt
  generate_dataset.py
  README.md
  TODO.md
  data/
    sample_sales.csv
  src/
    data.py
    dashboard.py
```

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Generate Sample Dataset (>= 1000 rows)
```bash
python generate_dataset.py --out data/sample_sales.csv --rows 1500
```

## Run Locally
```bash
streamlit run app.py
```

## Streamlit Cloud Deployment
1. Push this repo to GitHub.
2. In Streamlit Community Cloud, create a new app and connect the repo.
3. Set the entrypoint to `app.py`.
4. Ensure `data/sample_sales.csv` exists in the repo.

### Optional: Streamlit config
A `.streamlit/config.toml` file can be added if needed.

