# Inventario científico

El inventario archivo por archivo (ruta, tipo, tamaño, SHA-256, estado en Git, ramas remotas idénticas o distintas, función, importancia, grupo de publicación y riesgos) está en `reports/auditoria_github_local/clon_remoto_2026-11-27/inventario.csv`. Se regenera en cualquier equipo con `python scripts/auditoria_inventario.py`, que solo lee.

## Resumen: rama `sprint-09-variantes-importancia`, 27 de noviembre de 2026

| Grupo | Archivos | Tamaño | Contenido |
|---|---|---|---|
| **A**, publicación necesaria | 449 | 80,1 MiB | 12 módulos `src/` + `src/ingestion/ingest_smv.py`, 17 scripts, 13 módulos de prueba, 15 notebooks (+ 1 enlace simbólico), 5 protocolos, 37 tablas de métricas, 11 archivos de predicciones (33,4 MiB), 62 informes, 33 gráficos, 234 evidencias y resultados auxiliares, dependencias y plan de tesis (PDF) |
| **B**, publicación condicionada | 1.316 | 130,2 MiB | 11 datasets procesados (9,8 MiB) y 1.305 originales (120,4 MiB): 22 XML SMV, 1.062 respuestas BVL, 59 PDF de terceros (102,5 MiB) |
| **C**, no publicar | 1 | 0,02 MiB | `pace=-blank-at-eol diff --cached --check` (archivo accidental) |

Fuera de la copia de trabajo, `.git` ocupa 117 MiB y el proyecto completo 217 MiB.

## Almacenamiento y límites de GitHub

- El archivo más grande es `data/raw/sectorial_documental/cosapi24corp.pdf`, con 14,8 MiB. **Ninguno supera el aviso de 50 MiB ni el límite de 100 MiB.** El repositorio está muy por debajo del tamaño recomendado.
- **Git LFS no hace falta**, y no se configuró.
- El mayor ahorro posible está en los 59 PDF de terceros (102,5 MiB, el 47 % de la copia de trabajo). Cada uno tiene su URL de origen en `data/raw/sectorial_*/evidencias_actividad.csv`, y existen `scripts/descargar_evidencia_sectorial.py` y `descargar_evidencia_fase3.py`. Retirarlos sería una decisión del investigador. No se hizo, porque borrar archivos está fuera del alcance de esta auditoría y ya forman parte del historial.
- Los 30 archivos más grandes están en `reports/auditoria_github_local/clon_remoto_2026-11-27/mayores_30.csv`.

## Criterios de clasificación

Están codificados en `scripts/auditoria_inventario.py` (`CRITERIOS`, `clasificar()`) y se copian en cada `resumen.md` que genera el script. En resumen:
- **A:** código, notebooks, configuración, protocolos, resultados, informes y documentación.
- **B:** datos, modelos serializados y archivos de 50 MiB o más.
- **C:** entornos, cachés, temporales, registros, nombres de credencial y archivos accidentales.

## Lo que esta auditoría no pudo ver

La copia local de trabajo del investigador está en otro equipo: `/home/ricardo/proyectos/tesis-flujo-caja-ia`, según las rutas de sus informes. Desde aquí no son visibles los archivos sin commit, los excluidos por `.gitignore` ni el trabajo posterior al 5 de noviembre que pueda existir allí. Para completar el inventario local, ejecute en ese equipo:

```bash
cd ~/proyectos/tesis-flujo-caja-ia
git fetch --all
python scripts/auditoria_inventario.py            # escribe reports/auditoria_github_local/<equipo>_<fecha>/
```

En `resumen.md` y en la columna `solo_local` de `inventario.csv` aparecerán exactamente los archivos que no están en ninguna rama remota, con su grupo de publicación sugerido.
