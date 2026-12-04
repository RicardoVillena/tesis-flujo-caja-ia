# Línea B del plan de mejoras del FCL

**B1–B4 ejecutados y evaluados. Se conserva boosting absoluto con E1 como modelo principal.** B3 redujo el error de Ridge en soles y dólares frente a Ridge E1. Ninguna variante de B cumplió el criterio de sustitución frente al modelo principal.

## Evaluación

Se compararon las mismas 666 observaciones de empresas no financieras de la SMV, 547 en soles y 119 en dólares, en diez pliegues de 2017–2021. Cada pliegue se ajustó por moneda con etiquetas de años anteriores y conservó los hiperparámetros E1 del Sprint 09. El análisis es retrospectivo y exploratorio. Los años 2022–2026 quedaron fuera. Las tres referencias se reprodujeron frente a las predicciones archivadas, con una diferencia absoluta máxima de 4,1 × 10⁻⁸ unidades reportadas.

El criterio general exigió reducir al menos 1 % el RMSE anual medio, bajar el RMSE en cuatro de los cinco años y mantener o reducir el MAE anual medio. Los porcentajes de la tabla comparan los promedios de los cinco errores anuales. Un signo negativo indica menor error.

| Punto | Contraste | Dólares Δ RMSE / Δ MAE | Soles Δ RMSE / Δ MAE | Decisión |
| --- | --- | ---: | ---: | --- |
| B1 | Dos submodelos de cambio frente a boosting E1 | +1,48 % / +1,88 % | +0,08 % / +0,71 % | Conservar el pronóstico de FCL en una etapa |
| B2 | Diez atributos contables y de continuidad frente a boosting E1 | +0,31 % / +1,43 % | +0,92 % / −0,59 % | Conservar E1. Los dos errores bajaron juntos en 1/5 años en dólares y 2/5 en soles |
| B3 | Ridge con recorte p01–p99 y asinh frente a Ridge E1 | −10,71 % / −1,61 % | −46,51 % / −21,22 % | Cumple frente a Ridge en ambas monedas, con 4/5 y 5/5 años de menor RMSE, respectivamente |
| B3 | Boosting con recorte p02–p98 frente a boosting E1 | +0,52 % / +0,60 % | −0,30 % / −0,20 % | La reducción en soles quedó por debajo del 1 % |
| B4 | E1 frente a E2 con la misma configuración de boosting | −0,55 % / −0,69 % | +0,05 % / −0,23 % | El bloque bursátil agregado carece de una ventaja estable |
| B4 | Ridge con rezagos compactos frente a Ridge E1 | −13,73 % / −11,56 % | −4,11 % / −1,88 % | Cumple para Ridge en soles. En dólares solo baja el RMSE en 3/5 años |
| B4 | Boosting con rezagos compactos frente a boosting E1 | −0,09 % / +0,93 % | +1,28 % / +0,37 % | Conservar los rezagos de E1 |
| B4 | Ridge con cuatro componentes principales frente a Ridge E1 | +1,62 % / +1,52 % | −0,40 % / −0,27 % | El beneficio en soles quedó por debajo del 1 % |

### B1 · Pronóstico por componentes

Se estimaron por separado los cambios de FCO y CAPEX y se sumaron los niveles pronosticados para reconstruir el FCL. Los dos modelos se ajustaron sobre las mismas filas con ambos componentes observados en origen y destino. El CAPEX pronosticado se limitó a cero cuando resultó positivo, lo que afectó a 67 filas. Los submodelos cubrieron 665 de las 666 filas. En la restante, en soles, se usó la predicción E1 por falta de un componente de origen.

### B2 · Nuevos atributos

Se añadieron devengos sobre activo, dos rezagos de CAPEX, cambio de CAPEX normalizado por activo previo, dos brechas frente a la media histórica, longitud del historial continuo y tres indicadores de falta de historial. En la validación interna, con una configuración fija compartida, RMSE y MAE bajaron en soles un 0,52 % y 2,71 %. En dólares el RMSE interno subió 0,19 % y el MAE bajó 0,18 %. La comparación externa aplicó las configuraciones E1 de cada pliegue y el criterio específico de B2 en ambas monedas.

### B3 · Tratamiento de extremos

Los cuantiles de los ratios y la escala de asinh para los predictores monetarios se calcularon con el entrenamiento de cada pliegue. El objetivo se mantuvo en sus unidades originales.
En soles, buena parte de la reducción de Ridge se explica por la observación OE6928 de 2018, responsable del 77,57 % de la suma de errores cuadrados de Ridge E1 en los cinco años. Su error absoluto cayó de aproximadamente 12,05 millones a 56.741 unidades reportadas con p01–p99 y asinh. El R² concatenado de Ridge pasó de −2,114 a 0,303 en soles y de 0,480 a 0,604 en dólares.

Frente a **boosting E1**, ese mismo Ridge con p01–p99 y asinh bajó el RMSE anual medio 4,78 % en dólares, pero subió el MAE 12,37 % y redujo el RMSE en 3/5 años. En soles subieron tanto el RMSE (+1,12 %) como el MAE (+4,70 %). Boosting E1 cumplió la regla frente a persistencia en las dos monedas.

### B4 · Reducción de predictores

Se midió el aporte del bloque bursátil agregado añadiendo sus tres series a E1 con hiperparámetros comunes. También se compararon 21 predictores con los 23 de E1 mediante la sustitución de seis rezagos de FCO y FCL por dos de FCO, uno de CAPEX y una brecha frente a la media de FCO. El contraste con PCA sustituyó esos seis rezagos por cuatro componentes ajustados dentro del entrenamiento. En dólares, Ridge compacto redujo el RMSE anual medio 8,00 % frente al modelo principal, con un MAE 1,01 % mayor y menor RMSE en 2/5 años.

## Archivos y reproducción

- [Notebook con código y resultados](linea_b_codigo_y_resultados.ipynb) · [Vista HTML](linea_b_codigo_y_resultados.html)
- [Protocolo](protocolo.json) · [Código del experimento](../../../src/linea_b_feature_engineering.py)
- [Comparaciones por año](comparaciones_anuales.csv) · [Resumen por moneda](comparaciones_resumen.csv) · [Métricas anuales con R²](metricas_anuales.csv) · [Métricas concatenadas](metricas_concatenadas.csv)

Desde la raíz del repositorio, `python -m src.linea_b_feature_engineering` vuelve a calcular las tablas. La opción `--check` verifica los archivos frente a la ejecución sin reescribirlos.
