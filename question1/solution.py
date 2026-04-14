import os
import pandas as pd
import matplotlib.pyplot as plt


def ensure_output_dir():
    output_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(output_dir, exist_ok=True)
    return output_dir


def load_data():
    current_dir = os.path.dirname(__file__)
    possible_paths = [
        os.path.join(current_dir, "..", "bmw_global_sales_2018_2025.csv"),
        os.path.join(current_dir, "..", "data", "bmw_global_sales_2018_2025.csv"),
        os.path.join(current_dir, "bmw_global_sales_2018_2025.csv"),
    ]

    for path in possible_paths:
        if os.path.exists(path):
            return pd.read_csv(path)

    raise FileNotFoundError("Dataset not found.")


def weighted_bev(group):
    return (group["BEV_Share"] * group["Units_Sold"]).sum() / group["Units_Sold"].sum()


def prepare_annual_region_data(df):
    annual = (
        df.groupby(["Year", "Region"])
        .apply(lambda g: pd.Series({
            "BEV_Share": weighted_bev(g),
            "Units_Sold": g["Units_Sold"].sum(),
            "Revenue_EUR": g["Revenue_EUR"].sum()
        }))
        .reset_index()
        .sort_values(["Region", "Year"])
    )
    return annual


def calculate_correlation(df):
    results = []

    for region, group in df.groupby("Region"):
        group = group.sort_values(["Year", "Month"])

        corr_units = group["BEV_Share"].corr(group["Units_Sold"])
        corr_revenue = group["BEV_Share"].corr(group["Revenue_EUR"])

        results.append({
            "Region": region,
            "Corr_BEV_Units": corr_units,
            "Corr_BEV_Revenue": corr_revenue
        })

    return pd.DataFrame(results)


def calculate_growth(annual):
    rows = []

    for region, group in annual.groupby("Region"):
        group = group.sort_values("Year").reset_index(drop=True)

        bev_start = group.loc[0, "BEV_Share"]
        bev_end = group.loc[len(group)-1, "BEV_Share"]

        units_start = group.loc[0, "Units_Sold"]
        units_end = group.loc[len(group)-1, "Units_Sold"]

        revenue_start = group.loc[0, "Revenue_EUR"]
        revenue_end = group.loc[len(group)-1, "Revenue_EUR"]

        bev_change = (bev_end - bev_start) * 100

        units_growth = ((units_end / units_start) - 1) * 100 if units_start != 0 else None
        revenue_growth = ((revenue_end / revenue_start) - 1) * 100 if revenue_start != 0 else None

        rows.append({
            "Region": region,
            "BEV_Change_pp": bev_change,
            "Units_Growth_%": units_growth,
            "Revenue_Growth_%": revenue_growth
        })

    return pd.DataFrame(rows)


def plot_bev_trend(annual, output_dir):
    plt.figure(figsize=(10, 6))

    for region, group in annual.groupby("Region"):
        plt.plot(group["Year"], group["BEV_Share"] * 100, marker="o", label=region)

    plt.title("BEV Share Trend by Region (%)")
    plt.xlabel("Year")
    plt.ylabel("BEV Share (%)")
    plt.legend()
    plt.grid(True)

    path = os.path.join(output_dir, "bev_trend.png")
    plt.savefig(path)
    plt.close()


def plot_scatter(df, output_dir, y_col, filename):
    plt.figure(figsize=(10, 6))

    for region, group in df.groupby("Region"):
        plt.scatter(group["BEV_Share"], group[y_col], label=region, alpha=0.6)

    plt.title(f"BEV Share vs {y_col}")
    plt.xlabel("BEV Share")
    plt.ylabel(y_col)
    plt.legend()
    plt.grid(True)

    path = os.path.join(output_dir, filename)
    plt.savefig(path)
    plt.close()


def print_summary(growth, corr):
    merged = pd.merge(growth, corr, on="Region")

    print("\n=== Final Results ===")
    print(merged.round(3).to_string(index=False))

    strongest_region = merged.sort_values("BEV_Change_pp", ascending=False).iloc[0]

    print("\n=== Key Insights ===")
    print(f"Region with strongest electrification transition: {strongest_region['Region']}")
    print(f"BEV Share increase: {strongest_region['BEV_Change_pp']:.2f} percentage points")

    print("\nCorrelation interpretation:")
    print("- Positive correlation: BEV growth supports sales/revenue")
    print("- Negative correlation: potential transition cost or market shift")


def main():
    output_dir = ensure_output_dir()
    df = load_data()

    annual = prepare_annual_region_data(df)
    corr = calculate_correlation(df)
    growth = calculate_growth(annual)

    plot_bev_trend(annual, output_dir)
    plot_scatter(df, output_dir, "Units_Sold", "bev_vs_units.png")
    plot_scatter(df, output_dir, "Revenue_EUR", "bev_vs_revenue.png")

    print_summary(growth, corr)


if __name__ == "__main__":
    main()