# Avance 03: unidad, escala y fecha de presentación de los estados SMV

**Fecha:** 2 de diciembre de 2026 · **Rama:** `feature/mejora-dataset-smv-avance-01`
**Protocolo preregistrado:** [PROTOCOLO_ESCALA.md](PROTOCOLO_ESCALA.md) (commit `e839fe1`, anterior a la descarga de balances).
**Naturaleza:** verificación documental. No se corrigió ningún importe y no se entrenó ningún modelo.

## 1. Objetivo

Este avance responde a los pendientes que señaló el [dictamen de Codex](../avance_01/AUDITORIA_CODEX_AVANCE_01.md) y que dejó abiertos el [piloto de flujos](../avance_02_piloto_flujo/INFORME_PILOTO.md): la unidad monetaria, la fecha de presentación y la versión de los estados financieros. A ellos se suma la duda de [auditoria_unidades.md](../../reports/sprint_09/experimento_final/auditoria_unidades.md) L9 sobre la compatibilidad de escala entre el activo y el flujo de una misma fila.

## 2. Lo que la fuente oficial documenta

El diccionario de datos de la ficha oficial `FluEfe.aspx` se registró en `diccionario_oficial_smv.csv`, con su URL, la fecha de consulta y el SHA-256 de la página. Aporta tres elementos:

| Elemento | Definición oficial | Consecuencia |
|---|---|---|
| `Monto 1` / `Monto 2` | «Importe del Periodo Actual» / «Importe del Periodo Comparado» | Confirma oficialmente la interpretación empírica del piloto |
| 2.º carácter de `Cuenta` | D: empresas en general; F/B: bancos y financieras; E/S: seguros; A: AFP; V/C: CAVALI | **Acredita el significado de los prefijos**, que el Avance 01 consideraba sin acreditar |
| Campos de salida (15) | Ninguno de unidad o escala; ninguno de fecha de presentación | La **unidad absoluta** y la **fecha de presentación** no se pueden obtener del portal de datos abiertos |

La operación `obtener_EFData`, la única del WSDL con otra firma, devolvió `total=0`.

## 3. Metodología

- Se hicieron 5 consultas a `obtener_BalanceGeneral` para los mismos ejercicios del piloto (2009, 2010, 2015, 2016 y 2017), con `Periodo=A` y `Tipo=I`. Los archivos se guardan con gzip sin pérdida y con el SHA-256 de los bytes originales.
- Se reutilizaron la muestra congelada del Avance 02 (1.073 filas) y sus reportes de flujo.
- Las cuentas del balance se seleccionaron con reglas fijadas antes de ver importes: descripción oficial normalizada y prefijo `1D`. Las reglas identificaron exactamente una cuenta en todos los casos: `1D0109` (efectivo) y `1D020T` (activo total).
- Las comparaciones E1–E4 usan igualdad exacta en aritmética decimal. Solo se evaluó el formato D; 290 filas de otros formatos quedan como no evaluadas.

## 4. Resultados preregistrados

### 4.1 Escala relativa flujo–balance (E1, E2, E3)

| Comparación | Cumple | No cumple | No evaluable | No evaluado (formato) |
|---|---:|---:|---:|---:|
| E1: efectivo final = inicial + variación (flujo) | 610 | **0** | 173 | 290 |
| E2: efectivo final del flujo = efectivo del balance | **783** | **0** | 0 | 290 |
| E3: activo total del balance = `ActivoTotal` del panel | **783** | **0** | 0 | 290 |

En las 783 presentaciones de formato D, el efectivo del estado de flujos coincide exactamente con el del balance, y el activo total del balance coincide con `ActivoTotal` del panel. Según la regla fijada en el protocolo, **el cociente FCO/ActivoTotal de esas filas es escalarmente consistente**: ambos importes están en la misma unidad de presentación. La duda planteada en `auditoria_unidades.md` L9 queda resuelta para estos ejercicios.

E1 no es evaluable en 2009 porque la plantilla de ese año no contiene las cuentas `3D0402`/`3D0405`.

### 4.2 Reexpresiones del activo total entre presentaciones (E4)

| Estado | Filas |
|---|---:|
| Igual al comparativo del año siguiente | 321 |
| **Reexpresión de escala ×1.000** | **2** |
| Otra diferencia (reexpresión no escalar) | 117 |
| No evaluable | 33 |

Las dos reexpresiones de escala corresponden a **Transacciones Financieras S.A. (CD0009)**:

| Presentación | Activo total declarado | Mismo dato en la presentación siguiente |
|---|---:|---:|
| 2015 (reporte 2015) | 60.862 | 60.752.732 (reporte 2016) |
| 2016 (reporte 2016) | 67.619.923 | 67.620 (reporte 2017) |

