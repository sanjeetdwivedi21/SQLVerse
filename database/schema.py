import sqlite3
def list_tables(conn):
 return [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
def table_columns(conn,table):
 return [{'name':r[1],'type':r[2],'notnull':bool(r[3]),'pk':bool(r[5])} for r in conn.execute(f'PRAGMA table_info("{table}")')]
def foreign_keys(conn,table):
 return [{'from':r[3],'to_table':r[2],'to':r[4]} for r in conn.execute(f'PRAGMA foreign_key_list("{table}")')]
def row_count(conn,table):
 return int(conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0])
