# Índice para agentes de IA

Lea este archivo antes de abrir otros. Todas las rutas son relativas a la raíz y se verificaron contra el commit `32d459a` de `sprint-09-variantes-importancia` el 27 de noviembre de 2026. Cada cifra remite al archivo del que se copió; no se recalculó nada.

> **Advertencia sobre el `README.md` raíz.** La mitad superior del README es el **plan inicial** (ARIMA, XGBoost, LightGBM, LSTM/GRU, SHAP, Monte Carlo, Streamlit, estructura `models/`, `results/`, `app/`). **Nada de eso está implementado.** Lo implementado empieza en la sección «Semana 5». No infiera técnicas, carpetas ni resultados a partir de la mitad superior.

## 1. Estado actual en una tabla

| Pregunta | Respuesta | Fuente |
|---|---|---|
| Rama científica principal | `sprint-09-variantes-importancia`. Contiene a todas las demás ramas; `main` solo tiene 3 archivos. | `reports/auditoria_github_local/clon_remoto_2026-11-27/ramas.csv` |
| Fase | La experimentación se detuvo tras el experimento final del Sprint 09 y la sesión IA07. Siguen pendientes la confirmación independiente y la redacción. | `reports/sprint_09/experimento_final/README.md`; `reports/auditoria_avance_general.md` |
| Tarea | **Regresión** del FCL preliminar del año siguiente (t+1) en un panel anual empresa-ejercicio. | `reports/sprint_08/especificacion_e2.json` |
| Variable objetivo | `objetivo_fcl_t1` = FCO(t+1) + CAPEX_reportado(t+1) de la misma empresa (RPJ), unido por Ejercicio+1 exacto. Queda faltante si CAPEX(t+1) > 0. **No es un FCFF validado.** | `src/feature_engineering.py`; `reports/sprint_08/especificacion_e2.json` |
| Dataset canónico de entrenamiento | `data/processed/panel_financiero_macro_bursatil.csv`: 4.221 filas × 68 columnas, 336 empresas, ejercicios 2005–2025. Filtro `utilizable_supervisado` = 3.560 filas de 309 empresas. SHA-256 `c0a11695…`. | `reports/auditoria_github_local/panel_canonico_resumen.json` |
| Partición | Entrenamiento: año objetivo ≤ 2021 (2.869 filas). Prueba: 2022–2025 (691). Soles y dólares **siempre por separado**. | columna `particion`; `src/auditoria_calidad.py:119` |
| Validación vigente | Anidada: años externos 2017–2021; validación interna con los 3 años previos y al menos 8 años de historia. | `reports/sprint_09/protocolo.json` |
| Regla de mejora | RMSE anual medio al menos 1 % menor, menor RMSE en al menos 4 de 5 años y MAE no mayor. No es una prueba de significancia. | idem |
| Modelos existentes | Media histórica, persistencia, Ridge, Elastic Net, HistGradientBoosting (pérdida cuadrática y absoluta). | `reports/auditoria_github_local/catalogo_experimentos.csv` |
| Mejor procedimiento consistente | `persistencia\|boosting_abs:E1`: boosting con pérdida absoluta que predice el **cambio** sobre FCL(t). Supera a la persistencia en dólares (−1,75 % de RMSE, 5 de 5 años) y en soles (−1,06 %, 4 de 5). | `reports/sprint_09/experimento_final/resumen_tecnico.md` |
| Hipótesis | H1 (macro) y H2 (bursátil): **no respaldadas**. H3a (boosting > Ridge): no en general. H4a (aporte estable): solo variables financieras. H4b (selección E4): no. | `reports/sprint_09/informe_sprint_09.md` §6 |
| Plan de tesis oficial | `notebooks/Trabajo_de_investigacion_final.pdf`: «Valoración Corporativa Probabilística», valor intrínseco con ML frente a DCF, con LSTM + Monte Carlo en H1. **Lo ejecutado predice FCL preliminar.** La brecha está analizada en `reports/sprint_09/alineacion_investigacion/viabilidad_pendientes.md`. | — |

## 2. Qué leer según la pregunta

