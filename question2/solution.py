import os
import pandas as pd
import numpy as np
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
        os.path.join(base, "bmw_global_sales_2018_2025.csv"),
    ]

    for p in paths:
        if os.path.exists(p):
            return pd.read_csv(p)

    raise FileNotFoundError("CSV not found")


def classify_gdp(df):
    df = df.copy()
    df["GDP_Level"] = pd.qcut(
        df["GDP_Growth"],
        q=3,
        labels=["Low", "Medium", "High"],
        duplicates="drop"
    )
    return df


def remove_outliers(group, col):
    q1 = group[col].quantile(0.01)
    q99 = group[col].quantile(0.99)
    return group[(group[col] >= q1) & (group[col] <= q99)]


def estimate_elasticity(group):
    group = group.copy()
    group = group[(group["Avg_Price_EUR"] > 0) & (group["Units_Sold"] > 0)]

    if len(group) < 10:
        return None

    group = remove_outliers(group, "Avg_Price_EUR")
    group = remove_outliers(group, "Units_Sold")

    if len(group) < 10:
        return None

    log_price = np.log(group["Avg_Price_EUR"])
    log_units = np.log(group["Units_Sold"])

    beta = np.polyfit(log_price, log_units, 1)[0]
    return beta


def calculate_elasticity(df):
    results = []

    for model, group in df.groupby("Model"):
        elasticity = estimate_elasticity(group)

        if elasticity is None:
            continue

        results.append({
            "Model": model,
            "Elasticity": elasticity
        })

    result_df = pd.DataFrame(results)
    return result_df.sort_values("Elasticity", ascending=True).reset_index(drop=True)


def calculate_by_gdp(df):
    results = []

    for (model, gdp), group in df.groupby(["Model", "GDP_Level"], observed=False):
        elasticity = estimate_elasticity(group)

        if elasticity is None:
            continue

        results.append({
            "Model": model,
            "GDP_Level": gdp,
            "Elasticity": elasticity
        })

    return pd.DataFrame(results).sort_values(
        ["Model", "GDP_Level"]
    ).reset_index(drop=True)


def save_outputs(elasticity_df, gdp_df, output_dir):
    elasticity_path = os.path.join(output_dir, "question2_model_elasticity.csv")
    gdp_path = os.path.join(output_dir, "question2_gdp_elasticity.csv")

    elasticity_df.to_csv(elasticity_path, index=False)
    gdp_df.to_csv(gdp_path, index=False)

    print(f"Saved: {elasticity_path}")
    print(f"Saved: {gdp_path}")


def plot_top_bottom_elasticity(elasticity_df, output_dir):
    top_sensitive = elasticity_df.head(5)
    least_sensitive = elasticity_df.tail(5)
    plot_df = pd.concat([top_sensitive, least_sensitive], axis=0)

    plt.figure(figsize=(10, 6))
    plt.bar(plot_df["Model"], plot_df["Elasticity"])
    plt.axhline(0, linewidth=1)
    plt.title("Most and Least Price Sensitive Models")
    plt.xlabel("Model")
    plt.ylabel("Elasticity")
    plt.xticks(rotation=45)
    plt.tight_layout()

    path = os.path.join(output_dir, "elasticity_top_bottom.png")
    plt.savefig(path)
    plt.close()
    print(f"Saved: {path}")


def plot_gdp_elasticity(gdp_df, output_dir):
    pivot_df = gdp_df.pivot(index="Model", columns="GDP_Level", values="Elasticity")

    plt.figure(figsize=(12, 7))

    x = np.arange(len(pivot_df.index))
    width = 0.25

    if "Low" in pivot_df.columns:
        plt.bar(x - width, pivot_df["Low"], width=width, label="Low")
    if "Medium" in pivot_df.columns:
        plt.bar(x, pivot_df["Medium"], width=width, label="Medium")
    if "High" in pivot_df.columns:
        plt.bar(x + width, pivot_df["High"], width=width, label="High")

    plt.axhline(0, linewidth=1)
    plt.title("Price Elasticity by GDP Level")
    plt.xlabel("Model")
    plt.ylabel("Elasticity")
    plt.xticks(x, pivot_df.index, rotation=45)
    plt.legend()
    plt.tight_layout()

    path = os.path.join(output_dir, "elasticity_by_gdp.png")
    plt.savefig(path)
    plt.close()
    print(f"Saved: {path}")


def print_results(elasticity_df, gdp_df):
    print("\n=== Most Price Sensitive Models (Most Negative Elasticity) ===")
    print(elasticity_df.head(10).round(3).to_string(index=False))

    print("\n=== Least Price Sensitive Models (Closest to Zero or Positive) ===")
    print(elasticity_df.tail(10).round(3).to_string(index=False))

    print("\n=== Elasticity by GDP Level ===")
    print(gdp_df.round(3).to_string(index=False))

    most_sensitive = elasticity_df.iloc[0]
    least_sensitive = elasticity_df.iloc[-1]

    print("\n=== Key Insights ===")
    print(
        f"Most price sensitive model: {most_sensitive['Model']} "
        f"(elasticity = {most_sensitive['Elasticity']:.3f})"
    )
    print(
        f"Least price sensitive model: {least_sensitive['Model']} "
        f"(elasticity = {least_sensitive['Elasticity']:.3f})"
    )
    print(
        "More negative elasticity indicates stronger price sensitivity. "
        "Positive elasticity may reflect premium positioning, demand shifts, or data noise."
    )


def main():
    output_dir = ensure_output_dir()
    df = load_data()
    df = classify_gdp(df)

    elasticity_df = calculate_elasticity(df)
    gdp_df = calculate_by_gdp(df)

    save_outputs(elasticity_df, gdp_df, output_dir)
    plot_top_bottom_elasticity(elasticity_df, output_dir)
    plot_gdp_elasticity(gdp_df, output_dir)
    print_results(elasticity_df, gdp_df)


if __name__ == "__main__":
    main()