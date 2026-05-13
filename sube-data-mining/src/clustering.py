import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import warnings
import joblib


def escalar_variables(df: pd.DataFrame, variables: list):
    """Escala variables con StandardScaler.

    Devuelve X_scaled (np.ndarray) y el objeto scaler.
    """
    scaler = StandardScaler()
    X = df[variables].values
    X_scaled = scaler.fit_transform(X)
    return X_scaled, scaler


def evaluar_k(X_scaled: np.ndarray, k_min: int = 2, k_max: int = 10) -> pd.DataFrame:
    """Evalúa KMeans para K en rango [k_min, k_max].

    Retorna DataFrame con columnas: k, inercia, silhouette
    """
    resultados = []
    n_samples = X_scaled.shape[0]
    for k in range(k_min, k_max + 1):
        if k >= n_samples:
            warnings.warn(f"k={k} >= n_samples={n_samples}, saltando")
            continue
        km = KMeans(n_clusters=k, random_state=42, n_init=10, max_iter=300)
        labels = km.fit_predict(X_scaled)
        inertia = km.inertia_
        sil = None
        try:
            if 1 < len(set(labels)) < n_samples:
                sil = silhouette_score(X_scaled, labels)
        except Exception as e:
            warnings.warn(f"No se pudo calcular silhouette para k={k}: {e}")
        resultados.append({'k': k, 'inercia': inertia, 'silhouette': sil})
    return pd.DataFrame(resultados)


def seleccionar_k(df_evaluacion: pd.DataFrame, k_preferido: int = 3, umbral_silhouette: float = 0.25) -> int:
    """Selecciona K según la regla especificada.

    - Si silhouette con K=3 >= umbral -> retorna 3
    - Si no, retorna el k con mayor silhouette en rango 2-6
    """
    # Buscar K=3
    row_k3 = df_evaluacion[df_evaluacion['k'] == k_preferido]
    if not row_k3.empty and pd.notna(row_k3.iloc[0]['silhouette']) and row_k3.iloc[0]['silhouette'] >= umbral_silhouette:
        print(f"Se selecciona K={k_preferido} con silhouette={row_k3.iloc[0]['silhouette']}")
        return k_preferido

    # Filtrar rango 2-6
    df_range = df_evaluacion[(df_evaluacion['k'] >= 2) & (df_evaluacion['k'] <= 6)].copy()
    df_range = df_range.dropna(subset=['silhouette'])
    if df_range.empty:
        # fallback: elegir k con mayor silhouette entre disponibles
        best = df_evaluacion.sort_values('silhouette', ascending=False).head(1)
        k_best = int(best['k'].iloc[0])
        print(f"No hay silhouette válidos en 2-6; se selecciona k={k_best} por fallback")
        return k_best
    k_best = int(df_range.sort_values('silhouette', ascending=False).iloc[0]['k'])
    print(f"Se selecciona K={k_best} con silhouette={df_range.sort_values('silhouette', ascending=False).iloc[0]['silhouette']}")
    return k_best


def entrenar_kmeans(X_scaled: np.ndarray, k: int, random_state: int = 42) -> KMeans:
    """Entrena y retorna el modelo KMeans.
    """
    km = KMeans(n_clusters=k, random_state=random_state, n_init=10, max_iter=300)
    km.fit(X_scaled)
    return km


def reasignar_etiquetas(df: pd.DataFrame, modelo: KMeans, X_scaled: np.ndarray, columna_orden: str = 'cantidad_total') -> pd.DataFrame:
    """Reasigna etiquetas del modelo ordenadas por la media de columna_orden.

    Agrega columna 'cluster' al dataframe y retorna copia modificada.
    """
    df = df.copy()
    labels = modelo.predict(X_scaled)
    df['cluster_raw'] = labels

    # Calcular media por cluster
    medias = df.groupby('cluster_raw')[columna_orden].mean().reset_index().rename(columns={columna_orden: 'media_cantidad'})
    medias = medias.sort_values('media_cantidad').reset_index(drop=True)
    # Mapear cluster_raw -> nueva etiqueta ordenada 0..K-1
    mapping = {int(row['cluster_raw']): idx for idx, row in medias.reset_index().iterrows()}
    # Pero above mapping may be wrong due to reset_index usage; create correct mapping:
    mapping = {int(medias.loc[i,'cluster_raw']): i for i in range(len(medias))}

    df['cluster'] = df['cluster_raw'].map(mapping)
    df = df.drop(columns=['cluster_raw'])
    return df


def guardar_scaler(scaler, ruta: str):
    """Guarda el scaler con joblib para reutilizarlo."""
    joblib.dump(scaler, ruta)


def cargar_scaler(ruta: str):
    """Carga un scaler guardado con joblib."""
    return joblib.load(ruta)
