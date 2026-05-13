# Segmentación de líneas SUBE 2025

Objetivo

Identificar grupos de líneas y servicios con patrones de demanda similares a partir de los registros SUBE 2025 para apoyar decisiones operativas.

Estructura

sigue la estructura provista en la especificación del encargo.

Cómo ejecutar

1. Colocar `sube_2025.csv` en `data/raw/`.
2. Crear un entorno virtual con Python 3.10+.
3. Instalar dependencias:

```powershell
pip install -r requirements.txt
```

4. Abrir el notebook:

```powershell
jupyter notebook notebooks/01_analisis_sube_2025.ipynb
```

Decisiones de ETL y metodología están documentadas en los módulos dentro de `src/`.
