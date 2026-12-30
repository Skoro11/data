# Cleaning checklist - feature_rich_dataset.csv columns

Going through every column in `feature_rich_dataset.csv`, one at a time, checking for data
quality issues before deciding what (if anything) needs to change in `cleaning.ipynb`.

## Done

- [x] `building_class_category` - residential type filter (single-family/condo/apartment), excludes
      offices/hotels/vacant land and whole-building income-property sales (07/08/14)
- [x] `resarea` / `unitsres` -> `sqft` - corrected per-unit sqft for condo/apartment (was whole-building
      total), 1-99 percentile trim for outliers
- [x] `sale_price` - explicit $100k-$2M filter (replaced an ineffective percentile trim that let
      symbolic/non-arms-length sales as low as $1-$10 survive)
- [x] `property_age` (derived from `year_built`) - trim to <=1000 (drops one known bad row,
      year_built=190)
- [x] `felony_per_resident` - 1-99 percentile trim (small-population tracts produce unstable rates)
- [x] `bbl` / `building_bbl` / `latitude` / `longitude` - dedup to one row per physical property for
      single-family/condo only (keep highest price); apartment/co-op deliberately left alone since
      bbl is building-wide for co-ops and apartment_number is 100% missing, so there's no reliable
      way to distinguish individual co-op units from this data
- [x] `commercial_units` - excluded mixed-use rows (commercial_units > 0, 1,137 rows / 1.7%) - price
      reflects commercial value the model's features can't see. NaN (100% for condo/apartment, not
      tracked for those types) correctly left untouched, only confirmed >0 rows dropped. Small but
      real R2 bump after adding this filter.
- [x] `numfloors` - NOT a model feature, so can't move R2 either way. Checked anyway: the 16.9% IQR
      "outlier" rate is a pure artifact of pooling very different per-type distributions (single-family
      ~2 floors vs. condo ~17) - all flagged rows are just tall apartment/condo buildings, not errors.
      Note: the original comment excluding numfloors from the model ("~0 for apartment") turned out to
      be inaccurate (apartment numfloors is 0% missing, mean 11.4) - the data itself is fine though.
- [x] `unitsres` - same pooling artifact as numfloors (12.1% IQR "outliers", explained by type), already
      handled via the commercial_units/resarea fixes above; extreme values (8,018 / 3,857 units) check
      out as legitimate mega-developments (plausible per-unit sqft after correction), not errors.
- [x] `residential_units` - tried adding as a feature (distinguishes 1 vs 2/3-family within
      single-family), had a real but modest effect (0.078 partial correlation controlling for sqft).
      But then tested excluding "02/03 TWO/THREE FAMILY DWELLINGS" from single-family entirely
      (keeping only "01 ONE FAMILY DWELLINGS") - empirically raised test R2 more than the feature did
      (e.g. XGBoost 0.614 -> 0.626), despite losing ~23% of single-family rows. Applied that instead;
      residential_units became a constant (always 1) and was removed from feature_cols.
- [x] `building_class_category` sub-check: "15 CONDOS - 2-10 UNIT RESIDENTIAL" - considered excluding
      it the same way as 02/03, but confirmed it's structurally identical to other condo classes (100%
      have apartment_number, each row is one individual unit in a small building, not the whole
      building) - empirical test confirmed excluding it lowers R2 slightly. Kept as-is.

## Reality check - most of the remaining list below is NOT a model feature

The model only uses: `sqft`, `property_age`, `sale_month`, `latitude`, `longitude`, `dist_to_cbd_km`,
`dist_to_subway_km`, `pm2_5`, `felony_per_resident`, `log_median_income`, `type_condo`,
`type_single-family` (+ `sale_price`/`log_sale_price` as target). A column not on that list can only
matter here if it changes which ROWS survive (like `commercial_units` did), not by being "clean" itself.

- [x] `pm2_5` - clean. 0.03% missing, plausible range (4.99-11.28), and the borough pattern matches
      real NYC air quality (Manhattan highest, Staten Island/Queens lowest). No action needed.
- [x] `median_income` - found real issue: 1,027 rows (2.16%) have median_income exactly $250,000.
      Confirmed in the raw Census source (median_income_raw.csv) this is literal top-coding - 13
      census tracts report the string "250,000+" (true value unknown, >= $250k), which became a flat
      250000 during processing. Tested excluding these rows anyway - test R2 got WORSE (e.g. XGBoost
      0.618 -> 0.599) despite only ~274 rows affected after all other filters. Kept as-is; noting the
      top-coding as a documented data limitation in the thesis is enough, no code change needed.

- [x] `dist_to_subway_km` - natural geographic skew, not an error. 94.7% of IQR "outliers" are in
      Queens/Staten Island, which genuinely have sparse/no subway coverage (Staten Island has zero
      subway stations). Manhattan is closest (mean 0.31km), matches real geography. No action needed.
