# Reproducible Phase 2 evidence — 22 December 2026

Actual official Olist dataset, not synthetic. 1,550,922 total parsed source rows across nine CSVs (including one million geolocation observations; not transactions).

| Source | Rows | Exact duplicates | Candidate-key duplicates |
|---|---:|---:|---:|
| orders | 99,441 | 0 | 0 |
| customers | 99,441 | 0 | 0 |
| items | 112,650 | 0 | 0 |
| payments | 103,886 | 0 | 0 |
| reviews | 99,224 | 0 | 814 |
| products | 32,951 | 0 | 0 |
| sellers | 3,095 | 0 | 0 |
| geolocation | 1,000,163 | 261,831 | 981,148 |
| category translation | 71 | 0 | 0 |

Duplicate candidate-key rows count additional rows sharing a candidate key, not number of duplicated groups. Review source ID and postal code prefix are demonstrably not unique. Full per-column missing counts and types in data_quality.json.

## Cleaning outcomes
- No orphans among six input relations; no unparseable nonblank operational timestamps or invalid money fields.
- 610 products missing category assigned Unknown; 13 products with nonblank untranslated category use original value.
- 551 extra review observations per order (beyond first); all reviews preserved, one deterministic latest review per order used for order-level score.
- 8 delivered orders missing customer-delivery date excluded from delivery duration/on-time denominator; one delivered order missing payment retained with a null payment total. No delivered order missing item data.
- 166 carrier-before-purchase records and 23 customer-delivery-before-carrier records flagged, not silently altered. Such anomalies affect lifecycle-stage investigations; elapsed purchase-to-customer delivery remains nonnegative.
- 9 zero-value payments, 2 zero-installment records, 3 not_defined payment types retained as observed.
- 576 orders with both item and tender records have payment totals differing from item plus freight. Do not forcibly reconcile these different business quantities. Reconciliation tests compare like monetary measures at detail and order grain.
- Geolocation profiled but not exported to avoid uncontrolled one-to-many postal-prefix fan-out. Customer/seller city/state retained.
- 552,515 rows across eight curated tables (not transactions); approximately 84 MiB CSV outputs. ETL measured 27.543 seconds in this executor for this run, not a production latency guarantee.
- 8/8 unit tests passed (synthetic test cases), 28 ETL check groups passed, six exact monetary reconciliations and independent standard-library Decimal CSV check all passed. All 99,441 orders checked independently with zero discrepancies.

## Monetary reconciliation (BRL)
| Measure | Scope | Order sum | Detail sum | Diff |
|---|---|---:|---:|---:|
| merchandise | all | 13,591,643.70 | 13,591,643.70 | 0.00 |
| merchandise | delivered | 13,221,498.11 | 13,221,498.11 | 0.00 |
| freight | all | 2,251,909.54 | 2,251,909.54 | 0.00 |
| freight | delivered | 2,198,275.64 | 2,198,275.64 | 0.00 |
| payments | all | 16,008,872.12 | 16,008,872.12 | 0.00 |
| payments | delivered | 15,422,461.77 | 15,422,461.77 | 0.00 |

These are data-quality control totals, not accounting revenue or profit. Merchandise excludes freight and tender data is separate. No business interpretation until Phase 3.

## PostgreSQL validation
Actual PostgreSQL 16.2 single-user mode: created all 8 tables, loaded curated CSVs, enforced constraints, committed, and reran checks in a fresh backend. Count and money checks passed and 0 order-level mismatches. Temporary database deleted. Normal network-based psycopg loader blocked by socket restriction; not reported as tested. JSON evidence is stored alongside this summary. No row-level data included in evidence.
