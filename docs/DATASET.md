# Source data contract
**Olist and collaborators — Brazilian E-Commerce Public Dataset by Olist**
- Publisher page: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- License listed by publisher: CC BY-NC-SA 4.0 (https://creativecommons.org/licenses/by-nc-sa/4.0/)
- Publisher description: approximately 100,000 historical Brazilian marketplace orders, 2016–2018, anonymized commercial records. This is source metadata, not an independently measured row count.
- Source page and license inspected December 22, 2026. The official Kaggle API archive was downloaded successfully; ZIP integrity and nine expected minimum CSV headers passed on December 22, 2026. The recorded archive SHA-256 is `967e41e04fc306fe604e2a693f488995a8b41e5047418f8a5c8e4abd6deca784`. See source_manifest.json for file hashes.
- Use only for the non-commercial educational portfolio purpose. Preserve attribution and share-alike obligations when sharing adaptations, and avoid redistribution of raw or row-level derived data. Keep review text and identifiers out of public reports; do not join unrelated personal data.

## Expected files (minimum contract)
| Filename | Expected grain / key |
|---|---|
| olist_orders_dataset.csv | order, order_id |
| olist_customers_dataset.csv | order-specific customer_id; customer_unique_id links repeat purchases |
| olist_order_items_dataset.csv | order_id + order_item_id |
| olist_order_payments_dataset.csv | order_id + payment_sequential |
| olist_order_reviews_dataset.csv | review records; test review_id/order_id uniqueness |
| olist_products_dataset.csv | product_id |
| olist_sellers_dataset.csv | seller_id |
| olist_geolocation_dataset.csv | coordinate observations by postal prefix; prefix not unique |
| product_category_name_translation.csv | Portuguese category mapping; check uniqueness |

These are expected logical keys, not confirmed constraints. Phase 2 will profile all actual records, identify types/missing values/key violations, and record counts, checksums and exceptions.

## Acquire
1. Go to the publisher page, sign in to Kaggle if asked, use Download.
2. Extract the ZIP. Put all nine CSV files directly in RetailIQ/data/raw (not inside a second subfolder).
3. Run `python scripts/check_sources.py --output reports/generated/source_intake.json`.
4. The current execution workspace already contains all nine files. If continuing in a fresh workspace, re-download from the publisher. For local work, retain the archive and run Phase 2 locally.
5. Do not commit the archive, data or authentication token.

Source check returns 0 when all nine minimum headers pass, 1 otherwise. It records exact names, sizes and SHA-256 hashes; it does not validate rows. Do not substitute synthetic data for actual analysis.
