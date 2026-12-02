# Piloto de reconstrucción del linaje de FCO y CAPEX desde `obtener_FlujoEfectivo`

**Avance 02** · 2 de diciembre de 2026 · **Rama:** `feature/mejora-dataset-smv-avance-01`
**Protocolo preregistrado:** [PROTOCOLO_PILOTO.md](PROTOCOLO_PILOTO.md), versionado antes de consultar la fuente (commit `359eb79`, anterior al de la descarga).
**Naturaleza:** conciliación documental. No se corrigió ningún importe y no se entrenó ningún modelo.

## 1. Objetivo

El objetivo es determinar si la respuesta actual del servicio oficial `obtener_FlujoEfectivo` de la SMV reproduce los valores de FCO y CAPEX del panel `data/processed/panel_fcl_preliminar.csv`, y con qué versión de la cifra. Este punto permanecía como el principal vacío de linaje del proyecto (`reports/procedimiento_smv.md`, L68-82) y como la etapa siguiente propuesta en el [dictamen de Codex](../avance_01/AUDITORIA_CODEX_AVANCE_01.md).

## 2. Metodología

- **Unidad de consulta.** El WSDL del servicio solo admite `Ejercicio`, `Periodo` y `Tipo`; no permite filtrar por empresa. Por ello, la muestra se definió por ejercicios y no por RPJ.
- **Muestra congelada.** Se eligieron los ejercicios 2009, 2010, 2015, 2016 y 2017 por los casos que contenían según el Avance 01, no por resultados. Estos ejercicios suman 1.073 filas del panel y 2.146 partidas. El archivo de la muestra lleva un SHA-256 preregistrado.
- **Consulta acotada.** Se hicieron 5 consultas de 21 posibles, con `Periodo=A` y `Tipo=I`. Las respuestas se conservan sin pérdida en `fuente/*.xml.gz`, y el SHA-256 de los bytes originales queda en `fuente/descargas.jsonl`.
- **Semántica de los importes, verificada empíricamente.** Cada respuesta contiene una fila por empresa y cuenta, con `Monto1` y `Monto2`. `Monto1` del reporte t coincide con `Monto2` del reporte t+1 en el 87,7 % (2009→2010), 90,9 % (2015→2016) y 91,7 % (2016→2017) de los pares empresa-cuenta. Por tanto, `Monto1` corresponde al ejercicio corriente y `Monto2` al comparativo del año anterior. Las diferencias restantes son reexpresiones.
- **Comparaciones preregistradas C1–C5 e hipótesis H-REV.** La tolerancia es la igualdad exacta, con aritmética decimal.

## 3. Resultados preregistrados

### 3.1 Reproducción de importes (C1, C2, C5)

| Partida | Con valor en el panel | Coinciden con `Monto1` del reporte de t | Coinciden **solo** con el comparativo de t+1 | Difieren | Panel vacío |
|---|---:|---:|---:|---:|---:|
| FCO | 1.049 | **1.049 (100 %)** | 0 | 0 | 24 |
| CAPEX | 1.009 | **1.009 (100 %)** | 0 | 0 | 64 |

En los cinco ejercicios, **todos** los importes de FCO y CAPEX del panel coinciden exactamente con la cifra del ejercicio corriente publicada en el reporte del propio ejercicio. Ninguno coincide únicamente con la cifra reexpresada del año siguiente.

Para estos ejercicios, el tramo de linaje de FCO y CAPEX que estaba «no acreditado» queda **reproducido** con una regla explícita: `Monto1` del reporte anual individual del ejercicio t, cuenta `codigo_FCO` o `codigo_CAPEX`.

### 3.2 Hipótesis H-REV: algoritmo de `revision_interanual`

| | Reexpresión de FCO o CAPEX entre el reporte de t y el de t+1 | Sin reexpresión | No evaluable |
|---|---:|---:|---:|
| `revision_interanual = True` | **212** | 0 | 0 |
| `revision_interanual = False` | 0 | **395** | 39 |

En los ejercicios con reporte t+1 disponible (2009, 2015 y 2016), la bandera es `True` exactamente cuando el FCO o el CAPEX de t se reexpresó en el reporte de t+1. La hipótesis se cumple sin excepciones. Las 39 filas no evaluables corresponden a empresas o cuentas ausentes en el reporte siguiente.

**Consecuencia para la fuga temporal (hallazgo H18 del Sprint 08).** Como el panel usa la cifra del reporte de t y no la reexpresada en t+1, la bandera señala filas cuya cifra **fue revisada después**, no filas que **contengan** información posterior. Para FCO y CAPEX en estos ejercicios, la sospecha de fuga por reexpresión no se sostiene. Las reexpresiones afectan al 31 % de los FCO evaluables (183 de 584) y al 18 % de los CAPEX evaluables (102 de 577).

### 3.3 CAPEX igual a cero (C4)

Los 149 CAPEX iguales a cero de la muestra corresponden a una **cuenta presente en la fuente con valor 0**. El cero no es un artefacto de la extracción: es el importe que la empresa registró en esa cuenta. Si ese cero refleja ausencia real de inversión es una cuestión contable que el servicio no permite resolver.

### 3.4 Significado oficial de los códigos

La fuente publica la descripción de cada cuenta, lo que permite documentar los códigos que el Avance 01 consideraba sin acreditar (`salidas/descripciones_oficiales_cuentas.csv`):

| Código | Descripción oficial (redacción más reciente) |
|---|---|
| `3D01ST` / `3F0501` / `3E0301` / `3A01ST` | Flujos de efectivo netos de actividades de operación, en los formatos 3D, 3F, 3E y 3A |
| `3D0206` | Compra de Propiedades, Planta y Equipo |
| `3E0405` | Compra de Inmuebles, Muebles y Equipos |
| `3F0625` | Salida por compras de **intangibles** e inmuebles, mobiliario y equipos |
| `3A0206` | Compra de **Intangibles** e Inmuebles, Maquinaria y Equipo (desde 2015; en 2010 solo inmuebles, maquinaria y equipo) |

