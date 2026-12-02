# Avance 04: verificación confirmatoria del linaje de FCO y CAPEX en el panel completo 2005–2025

**Fecha:** 2 de diciembre de 2026 · **Rama:** `feature/mejora-dataset-smv-avance-01`
**Protocolo preregistrado:** [PROTOCOLO_CONFIRMATORIO.md](PROTOCOLO_CONFIRMATORIO.md) (commit `e221fbe`, anterior a las 32 consultas).
**Naturaleza:** verificación documental. No se corrigió ningún importe y no se entrenó ningún modelo.

## 1. Objetivo y diseño

El piloto (Avance 02) y la verificación de escala (Avance 03) generaron seis hipótesis a partir de cinco ejercicios. Este avance las somete a prueba en los **16 ejercicios no consultados hasta entonces**: 2005–2008, 2011–2014 y 2018–2025, con 3.148 filas del panel.

Se reutilizaron sin cambios las funciones de conciliación (C1–C5) y de escala (E1–E4). Solo se amplió la lista de ejercicios. Se hicieron 32 consultas oficiales (16 de flujos y 16 de balances), autorizadas por el investigador, todas con HTTP 200. Se guardan con gzip sin pérdida y con el SHA-256 de los bytes originales.

## 2. Resultados confirmatorios (años de prueba)

| Hipótesis | Casos evaluables | Contradicciones | Resultado |
|---|---:|---:|---|
| H1. FCO y CAPEX del panel = `Monto1` del reporte de t | 6.047 | **1** | Refutada |
| H2. `revision_interanual` ⇔ reexpresión en el reporte t+1 | 2.815 | 0 | No refutada |
| H3. CAPEX = 0 ⇔ cuenta presente con 0 en la fuente | 434 | 0 | No refutada |
| H4. FCO vacío (formato D) ⇔ reporte con `3D08ST` y sin `3D01ST` | 30 | 0 | No refutada |
| H5. CAPEX vacío ⇔ cuenta CAPEX ausente en la fuente | 148 | 0 | No refutada |
| H6. Efectivo flujo = balance y activo del balance = `ActivoTotal` (formato D) | 2.123 | 0 | No refutada |

**H1, el caso refutado.** Expertia Travel S.A. (J40989) registra en el panel un FCO de −613 para 2025, mientras que la fuente consultada en diciembre de 2026 informa 453. Además, el reporte de 2025 presenta como comparativo de 2024 una cifra (−1.527) distinta de la del panel (−196). Ambos hechos son compatibles con que la empresa volviera a presentar su estado de 2025 después de que se construyera el panel, pero no pudo verificarse. Se mantiene como refutación.

**H6, corrección declarada.** La primera ejecución contó como contradicciones 159 filas en las que la cuenta de efectivo del balance no era identificable. El protocolo define la refutación como *"alguna fila evaluable da NO_CUMPLE"*, de modo que esas filas son no evaluables. El código se alineó con el texto del protocolo antes de cerrar los resultados. Las 159 filas corresponden en su totalidad a 2005: la plantilla de balance de ese año no tiene una cuenta `1D` con la descripción preregistrada. No hubo ningún `NO_CUMPLE`.

## 3. Resultados descriptivos en los 21 ejercicios

| Medida | Resultado |
|---|---|
| FCO con valor que coincide con la fuente oficial | 4.130 de 4.131 |
| CAPEX con valor que coincide con la fuente oficial | 3.974 de 3.974 |
| Reexpresión en el reporte siguiente | FCO: 1.078 de 3.740 evaluables (28,8 %); CAPEX: 567 de 3.618 (15,7 %) |
| Reexpresiones de escala ×1.000 del activo total | Solo CD0009 (2015 y 2016); ninguna en los 16 años de prueba |

## 4. Causas de los valores vacíos (exploratorio, no preregistrado)

| Causa | FCO vacíos | CAPEX vacíos |
|---|---:|---:|
| Método indirecto: FCO en `3D08ST` (formato D) | 54 de 90 | — |
| Plantillas `3B` (bancos) y `3S` (seguros), que el diccionario oficial reconoce como variantes de F y E pero la extracción histórica no contempló | 35 | 35 |
| Cuenta CAPEX ausente en la fuente para la familia del FCO | — | 212 |
| Otros (1 seguro con formato `3E`) | 1 | — |

Los vacíos de FCO no se deben a datos ausentes en la fuente: se explican por **reglas de extracción incompletas**. De las filas afectadas por `3B`/`3S`, 5 son de DIVERSOS, sector incluido en la población del experimento final. El resto pertenece a bancos, financieras y seguros, que el experimento excluye.

## 5. Indicadores antes y después

| Indicador | Antes del Avance 01 | Después del Avance 04 |
|---|---|---|
| Linaje de FCO/CAPEX reproducido desde la fuente oficial | No acreditado | 8.104 de 8.105 partidas con valor (21 ejercicios) |
| Algoritmo de `revision_interanual` | Sin documentar | Reconstruido y confirmado en años no vistos (2.815 casos, 0 contradicciones) |
| CAPEX = 0 | Ambiguo | Ceros reportados en la fuente (confirmado en 434 casos de prueba) |
| Causa de los FCO vacíos | Desconocida | 89 de 90 explicados por reglas de extracción (`3D08ST`, `3B`/`3S`) |
| Escala flujo–balance (formato D) | No acreditada | Consistente en todas las filas evaluables de 2006–2025 |
| Inconsistencias de escala acreditadas documentalmente | 0 | 1 emisor (CD0009, 2015–2016) |
| Importes corregidos / RMSE | 0 / E1 publicado | 0 / no evaluado |

## 6. Limitaciones

- La fuente es la versión vigente en diciembre de 2026. Las coincidencias no garantizan los bytes históricos, y el caso J40989 2025 indica que algunas cifras recientes pueden cambiar.
- La unidad absoluta y la fecha de presentación siguen sin estar disponibles en datos abiertos (Avance 03).
- Las comparaciones de escala solo cubren el formato D. En 2005 no son evaluables por la plantilla de ese año.
- Los hallazgos de la sección 4 son exploratorios.

## 7. Decisiones que corresponden al investigador

1. **Versión derivada de reconstrucción.** El linaje ya es reproducible al 99,99 %, lo que permite generar, separada del panel original, una versión que incorpore los 54 FCO de `3D08ST` y las plantillas `3B`/`3S`. Antes de ver métricas hay que documentar su efecto sobre la población elegible.
2. **CAPEX con intangibles** (formatos `3F`/`3B`/`3A`) en la población no financiera.
3. **CD0009 2016** y **J40989 2025**: mantener, marcar o tratar en la versión derivada.
4. **Fecha operativa de pronóstico.** El 28,8 % de los FCO y el 15,7 % de los CAPEX se reexpresan en el reporte siguiente. El panel usa la cifra original, que es la coherente con un pronóstico sin información futura.

## 8. Reproducción

```bash
python mejora_dataset/avance_04_panel_completo/verificar_panel_completo.py --check
python -m unittest discover -s mejora_dataset/avance_04_panel_completo/tests -v
git log --oneline -- mejora_dataset/avance_04_panel_completo   # el protocolo precede a la descarga
```
