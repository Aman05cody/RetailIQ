# RetailIQ project status — Commerce extension

## RetailIQ 3.0 — Studio Edit redesign (2026-12-23)

- Existing public commerce storefront https://retail-iq-smoky.vercel.app, API https://retailiq-commerce-api.onrender.com, and historical BI https://retailiq-web-five.vercel.app live. New Studio Edit storefront observed at the production URL after GitHub publication. Render latest backend deployment is live, exact production CORS verified. Dedicated Neon PostgreSQL 18 commerce schema observed.
- Frontend-only redesign: dynamic original procedural Three.js headphone viewer, PBR studio lighting, drag and keyboard rotation, scroll camera interpolation, reduced-motion and photo fallback, premium catalog, auth/checkout review, dedicated administration and inventory, separate Intelligence hub.
- Actual local verification: optimized Next.js static build, 6/6 isolated PostgreSQL regression groups, 18 local Chromium journey checks with zero page errors. Production API only: 11 synthetic QA checks including duplicate checkout, cancellation and stock restored 46 → 45 → 46. Production browser 10/10 recorded journey groups on the actual redesigned storefront and backend, zero console/page errors; customer checkout/cancellation, login persistence, 3D, responsive UI and anonymous admin protection verified. Production private admin sign-in was not attempted.
- No backend, schema, historical warehouse or Power BI changes. Frontend publication commit 99267c5340766644b9e2a28df3806b0129e52430; existing Vercel deployment automatically updated and verified. Read commerce/reports/V3_RELEASE_REPORT.md for scope and limitations.

## Public deployment checkpoint — 2026-12-23

- Created dedicated Render Free Python web service `retailiq-commerce-api` (Singapore), URL assigned: https://retailiq-commerce-api.onrender.com. Root `commerce/api`, build `pip install -r requirements.txt`, start `sh start.sh`, health `/health`. Auto-deploy disabled while secrets are configured. URL assignment is not evidence of a healthy deployment.
- Neon Free availability checked; isolated `retailiq-commerce` project and `retailiq_commerce` database require owner creation and direct private connection string in Render. No connection credentials received.
- Vercel connector rejected separate commerce project creation with HTTP 403. Owner must import GitHub manually using the instructions in commerce/README.md.
- Removed the historical dashboard's bottom captions only; attribution and CC BY-NC-SA 4.0 notice remain in its Dataset & license disclosure. Local Chromium checked six pages at desktop and mobile widths, theme, disclosure and caption absence; zero page errors. 17/17 historical unit tests passed; SQLite commerce 5 passed, 1 PostgreSQL-only group skipped. Historical live redeployment and production end-to-end acceptance not confirmed.
- No portfolio or résumé changes; production evidence and learning-package updates await the public stack. Native Power BI Desktop verification remains separate and pending.

2026-12-23: Existing analytics release is extended, not replaced. User reports deployed historical URL https://retailiq-web-five.vercel.app. Existing files under web/, historical warehouse, PBIP and verified evidence are unchanged.

- Checkpoint 1: isolated 11-table operational schema, FastAPI, SQLAlchemy, Alembic, password/session security, transactional checkout and stock restoration.
- Checkpoint 2: Next.js TypeScript/Tailwind storefront and admin, theme, catalog/cart/account and analytics navigation. Production static build passed.
- Checkpoint 3: PostgreSQL 16.2 API test suite 6/6 passed including concurrency; SQLite fallback 5 passed, 1 skipped. Native Desktop pending from historical release.
- Checkpoint 4: Chromium 13 journey checks passed against actual local TCP PostgreSQL/FastAPI, 7 screenshots, zero page errors. Backend restart retained 12 products and one confirmed synthetic order. Existing 17 historical tests and offline report checks passed.
- Checkpoint 5: release documentation, OpenAPI, interview extension and source package. Cloud deployment remains blocked pending isolated managed DB and Vercel project authorization. Existing analytics URL not modified; live re-verification timed out. Portfolio stays gated. No paid resources or unrelated apps modified. See commerce/reports/RELEASE_REPORT.md.

## Previous historical release status (preserved below)

# RetailIQ project status
Updated: 2026-12-23 | Phase 6 of 6 | **FINAL RELEASE IN PROGRESS; native Desktop acceptance and Vercel project creation pending**

## Final release request
User approved public GitHub and independent browser deployment before native Desktop acceptance. Vercel Hobby confirmed; static source upload succeeded, production project creation denied with 403; no production URL or portfolio change. Native runtime remains pending.

