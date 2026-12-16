# Technical architecture and methodologies

## Mapping from study to new implementation

The publication first describes baseline descriptive profiles, then regression forecasting and cost-benefit scenarios incorporating labor, procurement and patient flow, with visual analytics in Power BI/Tableau and qualitative case triangulation. It does not specify an original algorithm architecture precisely. The independently written source uses common open Python ML and integer-optimization algorithms.

## Integration and KPI equations

All amounts in fictional currency. Cost = labor + procurement + facility. Margin amount = revenue − cost. Margin percent = 100 × (sum revenue − sum cost)/sum revenue, cost per case = sum cost/sum cases, overtime share = sum overtime hours/sum work hours, procurement excess share = sum(purchased − used)/sum purchased, utilization proxy = sum occupied bed-days/sum bed-day capacity. Return null for zero denominators. Do not average ratios across groups unless explicitly weighted. The panel validates one-to-one joins and resource balances; no imputation or silent dropping of mismatched rows.

## Regression pipeline

Forecast target y(t+1) for each group from past-only features; full panel has 2 IDs and 14 numeric predictors. Known target calendar seasonality is allowed, actual future data are excluded. Ridge regression minimizes squared residuals plus alpha×squared coefficient norm (alpha=10). Numerical standardization and categorical one-hot encoding fit on training only; unrecognized categories handled by encoder. Forest estimates pair of separate targets via 100 trees per model, minimum leaf sample 5, random seed 42, single worker. No hyperparameter search performed.

Two baselines: persistence y(t); seasonal naive y(t−11), which is value at target month's index minus 12. Fixed model candidates chosen by validation MAE; report all independent test candidate scores. Prediction lower bound zero. WAPE = 100 sum|y−hat_y|/sum|y|, null if denominator zero; MAE = mean|y−hat_y|; RMSE = sqrt(mean(y−hat_y)^2). No average error from the article is inferred; no significance claim, prediction interval, calibration or generalization to unseen sites. Correlated department/time windows require appropriate clustered inference in a larger real experiment.

## Constrained integer models

Solver: SciPy mixed-integer linear programming (HiGHS via scipy.optimize.milp), https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html . All allocation decision variables integer; solver success and numerical feasibility checked before returning. No fallback that silently permits missing coverage.

### Generic workforce and capacity allocation

For each department i, choose nonnegative integers x_i (regular), y_i (supplemental), z_i (external), objective minimize sum(c_r x_i + c_s y_i + c_e z_i). Coverage x_i+y_i+z_i=d_i for synthetic requirement d_i. Individual lower/upper limits on x/y/z, shared sum x_i≤B. Fictional per-block costs ordered c_r≤c_s≤c_e; budget is count of blocks not dollars. All demand covered exactly. Workforce block demand = ceil(predicted cases/10) plus roughly one-third supplemental workload using simple fictional assumptions. Capacity block demand = ceil(predicted cases/10). Workforce shared regular budget floor(80% total demand), per-unit minimum regular floor(d_i/3); capacity regular budget floor(85%). Supplemental cap around half remaining block demand; external cap d_i. Fictional unit prices workforce 30/45/65, capacity 20/40/70. Comparison is deliberately simple and feasible: regular minimum, remainder external (workforce); all external (flow). It is not observed historical inefficiency. No real ratios, safe staffing or patient discharge decisions are encoded.

### Procurement

For fictional supplier j, order integer packs q_j and binary activation z_j. Minimize sum(price_per_pack_j × q_j + fixed_fee_j × z_j) + holding_price × ending stock; ending stock = initial stock + sum(pack_j×q_j) − demand. Constraints stock + orders ≥ demand, q_j≤cap_j z_j, z_j≤q_j, eligible supplier caps only. The model does not assume supplier C is eligible; it never gets an order. This is static one-period procurement modeling, no inventory decay, lead-time uncertainty, actual service level, regulations or commercial recommendation. Demand proxy = ceil(sum forecast cases/2), starting stock 20. Fictional price inputs are in code. The returned end stock and objective are verified; infeasible order problems fail explicitly.

### Scenario arithmetic

Independent nonoverlapping baseline cost buckets 250,000 labor, 100,000 procurement, 150,000 facility; low/mid/high hypothetical reductions 2%/5%/8% applied equally, setup 25,000, annual run cost 12,000, horizon three years. Annual avoided cost = sum(cost_i×rate_i), net = avoided minus operating cost, undiscounted horizon net = horizon×annual net − setup, simple payback = setup/net if net>0, else null. These rates are NOT derived from the original outcomes and scenario results are not added to the integer objectives to avoid double-counting. This is a hypothetical arithmetic illustration, not measured economic impact.

## BI outputs

Single long-form panel and separate KPI table, predictions, allocations and evidence. Join only on explicit appropriate keys and avoid multiplying financial rows with long-form model predictions. Use Python plots offline. Power BI/Tableau optional setup instructions and definitions in bi/; no native workbook or actual commercial-platform comparison is claimed. A production dashboard requires access controls, source-quality monitoring, permissioned workspaces, validated models and separate care-quality indicators.

## Limitations and responsible deployment

This is a fabricated-data experiment, not historical authors' code. The paper's dataset counts, case materials and regression details cannot be independently reproduced. Real hospital forecasts need code/data access, same forecast origin and validation protocol, baseline definitions, external/temporal validation, uncertainty, sensitivity, quality metrics, privacy and clinician/administrator review. An optimization that satisfies abstract tokens does not guarantee actual coverage, staffing compliance or patient safety. Avoid acting on fictional solution numbers.
