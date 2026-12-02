# Avance 02 — Piloto de `obtener_FlujoEfectivo`

Etapa siguiente propuesta en el [dictamen de Codex del Avance 01](../avance_01/AUDITORIA_CODEX_AVANCE_01.md). Informe: [INFORME_PILOTO.md](INFORME_PILOTO.md). Protocolo preregistrado: [PROTOCOLO_PILOTO.md](PROTOCOLO_PILOTO.md).

## Entregables y rutas exactas

| Entregable | Ruta |
|---|---|
| Protocolo preregistrado (versionado antes de consultar) | `mejora_dataset/avance_02_piloto_flujo/PROTOCOLO_PILOTO.md` |
| Muestra congelada y su SHA-256 | `mejora_dataset/avance_02_piloto_flujo/muestra_congelada.csv`, `muestra_congelada.sha256` |
| Descargador acotado (5 ejercicios, nunca sobrescribe) | `mejora_dataset/avance_02_piloto_flujo/descargar_flujo_piloto.py` |
| Respuestas oficiales (gzip sin pérdida) y registro de descarga | `mejora_dataset/avance_02_piloto_flujo/fuente/` |
| Conciliación reproducible (`--check`) | `mejora_dataset/avance_02_piloto_flujo/conciliar_flujo_piloto.py` |
| Pruebas (19) | `mejora_dataset/avance_02_piloto_flujo/tests/test_conciliar_flujo_piloto.py` |
| Conciliación por fila y partida (2.146) | `mejora_dataset/avance_02_piloto_flujo/salidas/conciliacion_partidas.csv` |
| Resumen de estados por ejercicio | `mejora_dataset/avance_02_piloto_flujo/salidas/resumen_estados.csv` |
| Contingencia H-REV | `mejora_dataset/avance_02_piloto_flujo/salidas/contingencia_hrev.csv` |
| CAPEX vacío o cero en la fuente (C4) | `mejora_dataset/avance_02_piloto_flujo/salidas/c4_capex_vacio_o_cero.csv` |
| Descripciones oficiales de los 8 códigos | `mejora_dataset/avance_02_piloto_flujo/salidas/descripciones_oficiales_cuentas.csv` |
| Manifiesto de hashes y controles | `mejora_dataset/avance_02_piloto_flujo/salidas/manifiesto.json` |

## Reproducción (desde la raíz, Python ≥ 3.10, sin red)

```bash
python mejora_dataset/avance_02_piloto_flujo/conciliar_flujo_piloto.py --check
python -m unittest discover -s mejora_dataset/avance_02_piloto_flujo/tests -v
git log --oneline -- mejora_dataset/avance_02_piloto_flujo
```

## Licencia

Las respuestas de `fuente/` y las tablas derivadas provienen del dataset «Estado de Flujo de Efectivo» de la SMV, publicado bajo [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) ([ficha](https://mvnet.smv.gob.pe/SMV.OpenData.Web/Views/Datasets/FluEfe.aspx)). Se aplican los avisos de [data/README.md](../../data/README.md). La conciliación es trabajo del autor y no constituye validación de la SMV.
