import io
import pandas as pd, matplotlib.pyplot as plt, streamlit as st
import core

st.set_page_config("Data Analysis Platform", layout="wide")
up = st.sidebar.file_uploader("Upload CSV / Excel", ["csv", "xlsx", "xls"])
page = st.sidebar.radio("Section", ["Dashboard", "Data Explorer", "Data Cleaning", "EDA",
                                    "Visualization", "Preprocessing", "Export"])
if not up:
    st.info("Upload a dataset to start."); st.stop()
try:
    sheet = st.sidebar.selectbox("Sheet", pd.ExcelFile(up).sheet_names) if not up.name.lower().endswith(".csv") else 0
    up.seek(0)
    if st.session_state.get("key") != (up.file_id, sheet):
        st.session_state.df = core.load(up, up.name, sheet)
        st.session_state.original = st.session_state.df.copy()
        st.session_state.key = (up.file_id, sheet)
    df = st.session_state.df
    if df.empty: st.warning("This sheet is empty."); st.stop()
    num = df.select_dtypes("number").columns.tolist()
    cat = [c for c in df if c not in num]

    def save(new):
        st.session_state.df = new; st.rerun()

    st.title(page)
    if page == "Dashboard":
        a, b, c, d = st.columns(4)
        a.metric("Rows", len(df)); b.metric("Columns", df.shape[1])
        c.metric("Missing cells", int(df.isna().sum().sum())); d.metric("Duplicates", int(df.duplicated().sum()))
        st.subheader("Data quality report"); st.dataframe(core.quality(df))
        st.write("Numerical:", num); st.write("Categorical:", cat)
    elif page == "Data Explorer":
        col = st.selectbox("Filter column", df.columns)
        if col in num and df[col].notna().any() and df[col].min() < df[col].max():
            lo, hi = float(df[col].min()), float(df[col].max())
            r = st.slider("Range", lo, hi, (lo, hi)); view = df[df[col].between(*r)]
        else:
            pick = st.multiselect("Values", df[col].dropna().unique())
            view = df[df[col].isin(pick)] if pick else df
        st.write("First rows"); st.dataframe(view.head(10)); st.write("Last rows"); st.dataframe(view.tail(10))
        st.write("Statistics"); st.dataframe(view.describe(include="all").astype(str))
    elif page == "Data Cleaning":
        st.dataframe(core.quality(df))
        if st.button("Fix text + unknown markers + auto types"): save(core.normalize(df))
        if st.button(f"Remove {df.duplicated().sum()} duplicate rows"): save(df.drop_duplicates())
        cols = st.multiselect("Columns with missing values", df.columns[df.isna().any()])
        how = st.selectbox("Strategy", ["Median", "Mean", "Mode", "Unknown", "Drop rows"])
        if st.button("Apply strategy") and cols: save(core.fill(df, cols, how))
        col = st.selectbox("Convert column", df.columns); to = st.selectbox("To", ["number", "text", "datetime"])
        if st.button("Convert"): save(df.assign(**{col: core.convert(df[col], to)}))
        if num:
            col = st.selectbox("IQR outliers in", num); mask = core.outliers(df[col])
            st.write(f"{mask.sum()} outliers"); st.dataframe(df[mask].head(100))
            if st.button("Remove outliers"): save(df[~mask])
        if st.button("Reset to original"): save(st.session_state.original.copy())
    elif page == "EDA":
        if num:
            stats = df[num].agg(["mean", "median", "std", "min", "max"]).T
            stats["mode"] = df[num].mode().reindex([0]).iloc[0]
            st.dataframe(stats)
            st.subheader("Correlation"); st.dataframe(df[num].corr())
        col = st.selectbox("Frequency of", df.columns)
        st.dataframe(df[col].value_counts().head(50))
        if col in cat and st.checkbox("Split multi-select values by ;"):
            st.dataframe(df[col].dropna().astype(str).str.split(";").explode().value_counts())
        g = st.selectbox("Group by", df.columns)
        if num:
            v = st.selectbox("Value", num); f = st.multiselect("Aggregations", ["count", "mean", "median", "sum", "min", "max"], ["count", "mean"])
            if f and g != v: st.dataframe(df.groupby(g)[v].agg(f))
        a = st.selectbox("Relationship: column A", df.columns); b = st.selectbox("column B", df.columns, index=min(1, df.shape[1]-1))
        if a != b:
            if a in num and b in num: st.write("Correlation:", df[a].corr(df[b]))
            elif a in num or b in num:
                c_, n_ = (b, a) if a in num else (a, b)
                st.dataframe(df.groupby(c_)[n_].agg(["count", "mean", "median"]))
            else: st.dataframe(pd.crosstab(df[a], df[b]).iloc[:30, :30])
    elif page == "Visualization":
        kind = st.selectbox("Chart", ["Histogram", "Bar", "Pie", "Box", "Scatter", "Line", "Correlation Heatmap"])
        needs_num = kind in ("Histogram", "Box", "Scatter", "Line")
        if (needs_num or kind == "Correlation Heatmap") and not num: st.warning("No numeric columns."); st.stop()
        fig, ax = plt.subplots(figsize=(9, 5))
        if kind == "Correlation Heatmap":
            c = df[num].corr(); im = ax.imshow(c, vmin=-1, vmax=1, cmap="coolwarm"); fig.colorbar(im)
            ax.set_xticks(range(len(c)), c.columns, rotation=90); ax.set_yticks(range(len(c)), c.columns)
        else:
            x = st.selectbox("Column (Y for numeric charts)", num if needs_num else df.columns)
            if kind == "Histogram": ax.hist(df[x].dropna(), bins=st.slider("Bins", 5, 100, 30))
            elif kind == "Box": ax.boxplot(df[x].dropna())
            elif kind == "Scatter": ax.scatter(df[st.selectbox("X", num)], df[x], s=5); ax.set_ylabel(x)
            elif kind == "Line":
                xx = st.selectbox("X", df.columns); df.groupby(xx)[x].mean().plot(ax=ax)
            else:
                s = df[x].dropna().astype(str)
                if st.checkbox("Split by ;"): s = s.str.split(";").explode()
                s.value_counts().head(10 if kind == "Bar" else 6).plot(kind=kind.lower(), ax=ax)
        ax.set_title(kind); fig.tight_layout(); st.pyplot(fig)
        png = io.BytesIO(); fig.savefig(png, format="png", dpi=150); plt.close(fig)
        st.download_button("Download chart", png.getvalue(), "chart.png")
    elif page == "Preprocessing":
        label = st.multiselect("Label Encoding", cat)
        onehot = st.multiselect("One-Hot Encoding (max 50 unique)", [c for c in cat if c not in label and df[c].nunique() <= 50])
        std = st.multiselect("StandardScaler", num)
        mm = st.multiselect("MinMaxScaler", [c for c in num if c not in std])
        st.caption("Missing data: use the Data Cleaning section.")
        if st.button("Apply"): save(core.preprocess(df, label, onehot, std, mm))
        st.dataframe(df.head(50))
    else:
        st.download_button("Cleaned CSV", df.to_csv(index=False).encode("utf-8-sig"), "cleaned.csv")
        if st.button("Prepare Excel"): st.download_button("Download Excel", core.excel_bytes(df), "cleaned.xlsx")
        if st.button("Prepare PDF report"): st.download_button("Download PDF", core.pdf_report(df), "report.pdf")
except Exception as e:
    st.error(f"Could not complete this operation: {e}")
