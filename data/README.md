# Dataset description and provenance

## Original paper

Section III (printed pp. 84–86) describes mixed-method analysis: secondary hospital-level financial and operational data across fiscal years, deidentified records, publicly available financial statements, unspecified healthcare analytics databases and industry case records, and qualitative examples. Metrics include operating margins, cost per patient case, supply spending, workforce scheduling and procurement. Figure 2 description at p. 86 reports 450,000 financial entries, 75,000 staffing records and 60,000 procurement transactions. No original records, accessions, hospital names, data dictionaries, exact inclusion criteria, original time span for all records, executable preprocessing or original regression train/test splits are given. The article reports three years of budget data for one forecast analysis; it does not provide those rows.

No original dataset has been downloaded or used. The published counts are not recreated or presented as companion sample sizes.

## Independently generated fictional panel

Default seed 42; 6 fictional hospital IDs, 4 departments (emergency, general, ICU, surgery), 72 numbered monthly periods, 1,728 rows per source. The four tables are joined at unique hospital/department/month keys (6,912 source-table rows, 1,728 resulting panel rows). Keys do not contain real facility or person names. Original datasets and optional public sources are separate from this demonstration.

| Table | Fields (along with common keys) |
|---|---|
| financial | labor_cost, procurement_cost, facility_cost, revenue; fictional currency units |
| staffing | regular_hours, overtime_hours, work_hours, hourly_rate; synthetic aggregate activity |
| procurement | items_used, items_purchased, unit_price; one generic aggregate consumption category |
| flow | cases, requested_bed_days, bed_day_capacity, occupied_bed_days, overflow_bed_days; fictional activity proxies, not actual admissions or care |

Each group draws a fictional hospital scale from Uniform(0.8,1.25). Volume parameters vary by department; monthly Poisson counts use a trend, sinusoidal seasonality, autocorrelated random component. Capacity is 30 arbitrary bed-day intervals per baseline bed count; requested bed-day proxy uses fictional cases times department-specific stay multiplier and noise. Occupied proxy capped at capacity, overflow is remainder. Workforce useful-hour proxy based on case count and arbitrary workload multiplier; overtime is remaining need after regular cap. Synthetic prices trend with time; procurement quantities equal usage plus random excess. Facility cost includes baseline capacity and modeled overflow expense, revenue uses fictional per-case rates. These assumptions are chosen only for reproducible software experiments, not based on real hospital statistics. No individual record, diagnosis, medical data, billing claim, or staff identity exists.

### Data quality

Source primary keys must be unique and complete. Require finite nonnegative fields, integer nonnegative month, exact matching keys across all sources, labor-hour balance (regular + overtime = work hours), purchased >= used, occupied <= capacity, and occupied + overflow = requested. Compute total cost as sum of only three nonoverlapping categories. Operating amount = revenue − total cost. Invalid input raises an explicit exception.

### Prediction dataset

After sorted panel construction, for each hospital/department and current month t >= 12, construct 14 numeric predictors and two categorical identities. Current cost/cases, lag1, trailing mean3, target-month prior-year observations (t−11), current overtime/procurement/overflow, current month index and known next-month seasonality sin/cos. Targets are cost(t+1) and cases(t+1). No future realized cost, case count, other feature values or labels are predictors. Each group has 59 windows at 72 months: 24 groups × 59 = 1,416 windows. The one-step rolling setup may observe actual prior months from earlier in the held-out interval, as would be available at the forecast origin; model fits never re-use holdout samples.

Train target months 13–47 (840 rows); validation 48–59 (288); test 60–71 (288). Same hospitals throughout, testing future periods rather than unseen hospitals. StandardScaler and OneHotEncoder fit inside training-only pipelines. Selection on validation MAE across four predetermined candidates; independent test not used to select the model. Data is entirely fictional and does not quantify transfer to real hospital costs.

## Optional public source for real follow-up

- **Hospital Provider Cost Report:** https://data.cms.gov/provider-compliance/cost-reports/hospital-provider-cost-report ; official methodology https://data.cms.gov/resources/hospital-provider-cost-report-methodology . A public-use subset of the Healthcare Provider Cost Reporting Information System (HCRIS), organized by CMS Certification Number and annual reporting period. Includes facility characteristics, utilization, charges/cost-center items, Medicare settlement and financial statement measures. Apply exact data dictionary/period/version, handle reporting anomalies and duplicate amendments, standardize fiscal-year periods and currency; no monthly staffing or individual supplier transaction details.
- **Full CMS Cost Reports:** https://www.cms.gov/data-research/statistics-trends-and-reports/cost-reports . CMS-2552-10 hospital cost report financial/operational extract (report, numeric and alphanumeric files). Use source documentation and fiscal-year archives; aggregate reported values carefully. The source explicitly warns against attributing interpretations to CMS.
- **Optional source for multi-institution safety/quality evaluation:** use only approved, suitable official outcome sources with appropriate time/geography alignment and reviewed definitions; no actual quality dataset or adapter is included.

These sources are verified as relevant independent follow-up options, not claimed as the original article's sources. No public source or restricted data has been used or rehosted. Real-data implementation would require a separate, approved study, not silent substitution. Historical cost reports are annual snapshots, cannot simply be interpolated into monthly operations, and do not support staffing actions or clinical safety inference.

## Paper claim register

`paper_claims.csv` preserves 17 selected attributed rows, including three reported data-size counts, results/ranges and overlap qualifiers. The evidence module validates formats, finite ranges and page labels. This register is not a training dataset or a revalidated result.
