# Automated Data Analysis & Visualization Platform

Streamlit app that analyzes, cleans, visualizes and preprocesses any CSV/Excel dataset, plus a notebook analyzing the Stack Overflow Developer Survey 2026 sample.

## Features
- Dataset overview, data quality report, filtering
- Cleaning: text normalization, missing values, duplicates, type conversion, IQR outliers
- EDA: statistics, frequencies, group-by, correlation, column relationships
- Charts: histogram, bar, pie, box, scatter, line, correlation heatmap
- Preprocessing: Label / One-Hot encoding, StandardScaler, MinMaxScaler
- Export: CSV, Excel, PDF report, PNG charts

## Run
```bash
git clone <repository-url>
cd <repository-folder>
python -m venv venv
venv\Scripts\activate        # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Notebook: `jupyter notebook StackOverflow_2026_Analysis.ipynb`

## Structure
| File | Purpose |
|---|---|
| app.py | User interface |
| core.py | Data logic |
| StackOverflow_2026_Analysis.ipynb | Analysis and answers to the 22 questions |
| survey.xlsx | Dataset |
| DOCUMENTATION.md | Project documentation |

## Team
- [Names]
