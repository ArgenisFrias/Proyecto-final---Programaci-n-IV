import json
import joblib
import pandas as pd
import sqlite3
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from extract import ROOT, extract
NUM = ['habitaciones','banos','metros_cuadrados','antiguedad_anios','parqueos']
CAT = ['zona','tipo_propiedad','estado_propiedad']
FEATURES = NUM + CAT

def train():
    with sqlite3.connect(ROOT/'data/viviendas.db') as conn:
        df = pd.read_sql_query('SELECT * FROM viviendas', conn)
    # Restaurar los nulos originales de predictores para ajustar imputación solo con entrenamiento.
    raw = extract().drop_duplicates().set_index('id_vivienda')
    for col in FEATURES:
        df.loc[df.id_vivienda.map(raw[col].isna()).fillna(False),col] = float('nan')
    X_train,X_test,y_train,y_test = train_test_split(df[FEATURES],df.precio_dop,test_size=.2,random_state=42)
    resultados = {}
    modelos = {}
    for nombre,modelo in [('Regresion Lineal',LinearRegression()),('Random Forest',RandomForestRegressor(n_estimators=100,random_state=42))]:
        pre = ColumnTransformer([('num',SimpleImputer(strategy='median'),NUM),('cat',Pipeline([('imputar',SimpleImputer(strategy='most_frequent')),('codificar',OneHotEncoder(handle_unknown='ignore'))]),CAT)])
        pipe = Pipeline([('preparar',pre),('modelo',modelo)])
        cv = -cross_val_score(pipe,X_train,y_train,cv=5,scoring='neg_mean_absolute_error').mean()
        pipe.fit(X_train,y_train)
        pred = pipe.predict(X_test)
        resultados[nombre] = {'MAE':mean_absolute_error(y_test,pred),'RMSE':root_mean_squared_error(y_test,pred),'R2':r2_score(y_test,pred),'MAE_CV':cv}
        modelos[nombre] = pipe
    ganador = min(resultados,key=lambda n:resultados[n]['MAE_CV'])
    joblib.dump(modelos[ganador],ROOT/'models/modelo_viviendas.pkl')
    info = {'modelo_final':ganador,'entrenamiento':len(X_train),'prueba':len(X_test),'metricas':resultados}
    (ROOT/'models/metricas.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
    print(info)
if __name__ == '__main__': train()
