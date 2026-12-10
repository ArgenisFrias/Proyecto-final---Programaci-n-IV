import logging
import pandas as pd

def transform(df):
    df = df.copy()
    logging.info('Registros iniciales: %s', len(df))
    logging.info('Duplicados exactos eliminados: %s', df.duplicated().sum())
    df = df.drop_duplicates().copy()
    if df.id_vivienda.duplicated().any():
        raise ValueError('Identificadores repetidos con datos diferentes')
    for col in ['habitaciones','banos','metros_cuadrados','antiguedad_anios','parqueos','precio_dop']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    for col in ['precio_dop','metros_cuadrados']:
        invalidos = df[col].le(0)
        logging.info('%s no positivos: %s', col, invalidos.sum())
        df.loc[invalidos,col] = float('nan')
    for col in ['habitaciones','banos','antiguedad_anios','parqueos']:
        df.loc[df[col].lt(0) | (df[col]%1 != 0),col] = float('nan')
    for col in ['zona','tipo_propiedad','estado_propiedad']:
        df[col] = df[col].astype('string').str.strip().replace('',pd.NA)
    # Para el dataset descriptivo usamos moda y mediana; el modelo ajusta sus propias imputaciones.
    for col in ['habitaciones','banos','antiguedad_anios','parqueos','zona','tipo_propiedad','estado_propiedad','metros_cuadrados']:
        valor = df[col].median() if col == 'metros_cuadrados' else df[col].mode().iloc[0]
        logging.info('%s: %s imputaciones con %s', col, df[col].isna().sum(), valor)
        df[col] = df[col].fillna(valor)
    logging.info('Filas sin precio excluidas: %s', df.precio_dop.isna().sum())
    df = df.dropna(subset=['precio_dop']).copy()
    df['fecha_publicacion'] = pd.to_datetime(df.fecha_publicacion, errors='coerce').dt.strftime('%Y-%m-%d')
    logging.info('Fechas inválidas: %s', df.fecha_publicacion.isna().sum())
    df['precio_por_m2'] = df.precio_dop / df.metros_cuadrados
    logging.info('Registros finales: %s', len(df))
    return df