## Final verification (23 Dec 2026)
- Fresh ETL 28 checks; 8/8 identical exports; zero per-order discrepancies. PostgreSQL 13 views independently reconciled with pandas (1,007,605 cells). 17/17 unit tests; all 153 PBIR schemas and model static references passed. 8 embedded aggregate tables / 693 rows match fresh SQL; 24 visible KPIs passed. Six pages, toggles, tooltips, cohort offset, desktop/mobile checked.
- GitHub README initialized under confirmed user approval; full publication receipt tracked in chat. Browser deployment denied by Vercel permission (403), no production URL; portfolio unchanged. Native Desktop execution pending.
- Windows guide docs/WINDOWS_POWERBI_RELEASE.md; comprehensive masterclass and 110 interview Q&A; release evidence reports/release.

## UI redesign (after Phase 6)
- Midnight & Tide visual identity: left navigation, premium KPI hierarchy, cleaner tables, responsive charts, tender donut and Pareto plot. Browser light/dark switch and executive metric/period controls tested. All six tabs, cohort offset, and mobile-width layout checks passed, zero JavaScript errors.
- Native PBIR navigation rail, midnight canvas and revised theme authored: 142 visual definitions, 150 field bindings unchanged, 36 navigation targets; no overlap or out-of-bounds definitions. All 153/153 published report schemas passed; 17/17 unit tests passed. Runtime still pending Windows.
- See docs/REDESIGN.md and reports/redesign. No analytics logic/data changes, no GitHub or portfolio release.

## Phase 6 release verification
- Fresh raw-source ETL, 28 checks passed; 8/8 byte-identical exports; independent CSV validation passed with zero per-order discrepancies.
- Fresh PostgreSQL standalone SQL execution and all 13 analytics exports independently compared in pandas: 1,007,605 values, zero mismatches.
- 17/17 unit tests passed; static model/report checks passed. Previous online schema validation and browser screenshot evidence preserved.
- Final README, source attribution, reproducible setup, handover, study guide, 66 technical Q&A and ten exercises; verified resume bullet options.
- Windows Power BI refresh, 157 DAX acceptance checks, visual behavior and genuine native screenshot verification are outstanding. Portfolio intentionally not updated until these pass. No resume modification or paid resources.
- GitHub repository Aman05cody/RetailIQ exists with write permission; public push rejected by publication review pending native Desktop verification/explicit approval. No remote write completed. Local commit SHA reported in chat.


## Phase 5 completed
- Authored six native PBIR dashboards, hidden category drill-through, 114 visuals, 16 slicers, 36 page navigation buttons and back button.
- 125/125 public native JSON schemas passed; 150 model field bindings and 36 navigation targets checked; all shapes within canvas, no layout overlaps. Visual semantics still require Desktop.
- Self-contained HTML design preview using verified Phase 3 aggregate data, six Chromium screenshots; navigation, cohort offset, mobile executive overflow and JavaScript error checks passed.
- Executive report, visual mapping and Windows acceptance instructions provided.
- Phase 6 release/portfolio/deployment not performed. No actual Power BI Desktop screenshot or executed DAX claim.

## Phase 5 deliverables and next step
See docs/PHASE_05_REPORT.md, reports/phase5, preview/RetailIQ_Preview.html and preview/screenshots. Run Setup_RetailIQ.cmd on Windows and complete the acceptance checklist before final release.

## Phase 4 completed
- Generated a real source-format Power BI Project (.pbip), TMSL model.bim, enhanced PBIR starter report with blank verification page. No fabricated PBIX or visual-render claim.
- 10 import tables (8 warehouse + disconnected RFM and cohort), 646,425 rows, 94.32 MiB of local CSVs. No PostgreSQL needed on Windows for file refresh.
- 10 active + 2 inactive single-direction relationships; continuous date dimension with scoped comparison flag; 49 explicit DAX measures with formats and folders; all model references statically verified.
- Power Query parameter and 10 typed M scripts, currency in cents, separate fact grains and proper filtering, fixed snapshots, acquisition flag, custom JSON theme, drill-through plan for Phase 5.
- SQL reference validation: 11 aggregate views/6,303 cells passed, acquisition monthly flags matched 26 months; 102 serialized columns checked, 10 unique grains and all 12 relationships passed.
- 7/7 public PBIP/PBIR JSON schemas passed online, 120 measure field/reference checks and 17/17 unit tests passed. 157 SQL-backed DAX acceptance checks prepared in six query files (NOT executed).
- Cumulative Windows one-click Setup_RetailIQ.cmd, guide, manual fallback, local folder config and evidence. Actual Windows setup batch, Power BI Desktop open/refresh/DAX/visuals/theme not verified in Linux.