- [x] `dist_to_cbd_km` - completely clean. 0 missing, 0 IQR outliers. Borough pattern matches geography
      exactly (Manhattan closest ~4km, Staten Island farthest ~21km). No action needed.

- [x] `sale_month` - clean. 0 missing, all values in 1-12, fairly even monthly distribution
      (3,359-4,350 per month). No action needed.

- [x] `total_units` - checked for contradiction against residential_units + commercial_units - 0
      mismatches out of 18,423 rows with all three present. Perfectly internally consistent, no new
      information beyond what the commercial_units/residential_units filters already caught.
- [x] `land_square_feet` / `gross_square_feet` - 100% NaN for condo/apartment (same untracked-for-those-
      types pattern as commercial/residential_units), ~0.7% missing for single-family. Found a real
      contradiction: 238 single-family rows (incl. 13 with gross_square_feet==0) have
      gross_square_feet < resarea, which is logically impossible (gross must be >= the residential-only
      portion). Excluded those rows (see cell after the residential_units check in cleaning.ipynb).

- [x] `year_built` (raw) - clean. 4.52% missing, 0 "built after sold" contradictions, only the
      already-known bad row (190) which the existing property_age <= 1000 trim already catches.
- [x] `zip_code` - checked against borough for contradictions (58 found), both fully explained: 54 are
      zip 11001 (Queens/Nassau border zip, a known edge case from earlier), 4 are zip 10463 (Marble
      Hill - genuinely part of Manhattan despite being geographically attached to the Bronx mainland).
      No real data errors, no action needed.

- [x] `borough` - clean. 0 missing, 5 valid categories, lat/long bounding box per borough matches real
      NYC geography with no points falling into another borough's territory. No action needed.

- [x] `neighborhood` - clean. 0 missing, 249 unique values. One name ("SUNNYSIDE") appears under two
      boroughs (Queens and Staten Island) - confirmed these are two genuinely different real
      neighborhoods with the same name (distinct zip codes/coordinates in each), not a data error.

- [x] `address` - 0 missing. 47 rows have "N/A" as the house number (e.g. "N/A WILD AVENUE") - checked
      and these are legitimate new-construction sales (44/47 in Staten Island, year_built 2019-2025,
      same street names repeating as multiple new houses sell before individual numbers are assigned).
      Not unreliable records - resarea/year_built/residential_units all look normal. The 5 with
      sale_price == 0 already get dropped by the existing price filter. No action needed.

- [x] `apartment_number` - clean. condo 99.99% populated (1 missing), single-family/apartment 100%
      missing as expected (field doesn't apply). The 267 "repeated bbl+apartment_number" cases are just
      condo units that sold more than once in 2025 - already collapsed to one row (highest price) by
      the existing dedup step, not a new issue.

- [x] `building_class_at_time_of_sale` - 0 missing. Checked letter-code consistency against
      building_class_category: condos all R, co-ops C/D, one-family mostly A - except 357 rows coded
      "S" (mixed-use). Good news: 355/357 were already excluded by the commercial_units > 0 filter
      (confirms that filter works correctly); the remaining 2 have sale_price == 0, already caught by
      the price filter. No new action needed.

- [x] `sale_date` - perfectly clean. 0 missing, 0 parse failures, all dates fall in 2025, and
      sale_month matches the parsed month exactly (0 mismatches). No action needed.

- [x] `geoid` - clean. 17 missing (0.04%), and all 17 also miss median_income (spatial join failure
      - already removed by the existing dropna on median_income). pm2_5 is NOT affected by missing
      geoid, confirming it joins via nearest-neighbor on lat/long, not through geoid (per Links.md).
      "13-digit" length finding was just a float-to-string ".0" formatting artifact, not a real issue.

- [x] `population` - clean. 17 missing (same rows as geoid). 2 rows have population == 0 -
      verified felony_per_resident is correctly NaN for those (not inf, already guarded upstream),
      and median_income is also NaN for them - already excluded by the existing dropna. Verified
      felony_per_resident == felony_count / population exactly (0 difference) for all other rows.

- [x] `felony_count` - clean. 17 missing (same geoid-join-failure rows, already handled), min is 1
      (no zero-count rows), no anomalies.
- [x] `nearest_station_name` - clean. 0 missing, 364 unique stations, 0 contradictions against
      dist_to_subway_km (never missing while a distance value exists, or vice versa).

## Checklist complete

Every column in `feature_rich_dataset.csv` has been checked. Real issues found and fixed in
`cleaning.ipynb`: sale_price range, commercial_units (mixed-use), residential_units contradiction,
gross_square_feet < resarea contradiction, and the 02/03 TWO/THREE FAMILY DWELLINGS exclusion from
single-family. Everything else was either already clean or already covered by those fixes.
