# Link for Geojson for New York boundaries (Borough_Boundaries.geojson):

Used to filter out all listings that are outside of the New York city and used to line out the real map for it

# 26.06.2026

https://data.cityofnewyork.us/City-Government/Borough-Boundaries/gthc-hcne about_data

2721 rows dropped

# Link for pollution raster (PM2.5)

03.10.2026

Used data from year 2024 because it was the newest, it resides in air_quality folder and will be joined with the main dataset using the nearest neighbour BallTree

https://data.cityofnewyork.us/Environment/NYCCAS-Air-Pollution-Rasters/q68s-8qxv/about_data

# Link for median income

04.10.2026
https://www.census.gov/

# Subway stops

04.10.2026

Updated 26.08.2026

https://www.mta.info/developers

# Felonies ()

Last updated 28.4.2026
Timeframe 01.01.2024 -31.12.2025

https://data.cityofnewyork.us/Public-Safety/NYPD-Complaint-Data-Historic/qgea-i56i/about_data

# Felonies re-export (2025 only, matches sales_2025 sale year)

28.12.2026

Re-exported since sales_2025.csv sales are all from 2025 - re-filtered to LAW_CAT_CD=FELONY, CMPLNT_FR_DT between 2025 Jan 01 and 2026 Dec 31 (columns kept: CMPLNT_FR_DT, LAW_CAT_CD, Longitude, Latitude). Resides in data/feature engineering/crime/NYPD_Complaint_Data_Historic_20261228.csv.

The old 04.10.2026 export was missing a lot of backfilled 2025 complaints due to NYPD reporting lag: 117,982 felonies for 2025 in the old file vs 181,935 in this one. Use this file, not the old one, for the 2025-only crime feature.

https://data.cityofnewyork.us/Public-Safety/NYPD-Complaint-Data-Historic/qgea-i56i/about_data

# Census tracts

04.10.2026

https://data.cityofnewyork.us/City-Government/2020-Census-Tracts/63ge-mke6/about_data

# Link for property sales data (replaces scraped Zillow data due to Terms of Use)

12.12.2026

NYC Department of Finance Annualized Sales Update — official public sales records, no scraping/ToU issue. Need to join with PLUTO (via BBL) to get latitude/longitude since this dataset only has address/BBL.

https://www.nyc.gov/site/finance/property/property-annualized-sales-update.page

# PLUTO (Primary Land Use Tax Lot Output) - NOT in git (443 MB, over GitHub's 100 MB limit)

12.12.2026

Used for latitude/longitude, resarea, unitsres, numfloors and condo building lookup (condono), joined to sales via BBL.

https://data.cityofnewyork.us/City-Government/Primary-Land-Use-Tax-Lot-Output-PLUTO-/64uk-42ks

How to restore on a new computer:
1. Open the link -> Export -> CSV
2. Save it as data/listings/Primary_Land_Use_Tax_Lot_Output_(PLUTO)_20261212.csv (or update the path in dataset.ipynb)
3. The 12.12.2026 export had European number format, so dataset.ipynb reads it with decimal="," and thousands=".". If a new export uses "." for decimals, remove those two arguments.

# Link for MTA Central Business District geofence (used as the CBD/city center reference point)

29.12.2026

Official MTA geofence polygon for the Manhattan Central Business District, as legally defined by the MTA Reform and Traffic Mobility Act: the area of Manhattan south of and inclusive of 60th Street, excluding the FDR Drive and the West Side Highway/Route 9A. Used instead of a single landmark (e.g. Times Square) as the dist_to_cbd reference point - the polygon's centroid is used instead of picking one landmark. Resides in data/feature engineering/city_center/MTA_Central_Business_District_Geofence__Beginning_June_2024_20261229.geojson.

https://data.ny.gov/Transportation/MTA-Central-Business-District-Geofence-Beginning-J/srxy-5nxn/about_data
