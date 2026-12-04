# Primera mejora del dataset SMV: verificación de la selección de registros y anotaciones de calidad por registro

> **Resultados actualizados:** el [Avance 05](../avance_05_resultados/INFORME_AVANCE_05.md) mide la reducción de faltantes y verifica la trazabilidad e integridad del panel reconstruido.

**Proyecto:** Predicción del flujo de caja libre preliminar (FCL) con inteligencia artificial — panel SMV 2005–2025
**Avance:** 01, revisión local v1.1 · **Fecha:** 2 de diciembre de 2026 · **Rama:** `feature/mejora-dataset-smv-avance-01`
**Naturaleza del resultado:** dataset con anotaciones de calidad. No es un dataset contablemente corregido.

## 1. Objetivo

Este avance busca convertir en evidencia ejecutable dos hallazgos de la auditoría de la arquitectura de mejora:

1. Que la selección de 4.221 registros del panel a partir de 5.997 registros fuente puede reproducirse con una regla explícita.
2. Que el panel contiene situaciones de calidad no cuantificadas por registro: formatos contables heterogéneos, CAPEX igual a cero, cambios de formato, revisiones interanuales y señales de escala.

La finalidad es mejorar la **trazabilidad** y la **capacidad de detección** del dataset sin alterar ningún importe financiero.

## 2. Problema abordado

La documentación previa dejaba abiertos tres vacíos:

- **Selección no explicada.** La conciliación previa ya había establecido la coincidencia de las 4.221 claves y sus campos compartidos. Faltaba un procedimiento registrado para explicar la inclusión y exclusión frente a los 5.997 registros fuente. [Procedimiento SMV](../../reports/procedimiento_smv.md)
- **Incidencias conocidas solo en agregado.** `reports/revision_entrega_semana5.md` (L66-82) enumeraba los códigos contables utilizados, la duda sobre si una cuenta ausente equivale a cero, la existencia de 1.271 banderas de revisión y los recuentos de faltantes. El avance reúne estas señales en una matriz por registro y conserva el vínculo con casos de auditorías anteriores.
- **Escala revisada solo en entrenamiento.** Las revisiones de escala previas (Sprint 08 y auditoría de unidades del Sprint 09) se limitaron a la partición de entrenamiento o a la población elegible.

## 3. Metodología

El procedimiento sigue cuatro principios:

1. **Inmutabilidad de los originales.** Todas las entradas se leen sin modificarse. Su integridad se comprueba con SHA-256 antes y después de la ejecución, y se contrasta con la referencia independiente registrada el 16-10-2026 en `reports/trazabilidad_smv.json`.
2. **Separación entre observación y error.** Cada situación detectada se registra con el estado `OBSERVACION_NO_VERIFICADA`. La confirmación de un error requiere los estados financieros originales, que no forman parte de este avance.
3. **Reglas explícitas y heredadas.** Los umbrales no se ajustaron a los datos. Se reutilizaron los criterios ya empleados en auditorías previas: salto ≥ 100× de la regla H07 del Sprint 08, |FCO/Activo| > 1 de la auditoría de unidades, y población no financiera del experimento final.
4. **Reproducibilidad estricta.** El script utiliza únicamente la biblioteca estándar de Python, no registra marcas de tiempo y dispone de un modo `--check` que regenera las salidas y las compara byte a byte con las versionadas.

## 4. Procedimientos implementados

| Procedimiento | Implementación | Salida |
|---|---|---|
| Reproducción de la selección | Extracción de los 22 XML con descarte de la copia idéntica de 2025 por SHA-256. Aplicación de `TipoEmpresa == "EMPRESAS EMISORAS"`. Contraste por clave RPJ/Ejercicio y de todos los campos compartidos con el panel. | `salidas/verificacion_seleccion.json`, `salidas/diferencias_seleccion.csv` |
| Controles de calidad por registro | 12 reglas de detección agrupadas en seis categorías: dato ausente, valor ambiguo, signo atípico, comparabilidad, temporalidad y escala sospechosa. | `salidas/matriz_incidencias.csv`, `salidas/resumen_incidencias.csv` |
| Versión derivada de auditoría | Copia literal de las 23 columnas originales más 21 columnas de diagnóstico `q_*`. | `salidas/panel_smv_anotaciones_calidad.csv`, `salidas/diccionario_anotaciones.csv` |
| Exposición de resultados previos | Cruce de las incidencias con los 666 pares empresa-año de la evaluación externa 2017–2021 del experimento final, en t (atributos) y t+1 (objetivo). | `salidas/exposicion_evaluacion_externa.csv` |
| Medición del avance | Tabla de indicadores antes/después generada por el mismo script. | `salidas/indicadores_antes_despues.csv` |
| Pruebas automatizadas | 33 pruebas. Entre ellas, pruebas negativas que alteran copias en memoria para demostrar que el verificador detecta discrepancias. | `tests/test_verificar_dataset_smv.py` |

