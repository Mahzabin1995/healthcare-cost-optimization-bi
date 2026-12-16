# Optional Power BI and Tableau dashboard integration

The offline Python experiment produces CSV and PNG files without using any commercial BI product. Native Power BI and Tableau files are not supplied; the scenarios below are setup guidance and unexecuted illustrative measure definitions. No proprietary product performance or licensing claim.

## Data import

Power Query Text/CSV connector documentation: https://learn.microsoft.com/power-query/connectors/text-csv . In an authorized local Desktop setup, use Get Data → Text/CSV → select generated bi_monthly_panel.csv. Inspect delimiter and types, load as table named bi_monthly_panel. Forecast predictions, allocations, and article claim register are separate tabs/tables. Avoid multiplying the panel by joining each row with four model predictions or two targets. Read local files only; do not publish confidential data, and never upload raw patient/financial data to public dashboards.

Tableau documentation: https://help.tableau.com/current/pro/desktop/en-us/examples_text.htm . Use Text File connection for generated bi_monthly_panel.csv; ensure numeric costs, month index and identifiers. Use separate data sources or carefully defined relationships for forecast/optimization evidence. Example calculations in tableau_calculations.txt. No Tableau Public publishing is needed; optional platform requires authorized installation/license, and this integration has not been run in either app.

## Suggested original dashboard layout

1. Cost and volume overview: ratio-weighted KPI cards (total cost, margin percentage, cost per case), monthly cost stack by department and hospital filtering.
2. Workforce and procurement: aggregate overtime share, items purchased versus used, costs and resource utilization. Make the denominator explicit.
3. Forecast review: filter by target type, model, split; compare actual vs prediction for cost or case count, with an explicit held-out test label. Do not sum repeated model rows.
4. Constraint demonstration: fictional workforce/capacity allocation bars by department, no unmet fictional units; view procurement pack orders from report JSON.
5. Publication evidence: separate source claim table with page and qualifier, no mixing with generated KPI observations.

Use neutral color and readable labels. Ratio measures should be recomputed from numerator and denominator when filters change, not average row percentages. The illustrative DAX and Tableau definitions are in adjacent text files, not tested workbook code. Real dashboards must meet access control and organization-specific needs; these are research visualizations.
