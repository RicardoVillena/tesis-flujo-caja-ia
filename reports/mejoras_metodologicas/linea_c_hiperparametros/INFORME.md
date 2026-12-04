# Línea C del plan de mejoras del FCL

**C1, C2 y C3 completados.** Se conserva boosting E1 como modelo principal. Ningún procedimiento predefinido cumplió la regla frente a boosting E1 y persistencia en la misma moneda.

## Evaluación

Se emplearon las mismas 666 observaciones históricas del Sprint 09, 119 en dólares y 547 en soles, con los 23 atributos de E1. Los cinco cortes externos van de 2017 a 2021. Cada ajuste usó etiquetas anteriores al año evaluado y por moneda. La selección interna usa tres años previos con ventanas expansivas. El alcance es retrospectivo. Los datos de 2022–2026 quedaron fuera.

Los porcentajes comparan promedios de cinco errores anuales. Un valor negativo indica reducción del error. Para sustituir al modelo principal se exige, frente a persistencia y boosting E1, al menos 1 % menos RMSE anual medio, RMSE menor en al menos cuatro de cinco años y MAE anual medio igual o menor. Se evaluaron los procedimientos con semilla 11 fijada de antemano, búsqueda conjunta de las cinco semillas y lineales. Las otras semillas muestran la estabilidad del método.

## C1 · Comparación de métodos de búsqueda

Se ejecutaron 6.000 intentos sobre HistGradientBoosting con pérdida absoluta para corregir persistencia. TPE y búsqueda aleatoria compartieron las semillas 11, 23, 37, 53 y 71 y sus 15 configuraciones iniciales por pareja. Cada estudio ejecutó 60 intentos, secuenciales y sin interrupción por desempeño. Los estudios independientes se ejecutaron en paralelo con un hilo por ajuste. La tabla resume las diferencias por semilla de TPE frente a aleatoria con selección por RMSE.

| Moneda | Mediana Δ RMSE % | Mediana Δ MAE % | Parejas con menor RMSE TPE |
| --- | --- | --- | --- |
| Dólares | 1,59 | 2,34 | 2 |
| Soles | 0,09 | 0,08 | 2 |

Al seleccionar en conjunto entre las 300 configuraciones de las cinco semillas de cada método, el contraste fue el siguiente.

| Moneda | Procedimiento | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | TPE, RMSE, 5 semillas | Aleatoria, RMSE, 5 semillas | 1,50 | 1,28 | 2 | No |
| Soles | TPE, RMSE, 5 semillas | Aleatoria, RMSE, 5 semillas | −0,59 | −0,96 | 5 | No |

## C2 · RMSE, MAE y criterio compuesto

Los tres criterios eligieron entre los mismos intentos de C1. El criterio compuesto promedia a partes iguales el RMSE y el MAE relativos a persistencia en cada año interno y después promedia los resultados entre años. La búsqueda TPE generó sus configuraciones guiada por RMSE interno.

| Moneda | Procedimiento | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | Aleatoria, MAE, 5 semillas | Aleatoria, RMSE, 5 semillas | 1,39 | −0,11 | 1 | No |
| Dólares | TPE, MAE, 5 semillas | TPE, RMSE, 5 semillas | −0,51 | −2,04 | 3 | No |
| Dólares | Aleatoria, Compuesto, 5 semillas | Aleatoria, RMSE, 5 semillas | 1,62 | −0,17 | 1 | No |
| Dólares | TPE, Compuesto, 5 semillas | TPE, RMSE, 5 semillas | 0,30 | 0,84 | 2 | No |
| Soles | Aleatoria, MAE, 5 semillas | Aleatoria, RMSE, 5 semillas | −0,31 | −1,39 | 3 | No |
| Soles | TPE, MAE, 5 semillas | TPE, RMSE, 5 semillas | −1,14 | −0,76 | 4 | Sí |
| Soles | Aleatoria, Compuesto, 5 semillas | Aleatoria, RMSE, 5 semillas | −0,73 | −1,22 | 3 | No |
| Soles | TPE, Compuesto, 5 semillas | TPE, RMSE, 5 semillas | −0,49 | 0,43 | 3 | No |

