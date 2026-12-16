# Paper evidence and provenance

Source: supplied 27-page article, journal pp. 80–106. Metadata verified against publisher https://ijmsphr.com/index.php/ijmsphr/article/view/223 ; DOI https://doi.org/10.37547/ijmsphr/Volume06Issue10-06. The article is CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). This is an attributed paraphrase, not reproduction of the full paper.

| Section / journal page | Main content | Independent response |
|---|---|---|
| Abstract / Introduction 80–82 | Rising costs, data fragmentation, BI-enabled financial decisions | Motivation and panel design |
| Literature Review / Fig. 1 82–84 | Cost, modeling, BI, optimization, value-based care, barriers | Context and limitations |
| Section III, Fig. 2 84–86 | Mixed methods, secondary anonymous financial/operations data, descriptive baseline, regression, cost-benefit and qualitative triangulation | New data generator, forecast, scenario arithmetic |
| Section IV 86–88 | Financial modeling and dashboard integration using Power BI/Tableau | BI-compatible panel, formulas, plots |
| Section V / Fig. 3 88–90 | Workforce, procurement, patient flow and optimization | Bounded integer allocation illustrations |
| Section VI / Fig. 4 90–92 | Discussion, comparative BI benefits and tradeoffs | Responsible platform limits, no native benchmark |
| Section VII 92–95 and Fig. 5 | Narrative outcome metrics and forecast error trends | Page-traced claim register, no recomputation from missing records |
| Section VIII 95 onward | Secondary data limitations, organization range, nonclinical measures, technology barriers, limited long-term assessment | Transparent scope, follow-up data and validation path |
| Section IX and References | Conclusions, recommendations, future research and bibliography | Full primary citation, separate software provenance |

## Original design

Quantitative and qualitative mixed methods. The paper describes multi-fiscal-year, anonymized hospital/health-system measures (margins, cost per case, supply spending, staff schedules, procurement). Data collected from publicly available financial statements, unspecified databases and industry-related case records; clinical individual-level records not used. Figure 2 description says 450,000 financial entries, 75,000 staffing records and 60,000 procurement transactions. Descriptive baseline plus predictive regression, cost-benefit evaluation, dashboards in Power BI/Tableau, comparison of integration/usability/scalability/visualization/financial effects, and triangulation with case evidence. No original code, full dataset accessions, raw rows, case identifiers, exact split, regression coefficients, forecast metric denominator, hyperparameters, dashboard workbook, uncertainty or counterfactual validation are provided.

## Selected article-reported results

| Paper metric | Reported value | Page | Qualification |
|---|---:|---:|---|
| Financial entries | 450,000 | 86 | Figure 2 description, no file supplied |
| Staffing records | 75,000 | 86 | Figure 2 description |
| Procurement transactions | 60,000 | 86 | Figure 2 description |
| Power BI forecast-error reduction | 18% | 93 | Metric details unavailable |
| Tableau forecast-error reduction | 21% | 93 | Metric details unavailable |
| Overtime expenditure excess in nonpredictive schedules | 12–15% | 93 | Departments in reported comparison |
| Overtime decrease | 14% | 93 | One hospital, six months |
| Labor cost per patient decrease | 9% | 93 | Reported across institutions |
| Excess annual consumable procurement over use | 22% | 93 | Selected consumables at one institution |
| Reported procurement savings | nearly 11% | 93 | Same category after demand forecasting |
| Procurement expenditure decrease | 7% | 93 | Contract renegotiation in a fiscal year |
| Excess average stay over forecast | >1.8 days | 93 | One hospital |
| Temporary overflow-ward cost decrease | 10% | 93 | Peak times |
| First-year operational waste decrease | 8–12% | 94 | Reported summary |
| Labor cost per case decrease | 9% | 94 | Summary overlapping p. 93 |
| Procurement cost decrease | 7–11% | 94 | Summary overlapping examples |
| Forecast accuracy improvement | nearly 20% | 94 | Metric definition unspecified |

These different units, circumstances and overlapping summaries cannot be added or pooled. The article describes improved quality/satisfaction indicators but notes that direct clinical outcomes, patient safety and employee satisfaction were not measured (p. 96 discussion of limitations), so it does not establish clinical safety or causal benefits. Statements that use "significant" must not be inflated into statistical significance without p-values or study-level data. The article does not report a controlled current commercial product benchmark. The companion cannot independently confirm the published percentages.

## Source-linked examples for future methods

- Official article and DOI above.
- CMS hospital cost reports (public follow-up, not original sources): https://www.cms.gov/data-research/statistics-trends-and-reports/cost-reports
- Power Query CSV connector: https://learn.microsoft.com/power-query/connectors/text-csv
- Tableau text connector: https://help.tableau.com/current/pro/desktop/en-us/examples_text.htm
- SciPy MILP: https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html

Separate original paper results, new generated experiment results and any future real data experiments. No fabrication of patient records, original author roles, or historic work is acceptable.
