# Auditoría integral y consolidación científica: informe final

**Fecha:** 27 de noviembre de 2026.
**Equipo de la auditoría:** distinto del de desarrollo (WSL2).
**Rama de trabajo:** `feature/consolidacion-cientifica-github`, creada desde `origin/sprint-09-variantes-importancia` (`32d459a`).

**Método:**
1. Se clonó el repositorio y se trajeron todas las ramas.
2. Se generó el inventario con hashes (`scripts/auditoria_inventario.py`).
3. Se perfilaron los datasets (`scripts/catalogo_datasets.py`).
4. Se recalcularon los hashes registrados en `reports/`.
5. Se ejecutó la suite de pruebas en un entorno aislado con las versiones exactas.

No se modificaron datos, resultados, modelos ni historial, y no se entrenó nada.

## Hallazgo previo: dónde está el proyecto local

En este equipo **no existe una copia local de trabajo de la tesis**. Se buscó en todo WSL y en los discos C: y D:. El único proyecto relacionado es otro repositorio del investigador, con otro remoto. Las rutas de los informes indican que la copia de trabajo vive en otro equipo, en `/home/ricardo/proyectos/tesis-flujo-caja-ia`, con el entorno conda `tesis-fcl`.

En consecuencia, la Fase 1 (auditoría local) se ejecutó sobre un clon recién descargado, idéntico al remoto. Los archivos que existan solo en el equipo original no pudieron auditarse. Para cubrirlos se dejó `scripts/auditoria_inventario.py`, que en ese equipo lista exactamente lo que no está en GitHub (ver K).

## Respuestas

**A. ¿Cuántos archivos había localmente?**
En el clon de la rama científica hay 1.766 archivos versionados (211 MiB). El equipo original no fue accesible. Se sabe por `.gitignore` y por los JSON de validación que allí existen al menos `data/raw/base_de_datos.xlsx`, los registros de descarga SMV y `data/processed/smv_infofinanciera_extraida.csv`.

**B. ¿Cuántos estaban en GitHub?**
Hay 6 ramas remotas:

| Rama | Archivos |
|---|---|
| `main` | 3 |
| `eda-2005-2025` | 5 |
| `feature-engineering-semana5-presentacion` | 17 |
| `feature-engineering` | 54 |
| `sprint-06-data-modeling` | 1.206 |
| **`sprint-09-variantes-importancia`** | **1.766** |

Todas las demás están contenidas en la historia de `sprint-09`. La única ruta que no llega a `sprint-09` es `data/raw/base_de_datos.xlsx`, que sigue en `main`, `eda` y `feature-engineering-semana5-presentacion`. Ver `clon_remoto_2026-11-27/ramas.csv` y `solo_en_remoto.csv`.

**C. ¿Qué archivos importantes faltaban?**
No falta ningún archivo indispensable para reproducir los experimentos: datos procesados, código, protocolos, predicciones y métricas están versionados y sus hashes coinciden. Faltaban:
1. Un punto de entrada que distinga el plan inicial de lo implementado: el README induce a error.
2. Un catálogo de datasets que separe el de entrenamiento de los auxiliares bursátiles.
3. Un catálogo consolidado de experimentos.
4. Una guía de reproducibilidad única.

Sigue faltando, y no se puede recuperar desde aquí, el script original de consolidación del panel base FCO/CAPEX (`reports/procedimiento_smv.md`).

**D. ¿Cuánto almacenamiento requieren?**

| Componente | Tamaño |
|---|---|
| Copia de trabajo | 211 MiB |
| `.git` | 117 MiB |
| `data/raw` | 120 MiB, de los cuales 102,5 MiB son 59 PDF de terceros |
| `data/processed` | 9,8 MiB |
| `reports` | 73 MiB, con 33 MiB de predicciones |
| `notebooks` | 8 MiB |
| Código y pruebas | < 2 MiB |

El archivo más grande ocupa 14,8 MiB. Ninguno supera el aviso de 50 MiB ni el límite de 100 MiB de GitHub, así que **Git LFS no hace falta**.

