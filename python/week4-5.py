from pathlib import Path
import pandas as pd


# -----------------------------
# 1. Set project folders
# -----------------------------

project_folder = Path(__file__).resolve().parent.parent

input_folder = project_folder / "output"
week2_folder = project_folder / "week2_output"
cleaned_folder = project_folder / "week4_5_output"

cleaned_folder.mkdir(exist_ok=True)


# -----------------------------
# 2. Input files
# -----------------------------

sold_file = input_folder / "enriched_residential_sold.csv"
listings_file = input_folder / "enriched_residential_listings.csv"


# -----------------------------
# 3. Columns to convert
# -----------------------------

date_columns = [
    "CloseDate",
    "PurchaseContractDate",
    "ListingContractDate",
    "ContractStatusChangeDate"
]

numeric_columns = [
    "ClosePrice",
    "ListPrice",
    "OriginalListPrice",
    "LivingArea",
    "LotSizeAcres",
    "BedroomsTotal",
    "BathroomsTotalInteger",
    "DaysOnMarket",
    "YearBuilt",
    "Latitude",
    "Longitude",
    "rate_30yr_fixed"
]


# -----------------------------
# 4. Clearly technical columns
# -----------------------------

technical_columns = [
    "ModificationTimestamp",
    "OriginalEntryTimestamp",
    "SourceSystem",
    "SourceSystemID"
]


# Important columns should not be removed,
# even if they have many missing values.
important_columns = [
    "ClosePrice",
    "ListPrice",
    "OriginalListPrice",
    "LivingArea",
    "LotSizeAcres",
    "BedroomsTotal",
    "BathroomsTotalInteger",
    "DaysOnMarket",
    "YearBuilt",
    "Latitude",
    "Longitude",
    "CloseDate",
    "PurchaseContractDate",
    "ListingContractDate",
    "ContractStatusChangeDate",
    "rate_30yr_fixed",
    "PropertyType",
    "PropertySubType",
    "CountyOrParish",
    "MLSAreaMajor",
    "year_month"
]


