import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def transacciones_por_mes(df: pd.DataFrame, ruta_salida: str):
    """Guarda gráfico de transacciones por mes (suma de CANTIDAD)."""
    s = df.groupby(df['DIA_TRANSPORTE'].dt.month)['CANTIDAD'].sum()
    plt.figure(figsize=(8,5))
    sns.barplot(x=s.index, y=s.values, palette='Blues')
    plt.xlabel('Mes')
    plt.ylabel('Cantidad')
    plt.title('Transacciones por mes (2025)')
    plt.tight_layout()
    plt.savefig(ruta_salida)
    plt.close()


def transacciones_por_tipo(df: pd.DataFrame, ruta_salida: str):
    s = df.groupby('TIPO_TRANSPORTE')['CANTIDAD'].sum().sort_values(ascending=False)
    plt.figure(figsize=(8,5))
    sns.barplot(x=s.values, y=s.index, palette='viridis')
    plt.xlabel('Cantidad')
    plt.ylabel('Tipo de transporte')
    plt.title('Transacciones por tipo de transporte')
    plt.tight_layout()
    plt.savefig(ruta_salida)
    plt.close()


def top10_lineas(df_analitico: pd.DataFrame, ruta_salida: str):
    s = df_analitico.sort_values('cantidad_total', ascending=False).head(10)
    plt.figure(figsize=(10,6))
    sns.barplot(x='cantidad_total', y='LINEA', data=s, palette='magma')
    plt.xlabel('Cantidad total')
    plt.ylabel('Línea')
    plt.title('Top 10 líneas por cantidad_total')
    plt.tight_layout()
    plt.savefig(ruta_salida)
    plt.close()


def top10_municipios(df_analitico: pd.DataFrame, ruta_salida: str):
    s = df_analitico.groupby('MUNICIPIO')['cantidad_total'].sum().sort_values(ascending=False).head(10)
    plt.figure(figsize=(10,6))
    sns.barplot(x=s.values, y=s.index, palette='cubehelix')
    plt.xlabel('Cantidad total')
    plt.ylabel('Municipio')
    plt.title('Top 10 municipios por cantidad_total')
    plt.tight_layout()
    plt.savefig(ruta_salida)
    plt.close()

# Las demás funciones (metodo_codo, silhouette_scores, distribucion_clusters, prom_por_cluster, scatter, pca) pueden implementarse según necesidad en el notebook llamando a matplotlib directamente.