| Si necesita… | Lea, en este orden |
|---|---|
| Resultados finales | `reports/sprint_09/experimento_final/resumen_tecnico.md` → `reports/sprint_09/informe_sprint_09.md` → `reports/ia07/informe_resultados.md` |
| Métricas en tabla | `reports/sprint_09/experimento_final/resumen_procedimientos.csv`; `reports/sprint_09/resumen_procedimientos.csv`; `reports/sprint_08/comparacion_modelos/resumen_procedimientos.csv`; `reports/ia07/metricas_prueba.csv` |
| Métricas por año | `metricas_por_anio.csv` en cada una de esas carpetas |
| Comparaciones pareadas | `resumen_comparaciones.csv` y `comparaciones_por_anio.csv` (Sprint 09 y experimento final) |
| Predicciones fila a fila | `reports/sprint_09/experimento_final/predicciones.csv`; `reports/sprint_09/predicciones.csv`; `reports/sprint_08/comparacion_modelos/predicciones_externas.csv`; `reports/ia07/predicciones_prueba.csv` |
| Hiperparámetros elegidos | `reports/sprint_09/experimento_final/configuraciones_seleccionadas.csv`; `reports/sprint_08/comparacion_modelos/hiperparametros_elegidos.csv`; `reports/ia07/seleccion_congelada.csv` |
| Protocolos (fijados antes de ejecutar) | `reports/sprint_09/protocolo.json`; `reports/sprint_09/alineacion_investigacion/protocolo.json`; `reports/sprint_09/experimento_final/protocolo.json`; `reports/ia07/protocolo.json` |
| Importancia de variables | `reports/sprint_09/importancia_individual.csv`, `importancia_bloques.csv`; `reports/sprint_09/experimento_final/importancia_procedimiento_final/importancia_resumen.csv` |
| Concentración del error | `reports/sprint_09/experimento_final/concentracion_error.csv`; `auditoria_unidades.md` |
| Definición de variables | `reports/diccionario_features.md`; `reports/trazabilidad_variables.md`; `reports/sprint_09/matriz_operacionalizacion.md`; `reports/auditoria_github_local/esquema_panel_canonico.csv` |
| Calidad de datos y fuga temporal | `reports/sprint_08/resumen_auditoria.md`; `hallazgos_calidad.csv`; `auditoria_temporal.csv` |
| Matriz de consistencia | `reports/sprint_09/alineacion_investigacion/matriz_consistencia.md` (revisada); `reports/sprint_09/matriz_consistencia.md` |
| Decisiones y propuestas del investigador | `reports/memoria_investigacion.md` |
| Auditorías independientes | `reports/auditoria_avance_general.md`, `reports/sprint_0*/auditoria_*.md`, `reports/ia07/auditoria_optimizacion_hiperparametros.md` |
| Reproducir | `docs/GUIA_REPRODUCIBILIDAD.md` |

## 3. Mapa de dependencias

```text
SMV (XML, ODbL) ── data/raw/smv/*.xml ──┐ (consolidación histórica de FCO/CAPEX: script NO disponible)
                                        v
                       data/processed/panel_fcl_preliminar.csv  (4.221 × 23)
                                        │  notebooks/02_feature_engineering.ipynb · scripts/reproduce_features.py (--check byte a byte)
                                        v
                       data/processed/features_financieras.csv  (4.221 × 57; 22 características + controles)
BCRP ─ data/raw/bcrp ─ notebooks/03 ─> macroeconomia_peru_2005_2025.csv ─┐
                                        │  notebooks/04_integracion_datos.ipynb
                                        v
                       data/processed/panel_financiero_macroeconomico.csv (4.221 × 62)
BVL ── data/raw/bvl ── notebooks/05 ─> bursatil_mercado_anual.csv ───────┐  (diario/mensual/registro/instrumentos/cobertura: AUXILIARES, no entran al modelo)
                                        │  notebooks/06_integracion_bursatil.ipynb
                                        v
          ★ data/processed/panel_financiero_macro_bursatil.csv (4.221 × 68) ★  ← verificado por src/auditoria_calidad.load_inputs
                                        │
   ┌─────────────────┬──────────────────┼────────────────────┬─────────────────────────┬──────────────────────┐
   v                 v                  v                    v                         v                      v
notebooks/07–08   src/ablacion_     src/comparacion_    src/variantes_        src/alineacion_        src/optimizacion_
(Sprint 06)       variables.py      modelos.py          importancia.py        investigacion.py ──>   hiperparametros.py
reports/sprint_06 reports/sprint_08/ reports/sprint_08/  reports/sprint_09/    src/experimento_final.py (IA07)
                  ablacion*         comparacion_modelos                        reports/sprint_09/      reports/ia07/
                                                                               experimento_final/  ← RESULTADO FINAL
```

