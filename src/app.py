import sqlite3
import math
import joblib
import pandas as pd
from flask import Flask, request, jsonify
from extract import ROOT
from train_model import NUM,CAT,FEATURES
app = Flask(__name__)
modelo = joblib.load(ROOT/'models/modelo_viviendas.pkl')
@app.get('/health')
def health():
    return jsonify(status='ok')
@app.get('/summary')
def summary():
    with sqlite3.connect(ROOT/'data/viviendas.db') as conn:
        n,p,a = conn.execute('SELECT COUNT(*), AVG(precio_dop), AVG(metros_cuadrados) FROM viviendas').fetchone()
    return jsonify(cantidad=n,precio_promedio=round(p,2),area_promedio=round(a,2))
@app.post('/predict')
def predict():
    datos = request.get_json(silent=True)
    if not isinstance(datos,dict) or any(c not in datos for c in FEATURES):
        return jsonify(error='Se requieren todas las características',campos=FEATURES),400
    try:
        for c in NUM:
            v=datos[c]
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 or (c=='metros_cuadrados' and v==0) or (c!='metros_cuadrados' and v%1):
                raise ValueError(c)
        with sqlite3.connect(ROOT/'data/viviendas.db') as conn:
            for c in CAT:
                opciones=[r[0] for r in conn.execute(f'SELECT DISTINCT {c} FROM viviendas')]
                if datos[c] not in opciones: raise ValueError(c)
    except (ValueError,TypeError) as e:
        return jsonify(error=f'Valor inválido: {e}'),400
    precio=float(modelo.predict(pd.DataFrame([datos],columns=FEATURES))[0])
    return jsonify(precio_estimado=round(max(0,precio),2),moneda='DOP')
if __name__=='__main__': app.run(host='0.0.0.0',port=5000)
