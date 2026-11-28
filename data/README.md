# Dataset preparation

## Source
Olist Brazilian E-Commerce public dataset, hosted on Kaggle:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Use the dataset for educational, analytics and portfolio purposes and review the source's license/terms before redistribution.

## Download
1. Sign in to Kaggle and open the source page above.
2. Download the dataset archive using Kaggle's download option.
3. Extract the archive locally.
4. Put the original CSV files in `data/raw/` (this folder is ignored by Git).
5. Do not commit the archive, CSVs or generated SQLite database.

The expected CSV filenames commonly include:
- `olist_customers_dataset.csv`
- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_products_dataset.csv`
- `olist_sellers_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_order_reviews_dataset.csv`
- `olist_geolocation_dataset.csv`
- `product_category_name_translation.csv`

Dataset filenames and availability should be verified against the archive you download. Phase 2 ingestion will validate files before loading.

## Limitations
- The dataset is historical and not live operational data.
- Revenue definitions require care (e.g., item price, freight, payment totals are distinct).
- Geolocation data can have repeated postal-code-prefix entries and may require aggregation.
- The dataset's order status and timestamp fields need explicit filtering for each metric.
