# Último sprint: protocolo de los experimentos

**Fecha:** 10 de diciembre de 2026. Este protocolo se registra en un commit anterior al código y a los resultados.

## Elementos comunes

- **Configuración de referencia:** E1 (`persistencia|boosting_abs:E1`), la mejor configuración estable del sprint anterior. Es un gradient boosting con pérdida absoluta que corrige la persistencia con 23 variables.
- **Casos de evaluación:** las mismas 666 observaciones no financieras, años objetivo 2017–2021 (119 en dólares y 547 en soles). Cada año se predice con modelos entrenados solo con años anteriores, por moneda.
- **Hiperparámetros:** los que el Sprint 09 seleccionó por validación interna para cada moneda y año. No hay búsqueda nueva.
- **Métricas:** RMSE y MAE anuales, promediados entre años. Δ % = 100 · (variante / E1 − 1).
- **Control:** E1 reentrenado debe reproducir las predicciones publicadas. Si no lo hace, el experimento se detiene.
- **Carácter:** exploratorio. Los años 2017–2021 ya se examinaron en sprints anteriores.

## Experimento 1 (obligatorio). Ablación por grupos de variables

**Pregunta:** ¿qué aporta cada grupo de variables al desempeño de E1?

Se retira un grupo, se reentrena y se evalúa en los mismos casos. El FCL del año t se mantiene como base de la corrección en todas las variantes.

| Grupo | Variables |
|---|---|
| Estructura y rentabilidad (4) | `pasivo_activo`, `margen_neto`, `rentabilidad_activo_cierre`, `rotacion_activo_cierre` |
| Generación de caja e inversión (3) | `fco_activo`, `fco_ingresos`, `inversion_capex_activo` |
| Crecimiento y variaciones (4) | `crecimiento_ActivoTotal`, `crecimiento_TotalIngreso`, `cambio_FCO_activo_previo`, `cambio_FCL_preliminar_activo_previo` |
| Historia del flujo (8) | `FCO_lag1` a `FCO_lag3`, `FCO_std3_previa`, `FCL_preliminar_lag1` a `FCL_preliminar_lag3`, `FCL_preliminar_std3_previa` |
| Macroeconómicas (4) | `inflacion_lima_dic_dic_pct`, `tipo_cambio_promedio_soles_usd`, `tasa_referencia_promedio_pct`, `crecimiento_pbi_real_pct` |

La persistencia se reporta como la variante sin ninguna variable.

El Sprint 09 ya retiró cada variable por separado y dos bloques (financiero y macroeconómico). Lo nuevo es la división del bloque financiero en cuatro grupos. La variante sin macroeconómicas repite un resultado publicado y sirve de control.

**Criterios:**
- **Aporte estable:** al retirar el grupo, el RMSE medio aumenta al menos 1 % y aumenta en al menos 4 de 5 años.
- **Grupo prescindible:** al retirarlo se cumplen las tres condiciones de mejora (RMSE al menos 1 % menor, menor en al menos 4 de 5 años y MAE no mayor).
- En otro caso, el resultado es **no concluyente**.

Se añade un intervalo del 95 % del Δ RMSE con 2.000 remuestras de emisoras (semilla 20261210). Es descriptivo y no cambia la clasificación.

## Experimento 2 (opcional). Escalabilidad con el tamaño del entrenamiento

**Pregunta:** ¿cuánto se reduce el error al disponer de más empresas de entrenamiento? Contrasta la propuesta de ampliar la base con otra bolsa de valores.

En cada moneda y año se entrena E1 con el 25 %, 50 %, 75 % y 100 % de las **emisoras** del entrenamiento. Se muestrean emisoras completas, con subconjuntos anidados y 20 semillas (0 a 19). El 100 % es E1.

**Criterios**, por moneda, sobre el RMSE medio entre semillas:
- **Beneficio marginal relevante:** el RMSE con el 100 % es al menos 1 % menor que con el 75 %.
- En otro caso, el beneficio marginal dentro de la base actual **no es relevante**.

Se reportan la media y la desviación estándar entre semillas, también para el MAE, y la proporción de semillas en que cada tamaño supera a la persistencia.

**Límite:** la curva usa empresas de la misma SMV. No demuestra qué ocurriría con empresas de otro país.

## Presupuesto

Ablación: 60 ajustes (6 variantes, 2 monedas y 5 años). Curva: 610 ajustes (3 tamaños con 20 semillas más E1, 2 monedas y 5 años).
