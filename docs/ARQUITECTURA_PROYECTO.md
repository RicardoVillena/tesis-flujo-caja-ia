# Arquitectura real del proyecto

Esta es la estructura implementada en `sprint-09-variantes-importancia`. La estructura del `README.md` raíz (`models/`, `results/`, `app/`, notebooks 01–09 de modelado) es el plan inicial y **no existe**.

```text
tesis-flujo-caja-ia/
├── data/
│   ├── raw/          smv (XML, ODbL) · bcrp · bvl · damodaran · sectorial_documental · sectorial_fase3
│   └── processed/    panel_fcl_preliminar → features_financieras → panel_financiero_macroeconomico
│                     → ★ panel_financiero_macro_bursatil (canónico) + auxiliares macro y bursátiles
├── notebooks/        02 feature engineering · 03 macro · 04 integración · 05 bursátil · 06 integración bursátil
│                     07 baseline · 08 mejoras · 09 informe Sprint 06 · EDA
│                     sprint_07/10 · sprint_08/11–13 · sprint_09/14 · ia07/15
│                     Trabajo_de_investigacion_final.pdf (plan de tesis)
├── src/              un módulo por etapa (ver la tabla)
│   └── ingestion/ingest_smv.py   cliente del Web Service SMV
├── scripts/          reproduce_*.py (uno por etapa), trace_smv.py, descargas de evidencia sectorial,
│                     auditoria_inventario.py y catalogo_datasets.py (auditoría, solo lectura)
├── tests/            13 módulos unittest (154 pruebas)
├── reports/          resultados por etapa: sprint_06 · sprint_07 · sprint_08 · sprint_09 (+ alineacion_investigacion,
│                     experimento_final) · ia07 · auditoria_github_local; informes de Semana 5 y auditorías en la raíz
└── docs/             consolidación científica (este directorio)
```

| Módulo | Etapa | Entradas | Salidas |
|---|---|---|---|
| `src/ingestion/ingest_smv.py` | ingesta | Web Service SMV | `data/raw/smv/` |
| `src/feature_engineering.py` | Semana 5 | `panel_fcl_preliminar.csv` | `features_financieras.csv` |
| `src/clasificacion_sectorial.py`, `src/enriquecimiento_sectorial.py`, `src/sectorial_fase3.py` | Sprint 07 | panel, `data/raw/damodaran`, `data/raw/sectorial_*` | `reports/sprint_07/` |
| `src/auditoria_calidad.py` | Sprint 08 | panel canónico (lo verifica en `load_inputs`) | `reports/sprint_08/` |
| `src/ablacion_variables.py` | Sprint 08 | panel canónico, notebooks 07 y 08 (verificación literal) | `reports/sprint_08/ablacion*/` |
| `src/comparacion_modelos.py` | Sprint 08 | panel canónico | `reports/sprint_08/comparacion_modelos/` |
| `src/variantes_importancia.py` | Sprint 09 | panel canónico, `especificacion_e2.json` | `reports/sprint_09/` |
| `src/alineacion_investigacion.py` | Sprint 09 | panel canónico, catálogo del Sprint 07 | `reports/sprint_09/alineacion_investigacion/` |
| `src/experimento_final.py` | Sprint 09 | panel canónico, `saltos_escala_train.csv` | `reports/sprint_09/experimento_final/` |
| `src/importancia_procedimiento_final.py` | Sprint 09 | salidas del experimento final | `…/importancia_procedimiento_final/` |
| `src/optimizacion_hiperparametros.py` | IA07 | panel canónico | `reports/ia07/` |

**Patrón común:** cada etapa tiene un protocolo JSON escrito antes de ejecutar, un script `reproduce_*.py`, pruebas que releen las salidas y un informe Markdown. Las salidas incluyen predicciones con identificadores de fila, métricas por año y archivos de verificación con hashes.

**Particularidad:** `notebooks/08_clasificacion_sectorial.ipynb` es un enlace simbólico a `sprint_07/10_clasificacion_sectorial.ipynb`.
