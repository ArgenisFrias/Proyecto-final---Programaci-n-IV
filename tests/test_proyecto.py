import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from extract import extract
from transform import transform

def test_etl():
    df=transform(extract())
    assert len(df)==279
    assert not df.isna().any().any()
    assert df.id_vivienda.is_unique
    assert (df.precio_dop>0).all() and (df.metros_cuadrados>0).all()

def test_api():
    from app import app
    c=app.test_client()
    assert c.get('/health').status_code==200
    assert c.get('/summary').json['cantidad']==279
    datos=extract().iloc[0].to_dict()
    assert c.post('/predict',json=datos).json['precio_estimado']>0
    assert c.post('/predict',json={}).status_code==400
    datos['metros_cuadrados']=0
    assert c.post('/predict',json=datos).status_code==400
