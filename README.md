# IDX-Exchange-Data-Analyst
This repository contains the code and documentation developed during my IDX Exchange Data Analyst Internship. The project focuses on cleaning, analyzing, and visualizing MLS real estate data using Python, Pandas, and Tableau.
MLS data is confidential, so raw data files and credentials are not included in this public repository


# Tableau Public

## Competitive Analysis
View: [https://public.tableau.com/app/profile/phuc.vo6521/viz/competitive_analysis_17975753105430/SalesVolumebyPropertySubtype](https://public.tableau.com/views/competitive_analysis_17975753105430/SalesVolumebyPropertySubtype?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)

## Market Analysis
View: [https://public.tableau.com/app/profile/phuc.vo6521/viz/market_analysis_17953381391760/ClosedSales](https://public.tableau.com/views/market_analysis_17953381391760/ClosedSales?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)

# Week 0:
*Week 0 focused on setting up the MLS data environment and verifying the monthly CRMLS datasets before analysis.

## Files

- `python/check_week0.py` checks whether monthly listing and sold files are present.
- `python/crmls_listed.py` extracts MLS listing data.
- `python/crmls_sold.py` extracts MLS sold data.
- Monthly CSV files are stored locally in the `csv` folder and are not included in this repository.

## Week 0 Tasks Completed

- Organized the project folders.
- Downloaded the available monthly listing and sold datasets.
- Checked the available months for both dataset types.
- Identified any missing monthly files.
- Reviewed the MLS data pipeline and property metadata.
- Prepared the project for Week 1 dataset aggregation.

# Week 1: 
Week 1 combined the monthly MLS listing and sold datasets into unified datasets for analysis.

## Tasks Completed

- Loaded monthly listing files from January 2024 through the latest available month.
- Loaded monthly sold files for the same period.
- Combined the monthly listing files into one dataset.
- Combined the monthly sold files into one dataset.
- Recorded row counts before and after concatenation.
- Filtered both datasets to include only records where:

# Week 2: 
Week 2 focused on inspecting the combined residential datasets before further cleaning and analysis.

## Tasks Completed

- Checked the number of rows and columns.
- Reviewed column names and data types.
- Reviewed the property types in the datasets.
- Flagged columns with more than 90% missing values.
- Created numeric summaries for important real estate fields.
- Generated histograms and boxplots to examine distributions and possible outliers.
- Saved validation reports and charts locally.

# Week 3:
Week 3 added monthly mortgage-rate information to the combined MLS datasets.

## Tasks Completed
- Fetched the weekly MORTGAGE30US series from the Federal Reserve Economic Data website.
- Converted the weekly mortgage rates into monthly averages.
- Created a year_month key for the mortgage data.
- Created a matching year_month key for the sold dataset using CloseDate.
- Created a matching year_month key for the listings dataset using ListingContractDate.
- Merged the monthly mortgage rates onto both MLS datasets.
- Checked for missing mortgage rates after the merge.
- Saved enriched sold and listing datasets locally.

# Week 4–5: Data Cleaning and Quality Flags

Weeks 4–5 focused on cleaning the residential MLS datasets and identifying records that required review.

## Tasks Completed

- Converted date fields into consistent datetime formats.
- Converted numeric fields such as prices, square footage, and days on market.
- Removed or documented technical columns with excessive missing values.
- Created flags for:
  - Invalid close prices
  - Invalid bedroom counts
  - Invalid living-area values
  - Invalid days on market
  - Unreasonable coordinates
  - Listings that closed before being listed
  - Listings with missing or inconsistent dates
- Compared flagged records with valid records.
- Created cleaned sold and listing datasets.
- Saved data-quality reports locally.

## Outputs

The cleaning process produced:

- Clean sold records
- Clean listing records
- Data-quality flag reports
- Missing-value summaries
- Invalid-record comparisons

Generated datasets and reports are stored locally and are not included because the MLS data is confidential.

# Week 6: Feature Engineering and Geographic Enrichment

Week 6 added additional features and geographic information to improve the analysis.

## Tasks Completed

- Created additional real estate metrics and indicators.
- Used latitude and longitude to connect properties with school-district boundaries.
- Added school-district information to the MLS records.
- Reviewed records that could not be matched to a geographic boundary.
- Validated the geographic join results.
- Saved the enriched datasets locally.

## Geographic Features

The enriched datasets include geographic and school-related fields that support analysis of:

- Property location
- School district
- Latitude and longitude
- County and ZIP-code patterns
- Regional market differences

# Week 7: Outlier Detection and Final Datasets

Week 7 focused on identifying statistical outliers and creating final analysis-ready datasets.

## Tasks Completed

- Used the Interquartile Range method to identify outliers.
- Created outlier flags for:
  - Close Price
  - Living Area
  - Days on Market
- Created business-rule flags for unrealistic or invalid records.
- Compared flagged and unflagged records.
- Calculated outlier boundaries and summary statistics.
- Created final clean datasets for Tableau analysis.
- Documented the number and percentage of flagged records.

## Outlier Method

For each numerical field, the following method was used:

- Lower bound = Q1 − 1.5 × IQR
- Upper bound = Q3 + 1.5 × IQR

Records outside these boundaries were flagged for review. Flagging an outlier does not automatically mean that the record is incorrect. It identifies records that may require additional investigation.

# Tableau Analysis

The cleaned datasets were analyzed in Tableau Public.

## Market Analysis

The Market Analysis workbook includes:

- Monthly Median Close Price
- Average Days on Market
- New Listings
- Closed Sales
- ZIP-code and geographic market analysis

[View the Market Analysis on Tableau Public](https://public.tableau.com/views/market_analysis_17953381391760/ClosedSales?:language=en-US&:display_count=n&:origin=viz_share_link)

## Competitive Analysis

The Competitive Analysis workbook includes:

- Top 100 Agents by Sales Volume
- Top 100 Agents by Units
- Top 100 Offices by Sales Volume
- Top 100 Offices by Units
- ZIP Code Median Close Price
- ZIP Code Homes Sold
- Sales Volume by Property Subtype

[View the Competitive Analysis on Tableau Public](https://public.tableau.com/views/competitive_analysis_17975753105430/SalesVolumebyPropertySubtype?:language=en-US&:display_count=n&:origin=viz_share_link)

# Key Findings

The analysis produced several major findings:

- Median close prices changed over time but remained in a relatively high range.
- Average days on market varied across different months.
- New listing activity fluctuated significantly.
- A small number of agents and offices accounted for a large share of sales volume.
- Compass ranked highly in both sales volume and number of units.
- Single-family residences represented the largest property subtype by sales volume.
- ZIP-code maps showed that market activity and median prices varied geographically.
- Data-quality flags helped separate valid market variation from potentially unreliable records.
