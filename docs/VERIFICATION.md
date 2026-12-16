# Actual local verification

Re-verified December 16, 2026 in a fresh virtual environment on Windows 11 using Python 3.11.9 (the original bundle recorded 3.12.16), NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, Matplotlib 3.10.8. Dependencies were pinned from requirements.txt; coverage.py 7.18.0 added. No network, real hospital data or licensed BI platform was used.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest discover -s tests -v
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m health_finance.run --synthetic --config config/demo.json --output runs/demo
python -m compileall -q health_finance tests
```

25 tests passed, including end-to-end run and artifact checks. Tests exercise deterministic generation, data validation, one-to-one joins, invalid/missing keys, resource balances, KPI aggregation, future mutation leakage safety, seasonal alignment, temporal partitioning, validation-based selection, optimizer constraints and infeasibility, supplier eligibility, financial arithmetic and evidence register provenance. Measured line+branch coverage of package `health_finance` with coverage.py: **89%** (data 94%, forecast 91%, optimization 89%, run 88%, scenario 80%, evidence 77%). All 25 tests pass; every figure and table below was re-measured in this run and matched the bundle's recorded values.

## Observed full default synthetic benchmark

Seed 42; 6 fictional hospitals × 4 units × 72 months = 1,728 panel rows, 1,728 rows each in financial/staffing/procurement/flow (6,912 source rows). 1,416 complete forecast windows (840 train, 288 validation, 288 test). 17 separately attributed paper-claim rows. Prediction forecasts on identical held-out target intervals.

### Total cost forecasting, held-out synthetic months

| Model | MAE | RMSE | WAPE % |
|---|---:|---:|---:|
| Persistence | 10,436.22 | 12,701.06 | 9.73753 |
| Seasonal naive | 11,289.63 | 14,036.58 | 10.53380 |
| Ridge (validation-selected) | 7,736.06 | 9,612.12 | 7.21813 |
| Random forest | 9,164.40 | 11,234.51 | 8.55086 |

### Case volume forecasting, held-out synthetic months

| Model | MAE | RMSE | WAPE % |
|---|---:|---:|---:|
| Persistence | 28.18056 | 36.37192 | 9.61144 |
| Seasonal naive | 29.38194 | 39.56763 | 10.02120 |
| Ridge (validation-selected) | 21.09451 | 28.12511 | 7.19463 |
| Random forest | 23.06717 | 30.17075 | 7.86744 |

These synthetic results are a single seeded experiment on same-site future months. They do not validate the article's 18/21% forecast-error reduction percentages, quantify causal impact, or predict real patient volume.

### Observed fictional integer allocations

The selected model's predictions at fictional-01, target month 71, for emergency, general, ICU and surgery were approximately 512.37, 285.18, 104.08 and 222.41. These serve only as a fictional demand proxy. No actual facility, patient or employee information.

- Workforce blocks: 151 requested; 120 regular; 31 supplemental; zero external and unmet. Objective 4,995 vs intentionally simple feasible comparison 8,100 fictional currency. These are model objective values for an illustrative instance, not measured savings.
- Flow capacity blocks: 115 requested, 97 regular, 18 supplemental, zero external and unmet. Objective 2,660 vs deliberately simple feasible comparison 8,050. No clinical throughput or bed-days saved is asserted.
- Procurement: 563 fictional units required, 20 starting, 544 acquired (42 packs of 12 from eligible A and 4 packs of 10 from eligible B), 1 remaining, no unmet; 4,382 purchase cost and 0.5 holding cost, total 4,382.5. Ineligible supplier C received zero orders. No supplier or purchasing advice.
- Hypothetical three-year undiscounted net low/middle/high: -31,000, 14,000, 59,000 fictional currency, using arbitrary assumptions; not measured return.

Portfolio KPI examples: total fictional cost 162,647,573.63, revenue 181,991,999.82, 467,138 cases, weighted cost per case 348.18, margin 10.629%, utilization proxy 54.898%. These are aggregated across all synthetic periods and facilities, not a real hospital benchmark.

Generated outputs: four source CSVs, consolidated panel, KPI table, prediction table, allocation plan, attributed separate paper claim CSV, report JSON and four PNG plots. Verified nonempty; four PNGs opened for integrity check. No real healthcare data or original Power BI/Tableau workbooks.

## Untested or unavailable

Original raw data, primary code and model configuration; actual BI platform execution or comparison (DAX/calculations are illustrative); real-world financial or clinical validation, repeated seeds, mixed clinical/operational decisions, production or security certification. Actual individual role confirmation and software licensing approval were not performed; no licence is assigned. Do not assert these as complete.
