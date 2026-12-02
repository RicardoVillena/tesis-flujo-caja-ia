# Avance 01 — Verificación de la selección y anotaciones de calidad del panel SMV

Primera intervención ejecutada de la [arquitectura de mejora del dataset](../../docs/mejora_dataset/PLAN_TRABAJO.md). Produce un **dataset con anotaciones de calidad**, no un dataset contablemente corregido. Ningún importe financiero se modifica.

Informe de resultados ([INFORME_AVANCE_01.md](INFORME_AVANCE_01.md)), dictamen independiente ([AUDITORIA_CODEX_AVANCE_01.md](AUDITORIA_CODEX_AVANCE_01.md)) y registro de cambios ([CAMBIOS_PROPUESTOS_CODEX.md](CAMBIOS_PROPUESTOS_CODEX.md)).

## Entregables y rutas exactas

| Entregable | Ruta |
|---|---|
| Script reproducible de verificación | `mejora_dataset/avance_01/verificar_dataset_smv.py` |
| Pruebas automatizadas (33) | `mejora_dataset/avance_01/tests/test_verificar_dataset_smv.py` |
| Dataset derivado con anotaciones de calidad (4.221 × 44) | `mejora_dataset/avance_01/salidas/panel_smv_anotaciones_calidad.csv` |
| Diccionario de las 21 columnas `q_*` | `mejora_dataset/avance_01/salidas/diccionario_anotaciones.csv` |
| Matriz de incidencias (una fila por observación) | `mejora_dataset/avance_01/salidas/matriz_incidencias.csv` |
| Resumen de incidencias por tipo | `mejora_dataset/avance_01/salidas/resumen_incidencias.csv` |
| Tabla de indicadores antes/después | `mejora_dataset/avance_01/salidas/indicadores_antes_despues.csv` |
| Verificación de la regla de selección | `mejora_dataset/avance_01/salidas/verificacion_seleccion.json` |
| Diferencias de selección (vacío salvo encabezado = 0 diferencias) | `mejora_dataset/avance_01/salidas/diferencias_seleccion.csv` |
| Exposición de la evaluación externa 2017–2021 por año objetivo, moneda y tipo | `mejora_dataset/avance_01/salidas/exposicion_evaluacion_externa.csv` |
| Manifiesto con SHA-256 de entradas y salidas y controles | `mejora_dataset/avance_01/salidas/manifiesto.json` |
| Informe técnico | `mejora_dataset/avance_01/INFORME_AVANCE_01.md` |

## Reproducción (desde la raíz del repositorio)

Python 3.10 o superior. Solo biblioteca estándar: no requiere pandas ni el entorno conda.

```bash
# 1. Regenerar todas las salidas
python mejora_dataset/avance_01/verificar_dataset_smv.py

# 2. Comprobar que la regeneración es idéntica byte a byte a lo versionado
python mejora_dataset/avance_01/verificar_dataset_smv.py --check

# 3. Ejecutar las 33 pruebas
python -m unittest discover -s mejora_dataset/avance_01/tests -v

# 4. Confirmar que no cambió ningún dato, resultado ni notebook original
git status --short data reports notebooks src scripts tests
sha256sum data/processed/panel_fcl_preliminar.csv   # 5e27fa02d209b571c4e4e5da26137d6f12a3d7b8c2c1125f6de2d982a6ac8008
```

La regeneración requiere que pasen los controles de selección e integridad. El CSV de exposición cuenta pares distintos y presenta los años objetivo 2017–2021 y sus totales. La columna `q_pico_escala_reversion` utiliza t+1 y se reserva para auditoría retrospectiva. Las columnas `q_*` se mantienen fuera de los atributos de pronóstico.

El hash esperado del panel es el registrado el 16-10-2026 en `reports/trazabilidad_smv.json` (`panel_sha256`), anterior a este avance.

## Entradas (solo lectura)

`data/raw/smv/*.xml` (22 XML de `obtener_InfoFinanciera`), `data/processed/panel_fcl_preliminar.csv`, `reports/trazabilidad_smv.json`, `reports/sprint_08/saltos_escala_train.csv`, `reports/sprint_09/experimento_final/auditoria_unidades_casos.csv` y `reports/sprint_09/experimento_final/predicciones.csv`.

## Licencia de los datos derivados

`panel_smv_anotaciones_calidad.csv` y `matriz_incidencias.csv` son adaptaciones de bases de la Superintendencia del Mercado de Valores del Perú (SMV), ofrecidas bajo [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/), con las mismas condiciones y avisos descritos en [data/README.md](../../data/README.md). Las anotaciones son diagnósticos del autor; no constituyen validación de la SMV.
