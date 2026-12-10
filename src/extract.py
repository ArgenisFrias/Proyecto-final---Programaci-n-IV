from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
def extract():
    return pd.read_csv(ROOT / 'data/viviendas_proyecto_ciencia_datos.csv')