## C3 · Referencias lineales

Se ejecutaron 720 intentos para ElasticNet y Huber, con imputación, escalado de atributos y estandarización del residual con datos de cada entrenamiento. Solo se excluyeron configuraciones por fallo de convergencia o predicciones no finitas. Los intentos sin resultado interno fueron 0 y los ajustes externos saltados, 0. Los resultados de elastic net ampliado e Huber frente a Ridge y de la ampliación frente a la rejilla hasta 1 se muestran a continuación.

| Moneda | Procedimiento | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | ElasticNet hasta 10.000 | Ridge E1 | −6,17 | −9,01 | 3 | No |
| Dólares | Huber | Ridge E1 | 4,85 | 5,56 | 2 | No |
| Dólares | ElasticNet hasta 10.000 | ElasticNet hasta 1 | 0,00 | 0,00 | 0 | No |
| Soles | ElasticNet hasta 10.000 | Ridge E1 | −24,41 | −10,52 | 5 | Sí |
| Soles | Huber | Ridge E1 | −13,59 | −6,79 | 3 | No |
| Soles | ElasticNet hasta 10.000 | ElasticNet hasta 1 | 0,00 | 0,00 | 0 | No |

| Moneda | Procedimiento | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | ElasticNet hasta 10.000 | Boosting E1 | 0,06 | 3,92 | 2 | No |
| Dólares | Huber | Boosting E1 | 11,82 | 20,56 | 2 | No |
| Soles | ElasticNet hasta 10.000 | Boosting E1 | 42,90 | 18,92 | 0 | No |
| Soles | Huber | Boosting E1 | 63,34 | 23,87 | 0 | No |

## Comparación con el modelo principal y sensibilidad

La tabla recoge el procedimiento predefinido con menor RMSE anual medio por moneda frente a boosting E1. La decisión exige que también se cumplan las condiciones de MAE y consistencia anual.

| Moneda | Procedimiento | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | Aleatoria, RMSE, 5 semillas | Boosting E1 | −0,27 | 1,67 | 2 | No |
| Soles | TPE, MAE, 5 semillas | Boosting E1 | −0,34 | 1,13 | 3 | No |

Como sensibilidad se excluyó el emisor con mayor error cuadrático acumulado de persistencia por moneda. Estos son los resultados de esos mismos procedimientos en la sensibilidad.

| Moneda | Procedimiento | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | Aleatoria, RMSE, 5 semillas | Boosting E1 | −1,10 | 2,06 | 3 | No |
| Soles | TPE, MAE, 5 semillas | Boosting E1 | 0,01 | 1,35 | 2 | No |

## Reproducción

- [Notebook con código y resultados](linea_c_codigo_y_resultados.ipynb) · [Vista HTML](linea_c_codigo_y_resultados.html)
- [Plan original](https://github.com/RicardoVillena/tesis-flujo-caja-ia/blob/plan-de-mejoras/reports/plan_de_mejoras.md#63-optimización-de-hiperparámetros-línea-c) · [Protocolo](protocolo.json) · [Código del experimento](../../../src/linea_c_hiperparametros.py)
- [Intentos y métricas internas](intentos.jsonl) · [Configuraciones seleccionadas](selecciones.csv) · [Predicciones](predicciones.csv)
- [Resumen de comparaciones](comparaciones_resumen.csv) · [Comparaciones por año](comparaciones_anuales.csv) · [Métricas anuales con R²](metricas_anuales.csv) · [Métricas concatenadas](metricas_concatenadas.csv) · [Sensibilidad](sensibilidad.csv)

Entorno verificado con Python 3.12.3, Optuna 4.9.0, scikit-learn 1.9.0, pandas 3.0.5, NumPy 2.5.5 y SciPy 1.18.1. Con estas dependencias, `python -m src.linea_c_hiperparametros --trabajos 12` ejecuta el experimento desde la raíz. La carpeta temporal de caché guarda los resultados de cada estudio terminado para evitar repetirlo al reanudar con la misma versión.
