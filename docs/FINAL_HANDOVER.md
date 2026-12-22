# RetailIQ final handover
Release candidate: all six implementation phases authored; native Power BI runtime acceptance remains outstanding.

## Start here (Windows)
1. Extract the cumulative ZIP. Install Python 3.12 x64 and Power BI Desktop x64.
2. Double-click Setup_RetailIQ.cmd. If the data download is unsuccessful, manually obtain Olist's nine CSV files and place them in data/raw. Rerun setup.
3. Open powerbi/RetailIQ/RetailIQ.pbip. Refresh. Apply powerbi/theme/RetailIQ.theme.json.
4. Run the six DAX validation queries from powerbi/dax/ in DAX Query View. Compare the 157 prepared checks against validation_expected.csv.
5. Verify every page, date/state and category slicing, independent RFM filters, cohort offset, drill-through, navigation and tooltips. Capture genuine Power BI screenshots after validation.
6. Send any errors, screenshots and DAX results for verification before publishing portfolio content.

## Release evidence
- Actual source and ETL quality; independent CSV reconciliation and a clean-output byte-for-byte rebuild of eight files.
- Fresh PostgreSQL 16.2 standalone run and independent pandas reconciliation, 13 exports / 1,007,605 cells.
- Static model, 150 binding checks, 142 visual definitions, seven report pages (post-Phase-6 redesign); see reports/redesign for latest schema and layout validation. Static checks don't execute report engine.
- Redesigned screenshots and HTML preview were verified in Chromium after Phase 6. They are **not** native Power BI screenshots.
- 39-page learning handbook including 66 Q&A and ten exercises, original SQL, Python ETL, M and DAX code. Rebuild with optional reportlab: python scripts/build_learning_pdf.py.
- Resume bullets in learning/STUDY_GUIDE.md; no resume update performed.

## Reproducible Linux verification
Install requirements.txt; optional pgserver==0.1.4 for the standalone database. Run check_sources, run_etl, validate_exports, run_analytics --standalone, validate_analytics, prepare_powerbi, check_powerbi, validate_report_pages and unittest discover. PostgreSQL server mode is optional and was not end-to-end tested. The network database loader has separate documentation; no live server required for Desktop CSV imports.

## UI redesign
See REDESIGN.md for the new visual identity and browser controls. The native report theme should be applied in Desktop. Browser light/dark controls are independent of native Power BI.

## Publication
Repository must contain code/aggregate outputs only. Raw CSV, processed CSV, powerbi imports, generated row-level outputs, PBIX, .env and caches stay local. Attribution: Olist dataset, CC BY-NC-SA 4.0, independent non-commercial educational project. Do not publish a PBIX with private/row-level data. Portfolio update intentionally gated on genuine Desktop acceptance; no paid services or resume modifications. The authorized repository exists, but the public push was rejected by publication review pending Desktop verification/explicit approval. No remote write completed. Local commit hash is reported in chat.
