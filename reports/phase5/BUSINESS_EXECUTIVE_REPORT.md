# RetailIQ — Executive business report

**Historical Olist marketplace sample (2016–2018); BRL; delivered merchandise is gross item price, not accounting revenue.**

| Business question | Verified evidence | Recommended investigation |
|---|---|---|
| Sales scale/growth | R$13.22M delivered merchandise; 96,478 delivered of 99,441 placed orders; R$137.04 AOV. Jan–Aug 2018 merchandise +141.13% vs same 2017 months. | Benchmark seasonal capacity and investigate observed November peak; validate source coverage before interpreting growth. |
| Retention | 93,358 purchasing customers; 2,801 repeat customers (3.00%). Month-one comparable weighted retention 420/86,950 (0.48%). | Test post-delivery engagement with recent one-time buyers; investigate 997 at-risk repeat customers (heuristic segment). |
| Category mix | Health/beauty leads at R$1.23M; top 5 contribute 39.83%; 18 categories reach ≥80%. | Examine assortment availability and operational capacity for high-contribution categories. Do not infer margins. |
| Regional concentration | São Paulo accounts for 38.33% of delivered merchandise; Rio de Janeiro on-time 87.89% vs São Paulo 95.51%. | Diagnose high-volume regions with lower timeliness; verify carrier/service data. |
| Logistics and satisfaction | 89,936/96,470 eligible on-time (93.23%); average review 4.29 on time vs 2.27 late. | Investigate late-delivery exception workflow and support response; test intervention with controlled evaluation. |
| Order/payment operations | 625 cancellations (0.63%); credit cards represent 78.46% of delivered tender. | Investigate cancellation causes and payment friction using additional evidence. |

## Interpretation and limitations
Historical anonymized dataset from Olist, not a current marketplace forecast. The sparse edge months are excluded from comparative growth; data coverage could influence observed changes. Fixed RFM labels are heuristic, not predicted churn. Cohort rates use observed eligible cohorts and are right-censored. The review gap is associative, not causal; category, region and review selection may confound it. Source lacks cost, marketing exposure, validated refund and net-revenue detail, and complete market coverage. Recommendations are hypotheses to test, not proven interventions.

Evidence: Phase 3 BUSINESS_INSIGHTS.md, thirteen PostgreSQL CSV exports reconciled independently against Python (1,007,605 cells, zero mismatches), and aggregate CSVs included under reports/phase3. Native Power BI execution pending. See dataset attribution/license in docs/DATASET.md.
