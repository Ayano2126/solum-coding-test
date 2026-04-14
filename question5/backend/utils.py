import os
import math
import pandas as pd


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "data", "cms_dialysis.csv")


def parse_cms_date(value):
    """
    Parse CMS date fields such as:
    - 01Jan2021-31Dec2024  -> use the start date
    - 01Jan2021            -> parse directly
    - empty / invalid      -> NaT
    """
    if pd.isna(value):
        return pd.NaT

    text = str(value).strip()
    if not text:
        return pd.NaT

    # If it's a range, keep the start date
    if "-" in text:
        text = text.split("-")[0].strip()

    return pd.to_datetime(text, format="%d%b%Y", errors="coerce")


def safe_float(value, digits=2):
    if value is None:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    return round(float(value), digits)


def load_and_prepare_data():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Data file not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)
    df.columns = df.columns.str.strip()

    required_columns = [
        "Facility Name",
        "State",
        "ZIP Code",
        "Mortality Rate (Facility)",
    ]

    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(
            f"Missing required columns in cms_dialysis.csv: {', '.join(missing)}"
        )

    work = df.copy()

    # Choose a usable date column
    if "SMR Date" in work.columns:
        work["raw_date"] = work["SMR Date"]
    elif "Five Star Date" in work.columns:
        work["raw_date"] = work["Five Star Date"]
    else:
        raise ValueError(
            "Could not find a usable date column. Expected 'SMR Date' or 'Five Star Date'."
        )

    # Rename columns to standard internal names
    work = work.rename(
        columns={
            "Facility Name": "facility_name",
            "State": "state",
            "ZIP Code": "zip_code",
            "Mortality Rate (Facility)": "mortality_rate",
        }
    )

    # Parse dates
    work["raw_date"] = work["raw_date"].apply(parse_cms_date)
    work["year"] = work["raw_date"].dt.year
    work["month"] = work["raw_date"].dt.month

    # Parse mortality to numeric
    work["mortality_rate"] = pd.to_numeric(work["mortality_rate"], errors="coerce")

    # Clean zip
    work["zip_code"] = work["zip_code"].astype(str).str.extract(r"(\d+)")[0]
    work["zip_code"] = work["zip_code"].fillna("")

    # Clean text columns
    work["facility_name"] = work["facility_name"].astype(str).fillna("").str.strip()
    work["state"] = work["state"].astype(str).fillna("").str.strip().str.upper()

    # Remove invalid rows
    work = work.dropna(subset=["year", "month", "mortality_rate"])
    work = work[work["facility_name"] != ""]
    work = work[work["state"] != ""]

    # Keep types consistent
    work["year"] = work["year"].astype(int)
    work["month"] = work["month"].astype(int)

    return work


def apply_filters(df, args):
    filtered = df.copy()

    year = args.get("year")
    month = args.get("month")
    state = args.get("state")
    zip_code = args.get("zip")
    facility = args.get("facility")

    if year:
        try:
            filtered = filtered[filtered["year"] == int(year)]
        except ValueError:
            pass

    if month:
        try:
            filtered = filtered[filtered["month"] == int(month)]
        except ValueError:
            pass

    if state:
        filtered = filtered[filtered["state"].str.upper() == state.upper()]

    if zip_code:
        filtered = filtered[filtered["zip_code"].str.startswith(str(zip_code))]

    if facility:
        keyword = str(facility).strip().lower()
        filtered = filtered[
            filtered["facility_name"].str.lower().str.contains(keyword, na=False)
        ]

    return filtered


def build_summary(df):
    if df.empty:
        return {
            "total": 0,
            "avgMortality": None,
            "minMortality": None,
            "maxMortality": None,
            "top10Highest": [],
            "top10Lowest": [],
        }

    summary_df = (
        df.groupby(["facility_name", "state", "zip_code"], as_index=False)
        .agg({"mortality_rate": "mean"})
        .sort_values("mortality_rate", ascending=False)
    )

    top10_highest = summary_df.head(10).to_dict(orient="records")
    top10_lowest = (
        summary_df.sort_values("mortality_rate", ascending=True)
        .head(10)
        .to_dict(orient="records")
    )

    for row in top10_highest:
        row["mortality_rate"] = safe_float(row["mortality_rate"])

    for row in top10_lowest:
        row["mortality_rate"] = safe_float(row["mortality_rate"])

    return {
        "total": int(len(summary_df)),
        "avgMortality": safe_float(df["mortality_rate"].mean()),
        "minMortality": safe_float(df["mortality_rate"].min()),
        "maxMortality": safe_float(df["mortality_rate"].max()),
        "top10Highest": top10_highest,
        "top10Lowest": top10_lowest,
    }


def build_table(df, page=1, page_size=20):
    if df.empty:
        return {
            "data": [],
            "page": page,
            "pageSize": page_size,
            "total": 0,
        }

    table_df = (
        df.groupby(
            ["facility_name", "state", "zip_code", "year", "month"],
            as_index=False,
        )
        .agg({"mortality_rate": "mean"})
        .sort_values(
            ["year", "month", "state", "facility_name"],
            ascending=[False, False, True, True],
        )
    )

    total = len(table_df)
    start = (page - 1) * page_size
    end = start + page_size
    page_df = table_df.iloc[start:end].copy()

    page_df["mortality_rate"] = page_df["mortality_rate"].round(2)

    return {
        "data": page_df.to_dict(orient="records"),
        "page": page,
        "pageSize": page_size,
        "total": int(total),
    }


def build_analysis(df):
    if df.empty:
        return {
            "monthlyTrend": [],
            "byState": [],
            "byZip": [],
            "distribution": [],
            "ranking": [],
        }

    # Use yearly trend because current dataset uses range-style dates
    yearly = (
        df.groupby("year", as_index=False)
        .agg({"mortality_rate": "mean"})
        .sort_values("year")
    )

    monthly_trend = [
        {"label": str(row["year"]), "value": safe_float(row["mortality_rate"])}
        for _, row in yearly.iterrows()
    ]

    by_state_df = (
        df.groupby("state", as_index=False)
        .agg({"mortality_rate": "mean"})
        .sort_values("mortality_rate", ascending=False)
        .head(15)
    )

    by_state = [
        {"label": row["state"], "value": safe_float(row["mortality_rate"])}
        for _, row in by_state_df.iterrows()
    ]

    by_zip_df = (
        df.groupby("zip_code", as_index=False)
        .agg({"mortality_rate": "mean"})
        .sort_values("mortality_rate", ascending=False)
    )

    by_zip_df = by_zip_df[by_zip_df["zip_code"] != ""].head(15)

    by_zip = [
        {"label": row["zip_code"], "value": safe_float(row["mortality_rate"])}
        for _, row in by_zip_df.iterrows()
    ]

    bucket_df = df.copy()
    bucket_df["bucket"] = pd.cut(bucket_df["mortality_rate"], bins=8)

    dist = (
        bucket_df.groupby("bucket", observed=False)
        .size()
        .reset_index(name="count")
    )

    distribution = [
        {"label": str(row["bucket"]), "count": int(row["count"])}
        for _, row in dist.iterrows()
    ]

    ranking_df = (
        df.groupby(["facility_name", "state", "zip_code"], as_index=False)
        .agg({"mortality_rate": "mean"})
        .sort_values("mortality_rate", ascending=False)
        .head(20)
    )

    ranking_df["mortality_rate"] = ranking_df["mortality_rate"].round(2)

    return {
        "monthlyTrend": monthly_trend,
        "byState": by_state,
        "byZip": by_zip,
        "distribution": distribution,
        "ranking": ranking_df.to_dict(orient="records"),
    }