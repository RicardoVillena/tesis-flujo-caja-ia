# Línea D del plan de mejoras del FCL

**D1, D2 y D3 evaluados.** Ninguna variante nueva de D1–D3 cumplió la regla frente a E1 y persistencia simultáneamente.

## Evaluación

Se utilizaron 666 observaciones de empresas no financieras de la SMV, 119 en dólares y 547 en soles, con los mismos 23 atributos E1 y años objetivo 2017–2021. Los tres cortes internos y el corte externo se construyeron con ventanas expansivas y entrenamiento anterior al año evaluado. Para favorecer un cambio de modelo se exigió un RMSE anual medio al menos 1 % menor, RMSE menor en 4 de 5 años y MAE anual medio igual o menor, frente a E1 y persistencia en la misma moneda. Los años objetivo posteriores a 2021 quedaron fuera.

## D1 y D2

Se ejecutaron 640 configuraciones de LightGBM y XGBoost, 32 por biblioteca en cada uno de los diez pliegues moneda-año. Los árboles pronosticaron el residual de la persistencia normalizado con el percentil 75 del residual absoluto del entrenamiento y se evaluaron en unidades monetarias. Se probaron las pérdidas absoluta y Huber o pseudo-Huber. Para cada biblioteca hubo dos contrastes externos, elegidos por RMSE interno medio o por un promedio de RMSE y MAE normalizados frente a persistencia. Los signos negativos indican reducción del error anual medio. [Parámetros de LightGBM](https://lightgbm.readthedocs.io/en/v4.6.0/Parameters.html) · [Parámetros de XGBoost](https://xgboost.readthedocs.io/en/release_3.1.0/parameter.html)

| Moneda | Método | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | LightGBM, criterio compuesto | Boosting E1 | 0,38 | 1,18 | 3 | No |
| Dólares | LightGBM, RMSE | Boosting E1 | −0,11 | 4,68 | 2 | No |
| Dólares | XGBoost, criterio compuesto | Boosting E1 | −0,48 | 2,91 | 1 | No |
| Dólares | XGBoost, RMSE | Boosting E1 | 2,48 | 5,05 | 1 | No |
| Soles | LightGBM, criterio compuesto | Boosting E1 | 1,08 | 1,69 | 1 | No |
| Soles | LightGBM, RMSE | Boosting E1 | 1,38 | 2,08 | 0 | No |
| Soles | XGBoost, criterio compuesto | Boosting E1 | 1,20 | 2,98 | 0 | No |
| Soles | XGBoost, RMSE | Boosting E1 | 2,26 | 4,22 | 1 | No |

Incluyendo el contraste frente a persistencia, se observaron las siguientes mejoras que alcanzaron el umbral respecto a esa referencia.

| Moneda | Método | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | LightGBM, criterio compuesto | Persistencia | −1,37 | −3,04 | 4 | Sí |
| Dólares | XGBoost, criterio compuesto | Persistencia | −2,22 | −1,38 | 4 | Sí |
| Dólares | E1 + Huber acotado | Persistencia | −1,54 | −2,88 | 4 | Sí |
| Dólares | E1 + árbol alternativo acotado | Persistencia | −2,18 | −3,54 | 4 | Sí |

## D3

Se probaron ensambles convexos con un peso de persistencia, un modelo de boosting y Huber de C3. Los pesos se ajustaron solo con los tres cortes internos. El peso medio de Huber en soles fue 61 % en el ensamble con E1 de la primera ronda. Se fijó una segunda prueba exploratoria tras observar ese resultado. En las mezclas acotadas, E1 aportó al menos 50 %, el modelo auxiliar hasta 25 % y el resto correspondió a persistencia. Para Huber acotado se recortaron los ratios a los cuantiles 1 y 99 del entrenamiento y su corrección absoluta se limitó al percentil 90 del residual absoluto histórico. También se probó un árbol alternativo como auxiliar. La selección de pesos protegida aplicó los límites de RMSE y MAE en los cortes internos.

| Moneda | Método | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | E1 + Huber + persistencia | Boosting E1 | 6,12 | 10,45 | 1 | No |
| Dólares | E1 + Huber acotado | Boosting E1 | 0,21 | 1,35 | 1 | No |
| Dólares | E1 + Huber, con límites de error interno | Boosting E1 | 6,11 | 10,28 | 1 | No |
| Dólares | E1 + árbol alternativo acotado | Boosting E1 | −0,44 | 0,66 | 3 | No |
| Dólares | Árbol alternativo + Huber | Boosting E1 | 6,97 | 9,96 | 1 | No |
| Soles | E1 + Huber + persistencia | Boosting E1 | 62,58 | 21,98 | 0 | No |
| Soles | E1 + Huber acotado | Boosting E1 | 0,12 | 0,32 | 0 | No |
| Soles | E1 + Huber, con límites de error interno | Boosting E1 | 62,32 | 21,58 | 0 | No |
| Soles | E1 + árbol alternativo acotado | Boosting E1 | 0,12 | 0,35 | 1 | No |
| Soles | Árbol alternativo + Huber | Boosting E1 | 63,05 | 22,39 | 0 | No |

### Efecto sobre Huber

| Moneda | Método | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | E1 + Huber acotado | Boosting E1 | 0,21 | 1,35 | 1 | No |
| Dólares | E1 + árbol alternativo acotado | Boosting E1 | −0,44 | 0,66 | 3 | No |
| Dólares | Huber acotado | Boosting E1 | 4,41 | 13,33 | 2 | No |
| Soles | E1 + Huber acotado | Boosting E1 | 0,12 | 0,32 | 0 | No |
| Soles | E1 + árbol alternativo acotado | Boosting E1 | 0,12 | 0,35 | 1 | No |
| Soles | Huber acotado | Boosting E1 | 1,36 | 3,51 | 1 | No |

## Decisión y sensibilidad

Los siguientes procedimientos obtuvieron el menor RMSE anual medio por moneda frente a E1 en la Línea D.

| Moneda | Método | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | XGBoost, criterio compuesto | Boosting E1 | −0,48 | 2,91 | 1 | No |
| Soles | E1 + árbol alternativo acotado | Boosting E1 | 0,12 | 0,35 | 1 | No |

Al excluir del cálculo el emisor con mayor error cuadrático de persistencia en cada moneda, con las predicciones ya fijadas, el mismo procedimiento presentó estos resultados.

| Moneda | Método | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | XGBoost, criterio compuesto | Boosting E1 | 1,30 | 3,13 | 2 | No |
| Soles | E1 + árbol alternativo acotado | Boosting E1 | 0,16 | 0,40 | 1 | No |

## Candidato por moneda con la calibración M3

Se ensambló y verificó un candidato para los 666 casos. En dólares usa la corrección por moneda de M3, ajustada con residuos fuera de muestra de años anteriores. En soles usa E1. Se eligió esta combinación al conocer la evidencia histórica de M3 y queda pendiente de confirmación independiente. [Experimento M3](../m3_sector_moneda/INFORME.md) · [Predicciones del candidato](candidato_por_moneda.csv)

| Moneda | Método | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | Candidato E1 calibrado por moneda | Boosting E1 | −1,00 | −0,20 | 4 | Sí |
| Dólares | Candidato E1 calibrado por moneda | Persistencia | −2,73 | −4,37 | 5 | Sí |
| Soles | Candidato E1 calibrado por moneda | Boosting E1 | 0,00 | 0,00 | 0 | No |
| Soles | Candidato E1 calibrado por moneda | Persistencia | −1,06 | −3,26 | 4 | Sí |

Con las predicciones fijadas y sin el emisor dominante por moneda, el contraste frente a E1 queda así.

| Moneda | Método | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
| --- | --- | --- | --- | --- | --- | --- |
| Dólares | Candidato E1 calibrado por moneda | Boosting E1 | −2,13 | −0,50 | 5 | Sí |
| Soles | Candidato E1 calibrado por moneda | Boosting E1 | 0,00 | 0,00 | 0 | No |

## Reproducción

- [Notebook con código y resultados](linea_d_codigo_y_resultados.ipynb) · [Vista HTML](linea_d_codigo_y_resultados.html)
- [Protocolo](protocolo.json) · [Código del experimento](../../../src/linea_d_algoritmos.py)
- [Búsqueda interna](busqueda_interna.csv) · [Selecciones](selecciones.csv) · [Pesos](pesos_ensambles.csv)
- [Resumen por moneda](comparaciones_resumen.csv) · [Comparaciones por año](comparaciones_anuales.csv) · [R², RMSE y MAE por año](metricas_anuales.csv)

Desde la raíz del repositorio, con LightGBM 4.6.0 y XGBoost CPU 3.1.3 instalados en el entorno de Python, ejecutar `python -m src.linea_d_algoritmos`. La opción `--check` vuelve a entrenar y comprueba los trece CSV sin reescribirlos.
