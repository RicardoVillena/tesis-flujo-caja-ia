# Mejora del dataset y del pronóstico de flujo de caja libre

El panel documental conserva 4.221 filas y aumenta la cobertura del flujo de caja libre (FCL) del 92,35 % al 94,46 %. En una comparación exploratoria de 2017 a 2021, la combinación que usa el panel documental redujo en dólares el RMSE un 4,58 % y el MAE un 2,47 %. En soles, la misma combinación redujo el MAE un 0,56 % y aumentó el RMSE un 0,84 %, frente al Sprint 09.

## Calidad y trazabilidad de los datos

| Indicador | Panel original | Panel documental | Cambio |
|---|---:|---:|---:|
| Filas | 4.221 | 4.221 | 0 |
| FCO con valor | 4.131 | 4.220 | +89 |
| CAPEX con valor | 3.974 | 4.009 | +35 |
| FCL con valor | 3.898 | 3.987 | +89 |
| FCL con versión publicada al corte integrada | 0 | 19 | +19 |

Los incrementos de completitud recuperan el trabajo del Avance 05. Este avance incorpora las versiones publicadas de FCO y CAPEX con fecha acreditada al 30 de abril del año siguiente y registra su fuente. En siete filas, el FCL de esa publicación difiere del recuperado en el Avance 05. La diferencia documenta el importe disponible al corte. El panel conserva los valores originales y las recuperaciones para cotejo. También integra las publicaciones fechadas de inflación para los 21 ejercicios y de PBI para 6. El cotejo histórico completo del Avance 09 abarca 15 pares de cuatro empresas, el 0,53 % de los 2.822 orígenes candidatos del piloto. [Panel documental](salidas/panel_documental.csv) · [Cotejo por fila](salidas/cotejo_versiones.csv) · [Avance 09](../avance_09_ampliacion/INFORME_AMPLIACION.md)

Las columnas `FCO_para_estudio`, `CAPEX_para_estudio` y `FCL_para_estudio` contienen los importes que usa el estudio. `usa_version_financiera_fechada` identifica las filas que toman los importes publicados al corte. En las demás filas, las columnas de estudio toman los valores del panel recuperado en el Avance 05.

## Comparación predictiva

La evaluación usa las mismas 666 observaciones, etiquetas de FCL y años objetivo del Sprint 09, con 119 casos en USD y 547 en PEN. Los errores son medias de los cinco indicadores anuales, en la escala monetaria del Sprint 09. Un valor menor indica un error menor. Los porcentajes de la tabla se calculan frente a la referencia publicada.

| Moneda | Error | Sprint 09 | Ensamble con panel documental | Combinación 75/25 con panel documental | Combinación 75/25 con panel original |
|---|---|---:|---:|---:|---:|
| USD | RMSE | 188.714,03 | 207.118,82 (+9,75 %) | 180.071,93 (−4,58 %) | 180.570,22 (−4,32 %) |
| USD | MAE | 85.587,75 | 96.945,36 (+13,27 %) | 83.474,99 (−2,47 %) | 83.123,88 (−2,88 %) |
| PEN | RMSE | 233.620,76 | 250.032,41 (+7,02 %) | 235.585,01 (+0,84 %) | 231.011,81 (−1,12 %) |
| PEN | MAE | 75.331,16 | 77.673,75 (+3,11 %) | 74.910,53 (−0,56 %) | 74.183,93 (−1,52 %) |

La reducción en USD con el panel documental equivale a 8.642,10 de RMSE y 2.112,75 de MAE en la escala de la referencia. Ambos errores bajaron en dos de cinco años. En PEN el MAE bajó en tres de cinco años y el RMSE en uno de cinco. El CSV incluye también la comparación con persistencia y los resultados por año. [Comparaciones completas](salidas/comparacion_errores.csv) · [Errores anuales](salidas/metricas_anuales.csv) · [Predicciones por observación](salidas/predicciones_pareadas.csv)

## Efecto del cambio de dataset

Al usar el mismo ensamble sobre los dos paneles, el documental incrementó el RMSE y el MAE en cada moneda. En la combinación 75/25, el panel documental redujo el RMSE en USD un 0,28 % frente al panel original y aumentó su MAE un 0,42 %. En PEN elevó ambos errores, 1,98 % en RMSE y 0,98 % en MAE. La reducción frente al Sprint 09 se observa principalmente al combinar pronósticos y aparece también con el panel original.

La combinación 75/25 se probó después del primer resultado y reutiliza años ya examinados. Conserva el 75 % del pronóstico publicado y añade el 25 % de un pronóstico relativo al activo, con las variables macroeconómicas archivadas del Sprint 09. Los 666 casos incluyen insumos con fecha o unidad pendiente de verificación. La evaluación sustenta una mejora exploratoria, y la referencia vigente sigue siendo Sprint 09 hasta una comparación temporal independiente. El tramo 2022–2025 se excluyó del cálculo de errores. [Protocolo](PROTOCOLO.md) · [Referencia del Sprint 09](../../reports/sprint_09/experimento_final/resumen_tecnico.md)

## Reproducción

El notebook contiene el informe y permite consultar las tablas guardadas o regenerar el estudio. Desde la raíz del proyecto, este comando reconstruye el panel y las predicciones y compara los siete CSV byte a byte con las salidas guardadas.

```bash
python mejora_dataset/avance_10_datos_prediccion/estudio.py --check
```

[Notebook](estudio_datos_prediccion.ipynb) · [Código](estudio.py)
