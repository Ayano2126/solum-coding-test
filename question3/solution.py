import os
import pandas as pd
import matplotlib.pyplot as plt


def ensure_output_dir():
    output_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(output_dir, exist_ok=True)
    return output_dir


def load_data():
    base = os.path.dirname(__file__)
    paths = [
        os.path.join(base, "..", "bmw_global_sales_2018_2025.csv"),
        os.path.join(base, "..", "data", "bmw_global_sales_2018_2025.csv"),
    ]

    for p in paths:
        if os.path.exists(p):
            return pd.read_csv(p)

    raise FileNotFoundError("Could not find bmw_global_sales_2018_2025.csv")


def prepare_monthly_patterns(df: pd.DataFrame):
    overall = (
        df.groupby("Month", as_index=False)
        .agg({
            "Units_Sold": "mean",
            "Revenue_EUR": "mean"
        })
        .sort_values("Month")
    )

    by_region = (
        df.groupby(["Region", "Month"], as_index=False)
        .agg({
            "Units_Sold": "mean",
            "Revenue_EUR": "mean",
            "GDP_Growth": "mean",
            "Fuel_Price_Index": "mean"
        })
        .sort_values(["Region", "Month"])
    )

    return overall, by_region


def calculate_region_correlations(by_region: pd.DataFrame):
    rows = []

    for region, group in by_region.groupby("Region"):
        corr_gdp_units = group["GDP_Growth"].corr(group["Units_Sold"])
        corr_gdp_revenue = group["GDP_Growth"].corr(group["Revenue_EUR"])
        corr_fuel_units = group["Fuel_Price_Index"].corr(group["Units_Sold"])
        corr_fuel_revenue = group["Fuel_Price_Index"].corr(group["Revenue_EUR"])

        peak_units_month = group.loc[group["Units_Sold"].idxmax(), "Month"]
        peak_revenue_month = group.loc[group["Revenue_EUR"].idxmax(), "Month"]

        rows.append({
            "Region": region,
            "Corr_GDP_Units": corr_gdp_units,
            "Corr_GDP_Revenue": corr_gdp_revenue,
            "Corr_Fuel_Units": corr_fuel_units,
            "Corr_Fuel_Revenue": corr_fuel_revenue,
            "Peak_Units_Month": peak_units_month,
            "Peak_Revenue_Month": peak_revenue_month
        })

    result = pd.DataFrame(rows)
    return result


def save_tables(overall: pd.DataFrame, by_region: pd.DataFrame, corr_table: pd.DataFrame, output_dir: str):
    overall.to_csv(os.path.join(output_dir, "monthly_overall_patterns.csv"), index=False)
    by_region.to_csv(os.path.join(output_dir, "monthly_region_patterns.csv"), index=False)
    corr_table.to_csv(os.path.join(output_dir, "region_correlation_summary.csv"), index=False)


def plot_overall_seasonality(overall: pd.DataFrame, output_dir: str):
    plt.figure(figsize=(10, 6))
    plt.plot(overall["Month"], overall["Units_Sold"], marker="o")
    plt.title("Average Monthly Units Sold")
    plt.xlabel("Month")
    plt.ylabel("Average Units Sold")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "overall_units_seasonality.png"))
    plt.close()

    plt.figure(figsize=(10, 6))
    plt.plot(overall["Month"], overall["Revenue_EUR"], marker="o")
    plt.title("Average Monthly Revenue")
    plt.xlabel("Month")
    plt.ylabel("Average Revenue (EUR)")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "overall_revenue_seasonality.png"))
    plt.close()


def plot_region_seasonality(by_region: pd.DataFrame, output_dir: str):
    plt.figure(figsize=(10, 6))
    for region, group in by_region.groupby("Region"):
        plt.plot(group["Month"], group["Units_Sold"], marker="o", label=region)

    plt.title("Monthly Units Sold by Region")
    plt.xlabel("Month")
    plt.ylabel("Average Units Sold")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "region_units_seasonality.png"))
    plt.close()

    plt.figure(figsize=(10, 6))
    for region, group in by_region.groupby("Region"):
        plt.plot(group["Month"], group["Revenue_EUR"], marker="o", label=region)

    plt.title("Monthly Revenue by Region")
    plt.xlabel("Month")
    plt.ylabel("Average Revenue (EUR)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "region_revenue_seasonality.png"))
    plt.close()


def print_summary(overall: pd.DataFrame, corr_table: pd.DataFrame):
    peak_units_month = overall.loc[overall["Units_Sold"].idxmax(), "Month"]
    trough_units_month = overall.loc[overall["Units_Sold"].idxmin(), "Month"]
    peak_revenue_month = overall.loc[overall["Revenue_EUR"].idxmax(), "Month"]
    trough_revenue_month = overall.loc[overall["Revenue_EUR"].idxmin(), "Month"]

    print("\n=== Overall Seasonal Pattern ===")
    print(f"Peak Units Sold Month: {peak_units_month}")
    print(f"Lowest Units Sold Month: {trough_units_month}")
    print(f"Peak Revenue Month: {peak_revenue_month}")
    print(f"Lowest Revenue Month: {trough_revenue_month}")

    print("\n=== Regional Economic Interaction Summary ===")
    print(corr_table.round(4).to_string(index=False))


def main():
    output_dir = ensure_output_dir()
    df = load_data()

    overall, by_region = prepare_monthly_patterns(df)
    corr_table = calculate_region_correlations(by_region)

    save_tables(overall, by_region, corr_table, output_dir)
    plot_overall_seasonality(overall, output_dir)
    plot_region_seasonality(by_region, output_dir)
    print_summary(overall, corr_table)


if __name__ == "__main__":
    main()