import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from .plot_utils import formato_millones, format_axis_millones, etiquetar_barras, guardar_grafico


def transacciones_por_mes(df: pd.DataFrame, ruta_salida: str):
    """Guarda gráfico de transacciones por mes (suma de CANTIDAD)."""
    s = df.groupby(df['DIA_TRANSPORTE'].dt.month)['CANTIDAD'].sum()
    fig, ax = plt.subplots(figsize=(10,6))
    sns.barplot(x=s.index, y=s.values, palette='Blues', ax=ax)
    ax.set_xlabel('Mes', fontsize=12)
    ax.set_ylabel('Cantidad de transacciones (millones)', fontsize=12)
    ax.set_title('Transacciones mensuales SUBE 2025', fontsize=14)
    format_axis_millones(ax, axis='y')
    etiquetar_barras(ax, orientacion='vertical', separacion=0.02)
    guardar_grafico(fig, ruta_salida)


def transacciones_por_tipo(df: pd.DataFrame, ruta_salida: str):
    s = df.groupby('TIPO_TRANSPORTE')['CANTIDAD'].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10,6))
    sns.barplot(x=s.values, y=s.index, palette='viridis', ax=ax)
    ax.set_xlabel('Cantidad de transacciones (millones)', fontsize=12)
    ax.set_ylabel('Tipo de transporte', fontsize=12)
    ax.set_title('Transacciones por tipo de transporte', fontsize=14)
    format_axis_millones(ax, axis='x')
    etiquetar_barras(ax, orientacion='horizontal', separacion=0.02)
    guardar_grafico(fig, ruta_salida)


def top10_lineas(df_analitico: pd.DataFrame, ruta_salida: str):
    s = df_analitico.sort_values('cantidad_total', ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(12,7))
    sns.barplot(x='cantidad_total', y='LINEA', data=s, palette='magma', ax=ax)
    ax.set_xlabel('Cantidad total (millones)', fontsize=12)
    ax.set_ylabel('Línea', fontsize=12)
    ax.set_title('Top 10 líneas por cantidad de transacciones', fontsize=14)
    format_axis_millones(ax, axis='x')
    etiquetar_barras(ax, orientacion='horizontal', separacion=0.02)
    guardar_grafico(fig, ruta_salida)


def top10_municipios(df_analitico: pd.DataFrame, ruta_salida: str):
    s = df_analitico.groupby('MUNICIPIO')['cantidad_total'].sum().sort_values(ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(12,7))
    sns.barplot(x=s.values, y=s.index, palette='cubehelix', ax=ax)
    ax.set_xlabel('Cantidad total (millones)', fontsize=12)
    ax.set_ylabel('Municipio', fontsize=12)
    ax.set_title('Top 10 municipios por cantidad de transacciones', fontsize=14)
    format_axis_millones(ax, axis='x')
    etiquetar_barras(ax, orientacion='horizontal', separacion=0.02)
    guardar_grafico(fig, ruta_salida)

# Las demás funciones (metodo_codo, silhouette_scores, distribucion_clusters, prom_por_cluster, scatter, pca) pueden implementarse según necesidad en el notebook llamando a matplotlib directamente.
