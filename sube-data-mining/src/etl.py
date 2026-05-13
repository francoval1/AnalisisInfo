import pandas as pd
import csv
import warnings


def cargar_datos(ruta: str) -> pd.DataFrame:
    """Cargar CSV de SUBE con manejo de encoding.

    Intenta UTF-8 y si falla reintenta con latin-1. Devuelve DataFrame crudo.
    """
    try:
        df = pd.read_csv(ruta, sep=",", encoding="utf-8")
        return df
    except Exception as e_utf8:
        warnings.warn(f"Falló lectura con utf-8: {e_utf8}. Reintentando con latin-1")
        try:
            df = pd.read_csv(ruta, sep=",", encoding="latin-1")
            return df
        except Exception as e_latin:
            raise RuntimeError(f"No se pudo leer el CSV con utf-8 ni latin-1: {e_latin}")


def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica las reglas de limpieza descritas en la especificación.

    - Convierte tipos
    - Normaliza texto
    - Filtra año 2025
    - Maneja DATO_PRELIMINAR
    """
    df = df.copy()

    # Normalizar nombres de columnas (por si vienen con espacios)
    df.columns = [c.strip() for c in df.columns]

    # Convertir DIA_TRANSPORTE
    if 'DIA_TRANSPORTE' in df.columns:
        df['DIA_TRANSPORTE'] = pd.to_datetime(df['DIA_TRANSPORTE'], format="%Y-%m-%d", errors='coerce')
        n_null_dates = df['DIA_TRANSPORTE'].isna().sum()
        if n_null_dates > 0:
            warnings.warn(f"{n_null_dates} filas con DIA_TRANSPORTE inválido convertidas a NaT y serán descartadas")
            df = df.dropna(subset=['DIA_TRANSPORTE'])

    # Convertir CANTIDAD a int64
    if 'CANTIDAD' in df.columns:
        # Permitir comas o puntos mal formateados
        def to_int_safe(x):
            try:
                return int(x)
            except Exception:
                return pd.NA

        df['CANTIDAD'] = df['CANTIDAD'].apply(to_int_safe)
        n_bad = df['CANTIDAD'].isna().sum()
        if n_bad > 0:
            warnings.warn(f"{n_bad} filas con CANTIDAD no numérica serán descartadas")
            df = df.dropna(subset=['CANTIDAD'])
        df['CANTIDAD'] = df['CANTIDAD'].astype('int64')

    # Normalizar texto: strip y upper
    text_cols = df.select_dtypes(include=['object']).columns.tolist()
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip().str.upper()
        # reemplazar 'NAN' creados por el to-string si originalmente eran NaN
        df[col] = df[col].replace({'NAN': pd.NA})

    # Reportar nulos por columna
    nulls = df.isna().sum()
    for col, n in nulls.items():
        if n > 0:
            warnings.warn(f"Columna {col} tiene {n} valores nulos")

    # Tratar campos vacíos en JURISDICCION, PROVINCIA, MUNICIPIO
    for col in ['JURISDICCION', 'PROVINCIA', 'MUNICIPIO']:
        if col in df.columns:
            df[col] = df[col].fillna('SIN_DATO')
            df.loc[df[col].astype(str).str.strip() == '', col] = 'SIN_DATO'

    # Tratar CANTIDAD <= 0
    if 'CANTIDAD' in df.columns:
        mask_nonpos = df['CANTIDAD'] <= 0
        if mask_nonpos.any():
            warnings.warn(f"{mask_nonpos.sum()} filas con CANTIDAD <= 0 serán descartadas")
            df = df.loc[~mask_nonpos]

    # Validar DATO_PRELIMINAR
    if 'DATO_PRELIMINAR' in df.columns:
        uniques = df['DATO_PRELIMINAR'].dropna().unique().tolist()
        if any(u != 'NO' for u in uniques):
            warnings.warn(f"Se encontraron valores distintos de 'NO' en DATO_PRELIMINAR: {uniques}")
        # Eliminar la columna porque no aporta variabilidad
        df = df.drop(columns=['DATO_PRELIMINAR'])

    # Filtrar año 2025
    if 'DIA_TRANSPORTE' in df.columns:
        df = df[df['DIA_TRANSPORTE'].dt.year == 2025]

    return df


def exportar_resultados(df_modelo: pd.DataFrame, df_clusters: pd.DataFrame, ruta_modelo: str, ruta_clusters: str) -> None:
    """Exporta dataset_modelo y resultados_clusters a CSV.

    Guarda con encoding utf-8 y sin índice.
    """
    df_modelo.to_csv(ruta_modelo, index=False, encoding='utf-8')
    df_clusters.to_csv(ruta_clusters, index=False, encoding='utf-8')
