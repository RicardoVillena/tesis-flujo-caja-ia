# Experimentos y resultados

El catálogo completo, con los 16 campos por experimento, está en `reports/auditoria_github_local/catalogo_experimentos.csv`. Esta página lo resume y remite a los informes de cada etapa. No repite su contenido ni recalcula cifras, y no se volvió a entrenar ningún modelo para escribirla.

## Carácter de la evidencia

| Nivel | Qué etapas | Cómo leerlo |
|---|---|---|
| Exploratorio, solo entrenamiento | Sprint 08, Sprint 09, alineación, experimento final | Validación anidada 2017–2021. Esos años ya se habían examinado antes de cada etapa. |
| Validación interna | todas las etapas con modelos | Selección de hiperparámetros dentro de cada año externo, o en ventanas expansivas (Sprint 06, IA07) |
| Prueba 2022–2025 | Sprint 06 (notebooks 07 y 08) e IA07 | **Ya inspeccionada.** IA07 la evaluó una sola vez con configuraciones congeladas, pero no es confirmatoria. |
| Confirmación independiente | — | **No existe.** Hace falta información nueva, como el ejercicio 2026, evaluada con un protocolo congelado. |

## Experimentos

| ID | Etapa | Pregunta | Resultado principal | Código | Salidas | Commit | Reproducción |
|---|---|---|---|---|---|---|---|
| X01 | Sprint 06 | Ridge E0/E1/E2 con alpha = 1 | Prueba: R² negativo en todas las variantes (dólares E0 −2,03; soles E0 −1,49) | `notebooks/07_baseline_variantes.ipynb` | `reports/sprint_06/` | `b286885` | notebook ejecutado |
| X02 | Sprint 06 | alpha por CV, recorte y política sectorial | Prueba dólares R² 0,509; soles −4,51; BANCOS empeora | `notebooks/08_mejoras_baseline.ipynb` | `reports/sprint_06/mejoras/` | `b286885` | notebook ejecutado |
| X03 | Sprint 07 | Clasificación sectorial | Catálogos empresa-año que sirven de base a la población no financiera | `src/clasificacion_sectorial.py`, `src/enriquecimiento_sectorial.py`, `src/sectorial_fase3.py` | `reports/sprint_07/` | `ecf7f16` | `scripts/reproduce_clasificacion_sectorial.py`, `reproduce_enriquecimiento_sectorial.py` |
| X04 | Sprint 08 | Calidad de los 26 atributos | 21 hallazgos; disponibilidad temporal: 0 atributos verificados, 12 con posible fuga | `src/auditoria_calidad.py` | `reports/sprint_08/resumen_auditoria.md` | `ecf7f16` | `scripts/reproduce_auditoria_calidad.py` |
| X05 | Sprint 08 | Ablación con validación anidada | Conservar los 26 atributos | `src/ablacion_variables.py` | `reports/sprint_08/ablacion*/` | `ecf7f16` | `scripts/reproduce_ablacion_variables.py` |
| X06 | Sprint 08 | Media, persistencia, Ridge, Elastic Net, boosting | En dólares gana la persistencia; en soles, boosting ≈ Ridge (−0,96 %). Se conserva Ridge. | `src/comparacion_modelos.py` | `reports/sprint_08/comparacion_modelos/` | `ecf7f16` | `scripts/reproduce_comparacion_modelos.py` |
| X07 | Sprint 09 | Variantes E0–E4, sensibilidad t−1 e importancia | H1 y H2 no respaldadas; E4 no mejora; aporte estable solo de variables financieras | `src/variantes_importancia.py` | `reports/sprint_09/` | `cdf93a1`, `078158c` | `scripts/reproduce_sprint_09.py` (~7 min) |
| X08 | Sprint 09 | Población no financiera y tamaño | En soles, la persistencia (236.117) supera a los modelos directos (262.107) | `src/alineacion_investigacion.py` | `reports/sprint_09/alineacion_investigacion/` | `8239c27` | `scripts/reproduce_alineacion_investigacion.py` |
| X09 | Sprint 09 | Formulación del objetivo y pérdida robusta | `persistencia\|boosting_abs:E1` supera a la persistencia en ambas monedas (−1,75 % y −1,06 %) | `src/experimento_final.py` | `reports/sprint_09/experimento_final/` | `8239c27` | `scripts/reproduce_experimento_final.py` |
| X10 | Sprint 09 | Importancia del procedimiento final | Aporte estable de rezagos de FCO y FCL | `src/importancia_procedimiento_final.py` | `…/importancia_procedimiento_final/` | `8239c27` | `scripts/reproduce_importancia_procedimiento_final.py` |
| X11 | IA07 | Random Search frente a Optuna TPE (alpha de Ridge) | Optimizar alpha reduce una mediana de 51 %; el método de búsqueda cambia menos de 1,5 % | `src/optimizacion_hiperparametros.py` | `reports/ia07/` | `e68d3e2`, `32d459a` | `scripts/reproduce_optimizacion_hiperparametros.py` |

**Semillas:** Ridge (solver SVD) es determinista. Boosting usa `random_state = 0`. IA07 usa las semillas 20261103–20261122, con la principal 20261103. Los scripts del Sprint 09 fijan `OMP_NUM_THREADS=1`.

## Cobertura de los temas pedidos

| Tema | Dónde |
|---|---|
| Baseline | X01 y X02; referencias media y persistencia en X06–X09 |
| Ridge y Elastic Net | X01, X02, X05, X06 (Elastic Net solo aquí), X07–X09, X11 |
| Gradient Boosting | X06–X10 (HistGradientBoosting con pérdida cuadrática y absoluta) |
| Persistencia y media histórica | X06–X09; X02 y X11 como R² OOS |
| Feature engineering | `notebooks/02_feature_engineering.ipynb`, `src/feature_engineering.py`, `reports/resumen_feature_engineering.md` |
| Selección de características | X05 (ablación) y X07 (E4) |
| Hiperparámetros | X06–X09 (rejillas de 8) y X11 (búsqueda bayesiana y aleatoria) |
| Ablación | X05; X07 y X10 (importancia por retirada con reajuste) |
| Validación temporal | anidada 2017–2021 (X05–X10); ventanas expansivas (X02, X11) |
| Resultados por moneda y sector | todas las etapas separan monedas; por sector: `reports/sprint_06/metricas_por_sector.csv`, `reports/sprint_06/mejoras/metricas_agrupados_por_sector.csv`, `reports/sprint_09/alineacion_investigacion/poblacion_por_anio_sector_moneda.csv` |
| Valores extremos | X02 y X11 (recorte p01/p99 y p05/p95), X09 (pérdida absoluta), `reports/sprint_09/experimento_final/auditoria_unidades.md`, concentración del error |

## Estado de reproducibilidad, comprobado el 27 de noviembre de 2026

- **Pruebas automatizadas:** con el entorno exacto de `requirements-*.txt`, pasan 151 de 154. Los 3 fallos son los fallos históricos de integridad ya documentados en `reports/sprint_08/estado_verificacion.md`: archivos editados después de su registro y `data/raw/base_de_datos.xlsx`, que solo existe en el equipo del investigador. Detalle en `reports/auditoria_github_local/validacion_reproducibilidad.md`.
- **Integridad:** 4.582 hashes SHA-256 registrados en los JSON de `reports/` coinciden con los archivos actuales. Ninguna discrepancia afecta a `data/processed/` ni a las métricas.
- **No se ejecutaron** los scripts de reproducción completos ni los notebooks, porque regenerarían salidas oficiales. Las pruebas `test_sprint_09` y `test_experimento_final` leen los resultados y repiten controles reducidos, y pasan.
