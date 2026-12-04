# Avance 05. Evaluación de la calidad del dataset SMV

**Fecha:** 2 de diciembre de 2026

## Veredicto

**El dataset mejoró en completitud.** El indicador principal, la cobertura del flujo de caja libre (FCL) preliminar, pasó de **92,35 % a 94,46 %** en las mismas 4.221 filas (+2,11 puntos porcentuales). Las filas sin FCL bajaron de **323 a 234**, una reducción del **27,55 %**.

También mejoró la cobertura del flujo de caja operativo (FCO) y del CAPEX. Las **124 partidas añadidas** tienen respaldo en los XML de la SMV. Los controles dieron **0 duplicados empresa-año** y **0 importes preexistentes modificados**. La exactitud contable de todo el panel queda fuera de esta verificación.

## Confiabilidad documental antes y después

**Los FCL corroborados con la SMV aumentaron de 3.897 a 3.986**, equivalentes al **92,32 % y 94,43 % del panel** respectivamente (+2,11 puntos porcentuales). Para corroborar un FCL se exige que FCO y CAPEX coincidan con `Monto1` en la misma empresa, ejercicio, moneda y tipo de reporte, y que se cumpla la fórmula de FCL del panel.

| Control | Panel original | Panel recuperado |
|---|---:|---:|
| FCO que coincide con el XML, sobre FCO con dato | 4.130 de 4.131 | 4.219 de 4.220 |
| CAPEX que coincide con el XML, sobre CAPEX con dato | 3.974 de 3.974 | 4.009 de 4.009 |
| CAPEX cero expresamente reportado | 583 de 583 ceros | 588 de 588 ceros |
| FCL con ambas partidas conciliadas y fórmula consistente | 3.897 de 3.898 | 3.986 de 3.987 |

El derivado añade estados por partida y el campo `FCL_conciliado_SMV`, que contiene el FCL cuando cumple ambos cotejos y la fórmula. El caso **J40989 (2025)** queda identificado con el FCO histórico de −613 y el importe de 453 en el XML archivado. La discrepancia queda visible y su FCL conciliado queda vacío.

El control adicional de efectivo y activo contra el balance se cumple en **2.906 filas**, de las cuales **2.900** también tienen el FCL conciliado. Las filas de **CD0009 en 2015 y 2016** están marcadas por una reexpresión de escala del activo en el comparativo del ejercicio siguiente. Es una alerta retrospectiva de balance y conserva el resultado del cotejo directo de FCO y CAPEX. El control con balance acredita consistencia entre partidas comparadas. La unidad monetaria absoluta y la versión históricamente disponible siguen pendientes de verificar. [Panel con confiabilidad por fila](salidas/panel_con_confiabilidad.csv) · [Indicadores del cotejo](salidas/confiabilidad_antes_despues.csv) · [Casos de revisión](salidas/discrepancias_confiabilidad.csv)

## Indicadores de completitud antes y después

| Campo | Registros con dato antes | Registros con dato después | Faltantes antes → después | Reducción de faltantes |
|---|---:|---:|---:|---:|
| FCO | 4.131 (97,87 %) | 4.220 (99,98 %) | 90 → 1 | 98,89 % |
| CAPEX | 3.974 (94,15 %) | 4.009 (94,98 %) | 247 → 212 | 14,17 % |
| FCL preliminar | 3.898 (92,35 %) | 3.987 (94,46 %) | 323 → 234 | 27,55 % |

La cobertura usa las 4.221 filas como denominador. La reducción de faltantes se calcula sobre los faltantes originales. En la población no financiera, el FCO pasó de **3.086 a 3.145 de 3.145 filas**. Los pares empresa-año con FCL válido en el año siguiente y moneda consistente aumentaron de **2.735 a 2.783** en esa población (+1,76 %). Los 48 pares adicionales corresponden a 2010 y 2011, con 16 en dólares y 32 en soles. [Cobertura antes y después](salidas/cobertura_antes_despues.csv) · [Pares por año y moneda](salidas/cobertura_por_cohorte.csv)

## Cómo se verificó

- Se leyó `Monto1` de los 21 reportes de flujo por ejercicio, con coincidencia de empresa, ejercicio y moneda. Se recuperaron 54 FCO con `3D08ST`, 22 con `3B0401` y 13 con `3S0401`. Los 35 CAPEX se obtuvieron de las cuentas de compra de inmuebles, muebles y equipos `3B0503` y `3S0505`. [Trazabilidad por partida](salidas/trazabilidad_recuperaciones.csv)
- Se comprobó el cálculo del FCL como FCO + CAPEX con el signo informado cuando ambos componentes están disponibles y CAPEX es menor o igual a cero.
- Las 4.221 claves se conservaron, hay cero duplicados empresa-año y cero importes preexistentes de FCO, CAPEX y FCL modificados. Se verificó el SHA-256 histórico del panel antes y después de la reconstrucción. [Panel derivado](salidas/panel_recuperado.csv)

## Pendientes

Quedaron **234 filas sin FCL**. En 212 falta algún componente y en 22 el CAPEX positivo requiere revisión. Las cuentas ausentes se conservaron vacías y los ceros reportados se conservaron como valores. Las cifras históricas de CD0009 (2015–2016) y J40989 (2025) mantienen el tratamiento documentado en el Avance 04. La extracción usa los XML archivados en diciembre de 2026. La fecha efectiva de publicación y la versión disponible en cada momento siguen pendientes de acreditar. [Verificación del Avance 04](../avance_04_panel_completo/INFORME_CONFIRMATORIO.md)

## Reproducción

Abre el [notebook de calidad del dataset](estudio_mejora_dataset_smv.ipynb). El reporte y las tablas están guardados dentro del archivo. Al ejecutar las celdas se vuelven a calcular los controles con los XML locales. La última celda permite exportar el panel con controles por fila, la cobertura, los casos pendientes y su trazabilidad.
