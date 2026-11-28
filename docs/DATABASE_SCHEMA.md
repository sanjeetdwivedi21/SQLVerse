# Olist schema and business rules
Descriptions are in `database/schema_descriptions.json`.

Expected relationships: orders.customer_id -> customers.customer_id; order_items.order_id -> orders.order_id; order_items.product_id -> products.product_id; order_items.seller_id -> sellers.seller_id; payments.order_id -> orders.order_id; reviews.order_id -> orders.order_id; products.product_category_name -> product_category_translation.product_category_name.

Business rules: orders are order-level, order_items are line-level; price excludes freight; payment_value is not automatically equivalent to sales revenue; an order may have multiple payment rows; customer_id is a record key and customer_unique_id identifies broader customer identity; order purchase, approval, carrier handoff, delivery, and estimate timestamps are distinct; geolocation prefixes can repeat and may multiply joins.