## 5. Resultados

### 5.1 Selección de registros

| Medida | Valor |
|---|---:|
| Archivos XML (uno duplicado por SHA-256) | 22 |
| Registros fuente sin duplicar archivos | 5.997 |
| Registros seleccionados por la regla | 4.221 |
| Filas del panel | 4.221 |
| Emisoras ausentes del panel / no emisoras presentes en el panel | 0 / 0 |
| Celdas compartidas comparadas / distintas | 67.536 / 0 |
| Registros excluidos (17 categorías de `TipoEmpresa`, 170 RPJ) | 1.776 |
| RPJ excluidos que aparecen en el panel en cualquier año | 0 |

La regla reproduce la selección de forma exacta con las claves textuales originales. Los XML incluyen dos grafías de `SG0005` en 2017 que solo difieren por espacios finales. Ambas filas se excluyen por tipo de empresa. El universo de 5.997 corresponde a filas tras deduplicar archivos. Si se recortaran los RPJ, se obtendrían 5.996 claves. Entre las categorías excluidas destacan las sociedades agentes de bolsa (463), las administradoras de fondos mutuos (284) y las de fondos de inversión (278). No obstante, la coincidencia **no acredita** que esa haya sido la regla aplicada históricamente: no se conserva el script de consolidación. Por esa razón, la regla se registra como **inferida**.

### 5.2 Incidencias detectadas

Se registraron **2.385 observaciones** en **1.920 de las 4.221 filas**. De ellas, 1.005 filas tienen como única observación la bandera original `revision_interanual`, y **915 filas** presentan al menos otra observación.

| Categoría | Tipo | Observaciones | En sectores no financieros | RPJ |
|---|---|---:|---:|---:|
| Dato ausente | FCO faltante | 90 | 59 | 74 |
| Dato ausente | CAPEX faltante | 247 | 41 | 55 |
| Valor ambiguo | CAPEX = 0 | 583 | 555 | 138 |
| Valor ambiguo | FCO = 0 | 16 | 16 | 6 |
| Signo atípico | CAPEX positivo | 22 | 8 | 16 |
| Comparabilidad | Formato distinto de 3D en sector no financiero | 96 | 96 | 10 |
| Comparabilidad | Cambio de formato de FCO / de CAPEX | 8 / 8 | 4 / 4 | 8 |
| Temporalidad | Revisión interanual marcada | 1.271 | 960 | 289 |
| Escala sospechosa | Salto ≥ 100× frente a t−1 | 29 | 28 | 18 |
| Escala sospechosa | \|FCO / Activo\| > 1 | 15 | 15 | 10 |

Entre las filas con ambos códigos presentes, los dos prefijos coinciden. La comparación utiliza el último código disponible de la misma empresa y admite huecos entre ejercicios. Los prefijos se usan como familias operativas de códigos, con su interpretación oficial pendiente.

Tres resultados merecen atención:

- **Formatos contables heterogéneos en la población no financiera.** Diez emisoras clasificadas en DIVERSOS presentan FCO y CAPEX en formato `3F` (o `3E` en un caso), el mismo que usan bancos y financieras: Credicorp, Intercorp Perú, Intercorp Financial Services, Edyficar, Solución EAH, Hipotecaria Sura, Crédito Leasing, Leasing Perú, Factoring Total y Latina Holding. Ocho RPJ cambian de formato en el tiempo: cuatro AFP pasan de `3D` a `3A` en 2010, y Credicorp e Intercorp Financial Services pasan de `3F` a `3D` en 2025, Edyficar pasa de `3F` a `3D` en 2016 y Latina Holding de `3E` a `3D` en 2007. Se observan 16 transiciones por partida en 8 filas empresa-año y 8 RPJ.
- **CAPEX igual a cero.** Es 2,4 veces más frecuente que el CAPEX faltante (583 frente a 247). Si un cero representara una cuenta no reportada, el FCL preliminar de esas filas sería igual al FCO.
- **Saltos de escala.** Al aplicar el mismo alcance del Sprint 08 se reproducen sus 23 cambios, con coincidencia exacta de las claves y variables. En el panel completo se identifican 29 saltos en 24 filas. Cuatro saltos presentan una reversión en la misma variable al año siguiente, en tres filas. Esta señal es retrospectiva.

