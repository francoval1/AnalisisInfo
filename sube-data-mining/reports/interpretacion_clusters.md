# Informe: Interpretación de clusters - SUBE 2025

## Resumen ejecutivo
Se realizó una segmentación de líneas/servicios a partir de los registros SUBE 2025 mediante K‑Means (método no supervisado). El objetivo fue identificar grupos con comportamientos de demanda similares para apoyar decisiones operativas: priorización de servicios, detección de zonas críticas y clasificación por niveles de demanda.

K seleccionado: 3. Aunque el Silhouette score es una métrica útil para validar la cohesión de los clusters (y en algunos casos k=2 puede alcanzar un Silhouette superior), se optó por k=3 porque produce una segmentación interpretable en tres categorías —bajo, medio y alto volumen— manteniendo un valor de Silhouette aceptable (silhouette(K=3) = 0.4379).

## Descripción del dataset procesado
- Registros crudos leídos: 541,557 filas.
- Registros tras limpieza: 541,555 (se descartaron 2 filas con `CANTIDAD <= 0`).
- Grupos analíticos (por NOMBRE_EMPRESA, LINEA, AMBA, TIPO_TRANSPORTE, JURISDICCION, PROVINCIA, MUNICIPIO): 1,949 filas.
- Outliers detectados sobre `cantidad_total` (IQR, umbral Q3 + 3*IQR): 184 grupos; se aplicó winsorización (reemplazo por el límite superior) para reducir la influencia en K‑Means.

## Variables usadas para clustering
- cantidad_total
- cantidad_promedio_diaria
- cantidad_maxima_diaria
- cantidad_minima_diaria
- cantidad_desvio
- dias_con_movimiento
- porcentaje_fin_semana

Se escalaron con StandardScaler antes de aplicar K‑Means. El scaler fue guardado para uso futuro.

## Tabla resumen por cluster
Los valores en la columna "Cantidad total promedio" están expresados en millones (M).

| Cluster | Cantidad de registros | % del total | Cantidad total promedio (M) | Promedio diario | Días con movimiento (promedio) | Interpretación |
|---:|---:|---:|---:|---:|---:|:--|
| 0 | 530 | 27.2% | 0.07 M | 1,227.4 | 95.4 | Bajo volumen |
| 1 | 1,193 | 61.2% | 1.03 M | 2,931.8 | 344.5 | Volumen medio |
| 2 | 226 | 11.6% | 6.08 M | 32,923.6 | 354.2 | Alto volumen |

*Notas*: las interpretaciones se asignaron automáticamente ordenando los clusters por la media de `cantidad_total` (menor → bajo, intermedio → medio, mayor → alto).

## Interpretación y recomendaciones operativas
1. Cluster 2 (alta demanda)
   - Priorizar mantenimiento, frecuencia y recursos operativos (flota, personal) en estas líneas.
   - Monitoreo continuo de congestión y análisis por tramo horario para ajustar oferta.
2. Cluster 1 (demanda media)
   - Evaluar mejoras selectivas: incremento de frecuencias en horarios pico, campañas de información.
   - Identificar subgrupos con tendencia a aumentar o disminuir (usar análisis temporal por mes/día).
3. Cluster 0 (baja demanda)
   - Revisar la viabilidad operativa: evaluar operación con unidades más pequeñas, servicios bajo demanda o integración con otros modos.
   - Considerar esquemas de subsidio o reestructuración si el objetivo es cobertura territorial.

## Consideraciones metodológicas (decisiones tomadas)
- Método: K‑Means porque no existe variable objetivo y el objetivo es descubrir agrupamientos naturales. Comentario en código: "El dataset no posee variable objetivo, por eso se usa un método no supervisado (K‑Means)."
- Winsorización aplicada a `cantidad_total` para limitar la influencia de líneas extremadamente grandes (K‑Means es sensible a outliers).
- Se eliminó la columna `DATO_PRELIMINAR` porque solo contiene "NO" y no aporta variabilidad.
- Se filtraron registros fuera de 2025 y filas con `CANTIDAD` no numérica o <= 0.

## Reproducibilidad y archivos generados
Para reproducir localmente (desde el root `c:\AnalisisInfo\sube-data-mining`):
```powershell
# activar virtualenv
.\.venv\Scripts\Activate.ps1

# instalar dependencias (si no están)
pip install -r requirements.txt

# ejecutar pipeline (genera CSVs y PNGs)
python run_pipeline.py

# abrir notebook para reproduccion paso a paso
jupyter notebook notebooks/01_analisis_sube_2025.ipynb
```
Archivos generados por el pipeline (ejemplos):
- `data/processed/dataset_modelo.csv`
- `outputs/resultados_clusters.csv`
- PNGs en `outputs/graficos/` (transacciones_por_mes.png, top10_lineas.png, metodo_codo.png, silhouette_scores.png, pca_clusters.png, etc.)

## Visualizaciones principales (generadas en `outputs/graficos/`)

![Transacciones por mes](../outputs/graficos/transacciones_por_mes.png)

![Transacciones por tipo](../outputs/graficos/transacciones_por_tipo.png)

![Top 10 líneas](../outputs/graficos/top10_lineas.png)

![Top 10 municipios](../outputs/graficos/top10_municipios.png)

![Método del codo](../outputs/graficos/metodo_codo.png)

![Silhouette scores](../outputs/graficos/silhouette_scores.png)

![Distribución de clusters](../outputs/graficos/distribucion_clusters.png)

![Promedios por cluster](../outputs/graficos/promedios_por_cluster.png)

![Scatter (escalado)](../outputs/graficos/scatter_clusters.png)

![PCA (2 componentes)](../outputs/graficos/pca_clusters.png)

## Siguientes pasos recomendados
- Análisis detallado por subgrupos temporales (por mes y por hora si se dispone de granularidad horaria) para detectar variaciones estacionales o picos.
- Validación con expertos operativos: contrastar clusters con conocimiento de la red para ajustar acciones.
- Implementar un dashboard interactivo para monitoreo continuo de demandas por cluster y evolución temporal.

---
Generado automáticamente. Si querés, puedo convertir esto a PDF o añadir visualizaciones embebidas aquí.