El FCO es equivalente entre formatos según su descripción. El **CAPEX no lo es**: en los formatos `3F` y `3A` incluye intangibles y en `3D` no. Esto da sustento documental a la observación de comparabilidad de las 96 filas de sectores no financieros con formato `3F`/`3E` del Avance 01.

## 4. Hallazgos exploratorios (no preregistrados)

Se informan por separado porque surgieron al examinar los resultados:

- **FCO vacío en 2010 (24 filas).** Las 24 empresas reportan por **método indirecto**, y su FCO figura en la cuenta `3D08ST`: *"Flujos de Efectivo y Equivalente al Efectivo Procedente de (Utilizados en) Actividades de Operación"*. La regla histórica tomó solo `3D01ST`. Se trata de una **omisión de extracción documentada con la fuente**, recuperable en principio. **No se corrigió**: incorporarla cambiaría la población elegible y requiere decisión del investigador.
- **CAPEX vacío en 2009–2010 (64 filas).** Todas corresponden a formato `3F` (bancos y financieras). La cuenta `3F0625` no existe en los reportes de esos ejercicios, que usaban otra plantilla. Estas filas pertenecen a sectores excluidos de la población del experimento final.

## 5. Indicadores antes y después

| Indicador (plan de mejora) | Antes del piloto | Después del piloto | Evidencia |
|---|---|---|---|
| K02 Linaje FCO/CAPEX reproducido desde la fuente oficial | No acreditado (0 partidas) | 2.058 de 2.058 partidas con valor en 5 ejercicios (100 %) | `salidas/conciliacion_partidas.csv` |
| Algoritmo de `revision_interanual` | Sin documentar | Reconstruido: 212/212 y 0/395 | `salidas/contingencia_hrev.csv` |
| CAPEX = 0: ¿cero reportado o ausencia? | Pregunta abierta | 149 de 149 son ceros reportados en la fuente | `salidas/c4_capex_vacio_o_cero.csv` |
| Significado de los prefijos 3D/3F/3E/3A | No acreditado | 8 códigos con descripción oficial por ejercicio | `salidas/descripciones_oficiales_cuentas.csv` |
| Causa de FCO/CAPEX vacíos | Desconocida | 88 de 88 en la muestra explicados (cuenta `3D08ST` o plantilla `3F`) | Sección 4 |
| Importes corregidos | 0 | 0 | `salidas/manifiesto.json` |
| RMSE / MAE | E1 publicado | No evaluado | — |

## 6. Controles

- El SHA-256 de la muestra coincide con el valor preregistrado.
- El SHA-256 de los bytes descomprimidos de cada reporte coincide con el registro de descarga.
- El SHA-256 del panel original sigue siendo `5e27fa02…8008`.
- `--check` regenera las salidas idénticas byte a byte.
- Pasan las 19 pruebas del piloto, que incluyen el rechazo de una muestra o un reporte alterados, cuentas duplicadas e importes no finitos, y casos sintéticos de todos los estados.
- No hubo cambios en `data/`, `reports/`, `notebooks/`, `src/`, `scripts/` ni `tests/`.

## 7. Limitaciones

- **Vigencia de la fuente.** La consulta es de 2026. La coincidencia demuestra que el panel reproduce la versión **actual** del servicio, no que esos fueran los bytes disponibles en cada fecha histórica. Si una empresa volvió a presentar un estado, el servicio podría mostrar la versión nueva.
- **Fecha de presentación.** El servicio no informa fechas de presentación. La disponibilidad al 31/12/t o en otra fecha operativa sigue sin verificarse.
- **Alcance del piloto.** Cubre 5 de 21 ejercicios. Los resultados no se extrapolan automáticamente a 2005–2008, 2011–2014 ni 2018–2025.
- **Regla de implementación.** Para los CAPEX vacíos sin código en el panel se usó el código CAPEX de la familia del FCO. El protocolo no detallaba esta regla.

## 8. Decisiones que corresponden al investigador

1. **Ampliar la conciliación a los 21 ejercicios.** Son 16 consultas adicionales, de tamaño similar. El piloto respalda su viabilidad: la regla reproduce el 100 % de los valores comparables.
2. **Tratamiento de los 24 FCO de método indirecto (`3D08ST`).** Puede mantenerse el panel tal como está o construir una versión derivada que los incorpore, separada del panel original, con su efecto sobre la población elegible documentado antes de ver métricas.
3. **Comparabilidad del CAPEX entre formatos.** Hay que decidir si el CAPEX con intangibles (`3F`, `3A`) se mantiene en la población no financiera.
4. **Fecha operativa de pronóstico.** Sigue siendo una decisión pendiente. El piloto muestra que la elección entre cifra original y reexpresada es empíricamente relevante para el 18–31 % de las partidas.

## 9. Reproducción

```bash
python mejora_dataset/avance_02_piloto_flujo/conciliar_flujo_piloto.py --check
python -m unittest discover -s mejora_dataset/avance_02_piloto_flujo/tests -v
git log --oneline -- mejora_dataset/avance_02_piloto_flujo   # el protocolo precede a la descarga
```

La conciliación no consulta la red: trabaja sobre las respuestas versionadas en `fuente/`. `descargar_flujo_piloto.py` repite la consulta oficial solo para los ejercicios cuyo archivo no exista en `fuente/`, porque nunca sobrescribe. Una nueva descarga podría diferir si la SMV actualizó el servicio.