## Deliverable locations
docs/PHASE_04_POWERBI.md, reports/phase4/SUMMARY.md and JSON evidence; powerbi/RetailIQ/RetailIQ.pbip, semantic model, M scripts, DAX catalog, validation queries, theme and relationships.

## Decisions / limitations
Use fixed RFM snapshot and cohort tables disconnected from transactional filters; cohort measure only for single offset with weighted eligible denominator. Product filters apply item-grain metrics only. Date coverage Jan 2017–Aug 2018; incomplete date context growth blank. DAX merchandise for no delivered rows is blank rather than SQL zero, documented. Local CSV generation from original public archive (checksums pinned); no row-level exports or raw data in checkpoint. Native TMSL/PBIR is authored offline and schema envelopes validated, not confirmed openable/refreshable in actual Desktop. No paid hosting, deployment, portfolio or GitHub changes.

## Manual action
Download latest Power BI Desktop x64 and Python 3.12 if needed, extract zip, double-click Setup_RetailIQ.cmd, open powerbi/RetailIQ/RetailIQ.pbip, Refresh, inspect Model view and apply theme. Run six prepared DAX Query View scripts when ready; report errors or screenshots. If direct Kaggle fetch fails, download original source and place nine CSVs in data/raw. No credentials should be sent. Can author Phase 5 before Desktop check, but actual rendering and final acceptance require Windows validation.

## Next
Phase 5 only after approval: use model to author six dashboard pages with meaningful visuals, consistent theme, slicers, navigation and drill-through configuration; validate report definitions and provide local acceptance steps. Do not claim actual rendered report if not tested.

## Previous phase evidence
## Phase 3 completed
- Implemented 16 reusable PostgreSQL views (13 exported analytics plus 3 supporting views) and read-only query examples.
- Real dataset outputs: executive, monthly/annual sales, per-customer RFM and segment distribution, cohort retention, category Pareto, per-product, state, delivery/review, correlation, tender and order status.
- Ran final SQL load and views on PostgreSQL 16.2 standalone; 118.644 seconds includes temporary database setup, loading, queries and CSV exports, not individual query benchmark.
- Independently reconstructed each of the 13 exports with Python pandas from curated facts and dimensions. **1,007,605 cells compared, all 13/13 exports passed, zero mismatches.** 12/12 synthetic unit tests passed.
- Rendered four charts and visually inspected them: monthly trends, leading categories, retention matrix and delivery review comparison.
- Aggregate CSVs, SQL/Python evidence and business insights in reports/phase3. Full per-customer and product ID exports remain local under ignored reports/generated/analytics.

## Verified data findings
| Metric | Result |
|---|---|
| Observed placed / delivered orders | 99,441 / 96,478 |
| Delivered merchandise sales | R$13,221,498.11 |
| AOV (merchandise-only) | R$137.04 |
| Purchasing / repeat customers | 93,358 / 2,801 (3.00%) |
| RFM customer rows / segments | 93,358 / 6 |
| Cohort rows | 552 (including unobserved/null cells) |
| Category / product / state rows | 74 / 32,216 / 27 |
| Eligible on-time deliveries | 89,936 / 96,470 (93.23%) |
| Mean on-time vs late review | 4.29 vs 2.27 out of 5 |
| Cancellation rate | 625 / 99,441 (0.63%) |
| Pearson correlation of signed days late vs review | -0.2674 (95,824 pairs) |

## Decisions and limitations
Screened January 2017–August 2018 as comparable window (20 months); sparse late 2016 and September/October 2018 excluded from growth comparisons. All historic orders retained in full totals. RFM snapshot 2018-09-01; tied scores, rule-based segments, no churn prediction. Cohort censoring represented by nulls, not zeros. Annual YoY suppressed because adjacent full years unavailable. No causal claims, profit or margins. Networked client not yet validated; read-only example queries are supplied for local learning, not individually executed. Native Power BI report not yet built. Source attribution / CC BY-NC-SA license unchanged. No public redistribution of raw or row-level records. No GitHub push or portfolio changes.

