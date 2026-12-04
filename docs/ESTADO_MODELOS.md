# Estado de los modelos

No hay modelos serializados en el repositorio: ningún archivo `.pkl`, `.joblib` ni similar. Cada modelo se reconstruye ajustándolo con el código y el protocolo correspondientes, y las predicciones quedan guardadas fila a fila. Todo lo que sigue predice el FCL preliminar t+1, con soles y dólares por separado.

## Métricas de validación anidada (años externos 2017–2021, RMSE y MAE anuales medios)

Estas cifras se copian sin recalcular de los `resumen_procedimientos.csv` de cada carpeta. Las filas de una misma moneda y etapa son comparables; las de etapas distintas, en soles, no lo son, porque cambia la población.

| Etapa (población) | Procedimiento | Dólares RMSE | Soles RMSE | Fuente |
|---|---|---|---|---|
| Sprint 08 (completa) | persistencia | **192.066** | 1.310.531 | `reports/sprint_08/comparacion_modelos/resumen_procedimientos.csv` |
| | media histórica | 288.696 | 933.387 | idem |
| | Ridge E2 (modelo vigente) | 247.885 | 919.862 | idem |
| | Elastic Net E2 | 259.556 | 943.622 | idem |
| | boosting E2 | 234.081 | 911.069 | idem |
| Sprint 09 (completa) | boosting E3 | 234.770 | **905.410** | `reports/sprint_09/resumen_procedimientos.csv` |
| Experimento final (no financiera) | persistencia | 192.066 | 236.117 | `reports/sprint_09/experimento_final/resumen_procedimientos.csv` |
| | **persistencia\|boosting_abs:E1** | 188.714 (−1,75 % frente a la persistencia, 5/5 años) | 233.621 (−1,06 %, 4/5) | idem; `resumen_comparaciones.csv` |
| | relativa\|boosting:E1 | 171.286 (no consistente: 2/5 años) | explota | idem |

## R² en validación 2017–2021

El punto P4 añade un cálculo descriptivo con las predicciones externas ya publicadas. El R² anual medio da el mismo peso a cada año. El R² concatenado reúne todas las observaciones de una moneda y usa una sola media observada como referencia para el denominador. Un R² negativo indica un error cuadrático mayor al de predecir esa media dentro del grupo evaluado.

| Experimento | Moneda | Procedimiento | Casos | R² anual medio | R² concatenado |
|---|---|---|---:|---:|---:|
| Sprint 08, población completa | USD | Persistencia | 119 | 0,324 | 0,569 |
| Sprint 08, población completa | PEN | Persistencia | 829 | −1,946 | −0,895 |
| Sprint 09 final, población no financiera | USD | Persistencia | 119 | 0,324 | 0,569 |
| Sprint 09 final, población no financiera | USD | Corrección de persistencia E1 | 119 | **0,351** | **0,580** |
| Sprint 09 final, población no financiera | PEN | Persistencia | 547 | 0,271 | 0,303 |
| Sprint 09 final, población no financiera | PEN | Corrección de persistencia E1 | 547 | **0,291** | **0,323** |

En el Sprint 09 final, `persistencia|boosting_abs:E1` supera a persistencia en R² anual en cinco de cinco años en USD y cuatro de cinco en PEN. El R² de E1 sigue siendo negativo en 2018 en USD y en 2019 en PEN. En PEN, cada sprint usa una población distinta, de modo que la comparación de cada procedimiento se hace dentro de su experimento. Se mantiene el criterio original de selección por RMSE y MAE. La evaluación anual independiente de 2026 sigue pendiente.

[Notebook con código y resultados](../reports/mejoras_metodologicas/p4_r2_validacion/r2_validacion.ipynb) · [Tabla por año](../reports/mejoras_metodologicas/p4_r2_validacion/r2_por_anio.csv) · [Resumen de los 86 pares moneda-procedimiento por experimento](../reports/mejoras_metodologicas/p4_r2_validacion/r2_resumen.csv) · [Protocolo](../reports/mejoras_metodologicas/p4_r2_validacion/protocolo.json)

El siguiente comando verifica las tablas desde la raíz del repositorio.

```bash
python reports/mejoras_metodologicas/p4_r2_validacion/calcular_r2.py --check
```

## Métricas de prueba 2022–2025 (ya inspeccionada; no confirmatoria)

| Etapa | Procedimiento | Dólares RMSE / R² | Soles RMSE / R² | Fuente |
|---|---|---|---|---|
| Sprint 06 | Ridge E0, alpha = 1 | 804.755 / −2,03 | 1.424.709 / −1,49 | `reports/sprint_06/resultados_experimentos.csv` |
| IA07 | Ridge, alpha por TPE | 310.895 / 0,548 | ver archivo | `reports/ia07/metricas_prueba.csv` |
| IA07 | persistencia | 345.073 / 0,443 | ver archivo | idem |

## Situación por modelo

| Modelo | Estado |
|---|---|
| Persistencia | Es la referencia más fuerte en dólares. Ningún modelo directo la supera de forma consistente. |
| Media histórica | La superan casi todos los procedimientos. |
| Ridge (mediana + StandardScaler) | Modelo vigente del Sprint 08. En soles queda muy regularizado (alpha 1e4–1e6). |
| Elastic Net | Evaluado solo en el Sprint 08; no se recomienda. |
| HistGradientBoosting, pérdida cuadrática | Menor RMSE observado en soles, sin cumplir la regla frente a Ridge. |
| **HistGradientBoosting, pérdida absoluta, corrección de persistencia** | Único procedimiento consistente frente a la persistencia en ambas monedas, por un margen pequeño, elegido entre 36 por moneda. |
| LSTM/GRU, ARIMA, XGBoost, LightGBM, SHAP, Monte Carlo | **No implementados.** Solo aparecen en el plan del README. Su viabilidad se analiza en `reports/sprint_09/alineacion_investigacion/viabilidad_pendientes.md`. |
