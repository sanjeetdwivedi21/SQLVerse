from pathlib import Path
import sqlite3
import pandas as pd
import pytest
from database.loader import check_dataset_files,load_dataset,EXPECTED_FILES
from database.schema import list_tables,row_count
from database.verify import verify_database
def fixture_csvs(d):
 for t,f in EXPECTED_FILES.items():
  if t=='customers': df=pd.DataFrame({'customer_id':['c1'],'customer_unique_id':['u1']})
  elif t=='orders': df=pd.DataFrame({'order_id':['o1'],'customer_id':['c1'],'order_status':['delivered'],'order_purchase_timestamp':['2020-01-01']})
  elif t=='order_items': df=pd.DataFrame({'order_id':['o1'],'order_item_id':[1],'product_id':['p1'],'seller_id':['s1'],'price':[10.0],'freight_value':[2.0]})
  elif t=='products': df=pd.DataFrame({'product_id':['p1'],'product_category_name':['cat']})
  elif t=='sellers': df=pd.DataFrame({'seller_id':['s1']})
  elif t=='payments': df=pd.DataFrame({'order_id':['o1'],'payment_sequential':[1],'payment_value':[12.0]})
  elif t=='reviews': df=pd.DataFrame({'review_id':['r1'],'order_id':['o1'],'review_score':[5]})
  elif t=='geolocation': df=pd.DataFrame({'geolocation_zip_code_prefix':[1],'geolocation_lat':[0.0],'geolocation_lng':[0.0]})
  else: df=pd.DataFrame({'product_category_name':['cat'],'product_category_name_english':['category']})
  df.to_csv(d/f,index=False)
def test_missing_files(tmp_path): assert len(check_dataset_files(tmp_path))==len(EXPECTED_FILES)
def test_ingest_verify(tmp_path):
 raw=tmp_path/'raw'; raw.mkdir(); fixture_csvs(raw); db=tmp_path/'test.sqlite'
 counts=load_dataset(raw,db,chunksize=2); conn=sqlite3.connect(db)
 assert set(list_tables(conn))==set(EXPECTED_FILES); assert row_count(conn,'orders')==1; conn.close()
 report=verify_database(db); assert report['integrity']=='ok'; assert report['tables']['orders']['rows']==1
def test_missing_raises(tmp_path):
 with pytest.raises(FileNotFoundError): load_dataset(tmp_path,tmp_path/'db.sqlite')
