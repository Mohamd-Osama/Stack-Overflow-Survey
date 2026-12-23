import io
import pandas as pd, numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler, MinMaxScaler

def load(file, name, sheet=0):
    return pd.read_csv(file) if name.lower().endswith(".csv") else pd.read_excel(file, sheet_name=sheet)

def normalize(df):
    """Trim text, unify case, unknown markers -> NaN, auto-detect numbers."""
    df = df.copy()
    for c in df.select_dtypes(exclude=["number","datetime","bool"]):
        s = df[c].map(lambda v: v.strip() if isinstance(v, str) else v)
        s = s.mask(s.astype(str).str.lower().isin(["", "unknown", "n/a", "not specified"]))
        t = s.dropna().astype(str)
        if len(t):
            m = t.groupby(t.str.lower()).agg(lambda x: x.value_counts().index[0])
            s = s.map(lambda v: m[str(v).lower()] if pd.notna(v) else v)
            n = pd.to_numeric(s, errors="coerce")
            if n.notna().sum() >= 0.95 * len(t): s = n
        df[c] = s
    return df

def outliers(s):
    q1, q3 = s.quantile([.25, .75]); i = q3 - q1
    return (s < q1 - 1.5*i) | (s > q3 + 1.5*i)

def fill(df, cols, how):
    df = df.copy()
    if how == "Drop rows": return df.dropna(subset=cols)
    for c in cols:
        num = pd.api.types.is_numeric_dtype(df[c])
        if how in ("Mean", "Median") and num: v = getattr(df[c], how.lower())()
        elif how == "Mode" and df[c].notna().any(): v = df[c].mode()[0]
        elif how == "Unknown" and not num: v = "Unknown"
        else: continue
        df[c] = df[c].fillna(v)
    return df

def convert(s, to):
    if to == "number": return pd.to_numeric(s, errors="coerce")
    if to == "datetime": return pd.to_datetime(s, errors="coerce")
    return s.astype("string")

def preprocess(df, label, onehot, std, mm):
    df = df.copy()
    for c in label: df[c] = LabelEncoder().fit_transform(df[c].astype(str))
    for c in std: df[c] = StandardScaler().fit_transform(df[[c]]).ravel()
    for c in mm: df[c] = MinMaxScaler().fit_transform(df[[c]]).ravel()
    return pd.get_dummies(df, columns=onehot, dtype=int) if onehot else df

def quality(df):
    return pd.DataFrame({"type": df.dtypes.astype(str), "missing_%": (df.isna().mean()*100).round(2),
                         "unique": df.nunique()})

def excel_bytes(df):
    b = io.BytesIO(); df.to_excel(b, index=False); return b.getvalue()

def pdf_report(df):
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    b = io.BytesIO()
    with PdfPages(b) as pdf:
        tables = [("Data quality", quality(df)), ("Statistics", df.describe().T.round(2))]
        for title, t in tables:
            for i in range(0, len(t), 25):
                part = t.iloc[i:i+25]
                fig, ax = plt.subplots(figsize=(11.7, 8.3)); ax.axis("off"); ax.set_title(f"{title} ({len(df)} rows)")
                ax.table(cellText=part.astype(str).values, rowLabels=[str(x)[:30] for x in part.index],
                         colLabels=part.columns, loc="center")
                pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)
    return b.getvalue()
