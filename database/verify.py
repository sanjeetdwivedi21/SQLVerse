from pathlib import Path
import sqlite3
from database.schema import list_tables,table_columns,row_count
def verify_database(db_path):
 if not Path(db_path).exists(): raise FileNotFoundError(db_path)
 conn=sqlite3.connect(db_path)
 try:
  report={'database':str(db_path),'integrity':conn.execute('PRAGMA integrity_check').fetchone()[0],'tables':{}}
  for table in list_tables(conn):
   cols=table_columns(conn,table); nulls={}
   for c in cols:
    name=c['name'].replace('"','""')
    nulls[c['name']]=conn.execute(f'SELECT COUNT(*) FROM "{table}" WHERE "{name}" IS NULL').fetchone()[0]
   report['tables'][table]={'rows':row_count(conn,table),'columns':cols,'null_counts':nulls}
  return report
 finally: conn.close()
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(); p.add_argument('--db',default='data/olist.sqlite'); a=p.parse_args(); r=verify_database(a.db)
 print('Integrity:',r['integrity'])
 for t,d in r['tables'].items():
  print(f"{t}: {d['rows']:,} rows")
  n={k:v for k,v in d['null_counts'].items() if v}
  if n: print(' NULLs:',n)
