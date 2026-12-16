# Cost-Effective Healthcare Operations: BI Financial Modeling and Optimization

**An offline, reproducible research companion for healthcare cost analytics, forecasting and constrained operational planning**

Healthcare business intelligence is particularly valuable when financial and operational records can be reconciled, forecast transparently, and translated into carefully constrained planning scenarios. This project turns the concepts of a published study into executable demonstrations of financial data integration, cost and volume forecasts, workforce allocation, procurement, capacity planning, and BI-compatible reporting.

> This is newly developed research companion software inspired by the publication. It uses independently generated fictional data, is not the original historical source code, does not reproduce the paper's quantitative outcomes, and is not a staffing, procurement, patient-care or investment recommendation.

## First-author research spotlight: Mahzabin Binte Rahman

**Mahzabin Binte Rahman — Student Researcher, Trine University**, is the first-listed and first author of this research publication. Her printed affiliation is Master of Science in Business Analytics, Trine University, Detroit, Michigan, USA. Her lead position in the published author list is documented by the article and journal.

Her research in business analytics addresses a significant challenge for healthcare organizations: making financial and resource-utilization information accessible for informed, sustainable operational planning. The paper examines how BI tools, forecasting, cost-benefit analysis and operational efficiency can be brought together rather than treated as disconnected business functions. As the first author of an interdisciplinary collaborative study, her documented research record provides a strong foundation for transparent, reproducible follow-up work.

