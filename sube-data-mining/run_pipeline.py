import os
import warnings
warnings.filterwarnings('always')

from src.etl import cargar_datos, limpiar_datos, exportar_resultados
from src.features import agregar_variables_temporales, crear_dataset_analitico, tratar_outliers
from src.clustering import escalar_variables, evaluar_k, seleccionar_k, entrenar_kmeans, reasignar_etiquetas, guardar_scaler
from src.visualizations import transacciones_por_mes, transacciones_por_tipo, top10_lineas, top10_municipios

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA

# Rutas
RAW = 'data/raw/sube_2025.csv'
RUTA_MODELO = 'data/processed/dataset_modelo.csv'
RUTA_CLUSTERS = 'outputs/resultados_clusters.csv'
GRAFI_DIR = 'outputs/graficos'
SCALER_PATH = 'outputs/scaler.joblib'

os.makedirs(GRAFI_DIR, exist_ok=True)

try:
    print('Cargando datos...')
    df_raw = cargar_datos(RAW)
    print('Shape raw:', df_raw.shape)

    print('Limpiando datos...')
    df = limpiar_datos(df_raw)
    print('Shape limpio:', df.shape)

    print('Agregando variables temporales...')
    df = agregar_variables_temporales(df)

    print('Creando dataset analítico...')
    df_analitico = crear_dataset_analitico(df)
    print('Shape analítico:', df_analitico.shape)

    print('Tratando outliers (winsorización sobre cantidad_total)...')
    df_analitico = tratar_outliers(df_analitico, columna='cantidad_total', factor_iqr=3.0)

    # Selección de variables para clustering
    vars_cluster = ['cantidad_total','cantidad_promedio_diaria','cantidad_maxima_diaria','cantidad_minima_diaria','cantidad_desvio','dias_con_movimiento','porcentaje_fin_semana']

    print('Escalando variables...')
    X_scaled, scaler = escalar_variables(df_analitico, vars_cluster)
    guardar_scaler(scaler, SCALER_PATH)

    print('Evaluando K de 2 a 10...')
    df_eval = evaluar_k(X_scaled, 2, 10)
    print(df_eval)

    print('Seleccionando K final...')
    k = seleccionar_k(df_eval, k_preferido=3, umbral_silhouette=0.25)
    print('K seleccionado:', k)

    print('Entrenando KMeans final...')
    modelo = entrenar_kmeans(X_scaled, k, random_state=42)

    print('Reasignando etiquetas por demanda...')
    df_result = reasignar_etiquetas(df_analitico, modelo, X_scaled, columna_orden='cantidad_total')

    # Estadísticas por cluster
    stats = df_result.groupby('cluster').agg(
        promedio_cantidad_total=('cantidad_total','mean'),
        promedio_cantidad_promedio_diaria=('cantidad_promedio_diaria','mean'),
        promedio_cantidad_maxima_diaria=('cantidad_maxima_diaria','mean'),
        promedio_dias_con_movimiento=('dias_con_movimiento','mean'),
        promedio_porcentaje_fin_semana=('porcentaje_fin_semana','mean'),
        cantidad_registros=('LINEA','count')
    ).reset_index()

    print('Estadísticas por cluster:\n', stats)

    # Exportar resultados
    print('Exportando CSVs...')
    exportar_resultados(df_result, stats, RUTA_MODELO, RUTA_CLUSTERS)
    print('Exportados:', RUTA_MODELO, RUTA_CLUSTERS)

    # Generar gráficos solicitados
    print('Generando gráficos...')
    transacciones_por_mes(df, os.path.join(GRAFI_DIR, 'transacciones_por_mes.png'))
    transacciones_por_tipo(df, os.path.join(GRAFI_DIR, 'transacciones_por_tipo.png'))
    top10_lineas(df_result, os.path.join(GRAFI_DIR, 'top10_lineas.png'))
    top10_municipios(df_result, os.path.join(GRAFI_DIR, 'top10_municipios.png'))

    # Metodo del codo e silhouette
    plt.figure(figsize=(8,5))
    plt.plot(df_eval['k'], df_eval['inercia'], marker='o')
    plt.xlabel('k')
    plt.ylabel('Inercia')
    plt.title('Método del codo - Inercia vs k')
    plt.axvline(k, color='red', linestyle='--')
    plt.tight_layout()
    plt.savefig(os.path.join(GRAFI_DIR,'metodo_codo.png'))
    plt.close()

    plt.figure(figsize=(8,5))
    plt.plot(df_eval['k'], df_eval['silhouette'], marker='o')
    plt.xlabel('k')
    plt.ylabel('Silhouette')
    plt.title('Silhouette score vs k')
    plt.axvline(k, color='red', linestyle='--')
    plt.tight_layout()
    plt.savefig(os.path.join(GRAFI_DIR,'silhouette_scores.png'))
    plt.close()

    # Distribución de clusters
    plt.figure(figsize=(8,5))
    df_result['cluster'].value_counts().sort_index().plot(kind='bar')
    plt.xlabel('Cluster')
    plt.ylabel('Cantidad de registros')
    plt.title('Distribución de clusters')
    plt.tight_layout()
    plt.savefig(os.path.join(GRAFI_DIR,'distribucion_clusters.png'))
    plt.close()

    # Promedios por cluster (barras agrupadas) - usar matplotlib para evitar parámetros incompatibles
    cols_plot = ['cantidad_total','cantidad_promedio_diaria','dias_con_movimiento']
    mean_by_cluster = df_result.groupby('cluster')[cols_plot].mean().reset_index()
    ax = mean_by_cluster.set_index('cluster').plot(kind='bar', figsize=(10,6))
    ax.set_xlabel('Cluster')
    ax.set_ylabel('Promedio')
    plt.tight_layout()
    plt.savefig(os.path.join(GRAFI_DIR,'promedios_por_cluster.png'))
    plt.close()

    # Scatter clusters usando datos escalados (ej: cantidad_total y cantidad_promedio_diaria)
    idx_total = vars_cluster.index('cantidad_total')
    idx_promedio = vars_cluster.index('cantidad_promedio_diaria')
    plt.figure(figsize=(8,6))
    for cl in sorted(df_result['cluster'].unique()):
        mask = df_result['cluster']==cl
        plt.scatter(X_scaled[mask, idx_total], X_scaled[mask, idx_promedio], label=f'Cluster {cl}', alpha=0.6)
    plt.xlabel('cantidad_total (escalada)')
    plt.ylabel('cantidad_promedio_diaria (escalada)')
    plt.title('Scatter de variables escaladas por cluster')
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(GRAFI_DIR,'scatter_clusters.png'))
    plt.close()

    # PCA a 2 componentes sobre X_scaled
    pca = PCA(n_components=2, random_state=42)
    pc = pca.fit_transform(X_scaled)
    plt.figure(figsize=(8,6))
    for cl in sorted(df_result['cluster'].unique()):
        mask = df_result['cluster']==cl
        plt.scatter(pc[mask,0], pc[mask,1], label=f'Cluster {cl}', alpha=0.6)
    plt.xlabel('PC1')
    plt.ylabel('PC2')
    plt.title('PCA (2 comp) - clusters')
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(GRAFI_DIR,'pca_clusters.png'))
    plt.close()

    print('Gráficos guardados en', GRAFI_DIR)
    print('Pipeline finalizado con éxito')

except Exception as e:
    print('Error durante el pipeline:', e)
    raise
