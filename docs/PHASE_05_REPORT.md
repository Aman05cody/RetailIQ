# Phase 5 — Report authoring and Windows acceptance

## Included report
Open `powerbi/RetailIQ/RetailIQ.pbip` after executing Setup_RetailIQ.cmd on Windows. For the latest redesign see docs/REDESIGN.md and reports/redesign/VISUAL_MAPPING.md. At the Phase 5 checkpoint, the six native PBIR dashboard pages and hidden Category Detail drill-through page are already authored. The original Phase 5 report layout included 114 visuals on 1440 × 900 canvases, 16 slicers, 36 navigation buttons plus one back button, data field projections and inter-visual filtering configuration. Latest detailed definitions and field assignments are in `powerbi/report_layout.json` and `reports/redesign/VISUAL_MAPPING.md`; the original mapping is retained for historical evidence.

## Open and verify on Windows
1. Extract this cumulative archive. Install Python 3.12 and Power BI Desktop x64 if absent. Follow PHASE_04_POWERBI.md; double-click Setup_RetailIQ.cmd, and if source download is blocked, obtain the nine original Olist CSVs as documented.
2. Open the PBIP file, accept the local data source as appropriate, refresh and check that all ten tables load. If the enhanced report format requires enabling a preview feature on your Desktop version, follow the Desktop prompt and reopen the project.
3. View > Themes > Browse for themes: select `powerbi/theme/RetailIQ.theme.json`. Apply the provided palette. Inspect all seven pages and save a local PBIX copy through Desktop if desired. Do not publish raw or row-level data.
4. Clear all slicers; reconcile the executive KPIs against Phase 3. In DAX Query View run the six Validate_*.dax files and compare the 157 expected checks in validation_expected.csv. Offline structural checks cannot replace these tests.
5. Check purchase-month and customer-state filters on Executive, Sales, Products and Logistics. On Customers verify transaction slicers do not alter the disconnected fixed RFM snapshot; RFM segment slicer must not affect dynamic customer measures. On Cohorts verify month offset single selection, weighted eligible denominator and blank unobserved cells; a multi-offset context must return blank weighted retention. On Products filter category and verify only item-grain measures, not order-grain or payment totals. On Sales, payment type only filters tender visualizations.
6. Test all page navigation buttons (Ctrl+click in edit mode). On Products, right-click a product category data point and select Drill through > Category Detail; verify category filter and product IDs, then back. Check tooltip values and cross-filtering against intended scope. If drill-through does not appear, confirm dim_product.category_name is in target drill-through filters and source category field has the exact same lineage.
7. Verify readable headings, visual titles, axes, legends, number formats, matrix cohort months and absence of clipped labels. Adjust rendering in Desktop if required, as platform-specific visual defaults are not executed here. Save actual screenshots of six pages separately. Do not label the authored HTML preview as a Desktop render.

## Offline browser preview
Open preview/RetailIQ_Preview.html directly in a modern browser; no server, dependencies, external requests or keys are required. Navigate six tabs and change the cohort month offset. This is an independent design preview of verified aggregate historical data: it does not execute M, DAX or native slicer/drill-through logic. The six rendered PNGs in preview/screenshots are actual Chromium captures of this HTML, not screenshots of Power BI.

## Reproduce
- From the project root with Python dependencies installed: `python scripts/build_report_pages.py`, then `python scripts/validate_report_pages.py --online-schema` (schema access requires network).
- Do not run Phase 4 generate_powerbi.py alone after this phase: it overwrites the report starter; if regenerating model and report deliberately, regenerate Phase 4 first, reconfigure local path, and then rebuild report pages.
- `python scripts/build_preview.py` makes a standalone HTML from verified aggregate CSVs. Optional screenshot reproduction: install Playwright and its Chromium browser, then `python scripts/capture_preview.py`; alternatively set CHROMIUM_PATH to a compatible installed Chromium executable.
- `python -m unittest discover -s tests -v`.

## Release gate
Native report JSON schema and layout checks passed; actual Desktop refresh, DAX results, visual rendering, slicers, interactions, theme and drill-through are pending Windows verification. No live deployment or portfolio update in this phase.