def clean_dataset(input_file, dataset_name):
    print(f"\nProcessing {dataset_name} dataset")

    # Read the Week 3 enriched dataset
    df = pd.read_csv(input_file, low_memory=False)

    rows_before = len(df)
    columns_before = len(df.columns)

    print("Rows before cleaning:", rows_before)
    print("Columns before cleaning:", columns_before)

    # -----------------------------
    # 5. Convert date columns
    # -----------------------------

    for column in date_columns:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column],
                errors="coerce"
            )

    # -----------------------------
    # 6. Convert numeric columns
    # -----------------------------

    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # -----------------------------
    # 7. Read Week 2 missing-value report
    # -----------------------------

    missing_report_file = (
        week2_folder
        / f"{dataset_name}_null_report.csv"
    )

    if not missing_report_file.exists():
        raise FileNotFoundError(
            f"Missing Week 2 report: {missing_report_file}"
        )

    missing_report = pd.read_csv(
        missing_report_file,
        index_col=0
    )

    # Find columns with more than 90% missing values
    high_missing_columns = missing_report[
        missing_report["over_90_percent_missing"] == True
    ].index.tolist()

    print("\nColumns flagged above 90% missing:")
    print(high_missing_columns)

    # Remove high-missing columns only when they are not important
    high_missing_columns_to_remove = [
        column
        for column in high_missing_columns
        if column not in important_columns
        and column in df.columns
    ]

    # Remove clearly unnecessary technical columns
    technical_columns_to_remove = [
        column
        for column in technical_columns
        if column in df.columns
    ]

    # Combine both removal lists
    columns_to_remove = sorted(
        set(
            high_missing_columns_to_remove
            + technical_columns_to_remove
        )
    )

    print("\nColumns removed:")
    print(columns_to_remove)

    df = df.drop(columns=columns_to_remove)

    # -----------------------------
    # 8. Flag invalid numeric values
    # -----------------------------

    if "ClosePrice" in df.columns:
        df["invalid_close_price_flag"] = (
            df["ClosePrice"].notna()
            & (df["ClosePrice"] <= 0)
        )

    if "LivingArea" in df.columns:
        df["invalid_living_area_flag"] = (
            df["LivingArea"].notna()
            & (df["LivingArea"] <= 0)
        )

    if "DaysOnMarket" in df.columns:
        df["invalid_days_on_market_flag"] = (
            df["DaysOnMarket"].notna()
            & (df["DaysOnMarket"] < 0)
        )

    if "BedroomsTotal" in df.columns:
        df["invalid_bedrooms_flag"] = (
            df["BedroomsTotal"].notna()
            & (df["BedroomsTotal"] < 0)
        )

    if "BathroomsTotalInteger" in df.columns:
        df["invalid_bathrooms_flag"] = (
            df["BathroomsTotalInteger"].notna()
            & (df["BathroomsTotalInteger"] < 0)
        )

    # -----------------------------
    # 9. Flag date problems
    # -----------------------------

    df["listing_after_close_flag"] = False
    df["purchase_after_close_flag"] = False
    df["negative_timeline_flag"] = False

    if all(
        column in df.columns
        for column in [
            "ListingContractDate",
            "CloseDate"
        ]
    ):
        df["listing_after_close_flag"] = (
            df["ListingContractDate"]
            > df["CloseDate"]
        )

    if all(
        column in df.columns
        for column in [
            "PurchaseContractDate",
            "CloseDate"
        ]
    ):
        df["purchase_after_close_flag"] = (
            df["PurchaseContractDate"]
            > df["CloseDate"]
        )

    if all(
        column in df.columns
        for column in [
            "ListingContractDate",
            "PurchaseContractDate"
        ]
    ):
        listing_after_purchase = (
            df["ListingContractDate"]
            > df["PurchaseContractDate"]
        )
    else:
        listing_after_purchase = False

    df["negative_timeline_flag"] = (
        df["listing_after_close_flag"]
        | df["purchase_after_close_flag"]
        | listing_after_purchase
    )

    # -----------------------------
    # 10. Flag geographic problems
    # -----------------------------

    df["missing_coordinates_flag"] = False
    df["zero_coordinates_flag"] = False
    df["positive_longitude_flag"] = False
    df["implausible_coordinates_flag"] = False

    if all(
        column in df.columns
        for column in ["Latitude", "Longitude"]
    ):
        df["missing_coordinates_flag"] = (
            df["Latitude"].isna()
            | df["Longitude"].isna()
        )

        df["zero_coordinates_flag"] = (
            (df["Latitude"] == 0)
            | (df["Longitude"] == 0)
        )

        # California longitudes should normally be negative
        df["positive_longitude_flag"] = (
            df["Longitude"] > 0
        )

        # Approximate California boundaries
        df["implausible_coordinates_flag"] = (
            df["Latitude"].notna()
            & df["Longitude"].notna()
            & (
                (df["Latitude"] < 32)
                | (df["Latitude"] > 42.5)
                | (df["Longitude"] < -125)
                | (df["Longitude"] > -114)
            )
        )

    # -----------------------------
    # 11. Save cleaned dataset
    # -----------------------------

    cleaned_file = (
        cleaned_folder
        / f"cleaned_{dataset_name}.csv"
    )

    df.to_csv(cleaned_file, index=False)

    # -----------------------------
    # 12. Save data type report
    # -----------------------------

    dtype_report = pd.DataFrame({
        "column": df.columns,
        "data_type": df.dtypes.astype(str)
    })

    dtype_report.to_csv(
        cleaned_folder
        / f"{dataset_name}_data_types.csv",
        index=False
    )

    # -----------------------------
    # 13. Create summary report
    # -----------------------------

    report = {
        "dataset": dataset_name,
        "rows_before": rows_before,
        "rows_after": len(df),
        "columns_before": columns_before,
        "columns_after": len(df.columns),
        "columns_removed": ", ".join(columns_to_remove),
        "invalid_close_price": df.get(
            "invalid_close_price_flag",
            pd.Series(dtype=bool)
        ).sum(),
        "invalid_living_area": df.get(
            "invalid_living_area_flag",
            pd.Series(dtype=bool)
        ).sum(),
        "invalid_days_on_market": df.get(
            "invalid_days_on_market_flag",
            pd.Series(dtype=bool)
        ).sum(),
        "invalid_bedrooms": df.get(
            "invalid_bedrooms_flag",
            pd.Series(dtype=bool)
        ).sum(),
        "invalid_bathrooms": df.get(
            "invalid_bathrooms_flag",
            pd.Series(dtype=bool)
        ).sum(),
        "listing_after_close": df[
            "listing_after_close_flag"
        ].sum(),
        "purchase_after_close": df[
            "purchase_after_close_flag"
        ].sum(),
        "negative_timeline": df[
            "negative_timeline_flag"
        ].sum(),
        "missing_coordinates": df[
            "missing_coordinates_flag"
        ].sum(),
        "zero_coordinates": df[
            "zero_coordinates_flag"
        ].sum(),
        "positive_longitude": df[
            "positive_longitude_flag"
        ].sum(),
        "implausible_coordinates": df[
            "implausible_coordinates_flag"
        ].sum()
    }

    return report


# Clean the sold dataset
sold_report = clean_dataset(
    sold_file,
    "sold"
)

# Clean the listings dataset
listings_report = clean_dataset(
    listings_file,
    "listings"
)

# Save one report for both datasets
all_reports = pd.DataFrame([
    sold_report,
    listings_report
])

all_reports.to_csv(
    cleaned_folder / "week4_5_cleaning_report.csv",
    index=False
)

print("\nWeek 4–5 cleaning completed successfully.")
print("Output folder:", cleaned_folder)