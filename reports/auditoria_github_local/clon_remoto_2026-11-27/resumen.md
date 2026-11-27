# Inventario del proyecto — equipo de auditoría (clon limpio), 2026-11-27

- Rama local: `feature/consolidacion-cientifica-github` · HEAD `32d459a848` · generado por `scripts/auditoria_inventario.py` (solo lectura).
- Archivos en la copia de trabajo (sin `.git` ni entornos virtuales): **1782**, 210.4 MiB; `.git`: 117.0 MiB.
- Por estado en Git: rastreado_sin_cambios 1765, modificado 1, no_rastreado 16.
- Archivos que no están en ninguna rama remota (`solo_local`): **16**; modificados sin commit: **1**.
- Archivos de ramas remotas ausentes en esta copia: **1** rutas distintas (ver `solo_en_remoto.csv`).
- Sobre el aviso de 50 MiB de GitHub: 0; sobre el límite de 100 MiB: 0.
- Posibles secretos detectados: **0** (ver `hallazgos_sensibles.csv`; la muestra se oculta).

## Grupos de publicación

| Grupo | Archivos | Tamaño |
|---|---|---|
| A | 465 | 80.2 MiB |
| B | 1316 | 130.2 MiB |
| C | 1 | 0.0 MiB |

## Archivos locales que no están en GitHub

| Ruta | Tamaño | Estado Git | Grupo | Riesgo |
|---|---|---|---|---|
| `docs/ARQUITECTURA_PROYECTO.md` | 0.0 MiB | no_rastreado | A | — |
| `docs/DATASETS_Y_TRAZABILIDAD.md` | 0.0 MiB | no_rastreado | A | — |
| `docs/ESTADO_MODELOS.md` | 0.0 MiB | no_rastreado | A | — |
| `docs/EXPERIMENTOS_Y_RESULTADOS.md` | 0.0 MiB | no_rastreado | A | — |
| `docs/GUIA_REPRODUCIBILIDAD.md` | 0.0 MiB | no_rastreado | A | — |
| `docs/INDICE_PARA_AGENTES_IA.md` | 0.0 MiB | no_rastreado | A | — |
| `docs/INVENTARIO_CIENTIFICO.md` | 0.0 MiB | no_rastreado | A | — |
| `docs/PLAN_MEJORAS_IA.md` | 0.0 MiB | no_rastreado | A | — |
| `reports/auditoria_github_local/INFORME_AUDITORIA.md` | 0.0 MiB | no_rastreado | A | — |
| `reports/auditoria_github_local/catalogo_datasets.csv` | 0.0 MiB | no_rastreado | A | — |
| `reports/auditoria_github_local/catalogo_experimentos.csv` | 0.0 MiB | no_rastreado | A | — |
| `reports/auditoria_github_local/esquema_panel_canonico.csv` | 0.0 MiB | no_rastreado | A | — |
| `reports/auditoria_github_local/panel_canonico_resumen.json` | 0.0 MiB | no_rastreado | A | — |
| `reports/auditoria_github_local/validacion_reproducibilidad.md` | 0.0 MiB | no_rastreado | A | — |
| `scripts/auditoria_inventario.py` | 0.0 MiB | no_rastreado | A | — |
| `scripts/catalogo_datasets.py` | 0.0 MiB | no_rastreado | A | — |

## Ramas remotas

| Rama | Commit | Fecha | Archivos | Contenida en HEAD |
|---|---|---|---|---|
| origin/eda-2005-2025 | `ce5ca109c4` | 2026-10-08 | 5 | sí |
| origin/feature-engineering | `485d2ce6e7` | 2026-10-16 | 54 | sí |
| origin/feature-engineering-semana5-presentacion | `83484e6be5` | 2026-10-16 | 17 | sí |
| origin/main | `b74a5d7077` | 2026-10-02 | 3 | sí |
| origin/sprint-06-data-modeling | `b286885200` | 2026-10-21 | 1206 | sí |
| origin/sprint-09-variantes-importancia | `32d459a848` | 2026-11-05 | 1766 | sí |

## Criterios de clasificación

- **Grupo A (publicación necesaria):** código (`src/`, `scripts/`, `tests/`, `*.py`), notebooks, configuración y dependencias,
  protocolos, métricas, predicciones, informes y gráficos de `reports/`, y documentación (`*.md`, `docs/`).
- **Grupo B (publicación condicionada):** datos (`data/`), modelos serializados y archivos grandes (≥ 50 MiB). Requieren
  comprobar licencia, confidencialidad, tamaño y necesidad para reproducir.
- **Grupo C (no publicar):** entornos virtuales, cachés, temporales y registros (`*.log`, `*.pyc`…), archivos con nombre de
  credencial, y archivos accidentales (salida de comandos guardada como archivo).
- **Importancia alta:** protocolos, métricas y resúmenes de resultados, predicciones, informes, código de reproducción y los
  datasets procesados. **Media:** el resto de resultados, notebooks y datos originales. **Baja:** auxiliares, registros y temporales.
- Los archivos ya rastreados conservan su clasificación, pero se marcan los riesgos (licencia de terceros, datos sin fuente).

