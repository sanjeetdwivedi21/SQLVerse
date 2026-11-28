"""Chunked CSV ingestion into SQLite."""
from pathlib import Path
import sqlite3
import pandas as pd
EXPECTED_FILES = {
 'customers':'olist_customers_dataset.csv','orders':'olist_orders_dataset.csv',
 'order_items':'olist_order_items_dataset.csv','products':'olist_products_dataset.csv',
 'sellers':'olist_sellers_dataset.csv','payments':'olist_order_payments_dataset.csv',
 'reviews':'olist_order_reviews_dataset.csv','geolocation':'olist_geolocation_dataset.csv',
 'product_category_translation':'product_category_name_translation.csv'}
INDEX_SQL = [
 'CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id)',
 'CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(order_status)',
 'CREATE INDEX IF NOT EXISTS idx_orders_purchase ON orders(order_purchase_timestamp)',
 'CREATE INDEX IF NOT EXISTS idx_items_order ON order_items(order_id)',
 'CREATE INDEX IF NOT EXISTS idx_items_product ON order_items(product_id)',
 'CREATE INDEX IF NOT EXISTS idx_items_seller ON order_items(seller_id)',
 'CREATE INDEX IF NOT EXISTS idx_products_category ON products(product_category_name)',
 'CREATE INDEX IF NOT EXISTS idx_payments_order ON payments(order_id)',
 'CREATE INDEX IF NOT EXISTS idx_reviews_order ON reviews(order_id)',
 'CREATE INDEX IF NOT EXISTS idx_geo_zip ON geolocation(geolocation_zip_code_prefix)']
def check_dataset_files(raw_dir: Path):
    return [f for f in EXPECTED_FILES.values() if not (Path(raw_dir)/f).is_file()]
def load_dataset(raw_dir:Path, database_path:Path, chunksize:int=100_000):
    raw_dir, database_path=Path(raw_dir),Path(database_path)
    missing=check_dataset_files(raw_dir)
    if missing: raise FileNotFoundError('Missing CSV files: '+', '.join(missing))
    database_path.parent.mkdir(parents=True,exist_ok=True); counts={}
    conn=sqlite3.connect(database_path)
    try:
        for table,filename in EXPECTED_FILES.items():
            first=True; total=0
            for chunk in pd.read_csv(raw_dir/filename,chunksize=chunksize):
                chunk.to_sql(table,conn,if_exists='replace' if first else 'append',index=False)
                first=False; total+=len(chunk)
            counts[table]=total
        for sql in INDEX_SQL: conn.execute(sql)
        conn.commit()
    except Exception: conn.rollback(); raise
    finally: conn.close()
    return counts
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--raw-dir',default='data/raw'); p.add_argument('--db',default='data/olist.sqlite'); a=p.parse_args()
    print(load_dataset(Path(a.raw_dir),Path(a.db)))
