# Avance 03 — Unidad, escala y fecha de presentación

Responde a los pendientes del [dictamen de Codex](../avance_01/AUDITORIA_CODEX_AVANCE_01.md). Informe: [INFORME_ESCALA.md](INFORME_ESCALA.md). Protocolo preregistrado: [PROTOCOLO_ESCALA.md](PROTOCOLO_ESCALA.md).

| Entregable | Ruta |
|---|---|
| Protocolo preregistrado | `mejora_dataset/avance_03_escala/PROTOCOLO_ESCALA.md` |
| Diccionario oficial de la SMV (URL, fecha, SHA-256 de la página) | `mejora_dataset/avance_03_escala/diccionario_oficial_smv.csv` |
| Descargador acotado de `obtener_BalanceGeneral` (5 ejercicios) | `mejora_dataset/avance_03_escala/descargar_balance.py` |
| Balances oficiales (gzip sin pérdida) y registro de descarga | `mejora_dataset/avance_03_escala/fuente/` |
| Verificación reproducible E1–E4 (`--check`) | `mejora_dataset/avance_03_escala/verificar_escala.py` |
| Pruebas (13) | `mejora_dataset/avance_03_escala/tests/test_verificar_escala.py` |
| Resultado por fila (1.073) | `mejora_dataset/avance_03_escala/salidas/escala_por_fila.csv` |
| Resumen por comparación y ejercicio | `mejora_dataset/avance_03_escala/salidas/resumen_comparaciones.csv` |
| Subgrupos preregistrados (CD0009, FOSSAL, saltos, FCO > activo) | `mejora_dataset/avance_03_escala/salidas/subgrupos_preregistrados.csv` |
| Manifiesto | `mejora_dataset/avance_03_escala/salidas/manifiesto.json` |

```bash
python mejora_dataset/avance_03_escala/verificar_escala.py --check
python -m unittest discover -s mejora_dataset/avance_03_escala/tests -v
```

Licencia: los balances provienen del dataset «Estado de Situación Financiera» de la SMV, publicado bajo [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Se aplican los avisos de [data/README.md](../../data/README.md).