El propio emisor presentó el reporte de 2016, tanto los importes corrientes como los comparativos, en una escala **1.000 veces** mayor que la de los reportes de 2015 y 2017. El estado de flujos muestra lo mismo (dato exploratorio, a partir de los reportes del Avance 02): el FCO de 2016 figura como −409.369 en el reporte de 2016 y como −409 en el comparativo del reporte de 2017.

**Clasificación.** El valor del panel copia fielmente el reporte de 2016. Lo que queda acreditado documentalmente es una **inconsistencia de escala entre presentaciones del mismo emisor**. Es la primera observación del proyecto que deja de ser una sospecha y pasa a tener evidencia documental de la propia empresa. No se corrigió.

**FOSSAL 2016.** El activo total de 1 se mantiene igual en el comparativo de 2017. No hay evidencia de error de escala, y el caso sigue clasificado como activo casi nulo.

Las 117 reexpresiones no escalares (27 % de las evaluables) muestran que el activo total también se revisa con frecuencia entre presentaciones, igual que el FCO y el CAPEX en el piloto.

### 4.3 Exposición de resultados ya publicados

Esta sección es descriptiva y se basa en predicciones archivadas; no se recalculó ninguna métrica. El par CD0009 con t = 2016 y objetivo 2017 forma parte de la evaluación externa en soles. La persistencia usó como predicción el FCL de 2016 en la escala ×1.000 (−409.369) frente a un valor real de −189.

| Procedimiento archivado | Predicción | Error |
|---|---:|---:|
| Persistencia | −409.369 | −409.180 |
| Corrección absoluta E1 | −412.066,93 | −411.877,93 |

El error de ese único par supera el RMSE anual medio de la persistencia en soles (236.116,91). Para cuantificar su efecto sobre las comparaciones haría falta una evaluación autorizada, con un protocolo que decida el tratamiento del caso antes de calcular métricas.

## 5. Indicadores antes y después

| Indicador | Antes | Después | Evidencia |
|---|---|---|---|
| Significado de los prefijos 3D/3F/3E/3A | No acreditado | Acreditado por el diccionario oficial | `diccionario_oficial_smv.csv` |
| Escala flujo–balance en una misma presentación | No acreditada | 783 de 783 presentaciones de formato D consistentes | `salidas/escala_por_fila.csv` |
| Procedencia de `ActivoTotal` desde el balance | Solo coincidencia con InfoFinanciera | 783 de 783 iguales al activo total del balance | ídem |
| Sospechas de escala con evidencia documental | 0 confirmadas | 1 caso acreditado por el emisor (CD0009 2015–2016); 1 descartado como escala (FOSSAL 2016) | `salidas/subgrupos_preregistrados.csv` |
| Unidad absoluta (soles o miles) | No acreditada | **Sigue sin acreditarse**: el diccionario oficial no tiene ese campo | `diccionario_oficial_smv.csv` |
| Fecha de presentación | No disponible | **Sigue sin estar disponible** en datos abiertos | ídem |
| Importes corregidos / RMSE | 0 / E1 publicado | 0 / no evaluado | — |

## 6. Limitaciones

- Solo se evaluó el formato D, que corresponde a la mayoría de la población no financiera. Los formatos F, E y A requieren reglas de cuentas propias.
- La consistencia de escala es relativa. Que flujo y balance estén en la misma unidad no indica si esa unidad son soles o miles de soles.
- El intervalo de 10^2,5 a 10^3,5 detecta cambios de escala ×1.000. Reexpresiones que combinan escala y revisión contable podrían clasificarse como «otra diferencia».
- La cobertura es de 5 de 21 ejercicios.
- La fecha de presentación sigue sin conocerse, de modo que la disponibilidad al pronosticar no está verificada.

## 7. Decisiones que corresponden al investigador

1. **CD0009 2016.** Hay que decidir si se mantiene, se marca o se reescala en una versión derivada, separada del panel original, antes de cualquier reevaluación. El caso afecta a una fila de entrenamiento (objetivo 2016) y a un par de la evaluación externa (t = 2016).
2. **Fuente para la unidad absoluta y la fecha de presentación.** La alternativa son los estados financieros y las constancias de presentación del portal institucional de la SMV, fuera del portal de datos abiertos. Su acceso, sus condiciones de uso y su volumen no se han verificado.
3. **Ampliar E1–E4 a los 21 ejercicios y a los formatos F, E y A.** Requeriría 16 consultas adicionales de balance, además de las 16 de flujos ya planteadas en el Avance 02.

## 8. Reproducción

```bash
python mejora_dataset/avance_03_escala/verificar_escala.py --check
python -m unittest discover -s mejora_dataset/avance_03_escala/tests -v
git log --oneline -- mejora_dataset/avance_03_escala   # el protocolo precede a la descarga
```