### 5.3 Exposición de la evaluación externa ya publicada

De los 666 pares evaluados (119 en dólares y 547 en soles, años objetivo 2017–2021), **406 tienen alguna observación** en el año de los atributos o en el del objetivo.

| Tipo | Dólares (119) | Soles (547) |
|---|---:|---:|
| Revisión interanual (t o t+1) | 43 | 261 |
| CAPEX = 0 (t o t+1) | 16 | 137 |
| Formato distinto de 3D | 0 | 21 |
| Salto de escala ≥ 100× | 4 | 11 |
| \|FCO / Activo\| > 1 | 3 | 0 |

En dólares se observaron 58 de 119 pares y en soles 348 de 547. Hubo 297 pares con observación en t, 292 en t+1 y 183 en ambos. La desagregación por año objetivo, moneda y tipo se conserva en [el CSV de exposición](salidas/exposicion_evaluacion_externa.csv). El recuento mide exposición retrospectiva. El efecto sobre las métricas queda sin evaluar.

## 6. Indicadores antes y después

**a) Trazabilidad y detección de incidencias**

| Código | Indicador | Situación original | Después | Variación | Evidencia |
|---|---|---|---|---|---|
| A1 | Registros fuente con inclusión/exclusión reproducida por código | Conciliación de 4.221 claves ya documentada | 5.997 de 5.997 | Regla inferida automatizada | `verificacion_seleccion.json` |
| A2 | Diferencias regla–panel (claves y campos) | No medido como selección | 0 en 67.536 celdas | Medición nueva | `diferencias_seleccion.csv` |
| A3 | Pruebas específicas del Avance 01 | 0 | 33 | +33 | `tests/` |
| A4 | Filas con formato contable anotado (FCO / CAPEX) | Códigos sin cuantificar | 4.131 / 3.974 de 4.221 | +4.131 / +3.974 | `panel_smv_anotaciones_calidad.csv` |
| B1 | Filas no financieras con formato distinto de 3D | No cuantificado | 96 (10 RPJ) | Detección nueva | `matriz_incidencias.csv` |
| B2 | Cambios de formato dentro de una RPJ | No cuantificado | 16 transiciones por partida (8 RPJ) | Detección nueva | ídem |
| B3 | CAPEX = 0 localizado | Pregunta abierta | 583 (555 no financieras) | Detección nueva | ídem |
| B4 | Faltantes FCO / CAPEX por registro | 90 / 247 en agregado | 90 / 247 con identificador | Localización | ídem |
| B5 | CAPEX positivo | 22 | 22 | Localización | ídem |
| B6 | Revisiones interanuales | 1.271 (columna) | 1.271 en la matriz | Integración | ídem |
| B7 | Saltos de escala ≥ 100× | 23 (alcance del Sprint 08) | 23 en el mismo alcance y 29 en todo el panel | Mismo alcance 23/23, seis adicionales fuera de este | ídem |
| B8 | \|FCO/Activo\| > 1 | 5 (entrenamiento no financiero elegible) | 5 en el mismo alcance y 15 en todo el panel | Universo ampliado | ídem |
| B9 | Filas con al menos una observación | No calculado | 1.920 de 4.221 | Medición nueva | `panel_smv_anotaciones_calidad.csv` |
| B10 | Pares de la evaluación externa con observación | No calculado | 406 de 666 | Medición nueva | `exposicion_evaluacion_externa.csv` |

**b) Correcciones de datos y desempeño predictivo**

| Código | Indicador | Situación original | Después | Variación |
|---|---|---|---|---|
| C1 | Errores contables confirmados documentalmente | 0 | 0 | 0 |
| C2 | Importes financieros corregidos o modificados | 0 | 0 | 0 |
| D1 | RMSE / MAE del pronóstico | RMSE anual medio E1 de 188.714,03 en USD y 233.620,76 en PEN | No evaluado | No aplica |

