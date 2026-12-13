from pathlib import Path
import pandas as pd
import geopandas as gpd


# -----------------------------------
# 1. Project folders
# -----------------------------------

project_folder = Path(__file__).resolve().parent.parent

input_folder = project_folder / "week4_5_output"
output_folder = project_folder / "week6_output"

output_folder.mkdir(exist_ok=True)


# -----------------------------------
# 2. Input files
# -----------------------------------

sold_file = input_folder / "cleaned_sold.csv"
listings_file = input_folder / "cleaned_listings.csv"


# California school district boundaries
school_district_url = (
    "https://hub.arcgis.com/api/v3/datasets/"
    "b0e3b936426a47ce9d9a2e77e2bb86cc_0/"
    "downloads/data?format=geojson"
    "&spatialRefId=4326&where=1%3D1"
)


# -----------------------------------
# 3. Columns to convert
# -----------------------------------

date_columns = [
    "CloseDate",
    "PurchaseContractDate",
    "ListingContractDate"
]

numeric_columns = [
    "ClosePrice",
    "OriginalListPrice",
    "LivingArea",
    "DaysOnMarket"
]


# -----------------------------------
# 4. Prepare the data
# -----------------------------------

def prepare_data(df):
    # Convert date columns into real dates
    for column in date_columns:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column],
                errors="coerce"
            )

    # Convert numeric columns into numbers
    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    return df


# -----------------------------------
# 5. Create Week 6 features
# -----------------------------------

def create_features(df, dataset_name):
    print(f"\nCreating features for {dataset_name}")

    df = prepare_data(df)

    # Close price divided by original list price
    if (
        "ClosePrice" in df.columns
        and "OriginalListPrice" in df.columns
    ):
        valid_price = df["OriginalListPrice"] > 0

        df["price_ratio"] = (
            df["ClosePrice"]
            / df["OriginalListPrice"].where(valid_price)
        )

        # The handbook uses the same formula for this metric
        df["close_to_original_list_ratio"] = (
            df["ClosePrice"]
            / df["OriginalListPrice"].where(valid_price)
        )

    # Close price divided by living area
    if (
        "ClosePrice" in df.columns
        and "LivingArea" in df.columns
    ):
        valid_area = df["LivingArea"] > 0

        df["price_per_sqft"] = (
            df["ClosePrice"]
            / df["LivingArea"].where(valid_area)
        )

    # Create time-based columns
    if "CloseDate" in df.columns:
        df["Year"] = df["CloseDate"].dt.year
        df["Month"] = df["CloseDate"].dt.month
        df["YrMo"] = (
            df["CloseDate"]
            .dt.to_period("M")
            .astype("string")
        )

    # Number of days from listing to contract
    if (
        "ListingContractDate" in df.columns
        and "PurchaseContractDate" in df.columns
    ):
        df["listing_to_contract_days"] = (
            df["PurchaseContractDate"]
            - df["ListingContractDate"]
        ).dt.days

    # Number of days from contract to closing
    if (
        "PurchaseContractDate" in df.columns
        and "CloseDate" in df.columns
    ):
        df["contract_to_close_days"] = (
            df["CloseDate"]
            - df["PurchaseContractDate"]
        ).dt.days

    return df


# -----------------------------------
# 6. Add school districts
# -----------------------------------