Sprint 07 (`src/clasificacion_sectorial.py`, `src/enriquecimiento_sectorial.py`, `src/sectorial_fase3.py`) produce `reports/sprint_07/fase_3/catalogo_empresa_anio.csv`. `src/alineacion_investigacion.py` lo usa para definir la población no financiera.

## 4. Trampas conocidas para un agente

1. **La prueba 2022–2025 no es independiente.** Los notebooks 07 y 08 del Sprint 06 y la sesión IA07 ya la evaluaron (`reports/ia07/protocolo.json`, clave `prueba`; `reports/sprint_06/mejoras/resumen_mejoras.md`). Los Sprints 08 y 09 no la usaron. Ninguna cifra del repositorio es una confirmación independiente.
2. **Las cifras en soles no son comparables entre etapas:** el Sprint 09 usa la población completa (829 filas externas) y la alineación y el experimento final usan la no financiera (547). Por ejemplo, la persistencia en soles da 1.310.531 en el Sprint 09 y 236.117 en la población no financiera.
3. **R²** solo aparece en las evaluaciones de prueba (Sprint 06 e IA07). Los Sprints 08–09 informan RMSE y MAE. Si se necesita R² de validación, hay que calcularlo desde `predicciones*.csv` y declararlo como cálculo nuevo.
4. Los **archivos bursátiles diarios, mensuales y de registro son auxiliares**: no son datasets de entrenamiento. Al modelo solo entran 3 indicadores anuales de `bursatil_mercado_anual.csv`, unidos por Ejercicio t.
5. **Optuna/TPE** se usó para buscar hiperparámetros de Ridge, no para optimizar decisiones.
6. La etiqueta de moneda `D lares` es la original, deteriorada (dólares). La escala monetaria por emisor no está acreditada.
7. La disponibilidad temporal de los atributos no está verificada: 0 verificados y 12 con posible fuga (`reports/sprint_08/auditoria_temporal.csv`).
8. Tres empresas concentran entre el 71 % y el 100 % del error cuadrático, según el procedimiento.

## 5. Propuestas de mejora y evidencia bibliográfica

- Propuestas priorizadas: `docs/PLAN_MEJORAS_IA.md`.
- Antecedentes vinculados a la tesis: `reports/sprint_09/alineacion_investigacion/antecedentes.md`.
- La biblioteca bibliográfica (PDF) **no** está en este repositorio. Vive en la aplicación RAG del investigador (Evaluador de Artículos), y no debe copiarse aquí.

## 6. Documentos de consolidación

| Documento | Contenido |
|---|---|
| `docs/INVENTARIO_CIENTIFICO.md` | Inventario y clasificación A/B/C de los 1.766 archivos versionados |
| `docs/ARQUITECTURA_PROYECTO.md` | Estructura real de carpetas y módulos |
| `docs/DATASETS_Y_TRAZABILIDAD.md` | Catálogo de datasets, esquema, linaje y manifiesto de lo no publicable |
| `docs/EXPERIMENTOS_Y_RESULTADOS.md` | Los 11 experimentos con sus 14 atributos |
| `docs/ESTADO_MODELOS.md` | Modelos, métricas y su estado |
| `docs/GUIA_REPRODUCIBILIDAD.md` | Entorno, datos, ejecución y verificación |
| `docs/PLAN_MEJORAS_IA.md` | Mejoras metodológicas priorizadas |
| `reports/auditoria_github_local/` | Auditoría del 27 de noviembre de 2026: inventario, catálogos e informe final |
