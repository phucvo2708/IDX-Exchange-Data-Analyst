from pathlib import Path
import pandas as pd


# -----------------------------------
# 1. Project folders
# -----------------------------------

project_folder = Path(__file__).resolve().parent.parent

input_folder = project_folder / "week6_output"
output_folder = project_folder / "week7_output"

output_folder.mkdir(exist_ok=True)


# -----------------------------------
# 2. Numeric fields for Week 7
# -----------------------------------

numeric_fields = [
    "ClosePrice",
    "LivingArea",
    "DaysOnMarket"
]


# -----------------------------------
# 3. Apply IQR filtering
# -----------------------------------

def process_dataset(input_file, dataset_name):
    print(f"\nProcessing {dataset_name} dataset")

    df = pd.read_csv(
        input_file,
        low_memory=False
    )

    rows_before = len(df)

    # Make sure the important fields are numeric
    for column in numeric_fields:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    bounds = []
    flag_columns = []

    # -----------------------------------
    # Create IQR outlier flags
    # -----------------------------------

    for column in numeric_fields:
        if column not in df.columns:
            print(f"{column} was not found. Skipping.")
            continue

        # Calculate Q1, Q3, and IQR
        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)
        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        # Create a readable flag name
        flag_name = (
            column.lower()
            + "_outlier_flag"
        )

        # A value is an outlier if it is outside the IQR range
        df[flag_name] = (
            df[column].notna()
            & (
                (df[column] < lower_bound)
                | (df[column] > upper_bound)
            )
        )

        flag_columns.append(flag_name)

        bounds.append({
            "dataset": dataset_name,
            "column": column,
            "Q1": q1,
            "Q3": q3,
            "IQR": iqr,
            "lower_bound": lower_bound,
            "upper_bound": upper_bound,
            "outlier_count": df[flag_name].sum()
        })

        print(f"\n{column}")
        print("Q1:", q1)
        print("Q3:", q3)
        print("IQR:", iqr)
        print("Lower bound:", lower_bound)
        print("Upper bound:", upper_bound)
        print("Outliers:", df[flag_name].sum())

    # -----------------------------------
    # Business-rule flags
    # -----------------------------------

    if "ClosePrice" in df.columns:
        df["invalid_close_price_flag"] = (
            df["ClosePrice"].notna()
            & (df["ClosePrice"] <= 0)
        )
        flag_columns.append("invalid_close_price_flag")

    if "LivingArea" in df.columns:
        df["invalid_living_area_flag"] = (
            df["LivingArea"].notna()
            & (df["LivingArea"] <= 0)
        )
        flag_columns.append("invalid_living_area_flag")

    if "DaysOnMarket" in df.columns:
        df["invalid_days_on_market_flag"] = (
            df["DaysOnMarket"].notna()
            & (df["DaysOnMarket"] < 0)
        )
        flag_columns.append("invalid_days_on_market_flag")

    # -----------------------------------
    # Combine all flags
    # -----------------------------------

    df["any_quality_issue_flag"] = (
        df[flag_columns]
        .any(axis=1)
    )

    # -----------------------------------
    # Save the full flagged dataset
    # -----------------------------------

    flagged_file = (
        output_folder
        / f"flagged_{dataset_name}.csv"
    )

    df.to_csv(
        flagged_file,
        index=False
    )

    # -----------------------------------
    # Create filtered analysis dataset
    # -----------------------------------

    clean_df = df[
        ~df["any_quality_issue_flag"]
    ].copy()

    clean_file = (
        output_folder
        / f"clean_{dataset_name}.csv"
    )

    clean_df.to_csv(
        clean_file,
        index=False
    )

    # -----------------------------------
    # Compare before and after results
    # -----------------------------------

    comparison = {
        "dataset": dataset_name,
        "rows_before_filtering": rows_before,
        "rows_after_filtering": len(clean_df),
        "rows_removed": rows_before - len(clean_df),
        "median_close_price_before": df["ClosePrice"].median()
        if "ClosePrice" in df.columns
        else None,
        "median_close_price_after": clean_df["ClosePrice"].median()
        if "ClosePrice" in clean_df.columns
        else None,
        "median_living_area_before": df["LivingArea"].median()
        if "LivingArea" in df.columns
        else None,
        "median_living_area_after": clean_df["LivingArea"].median()
        if "LivingArea" in clean_df.columns
        else None,
        "median_days_on_market_before": df["DaysOnMarket"].median()
        if "DaysOnMarket" in df.columns
        else None,
        "median_days_on_market_after": clean_df["DaysOnMarket"].median()
        if "DaysOnMarket" in clean_df.columns
        else None
    }

    print("\nRows before filtering:", comparison["rows_before_filtering"])
    print("Rows after filtering:", comparison["rows_after_filtering"])
    print("Rows removed:", comparison["rows_removed"])

    return comparison, bounds


# -----------------------------------
# 4. Process sold dataset
# -----------------------------------

sold_comparison, sold_bounds = process_dataset(
    input_folder / "feature_engineered_sold.csv",
    "sold"
)


# -----------------------------------
# 5. Process listings dataset
# -----------------------------------

listings_comparison, listings_bounds = process_dataset(
    input_folder / "feature_engineered_listings.csv",
    "listings"
)


# -----------------------------------
# 6. Save reports
# -----------------------------------

comparison_report = pd.DataFrame([
    sold_comparison,
    listings_comparison
])

comparison_report.to_csv(
    output_folder / "before_after_comparison.csv",
    index=False
)

bounds_report = pd.DataFrame(
    sold_bounds + listings_bounds
)

bounds_report.to_csv(
    output_folder / "iqr_bounds_report.csv",
    index=False
)

print("\nWeek 7 completed successfully.")
print("Output folder:", output_folder)