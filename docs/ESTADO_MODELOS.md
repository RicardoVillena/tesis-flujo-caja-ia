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