- [GitHub profile](https://github.com/Mahzabin1995) (researcher link supplied by requester)
- [Google Scholar profile](https://scholar.google.com/citations?user=2YdyhAoAAAAJ&hl=en) (researcher link supplied by requester)
- [ORCID](https://orcid.org/0009-0009-7325-6860) (listed on publisher page)
- [Published article](https://doi.org/10.37547/ijmsphr/Volume06Issue10-06)
- [Publisher page](https://ijmsphr.com/index.php/ijmsphr/article/view/223)

The first-author position is verified. The article does not assign individual coding, framework-design, analysis or writing roles; those need authentic confirmation before being asserted. See [contribution notes](docs/CONTRIBUTIONS.md). All five original authors receive credit.

## Research publication

Rahman, M. B., Ahmad, S., Kanojiya, S., Yasin, M., & Hasan, M. (2025).
*Cost-Effective Healthcare Operations: Financial Modeling and Optimization Using Business Intelligence Tools*.
International Journal of Medical Science and Public Health Research, 6(10), 80–106.
Published 25 October 2025; submitted 28 August 2025; accepted 19 September 2025.
DOI: [10.37547/ijmsphr/Volume06Issue10-06](https://doi.org/10.37547/ijmsphr/Volume06Issue10-06).

### Why this research matters

- Financial and operational data are often isolated; combining them around traceable time and department keys supports better analysis.
- Regression-based forecasts can provide interpretable alternatives to static budget assumptions and simple persistence baselines.
- Workforce resources, procurement and capacity are interconnected operational considerations, but must not be changed on cost alone.
- BI dashboards help communicate evidence, uncertainties and decision tradeoffs. Clinical quality, employee well-being and patient safety need separate validated evidence and human oversight.

This repository explores these ideas; it does not establish healthcare or clinical outcomes.

## Article methodology vs. companion implementation

| Original study | Independent companion |
|---|---|
| Mixed-method secondary financial modeling and qualitative case evidence, Section III | Independently generated monthly data and a source-claim register |
| Figure 2 description reports 450,000 financial entries, 75,000 staffing records, 60,000 procurement transactions | 6 fictional hospitals × 4 departments × 72 months; 1,728 rows per source table |
| Regression forecasting and time-series analysis | Next-month cost and volume forecast with Ridge, random forest, two simple baselines |
| Workforce, procurement, and patient-flow financial modeling | Three constrained integer allocation demonstrations with post-solve feasibility checks |
| Power BI and Tableau dashboards and qualitative comparative assessment | Open CSV exports, Python figures, and illustrative DAX/Tableau measure definitions; commercial tools not executed |
| Cost-benefit and financial modeling | Transparent three-scenario arithmetic using independent fictional values |

The paper does not identify original dataset accessions, supply the reported source records, reveal exact regression equations, forecast error definition, training split/hyperparameters, platform workbook files, or original code. It describes regression but not a specific deep learning architecture. The companion supplies newly documented, testable methods instead of inventing missing historic artifacts.

## Companion architecture

```mermaid
flowchart TD
  F["Synthetic financial ledger"] --> J["Validated hospital + department + month join"]
  S["Synthetic staffing detail"] --> J
  P["Synthetic procurement detail"] --> J
  C["Synthetic flow and capacity detail"] --> J
  J --> K["Aggregated KPI calculations"]
  J --> W["Past-only temporal features"]
  W --> T["Chronological train · validation · test"]
  T --> M["Ridge · random forest · naive baselines"]
  M --> E["Held-out forecast evaluation"]
  M --> O["Validation-selected case demand proxy"]
  O --> A["Integer workforce · procurement · capacity problems"]
  A --> V["Feasibility checks and scenario summaries"]
  K --> B["BI-ready CSVs and plots"]
  E --> B
  V --> B
  X["Paper claim register"] --> Y["Separate source-reported evidence"]
```

Each model and optimization module is explicit and runnable without an external server. The conceptual mapping derives from the article's financial integration, forecasting and three optimization domains. The design diagram is independently authored for this companion; it is not a copied figure.

## Offline setup

The runtime needs Python and the dependencies in `requirements.txt`. No real data, paid BI account or web service is required. Tested on Python 3.11.9 (original bundle: 3.12.16).

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m health_finance.run --synthetic --config config/demo.json --output runs/demo
```

The package installation may require access to a package repository. For an authorized air-gapped deployment, prepare platform-compatible wheels in advance:

```bash
python -m pip download -r requirements.txt -d wheelhouse
# Transfer wheelhouse to the offline system:
python -m pip install --no-index --find-links wheelhouse -r requirements.txt
```

Use a new output directory per run; the CLI refuses to overwrite files. No confidential data is written. Generated runs are ignored by Git. The default experience is all local Python, so even if Power BI or Tableau is not installed the core run is complete. Optional BI imports require separately installed/authorized clients.

## Data sources and training protocol

- **Original article:** secondary hospital financial and operational data, including margin, cost per case, supply-chain spending, scheduling and procurement. Figure 2 reports the input counts above; exact sources and files are not provided.
- **New simulation:** seed 42, 6 hospitals, 4 departments, 72 monthly periods, 4 independently generated but internally reconciled source tables, each 1,728 rows. The model panel contains 1,728 unique hospital–department–month rows; 6,912 source rows across all four inputs.
- **Optional public follow-up data:** [CMS Hospital Provider Cost Report](https://data.cms.gov/provider-compliance/cost-reports/hospital-provider-cost-report), [CMS HCRIS Cost Reports](https://www.cms.gov/data-research/statistics-trends-and-reports/cost-reports). These are real annual hospital-level measures; they are not identified as the original paper dataset and were not used here. Annual data cannot supply monthly staffing, procurement or clinically verified patient-level information without additional sources.

See [data documentation](data/README.md) for exact schemas, generating rules, public links, and constraints.

| Partition | Target month index inclusive | Windows |
|---|---|---:|
| Training | 13–47 | 840 |
| Validation | 48–59 | 288 |
| Test | 60–71 | 288 |

One-step rolling-origin forecasts use only data known by current month, target month-of-year features which are known in advance, stable fictional identity and historical costs/volume. Fit preprocessing and estimators on training only. Select each target's model by validation MAE; report all fixed-model test results. Existing hospitals appear across chronological partitions by design; this is forecasting future months of the same simulated hospitals, not external site generalization. No multi-step forecast, clinical prediction or causal claim.

Learned models: Ridge (alpha 10) and RandomForestRegressor (100 trees, min leaf size 5, seed 42). Compare persistence and target-month prior-year observation. Evaluation: MAE, RMSE and WAPE (weighted absolute percentage error). Predictions are nonnegative. See [technical design](docs/TECHNICAL_DESIGN.md).

## Optimization framework

- **Workforce:** cost-minimize generic fictional service-block capacity while meeting every forecast-derived requirement, bounded regular/supplemental/external capacity and per-unit minimum regular coverage.
- **Procurement:** integer order packs and supplier activation with fixed fees, eligibility, lot capacity, stock, demand and holding cost; all fictional units covered.
- **Flow capacity:** integer allocations across four departments with shared regular capacity budget and bounded supplemental/overflow capacity; no admission, discharge or patient placement recommendation.
- **Cost-benefit sensitivity:** independent hypothetical nonoverlapping cost buckets, startup and recurring costs, three assumptions; no actual ROI assertion.

The SciPy MILP solver must finish successfully and each result is checked for integrality, bounds and constraints. Infeasible inputs raise an error; do not bypass limits or silently allow unmet demand. The demo has no actual staffing safety standards, labor regulations, supplier risk validation, real bed constraints, patient acuity or clinical throughput outcome. These are computational examples for research, not operational plans.

## BI dashboards and outputs

The complete offline CLI exports:
- `synthetic_financial.csv`, `synthetic_staffing.csv`, `synthetic_procurement.csv`, `synthetic_flow.csv`: individual generated source tables.
- `bi_monthly_panel.csv`: reconciled input metrics and amounts, one row per hospital/department/month.
- `bi_monthly_kpis.csv`: ratio-safe grain-level indicators.
- `forecast_predictions.csv`: per-target, per-model and split-level predictions; not an additional training table.
- `allocation_plan.csv`: synthetic workforce and capacity plans for selected fictional hospital/forecast month.
- `report.json`: versioned manifest, aggregated KPIs, forecast metrics, solver outputs, procurement scenario, cost-benefit assumptions.
- `cost_trends.png`, `cost_forecast.png`, `forecast_comparison.png`, `optimization_scenarios.png`: four original Python charts.
- `paper_claims_separate.csv`: attributed article counts and reported outcomes, separate from predictions.

Optional [BI integration and KPI measures](bi/README.md) explains how to import the CSV into Power BI or Tableau and calculate ratios with consistent aggregation. Example DAX and Tableau definitions are supplied as text; no proprietary workbook or platform comparison was executed.

## Paper-reported evidence — not our measured results

Reported article pp. 86, 93–94: 450,000 financial entries, 75,000 staffing records and 60,000 procurement transactions (Fig. 2 description); forecast-error reductions of 18% (Power BI) and 21% (Tableau); example overtime decrease of 14% over six months; labor cost per case decrease of 9%; procurement costs down 7–11%; first-year operational waste down 8–12%. Source data, definitions, uncertainty and counterfactual analysis are unavailable. These are reported outcomes with qualifiers, not a validated head-to-head product benchmark or this companion's metrics. See [paper evidence notes](docs/PAPER_EVIDENCE.md) and [claim register](data/paper_claims.csv).

## Actual synthetic verification

In the default run, 25 tests passed (89% measured line+branch coverage); the full run generated 1,728 reconciled panel rows and 1,416 forecast windows. Validation MAE selected Ridge for both targets. On held-out synthetic months, total-cost Ridge MAE was 7,736.06 fictional currency units and WAPE 7.22%; case-volume Ridge MAE 21.09 fictional cases per unit-month and WAPE 7.19%. The three constrained optimization problems solved with zero unmet fictional units. Allocation costs are scenario objectives, not observed savings. See [recorded verification](docs/VERIFICATION.md) for all model results and infeasibility tests.

## Responsible use

No patient data, real clinical targets, actual employee schedules, regulated personnel decisions, real purchasing decisions or recommendations to reduce care. Do not operationalize these illustrative constraints. Financial outcomes alone cannot establish care quality, employee well-being or patient safety. Real evaluations require authorized institution-specific data, verified staffing/quality constraints, measured uncertainty, external and prospective validation, ethics/privacy review, user testing and domain oversight. No product, regulatory, clinical, privacy or production security certification is claimed.

## Citation and licensing

Cite the original five authors via [CITATION.bib](CITATION.bib) and acknowledge this separately generated research companion when actual repository authorship and release are established. The article is CC BY 4.0; the software's rights and licensing must be authorized separately. No attribution or license is assigned on behalf of others. Keep real contributions and repository history authentic.