**E. ¿Qué archivos se incorporaron?**
Solo documentación y herramientas de auditoría de solo lectura:
- `docs/` (8 archivos): `INDICE_PARA_AGENTES_IA.md`, `INVENTARIO_CIENTIFICO.md`, `ARQUITECTURA_PROYECTO.md`, `DATASETS_Y_TRAZABILIDAD.md`, `EXPERIMENTOS_Y_RESULTADOS.md`, `ESTADO_MODELOS.md`, `GUIA_REPRODUCIBILIDAD.md` y `PLAN_MEJORAS_IA.md`.
- `scripts/auditoria_inventario.py` y `scripts/catalogo_datasets.py`.
- `reports/auditoria_github_local/`:
  - este informe;
  - `validacion_reproducibilidad.md`;
  - `catalogo_datasets.csv`, `esquema_panel_canonico.csv`, `panel_canonico_resumen.json` y `catalogo_experimentos.csv`;
  - `clon_remoto_2026-11-27/`, con el inventario por archivo, ramas, commits, los 30 archivos más grandes, almacenamiento, hallazgos sensibles (0) y resumen.
- `README.md`: un aviso de 4 líneas al principio, que no borra nada.

**F. ¿Qué archivos no se incorporaron y por qué?**

| Archivo | Motivo |
|---|---|
| `data/raw/base_de_datos.xlsx` | Sin fuente ni permisos verificados (`data/README.md`). Además no estaba en este equipo. |
| Registros SMV y `smv_infofinanciera_extraida.csv` | Regenerables, excluidos por `.gitignore`, ausentes aquí. |
| Entornos y cachés | Grupo C. El `__pycache__` generado por las pruebas se borró del clon. |
| PDF de la biblioteca del RAG | Prohibido por el encargo; viven en el Evaluador de Artículos. |

Tampoco se **retiró** nada de lo ya publicado, porque estaba fuera del alcance (ver K).

**G. ¿Cuál es el dataset canónico de la tesis?**
`data/processed/panel_financiero_macro_bursatil.csv`. SHA-256 `c0a116958c422ffc…`; 4.221 × 68; 336 empresas; 2005–2025. Con el filtro `utilizable_supervisado` quedan 3.560 filas de 309 empresas: 2.869 de entrenamiento (año objetivo ≤ 2021) y 691 de prueba (2022–2025). El objetivo es `objetivo_fcl_t1` = FCO + CAPEX_reportado de t+1.
- Es el que carga y verifica `src/auditoria_calidad.load_inputs()`, del que dependen todos los experimentos de los Sprints 08–09 e IA07.
- `bursatil_mercado_diario/mensual/registro/instrumentos/cobertura` son **auxiliares**. Al modelo solo entran 3 indicadores anuales de `bursatil_mercado_anual.csv`.
- Detalle en `docs/DATASETS_Y_TRAZABILIDAD.md`.

**H. ¿Dónde están los modelos y las métricas?**
No hay modelos serializados; cada modelo se reconstruye con su `scripts/reproduce_*.py`. Las métricas están en los `resumen_procedimientos.csv` y `metricas_por_anio.csv` de `reports/sprint_08/comparacion_modelos/`, `reports/sprint_09/`, `reports/sprint_09/alineacion_investigacion/` y `reports/sprint_09/experimento_final/`, y en `reports/ia07/metricas_prueba.csv`. Las predicciones fila a fila están en los `predicciones*.csv` de esas mismas carpetas. La tabla consolidada está en `docs/ESTADO_MODELOS.md`.

**I. ¿Qué experimentos están documentados y son reproducibles?**
Hay 11 (X01–X11, `catalogo_experimentos.csv`):
- X03–X11 tienen protocolo, script de reproducción y pruebas.
- X01 y X02 (Sprint 06) solo tienen el notebook ejecutado y sus hashes.

La suite completa da 151 de 154 pruebas aprobadas con el entorno exacto. Los 3 fallos son históricos y están documentados, y 4.582 hashes coinciden. Todo es **exploratorio**: la prueba 2022–2025 ya se inspeccionó en el Sprint 06 y en IA07, y no hay confirmación independiente.