def add_school_districts(df, dataset_name):
    print(f"\nAdding school districts to {dataset_name}")

    # Create an empty column
    df["school_district"] = pd.NA

    # Keep only valid California coordinates
    valid_coordinates = (
        df["Latitude"].notna()
        & df["Longitude"].notna()
        & (df["Latitude"] != 0)
        & (df["Longitude"] != 0)
        & df["Latitude"].between(32, 42.5)
        & df["Longitude"].between(-125, -114)
    )

    coordinate_data = df.loc[
        valid_coordinates,
        ["Latitude", "Longitude"]
    ].copy()

    if coordinate_data.empty:
        print("No valid coordinates were found.")
        return df

    # Convert property coordinates into map points
    property_points = gpd.GeoDataFrame(
        coordinate_data,
        geometry=gpd.points_from_xy(
            coordinate_data["Longitude"],
            coordinate_data["Latitude"]
        ),
        crs="EPSG:4326"
    )

    print("Downloading school district boundaries...")

    # Read the California school district boundary file
    districts = gpd.read_file(school_district_url)

    # Use the same coordinate system for both datasets
    districts = districts.to_crs("EPSG:4326")

    # Possible district-name column names
    possible_name_columns = [
        "DistrictName",
        "DISTRICT_NAME",
        "DIST_NAME",
        "NAME",
        "Name",
        "district_name"
    ]

    district_name_column = None

    for column in possible_name_columns:
        if column in districts.columns:
            district_name_column = column
            break

    if district_name_column is None:
        print("Available school district columns:")
        print(districts.columns.tolist())

        raise KeyError(
            "The school district name column was not found."
        )

    # Keep only the district name and map boundary
    districts = districts[
        [district_name_column, "geometry"]
    ].dropna(subset=["geometry"])

    print("Matching properties to school districts...")

    # Match each property point to a district boundary
    matched = gpd.sjoin(
        property_points,
        districts,
        how="left",
        predicate="within"
    )

    # Keep only one match per property
    matched = matched[
        ~matched.index.duplicated(keep="first")
    ]

    # Add district names to the original data
    df.loc[
        valid_coordinates,
        "school_district"
    ] = matched[
        district_name_column
    ].reindex(property_points.index).values

    matched_count = (
        df["school_district"].notna().sum()
    )

    unmatched_count = (
        df["school_district"].isna().sum()
    )

    print("Properties matched:", matched_count)
    print("Properties without a district:", unmatched_count)

    return df


# -----------------------------------
# 7. Create summary tables
# -----------------------------------

def create_summary(df, group_column, output_filename):
    if group_column not in df.columns:
        print(
            f"{group_column} was not found. "
            "Summary was skipped."
        )
        return

    summary = (
        df.groupby(group_column)
        .agg(
            property_count=("ClosePrice", "size"),
            median_close_price=("ClosePrice", "median"),
            average_close_price=("ClosePrice", "mean"),
            average_days_on_market=("DaysOnMarket", "mean"),
            median_price_per_sqft=("price_per_sqft", "median")
        )
        .reset_index()
        .sort_values(
            by="median_close_price",
            ascending=False
        )
    )

    summary.to_csv(
        output_folder / output_filename,
        index=False
    )

    print(f"Saved summary: {output_filename}")


# -----------------------------------
# 8. Load cleaned Week 4–5 datasets
# -----------------------------------

sold = pd.read_csv(
    sold_file,
    low_memory=False
)

listings = pd.read_csv(
    listings_file,
    low_memory=False
)

print("Cleaned Week 4–5 datasets loaded.")


# -----------------------------------
# 9. Create Week 6 features
# -----------------------------------

sold = create_features(sold, "sold")
listings = create_features(listings, "listings")


# -----------------------------------
# 10. Add school districts
# -----------------------------------

sold = add_school_districts(sold, "sold")
listings = add_school_districts(listings, "listings")


# -----------------------------------
# 11. Save final Week 6 datasets
# -----------------------------------

sold_output = (
    output_folder / "feature_engineered_sold.csv"
)

listings_output = (
    output_folder / "feature_engineered_listings.csv"
)

sold.to_csv(
    sold_output,
    index=False
)

listings.to_csv(
    listings_output,
    index=False
)

print("\nFeature-engineered datasets saved.")


# -----------------------------------
# 12. Create summary tables
# -----------------------------------

create_summary(
    sold,
    "CountyOrParish",
    "county_summary.csv"
)

create_summary(
    sold,
    "PropertySubType",
    "property_subtype_summary.csv"
)

create_summary(
    sold,
    "school_district",
    "school_district_summary.csv"
)


# -----------------------------------
# 13. Display sample results
# -----------------------------------

sample_columns = [
    "ClosePrice",
    "OriginalListPrice",
    "LivingArea",
    "price_ratio",
    "price_per_sqft",
    "Year",
    "Month",
    "YrMo",
    "listing_to_contract_days",
    "contract_to_close_days",
    "school_district"
]

available_columns = [
    column
    for column in sample_columns
    if column in sold.columns
]

print("\nSample of final Week 6 data:")
print(sold[available_columns].head())

print("\nWeek 6 completed successfully.")