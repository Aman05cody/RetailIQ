# RetailIQ — E-commerce & Business Intelligence

**RetailIQ 3.0 — Studio Edit:** Interactive Three.js storefront with original procedural PBR graphics, Next.js/TypeScript and FastAPI backed by an isolated Neon PostgreSQL database. Historical Olist analytics and native Power BI source remain separate and reproducible.

- [Live storefront](https://retail-iq-smoky.vercel.app/) · [Protected admin route](https://retail-iq-smoky.vercel.app/#admin) · [Live API docs](https://retailiq-commerce-api.onrender.com/docs) · [Historical BI](https://retailiq-web-five.vercel.app/)
- [Commerce architecture and deployment guide](commerce/README.md) · [RetailIQ 3.0 verification](commerce/reports/V3_RELEASE_REPORT.md)
- Storefront: original interactive 3D product presentation, reduced-motion and static-photo fallback, database-backed catalog, customer accounts, carts, wishlists, addresses, simulated order checkout and cancellation. Protected admin supports inventory, order status, operational metrics and CSV exports. No payment data or real fulfillment.
- Verified: 6/6 isolated PostgreSQL API regression groups, 18 local Chromium checks, 11 production API smoke checks and 10 production Chromium journey checks. Production API test verified stock 46 → 45 → 46 after checkout/cancellation and duplicate checkout replay. Public browser test verified customer workflow and zero page/console errors. Private production admin sign-in and native Power BI Desktop remain unverified.
- 36 REST method/path operations, 11 operational tables, 12 synthetic catalog products. Historical BI is not live storefront sales.

![RetailIQ 3.0 live storefront — genuine Chromium production capture](commerce/reports/v3_production_homepage.webp)

## Historical BI release documentation

# RetailIQ
**E-commerce Business Intelligence & Customer Analytics Platform**

An independent, non-commercial portfolio project by Aman Prasad Bari, designed for data analyst, data science and software engineering internship preparation. RetailIQ turns public Brazilian marketplace transactions into a reproducible warehouse, SQL analytics and Power BI reports.

**Current state:** Phase 6 redesigned release candidate; native Power BI report authored: six main pages, one hidden drill-through page, 142 visual definitions (including 28 new narrative/rail textboxes), 10 tables, 12 relationships, 49 DAX measures and 157 prepared Desktop checks. Interactive redesigned offline HTML preview, six dashboard screenshots, dark-mode and mobile captures included. PostgreSQL 16.2 standalone validated. Desktop open/refresh/DAX checks remain unverified. See [PROJECT_STATUS.md](PROJECT_STATUS.md).

## Business questions
- How do delivered sales, orders and customer acquisition evolve over time?
- Which customers purchase again, and how do cohorts and RFM groups behave?
- Which product categories and customer states contribute most merchandise sales?
- How are shipping timeliness and customer reviews associated?

## Architecture
```
Olist CSVs -> Python/pandas intake + ETL -> PostgreSQL dimensional warehouse
                                         -> clean CSV export (offline fallback)
Warehouse -> PostgreSQL analytical views + Python reconciliation
Curated facts/dimensions -> Power Query -> Power BI semantic model / DAX -> 6 reports
```

## Local setup
Read [Windows setup](docs/WINDOWS_SETUP.md) and [dataset guide](docs/DATASET.md). From this folder with Python 3.12:
```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe scripts\check_sources.py
```
The workspace source download passed; a fresh code-only checkpoint requires the nine public CSVs to be downloaded separately. A passing intake check verifies filenames and minimum headers only. Run the Phase 2 ETL and independent export validator next.

## Phase 2
See [ETL and database setup](docs/PHASE_02_ETL.md) and [verified evidence](reports/phase2/SUMMARY.md).

## Phase 3
See [SQL analytics guide](docs/PHASE_03_ANALYTICS.md) and [verified business insights](reports/phase3/BUSINESS_INSIGHTS.md). Four rendered aggregate charts and reconciliation evidence included.

## Phase 4
[Power BI Windows setup and model guide](docs/PHASE_04_POWERBI.md) · [offline validation evidence](reports/phase4/SUMMARY.md). Run Setup_RetailIQ.cmd on Windows and open powerbi/RetailIQ/RetailIQ.pbip. Phase 5 adds the authored native report pages.

## Phase 5
[Report and Windows acceptance guide](docs/PHASE_05_REPORT.md) · [Updated visual mapping](reports/redesign/VISUAL_MAPPING.md) · [Executive report](reports/phase5/BUSINESS_EXECUTIVE_REPORT.md) · Open preview/RetailIQ_Preview.html in a browser. Browser design preview uses verified aggregate data, not the native DAX engine.

## Preview (verified browser render, not native Power BI)

![Executive overview dark-mode browser preview](preview/screenshots/Executive_Dark.png)

[Open the standalone HTML locally](preview/RetailIQ_Preview.html) after downloading. Six dashboard screenshots plus light/dark and mobile preview captures are in preview/screenshots. See [redesign notes](docs/REDESIGN.md).

## Verified results

| KPI | Result |
|---|---:|
| Placed / delivered orders | 99,441 / 96,478 |
| Delivered merchandise | R$13,221,498.11 |
| Merchandise AOV | R$137.04 |
| Purchasing / repeat customers | 93,358 / 2,801 |
| Repeat rate | 3.00% |
| Eligible deliveries on time | 89,936 / 96,470 (93.23%) |
| Independent SQL/Python comparison | 1,007,605 cells; zero mismatches |
| Deterministic ETL reproduction | 8/8 CSV hashes match |

## Final handover
[Windows acceptance and release checklist](docs/FINAL_HANDOVER.md) · [Learning guide](learning/STUDY_GUIDE.md) · [Interview Q&A](learning/INTERVIEW_QA.tsv) · [Final verification evidence](reports/phase6/). Native report validation remains blocked on Windows; no claim of Power BI runtime or live business impact.

## Documentation
- [Business requirements](docs/BUSINESS_REQUIREMENTS.md)
- [Architecture and grain](docs/ARCHITECTURE.md)
- [KPI dictionary](docs/KPI_DICTIONARY.md)
- [Roadmap](docs/ROADMAP.md)
- [Dataset and attribution](docs/DATASET.md)

## Scope
Merchandise sales are gross item price, not accounting revenue or profit. The dataset lacks validated cost and refund detail, so no profit, margin, net revenue, CAC or marketing attribution will be inferred. Source license: CC BY-NC-SA 4.0; raw or derived row-level data is excluded from Git. This is not affiliated with Olist.

## Release status and deployment
The independent browser dashboard is deployable as a static site in `web/` (no API/server/database or environment variables). Vercel Hobby account confirmed, but the connected deployment API returned HTTP 403: permission to create a project denied. A production URL has **not** been verified. Import this repository in Vercel, choose Other framework, root directory `web`, no build/install command, output directory `.`; Deploy on Hobby. Portfolio publication is gated on successful deployment. Native Power BI runtime acceptance is separate and remains pending.

## Technology stack
Python 3.12, pandas/NumPy, PostgreSQL, SQL CTEs and analytical windows, Power Query M, Power BI PBIP/PBIR and DAX, vanilla HTML/CSS/JavaScript, Playwright and Chromium.

## Star / fact constellation
```mermaid
flowchart LR
  C[Customer dimension] --> O[Order fact]
  D[Calendar dimension] --> O
  O --> I[Item fact]
  P[Product dimension] --> I
  S[Seller dimension] --> I
  O --> T[Payment fact]
  O --> R[Review fact]
  D --> I
  RF[RFM snapshot - disconnected]
  CO[Cohort retention - disconnected]
```
The picture is conceptual. Exact native relationships, active roles and cardinality are in powerbi/relationships.json. Separate facts prevent fan-out; never sum order-level money after joining all detailed facts. The full execution pipeline is CSV intake -> schema/values/keys checks -> deterministic dimensional ETL -> SQL warehouse/views -> independent pandas validation -> prepared import tables -> semantic model and browser aggregation.

## Final Windows instructions
See [Windows release handover](docs/WINDOWS_POWERBI_RELEASE.md) for automated setup, native PBIP opening and refresh, theme import, DAX acceptance and Save As PBIX. Source code is shipped; raw data and row-level exports are not redistributed. See [data license and adaptation](LICENSE-DATA.md).

## Browser screenshots
![Sales browser report](preview/screenshots/Sales.png)
![Cohort browser report](preview/screenshots/Cohorts.png)
These are actual Chromium captures of this static implementation, not native Power BI reports or verified production screenshots.

Latest repeat verification: 28 ETL checks, 8 identical CSV hashes, zero order discrepancies, 13 SQL views/exports, 1,007,605 reconciled cells, 17 unit tests, 153 PBIR schema documents, 24 visible KPI checks, 8 embedded aggregate tables (693 rows). See reports/release. Native Desktop is pending.

## RetailIQ 3.0 focused reliability release (26 December 2026)
Session restoration and sign-out, database-aware request timing, stock-safe checkout and frontend request coordination are covered by the focused [technical release report](commerce/reports/FINAL_RELEASE_TECHNICAL.md). The approved Studio Edit visual direction and the historical Olist dashboard remain unchanged. Production verification is tracked separately from local regression results.
