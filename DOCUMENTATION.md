# Project Documentation

## 1. Objective
A web application that analyzes uploaded datasets without source code changes.

## 2. Architecture
`app.py` (Streamlit UI) calls `core.py` (Pandas, NumPy, scikit-learn). The current dataset is kept in the Streamlit session; the original copy allows reset. The notebook writes both files, so edit them there or directly, but keep them in sync.

## 3. Using the app
Upload a CSV or Excel file (choose the sheet), then use the sections:

| Section | What you do |
|---|---|
| Dashboard | Size, missing cells, duplicates, column types |
| Data Explorer | Filter, first/last rows, statistics |
| Data Cleaning | Fix text and types, handle missing values (mean, median, mode, Unknown, drop), duplicates, IQR outliers, reset |
| EDA | Statistics, correlation, frequencies, group-by, relationships |
| Visualization | Pick chart and columns, download PNG |
| Preprocessing | Label, One-Hot, Standard and MinMax scaling |
| Export | CSV, Excel, PDF report (quality and statistics) |

## 4. Survey cleaning rules (notebook)
- Trim text, unify case, treat Unknown / N/A / Not Specified as missing.
- Valid ranges: WorkExp 0–60, YearsCode 0–70, JobSat 0–10, yearly pay 1 to 100,000,000; Age must be a survey category.
- Remove exact duplicates and IDs ending in `_DUP`: 10,080 → 10,002 rows.
- Keep statistical outliers; report the median for pay.

## 5. Testing
Every section was opened without errors on the raw survey, a normalized copy and a small unrelated dataset. These tests did not click every button or upload through a browser, so do a manual pass before the demo.

## 6. Limitations
- Data is held in memory, so very large files may be slow.
- The PDF report contains tables only; charts are downloaded separately.
- Automatic text normalization merges values that differ only by case.
- Survey results show associations, not causes.
