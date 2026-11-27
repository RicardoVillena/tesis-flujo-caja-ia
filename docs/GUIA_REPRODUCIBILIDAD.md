# Guía de reproducibilidad

Probada el 27 de noviembre de 2026 en un clon limpio de `sprint-09-variantes-importancia`, en Ubuntu (WSL2) con Python 3.12.3. Las versiones verificadas originalmente usaban Python 3.12.15 en el entorno conda `tesis-fcl`.

## 1. Entorno

Opción A, la original, con conda:

```bash
conda env create -f environment-feature-engineering.yml        # crea tesis-fcl (Python 3.12)
conda activate tesis-fcl
# IA07 (Optuna) se instala en un entorno aparte, sin alterar tesis-fcl:
python -m venv --system-site-packages ~/.venvs/tesis-fcl-ia07
~/.venvs/tesis-fcl-ia07/bin/python -m pip install -r requirements-ia07.txt
```

Opción B, sin conda, que fue la usada para esta verificación:

```bash
python3.12 -m venv ~/.venvs/tesis-fcl
~/.venvs/tesis-fcl/bin/pip install -r requirements-feature-engineering.txt -r requirements-ia07.txt
```

Versiones exactas: pandas 3.0.6, numpy 2.5.4, scikit-learn 1.9.1, scipy 1.18.1, matplotlib 3.11.2, openpyxl 3.1.5, optuna 4.9.0 (`requirements-*.txt`). Se necesitan `matplotlib`, `openpyxl` y `optuna` para la suite completa: sin ellos fallan al importarse `test_ablacion_variables`, `test_comparacion_modelos`, `test_enriquecimiento_sectorial`, `test_sectorial_fase3` y `test_optimizacion_hiperparametros`.

## 2. Datos

No hay que descargar nada. Todos los datos necesarios para reproducir los experimentos están versionados en `data/processed/` y `data/raw/`, bajo las licencias de `data/README.md`. El panel base `data/processed/panel_fcl_preliminar.csv` es el punto de partida reproducible. Su reconstrucción desde la SMV sigue incompleta (ver `docs/DATASETS_Y_TRAZABILIDAD.md` §4).

Comprobación rápida de integridad:

```bash
sha256sum data/processed/panel_financiero_macro_bursatil.csv
# esperado: c0a116958c422ffc93daa218b5cc1f47e85831a7137e029f312fee5b6d0b4b2c
python scripts/reproduce_features.py --check     # features_financieras.csv debe coincidir byte a byte
```

## 3. Pruebas (no destructivas)

```bash
export OMP_NUM_THREADS=1
python -m unittest discover -s tests            # ~85 s; resultado esperado: 154 pruebas, 3 fallos históricos de integridad
```

Los 3 fallos esperados son `test_auditoria_calidad.test_prior_files_intact…`, `test_clasificacion_sectorial.test_reproducibilidad_fuentes…` y `test_enriquecimiento_sectorial.test_reproduccion_exacta…`. Detectan archivos editados después de su registro (`notebooks/03_extraccion_macroeconomica.ipynb`, `notebooks/README.md`), la ausencia de `data/raw/base_de_datos.xlsx` en un clon y, en el tercero, también la versión menor de Python que queda registrada en el JSON. No afectan a datos, predicciones ni métricas (`reports/sprint_08/estado_verificacion.md`).

## 4. Reproducir cada etapa

Cada comando **regenera las salidas oficiales** de su carpeta. Ejecútelos en una rama de trabajo y compare con `git diff` antes de aceptar nada.

| Etapa | Comando | Tiempo aproximado |
|---|---|---|
| Feature Engineering | `python scripts/reproduce_features.py --check` | segundos |
| Sprint 07 | `python scripts/reproduce_clasificacion_sectorial.py`; `python scripts/reproduce_enriquecimiento_sectorial.py` | minutos |
| Sprint 08 | `python scripts/reproduce_auditoria_calidad.py`; `python scripts/reproduce_ablacion_variables.py`; `python scripts/reproduce_comparacion_modelos.py` | minutos |
| Sprint 09 | `python scripts/reproduce_sprint_09.py` | ~7 min |
| Alineación | `python scripts/reproduce_alineacion_investigacion.py` | minutos |
| Experimento final | `python scripts/reproduce_experimento_final.py` (exige el protocolo versionado) | minutos (joblib) |
| Importancia final | `python scripts/reproduce_importancia_procedimiento_final.py` | minutos |
| IA07 | `~/.venvs/tesis-fcl-ia07/bin/python scripts/reproduce_optimizacion_hiperparametros.py` | largo: 38.400 trials |

**No vuelva a ejecutar la prueba 2022–2025 para elegir nada.** Ya está inspeccionada y no debe usarse para seleccionar modelos.

## 5. Comprobar los resultados

- Cada carpeta de resultados tiene `verificacion_reproduccion.json` o `integridad.json`, con hashes y diferencias relativas frente a la ejecución anterior.
- Las métricas pueden recalcularse desde `predicciones*.csv`. Según `reports/auditoria_avance_general.md`, coinciden con una diferencia de hasta 6,33e-8 en RMSE y MAE.
- Inventario y comparación con GitHub: `python scripts/auditoria_inventario.py`, que solo lee.
- Catálogo de datasets: `python scripts/catalogo_datasets.py`, que solo lee.