## Reproduce Phase 3
First reproduce Phase 2 if required. `python scripts/run_analytics.py --standalone` (Linux with pgserver==0.1.4) or `python scripts/run_analytics.py` (after loading a local PostgreSQL server); `python scripts/validate_analytics.py`; `python scripts/plot_analytics.py`; `python -m unittest discover -s tests -v`. See docs/PHASE_03_ANALYTICS.md.

## Manual action
No action blocking Phase 4 package construction. Native Power BI Desktop execution on Windows is required for actual report validation. PostgreSQL network setup optional if file import used. No credentials required here.

## Next
Phase 4 only on approval: build Power BI implementation package, exact imports, M, model, relationships, DAX, theme and validation instructions. Reconcile with the verified SQL outputs. Do not claim native PBIX verified if unavailable.

## Previous phase evidence
## Phase 1
Completed repository, source contract and download, business requirements, architecture and KPI dictionary. Olist Kaggle source CC BY-NC-SA 4.0. Nine raw CSVs available in workspace data/raw; checksums in docs/source_manifest.json. Phase 1 commit 9ed6d47.

## Phase 2 completed
- Profiled actual nine tables: 1,550,922 total source rows, including 99,441 orders.
- Implemented immutable-source ETL, deterministic review selection, category fallback, date model, exact integer-cent monetary handling and separate item/payment/review grains.
- Exported 8 dimensional tables, 552,515 combined rows (~84 MiB), to data/processed (ignored).
- Added PostgreSQL DDL with constraints and indexes, transactional standard client loader and actual standalone PostgreSQL validator.
- Data quality reports and independent serialized CSV validation; aggregate evidence in reports/phase2.
- Added Windows steps, optional Linux verification and file fallback docs/PHASE_02_ETL.md.

## Actual checks
| Check | Result |
|---|---|
| Source tables | 9/9 |
| Raw rows | 1,550,922 total relational rows, not transactions |
| Orders | 99,441 (96,478 delivered) |
| Item/payment/review rows | 112,650 / 103,886 / 99,224 |
| Output rows | 552,515 across 8 tables |
| Unit tests | 8/8 (synthetic fixtures) |
| ETL validation groups | 28 passed |
| Independent CSV validation | PASS, 99,441 order-level checks, zero discrepancies |
| Six monetary reconciliations | Exact, 0 cents mismatch |
| PostgreSQL 16.2 standalone test | PASS (DDL, load, constraints, commit, fresh-process check, 0 order-level mismatches) |
| Networked psycopg loader | BLOCKED by socket permission; not end-to-end tested |
| Measured ETL duration | 27.543 seconds, one executor run |
| Installed deps | psycopg 3.2.9 + binary installed, existing environment pip check passed; optional pgserver 0.1.4 installed |
| Fresh virtualenv | not tested |

## Decisions / limitations
Integer BRL cents instead of floating-point currency. For geography use state/city only; geolocation profiled, not exported, because postal prefix is not unique. Raw reviews preserved without private text, representative latest score per order. Keep missing totals as null. Payment sums and merchandise+freight are distinct, with 576 differing orders; no forced equality. Date table spans all date roles 2016–2020; purchases only 2016-09-04 to 2018-10-17. See detailed evidence for anomalies and exclusions. No claim of profit, margins, causal inference or BI execution. Standard PostgreSQL 17 local target remains unverified; actual 16.2 backend validation used an ephemeral cluster removed after testing. No GitHub push, deployment or portfolio modifications.

## Reproduce
Run scripts/check_sources.py, scripts/run_etl.py, scripts/validate_exports.py, python -m unittest discover -s tests -v. Follow docs/PHASE_02_ETL.md for PostgreSQL connection and load. Optional Linux single-user test: install pgserver==0.1.4 and run scripts/verify_postgres_standalone.py. Raw and processed CSVs are excluded from code-only checkpoint; download original from publisher then run ETL on a fresh machine.


## 26 December 2026 — focused reliability continuation
Implemented session-restoration and sign-out safeguards, bounded API recovery and request timing, reduced catalog/checkout SQL round trips, confirmed cart mutation coordination and stock filtering. Verified locally: 9 PostgreSQL test groups, 8 SQLite groups (1 concurrency-only skip), 17 historical unit tests, 22 Chromium checks, and successful Next.js static export/TypeScript. See commerce/reports/FINAL_RELEASE_TECHNICAL.md. New hosted deployment and production acceptance are separate gates; no native Power BI verification is claimed.