El avance es de **trazabilidad y detección**. No se corrigió ningún dato ni se entrenó ningún modelo, por lo que no se atribuye al avance ninguna mejora del error predictivo. La versión completa de la tabla, con las limitaciones de cada indicador, está en `salidas/indicadores_antes_despues.csv`.

## 7. Controles ejecutados

| Control | Resultado |
|---|---|
| SHA-256 del panel igual a la referencia previa de `reports/trazabilidad_smv.json` | Cumple |
| SHA-256 de los 22 XML igual al inventario previo | Cumple |
| Entradas sin cambios entre el inicio y el fin de la ejecución | Cumple |
| Las 23 columnas originales del derivado son idénticas celda a celda al panel (4.221 filas, mismo orden) | Cumple (prueba) |
| El derivado solo agrega columnas `q_*` documentadas en el diccionario | Cumple (prueba) |
| Ninguna observación figura como error confirmado | Cumple (prueba) |
| Regeneración idéntica byte a byte (`--check`) | Cumple |
| Pruebas negativas: el verificador detecta una no emisora incluida, una emisora excluida, un campo alterado y una clave faltante | Cumple |
| `git status` sin cambios en `data/`, `reports/`, `notebooks/`, `src/`, `scripts/` y `tests/` | Cumple |

## 8. Limitaciones

- **La regla de selección es inferida.** Explica el 100 % de los registros, pero su origen histórico sigue sin documentarse.
- **Linaje de FCO y CAPEX.** Los XML de `obtener_InfoFinanciera` no contienen FCO ni CAPEX. Su procedencia desde `obtener_FlujoEfectivo` continúa sin acreditarse, y este avance no la aborda.
- **Significado de los prefijos 3D/3F/3E/3A.** Se usan como etiquetas de familia de formato. Su correspondencia con plantillas oficiales por tipo de entidad no está acreditada en el repositorio.
- **Ceros, signos y escala.** No es posible distinguir una inversión nula de una cuenta no reportada, ni un cambio de unidades de un evento económico, sin los estados financieros originales.
- **Bandera `revision_interanual`.** Se desconoce el algoritmo que la generó y el valor originalmente publicado para t.
- **Umbrales heredados.** Los umbrales de 100× y \|FCO/Activo\| > 1 provienen de auditorías previas. Son criterios de cribado, no de error.
- **Exposición frente a efecto.** La exposición de la evaluación externa no mide el efecto de las incidencias sobre las métricas. Para medirlo se requeriría un experimento autorizado y con protocolo congelado.

## 9. Siguientes actividades

1. **Decisiones metodológicas previas (puerta G0).** Fijar la fecha operativa de pronóstico y el criterio para las 96 filas con formato distinto de 3D en sectores no financieros, antes de observar cualquier métrica.
2. **Piloto acotado de `obtener_FlujoEfectivo`.** Sin extracción masiva, sobre una muestra fija que incluya: las emisoras con CAPEX = 0 de la evaluación externa, las 10 emisoras con formato financiero, las 8 RPJ con cambio de formato y las 24 filas con saltos de escala. Su objetivo es obtener y cotejar estados de t y, cuando exista, el comparativo de t publicado en t+1, con código, unidad, signo, fecha de presentación y versión por partida. Conviene incluir controles sin banderas y fijar el tamaño antes de consultar la fuente.
3. **Conciliación documental de escala del balance** para las filas con saltos y reversión (por ejemplo CD0009 2016), contra los estados financieros publicados.
4. **Evaluación de sensibilidad.** Solo tras una autorización separada, y sobre años ya examinados (por tanto, exploratoria), para estimar si las observaciones afectan la comparación frente a la persistencia.

## 10. Reproducción ante terceros

Desde la raíz del repositorio, con Python 3.10 o superior:

```bash
python mejora_dataset/avance_01/verificar_dataset_smv.py --check
python -m unittest discover -s mejora_dataset/avance_01/tests -v
sha256sum data/processed/panel_fcl_preliminar.csv
```

El resultado esperado es `CHECK OK`, 33 pruebas superadas y el hash `5e27fa02d209b571c4e4e5da26137d6f12a3d7b8c2c1125f6de2d982a6ac8008`, idéntico al registrado antes de este avance.
