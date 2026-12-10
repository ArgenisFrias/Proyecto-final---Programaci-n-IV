# DAG básico para Airflow 2.x. Requiere montar el proyecto en el entorno de Airflow.
from datetime import datetime
from pathlib import Path
import sys
from airflow.decorators import dag, task
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from extract import extract
from transform import transform
from load import load
import pandas as pd
@dag(start_date=datetime(2025,1,1),schedule=None,catchup=False)
def viviendas_etl():
    @task
    def extraer(): return extract().to_json(orient='split')
    @task
    def transformar(datos):
        from io import StringIO
        return transform(pd.read_json(StringIO(datos),orient='split')).to_json(orient='split')
    @task
    def cargar(datos):
        from io import StringIO
        load(pd.read_json(StringIO(datos),orient='split'))
    cargar(transformar(extraer()))
dag = viviendas_etl()
