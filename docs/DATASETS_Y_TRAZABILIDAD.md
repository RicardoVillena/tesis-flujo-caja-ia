# Datasets y trazabilidad

Se regenera con `python scripts/catalogo_datasets.py`, que solo lee los datos. Las tablas completas, con SHA-256, productores y consumidores, están en `reports/auditoria_github_local/catalogo_datasets.csv`, y el esquema columna por columna en `reports/auditoria_github_local/esquema_panel_canonico.csv`.

## 1. Dataset canónico de entrenamiento

**`data/processed/panel_financiero_macro_bursatil.csv`**. SHA-256 `c0a116958c422ffc93daa218b5cc1f47e85831a7137e029f312fee5b6d0b4b2c`, el mismo hash que registra `reports/auditoria_avance_general.md`.

| Elemento | Valor |
|---|---|
| Unidad de observación | empresa (RPJ) × ejercicio anual (t) |
| Filas × columnas | 4.221 × 68; 336 empresas; ejercicios 2005–2025 |
| Filas supervisadas (`utilizable_supervisado`) | 3.560 de 309 empresas: tienen objetivo t+1 observado y la misma moneda en t y t+1 |
| Partición (`particion`, por `anio_objetivo`) | entrenamiento ≤ 2021: dólares 353, soles 2.516; prueba 2022–2025: dólares 92, soles 599 |
| Identificadores | `RPJ` (clave SMV, leer como texto), `RUC`, `NombreEmpresa` |
| Variable temporal | `Ejercicio` (t); `anio_objetivo` = t+1 |
| Moneda | `Moneda` (`Soles`, `D lares`) y `moneda_objetivo` |
| Sector | `TipoSector` (SMV), `CIIU`, `TipoEmpresa` |
| Objetivo | `objetivo_fcl_t1` = FCO(t+1) + CAPEX_reportado(t+1) |
| Predictores E2 (26) | 19 financieros, 4 macroeconómicos (`inflacion_lima_dic_dic_pct`, `tipo_cambio_promedio_soles_usd`, `tasa_referencia_promedio_pct`, `crecimiento_pbi_real_pct`) y 3 bursátiles (`rentabilidad_indice_anual_pct`, `volatilidad_diaria_anualizada_pct`, `monto_renta_variable_anual_millones_pen`). Lista exacta: `reports/sprint_08/especificacion_e2.json` |
| Faltantes | 7,2 % de las celdas del panel; 11,1 % de las celdas E2 en entrenamiento. Sus causas están identificadas en `reports/sprint_08/faltantes_causas_train.csv` |
| Lo que NO es predictor | objetivo, `moneda_objetivo`, `utilizable_supervisado`, `particion`, banderas, `estado_FCL` y demás controles |
| Población de las etapas finales | no financiera: excluye `TipoSector` ∈ {BANCOS, SEGUROS, FINANCIERAS, A.F.P.} (`src/alineacion_investigacion.py`) |

**Verificación automática:** `src/auditoria_calidad.load_inputs()` comprueba los conteos, que no haya duplicados RPJ-Ejercicio y que las características financieras se reconstruyan exactamente desde `panel_fcl_preliminar.csv`. También verifica que cada externo sea el valor anual de su Ejercicio (t), nunca el de `anio_objetivo`.

## 2. Catálogo de `data/processed/`

