import pandas as pd
import numpy as np
import warnings


def agregar_variables_temporales(df: pd.DataFrame) -> pd.DataFrame:
    """Agregar ANIO, MES, TRIMESTRE, NRO_DIA_SEMANA, DIA_SEMANA, ES_FIN_SEMANA.

    Asume que 'DIA_TRANSPORTE' es datetime.
    """
    df = df.copy()
    df['ANIO'] = df['DIA_TRANSPORTE'].dt.year
    df['MES'] = df['DIA_TRANSPORTE'].dt.month
    df['TRIMESTRE'] = df['DIA_TRANSPORTE'].dt.quarter
    df['NRO_DIA_SEMANA'] = df['DIA_TRANSPORTE'].dt.dayofweek

    dias_map = {0: 'LUNES', 1: 'MARTES', 2: 'MIERCOLES', 3: 'JUEVES', 4: 'VIERNES', 5: 'SABADO', 6: 'DOMINGO'}
    df['DIA_SEMANA'] = df['NRO_DIA_SEMANA'].map(dias_map)
    df['ES_FIN_SEMANA'] = df['NRO_DIA_SEMANA'] >= 5
    return df


def crear_dataset_analitico(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa por las columnas solicitadas y calcula las agregaciones.

    Rellena NaNs resultantes según la especificación.
    """
    cols_group = ['NOMBRE_EMPRESA', 'LINEA', 'AMBA', 'TIPO_TRANSPORTE', 'JURISDICCION', 'PROVINCIA', 'MUNICIPIO']
    for c in cols_group:
        if c not in df.columns:
            raise KeyError(f"Columna requerida no encontrada: {c}")

    # Día distinto de movimiento
    grouped = df.groupby(cols_group)

    agg = grouped['CANTIDAD'].agg(
        cantidad_total='sum',
        cantidad_promedio_diaria='mean',
        cantidad_maxima_diaria='max',
        cantidad_minima_diaria='min',
        cantidad_desvio='std'
    ).reset_index()

    # dias_con_movimiento
    dias = grouped['DIA_TRANSPORTE'].nunique().reset_index().rename(columns={'DIA_TRANSPORTE': 'dias_con_movimiento'})
    agg = agg.merge(dias, on=cols_group, how='left')

    # cantidad dia habil / fin de semana
    df_dia_habil = df[~df['ES_FIN_SEMANA']].groupby(cols_group)['CANTIDAD'].sum().reset_index().rename(columns={'CANTIDAD': 'cantidad_dia_habil'})
    df_fin = df[df['ES_FIN_SEMANA']].groupby(cols_group)['CANTIDAD'].sum().reset_index().rename(columns={'CANTIDAD': 'cantidad_fin_semana'})
    agg = agg.merge(df_dia_habil, on=cols_group, how='left')
    agg = agg.merge(df_fin, on=cols_group, how='left')

    # porcentaje_fin_semana
    agg['cantidad_dia_habil'] = agg['cantidad_dia_habil'].fillna(0)
    agg['cantidad_fin_semana'] = agg['cantidad_fin_semana'].fillna(0)
    agg['porcentaje_fin_semana'] = agg.apply(lambda r: (r['cantidad_fin_semana'] / r['cantidad_total']) if r['cantidad_total'] != 0 else 0.0, axis=1)

    # Rellenar cantidad_desvio NaN con 0 (grupos con un solo registro)
    n_desvio_nan = agg['cantidad_desvio'].isna().sum()
    if n_desvio_nan > 0:
        warnings.warn(f"cantidad_desvio tiene {n_desvio_nan} NaN; rellenando con 0")
        agg['cantidad_desvio'] = agg['cantidad_desvio'].fillna(0)

    # Rellenar cualquier otro NaN con 0
    other_nans = agg.isna().sum()
    for col, n in other_nans.items():
        if n > 0 and col != 'cantidad_desvio':
            warnings.warn(f"Columna {col} tiene {n} NaNs después de la agregación; rellenando con 0")
            agg[col] = agg[col].fillna(0)

    return agg


def tratar_outliers(df: pd.DataFrame, columna: str = 'cantidad_total', factor_iqr: float = 3.0) -> pd.DataFrame:
    """Aplica winsorización superior basada en IQR y reporta los outliers.

    NO elimina filas; reemplaza valores superiores al límite por el límite.
    """
    df = df.copy()
    if columna not in df.columns:
        raise KeyError(f"Columna {columna} no encontrada en el dataframe")

    q1 = df[columna].quantile(0.25)
    q3 = df[columna].quantile(0.75)
    iqr = q3 - q1
    limite_sup = q3 + factor_iqr * iqr

    mask_out = df[columna] > limite_sup
    n_out = mask_out.sum()
    if n_out > 0:
        # Reportar qué líneas/empresas son outliers
        muestras = df.loc[mask_out, ['NOMBRE_EMPRESA', 'LINEA', columna]]
        warnings.warn(f"{n_out} outliers detectados en {columna}. Ejemplos:\n{muestras.head().to_string(index=False)}")
        # Winsorización: limitar al límite superior
        df.loc[mask_out, columna] = limite_sup
    return df
