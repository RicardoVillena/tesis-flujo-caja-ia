# Avance 04 — Verificación confirmatoria en el panel completo 2005–2025

Informe: [INFORME_CONFIRMATORIO.md](INFORME_CONFIRMATORIO.md). Protocolo preregistrado: [PROTOCOLO_CONFIRMATORIO.md](PROTOCOLO_CONFIRMATORIO.md).

| Entregable | Ruta |
|---|---|
| Protocolo preregistrado | `mejora_dataset/avance_04_panel_completo/PROTOCOLO_CONFIRMATORIO.md` |
| Muestra (4.221 filas) y su SHA-256 | `mejora_dataset/avance_04_panel_completo/muestra_panel_completo.csv`, `.sha256` |
| Descargador de los 16 años de prueba (32 consultas) | `mejora_dataset/avance_04_panel_completo/descargar_anios_prueba.py` |
| Respuestas oficiales y registros de descarga | `mejora_dataset/avance_04_panel_completo/fuente/flujo/`, `fuente/balance/` |
| Verificación reproducible (`--check`) | `mejora_dataset/avance_04_panel_completo/verificar_panel_completo.py` |
| Pruebas (10) | `mejora_dataset/avance_04_panel_completo/tests/test_verificar_panel_completo.py` |
| Resultado de H1–H6 / contradicciones | `salidas/hipotesis_confirmatorias.csv`, `salidas/contradicciones.csv` |
| Conciliación (8.442 partidas) y escala (4.221 filas) | `salidas/conciliacion_partidas.csv`, `salidas/escala_por_fila.csv` |
| Resumen por año y reexpresiones ×1.000 | `salidas/resumen_por_anio.csv`, `salidas/reexpresiones_escala_1000.csv` |
| Manifiesto | `salidas/manifiesto.json` |

```bash
python mejora_dataset/avance_04_panel_completo/verificar_panel_completo.py --check
python -m unittest discover -s mejora_dataset/avance_04_panel_completo/tests -v
```

Licencia: las respuestas provienen de los datasets «Estado de Flujo de Efectivo» y «Estado de Situación Financiera» de la SMV, publicados bajo [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Se aplican los avisos de [data/README.md](../../data/README.md).