**J. ¿Qué debe consultar prioritariamente el Arquitecto RAG?**
1. `docs/INDICE_PARA_AGENTES_IA.md`;
2. `reports/sprint_09/experimento_final/resumen_tecnico.md` y `resumen_procedimientos.csv`;
3. `reports/sprint_09/informe_sprint_09.md`;
4. `reports/sprint_08/comparacion_modelos/informe_comparacion.md`;
5. `reports/ia07/informe_resultados.md`;
6. `docs/DATASETS_Y_TRAZABILIDAD.md` y `reports/auditoria_github_local/esquema_panel_canonico.csv`;
7. los cuatro `protocolo.json`;
8. `reports/sprint_09/alineacion_investigacion/viabilidad_pendientes.md`;
9. `reports/memoria_investigacion.md`.

Debe **ignorar** la mitad superior del `README.md` raíz como fuente de técnicas implementadas.

**K. ¿Qué limitaciones permanecen?**
1. **Copia local no auditada:** el equipo original no fue accesible. Hay que ejecutar allí `python scripts/auditoria_inventario.py` para ver lo no subido.
2. **Riesgo de privacidad o licencia:** `data/raw/base_de_datos.xlsx` sigue público en `main`, `eda-2005-2025` y `feature-engineering-semana5-presentacion`. Retirarlo exige un commit de eliminación en esas ramas, y como está en el historial, borrarlo del todo exigiría reescribirlo. Ambas acciones están prohibidas en este encargo y quedan a decisión del investigador.
3. `reports/auditoria_feature_engineering.md` está versionado, contra la indicación de `.gitignore` («nunca incorporar a una nueva publicación»).
4. Hay un archivo accidental versionado en la raíz (`pace=-blank-at-eol diff --cached --check`). No se eliminó.
5. Hay 59 PDF de terceros (102,5 MiB) cuya licencia de redistribución no está verificada. Se pueden volver a descargar con los scripts `descargar_evidencia_*`.
6. **Ciencia:** no hay confirmación independiente. La disponibilidad temporal no está verificada (12 atributos con posible fuga). La escala monetaria no está acreditada. El FCL preliminar no es FCFF, y hay distancia entre el plan de tesis (DCF, LSTM, Monte Carlo) y lo ejecutado. Las etapas 08–09 no informan R².
7. El linaje histórico de FCO/CAPEX no es reproducible desde la SMV.

**L. ¿En qué rama y commit quedó consolidado el proyecto?**
En `feature/consolidacion-cientifica-github`, sobre la base `32d459a`. Los commits figuran en `git log origin/sprint-09-variantes-importancia..feature/consolidacion-cientifica-github`.

**M. ¿Se realizó el push y cuál es su resultado verificable?**
Sí. Detalle en la sección «Publicación».

## Publicación

- **Push** de `feature/consolidacion-cientifica-github` a `origin`, sin `--force` ni merge: la rama se creó nueva (`* [new branch]`).
- **Verificación posterior:** `git ls-remote` y la API de GitHub devuelven, para esa rama, el mismo commit que el local, `8c08fcfbf6c8d683ec507dbad66419251448f428`. Este informe se añadió después en un commit de avance rápido.
- **Las demás ramas no cambiaron:** `main` `b74a5d7077`, `sprint-09-variantes-importancia` `32d459a848`, `sprint-06-data-modeling` `b286885200`, `feature-engineering` `485d2ce6e7`, `feature-engineering-semana5-presentacion` `83484e6be5`, `eda-2005-2025` `ce5ca109c4`. La rama predeterminada sigue siendo `main`.
- **Commits de la rama**, sobre `32d459a`:
  1. `220def8`: herramientas de auditoría;
  2. `db581cb`: auditoría y catálogos;
  3. `8c08fcf`: documentación y aviso en el README;
  4. el commit de este informe.
- **Controles previos al push:**
  - el diff solo modifica `README.md` (+4 líneas) y añade 24 archivos;
  - no se tocó `data/`, `src/`, `tests/`, `notebooks/` ni los resultados existentes;
  - 0 credenciales;
  - archivo nuevo más grande: 0,5 MiB (`inventario.csv`);
  - se retiraron de las salidas el nombre del equipo de auditoría y los datos ajenos a la tesis.
- **Pull request:** no se abrió. Para integrar, el investigador puede abrirlo en `https://github.com/RicardoVillena/tesis-flujo-caja-ia/pull/new/feature/consolidacion-cientifica-github`.