| Archivo | Tipo | Filas × col. | Faltantes | Producido por | Usado por |
|---|---|---|---|---|---|
| `panel_fcl_preliminar.csv` | base | 4.221 × 23 | 5,0 % | **script de consolidación no disponible** | notebook 02, `scripts/reproduce_features.py`, auditorías |
| `features_financieras.csv` | intermedio | 4.221 × 57 | 8,6 % | `notebooks/02_feature_engineering.ipynb`; `scripts/reproduce_features.py` | notebooks 04 y 07 |
| `macroeconomia_peru_2005_2025.csv` | auxiliar | 21 × 6 | 0 % | `notebooks/03_extraccion_macroeconomica.ipynb` | notebook 04; reconstrucción de externos en `src/` |
| `panel_financiero_macroeconomico.csv` | intermedio | 4.221 × 62 | 7,9 % | `notebooks/04_integracion_datos.ipynb` | notebook 06 |
| `bursatil_mercado_anual.csv` | auxiliar | 21 × 17 | 0,3 % | `notebooks/05_extraccion_bursatil.ipynb` | notebook 06; `src/` |
| `bursatil_mercado_diario.csv` | auxiliar, **no entra al modelo** | 5.478 × 4 | 1,8 % | notebook 05 | notebook 06 (agregación) |
| `bursatil_mercado_mensual.csv` | auxiliar, **no entra al modelo** | 253 × 4 | 0,2 % | notebook 05 | notebook 06 (control) |
| `bursatil_registro_smv.csv` | auxiliar, **no entra al modelo** | 1.032 × 30 | 14,0 % | notebook 05 | notebook 05 |
| `bursatil_instrumentos_smv.csv` | auxiliar, **no entra al modelo** | 849 × 16 | 10,6 % | notebook 05 | notebook 05 |
| `bursatil_empresas_cobertura.csv` | auxiliar, **no entra al modelo** | 336 × 14 | 4,6 % | notebook 05 | notebook 05 |
| **`panel_financiero_macro_bursatil.csv`** | **entrenamiento** | 4.221 × 68 | 7,2 % | `notebooks/06_integracion_bursatil.ipynb` | todos los experimentos (ver el índice) |

## 3. Datos originales (`data/raw/`)

| Carpeta | Contenido | Archivos | Licencia o condición |
|---|---|---|---|
| `smv/` | 22 respuestas XML de `obtener_InfoFinanciera` (2005–2025) y README | 23 | ODbL 1.0 (`data/README.md`); inventario y SHA-256 en `reports/trazabilidad_smv.json` |
| `bcrp/` | series del BCRP (JSON) | 8 | datos públicos del BCRP |
| `bvl/` | respuestas de la BVL (JSON y `.bin`) | 1.062 | condiciones de uso no documentadas |
| `damodaran/` | industrias y betas 2026 | 3 | datos públicos de A. Damodaran; redistribución no verificada |
| `sectorial_documental/`, `sectorial_fase3/` | memorias anuales y estadísticas (PDF, XLSX, TXT, JSON) | 208 | **documentos de terceros: licencia de redistribución no verificada** |

## 4. Manifiesto de lo que no se publica

| Recurso | Dónde está | Por qué no se publica | Cómo se obtiene | ¿Hace falta para reproducir? |
|---|---|---|---|---|
| `data/raw/base_de_datos.xlsx` (86.183 bytes) | equipo del investigador; **además sigue en las ramas remotas `main`, `eda-2005-2025` y `feature-engineering-semana5-presentacion`** | no tiene fuente ni permisos verificados (`data/README.md`) | proporcionado por el investigador; procedencia no documentada | No: ni Feature Engineering ni los modelos lo usan. Solo lo leen las comprobaciones de integridad de algunas pruebas históricas. |
| Registros de descarga SMV (`data/raw/smv/*` salvo los XML) | equipo del investigador | logs locales (`.gitignore`) | `src/ingestion/ingest_smv.py` | No |
| `data/processed/smv_infofinanciera_extraida.csv` | equipo del investigador | intermedio regenerable (`.gitignore`) | `src/ingestion/ingest_smv.py` sobre los XML | No |
| Detalle histórico FCO/CAPEX y script de consolidación del panel base | no disponible | nunca se versionó | consultas `obtener_FlujoEfectivo` de la SMV por empresa y ejercicio (`reports/procedimiento_smv.md`) | Solo para reconstruir `panel_fcl_preliminar.csv` desde la fuente. Todo lo demás se reproduce desde el panel incluido. |

## 5. Límites de trazabilidad

- El linaje histórico de FCO y CAPEX no es reproducible desde la fuente: los XML de resumen no traen esas cuentas.
- La escala monetaria por emisor no está acreditada. La auditoría de unidades (`reports/sprint_09/experimento_final/auditoria_unidades.md`) no confirmó errores, pero dejó casos sospechosos sin conciliar, como CD0009 2016 o FOSSAL 2017.
- No hay fechas de publicación ni versiones históricas (vintages) de los estados ni de las series macroeconómicas.
