import sqlite3
from extract import ROOT

def load(df):
    df.to_csv(ROOT / 'data/viviendas_limpias.csv', index=False)
    with sqlite3.connect(ROOT / 'data/viviendas.db') as conn:
        df.to_sql('viviendas', conn, if_exists='replace', index=False)
        print(conn.execute('SELECT COUNT(*) FROM viviendas').fetchone())
