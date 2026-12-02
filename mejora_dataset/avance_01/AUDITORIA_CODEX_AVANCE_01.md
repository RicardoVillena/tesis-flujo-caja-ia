# Auditoría independiente del Avance 01 del dataset SMV

**Universidad Nacional de Ingeniería · Maestría en Inteligencia Artificial · 2 de diciembre de 2026**

## Dictamen y alcance

El Avance 01 aporta evidencia reproducible de selección y trazabilidad. Una regla inferida reproduce las 4.221 filas del panel base a partir de 5.997 filas de los XML archivados. Las 23 columnas originales se preservan íntegras y se incorporan 21 anotaciones de calidad. La auditoría acredita la consistencia del procedimiento con los archivos locales. El origen contable del FCO y CAPEX, la disponibilidad temporal y la escala monetaria aún requieren documentación de la SMV. La variable de estudio sigue siendo el FCL preliminar del ejercicio siguiente, definido a partir de FCO y CAPEX reportado, con la validación como FCFF pendiente.

La revisión comenzó en el repositorio `RicardoVillena/tesis-flujo-caja-ia`, en la rama local `feature/mejora-dataset-smv-avance-01`, con árbol limpio y HEAD `feb6ccc`. Se inspeccionaron las referencias de planificación, consolidación y `plan-de-mejoras` sin cambiar de rama. Los tres archivos de [planificación](../../docs/mejora_dataset/PLAN_TRABAJO.md), [indicadores](../../docs/mejora_dataset/INDICADORES_MEJORA.md) y [seguimiento](../../docs/mejora_dataset/MATRIZ_SEGUIMIENTO.csv), las auditorías requeridas y todos los archivos del Avance 01 estaban disponibles. La rama de planificación seguía mostrando puertas pendientes. Este dictamen acredita resultados del Avance 01 sin registrar decisiones de aprobación.

### Procedimiento de verificación

Se contrastaron las salidas de `feb6ccc` con una segunda lectura de los XML mediante un analizador DOM. Se deduplicaron archivos por SHA-256, se cotejaron las claves textuales y los 16 campos compartidos, se recalcularon los indicadores de fila con precisión decimal y se comprobaron las coincidencias exactas de incidentes por RPJ, año, tipo y variable. Se compararon las 97.083 celdas originales del derivado en el mismo orden que el panel. Para la exposición se reconstruyó el universo a partir de las predicciones archivadas, comparando los conjuntos por procedimiento y su correspondencia con el panel. Se usaron los años ya archivados y se prescindió de recalcular métricas predictivas.

Las 4.221 filas corresponden tanto al panel base de 23 columnas como al panel integrado de 68, que registra 2.869 observaciones de entrenamiento, 691 de prueba histórica y 661 sin etiqueta elegible. Se verificaron 336 RPJ en el periodo 2005–2025. Fuentes de la conciliación y universos [XML SMV](../../data/raw/smv), [panel base](../../data/processed/panel_fcl_preliminar.csv), [panel integrado](../../data/processed/panel_financiero_macro_bursatil.csv), [procedimiento SMV](../../reports/procedimiento_smv.md) y [trazabilidad previa](../../reports/trazabilidad_smv.json).

## Afirmaciones de Claude verificadas

| Afirmación | Resultado de la auditoría | Dictamen | Evidencia |
|---|---|---|---|
| 5.997 registros SMV | 22 XML, uno idéntico al de 2025. Los 21 archivos de contenido distinto contienen 5.997 filas. `SG0005` en 2017 aparece en dos grafías que solo difieren por espacios finales. Ambas se excluyen. La cifra de claves sería 5.996 si se recortaran espacios. | Verificada como recuento de filas y de claves textuales literales | [Selección](salidas/verificacion_seleccion.json) |
| 4.221 registros del panel | 4.221 claves RPJ/ejercicio, todas emisoras y con correspondencia exacta. La regla excluye 1.776 filas de otras categorías. | Verificada para el panel local | [Selección](salidas/verificacion_seleccion.json) · [diferencias](salidas/diferencias_seleccion.csv) |
| 67.536 celdas compartidas coincidentes | Las 4.221 filas tienen coincidencia en los 16 campos compartidos. | Verificada | [Selección](salidas/verificacion_seleccion.json) |
| 12 reglas de detección | 12 tipos de observación, de los cuales 11 se activan en el panel. La regla de prefijos distintos en la misma fila registra cero. | Verificada | [Script](verificar_dataset_smv.py) · [resumen](salidas/resumen_incidencias.csv) |
| 23 columnas originales | Encabezados, orden y celdas originales idénticos. | Verificada | [Panel base](../../data/processed/panel_fcl_preliminar.csv) · [derivado](salidas/panel_smv_anotaciones_calidad.csv) |
| 21 columnas de diagnóstico | El derivado contiene 21 campos adicionales `q_*`, todos en el diccionario. | Verificada | [Diccionario](salidas/diccionario_anotaciones.csv) |
| 44 columnas en el derivado | 23 + 21 columnas en las 4.221 filas. | Verificada | [Derivado](salidas/panel_smv_anotaciones_calidad.csv) |
| 2.385 observaciones | 2.385 eventos distintos por RPJ, ejercicio, tipo y variable. Una misma fila puede generar varias observaciones. | Verificada | [Matriz](salidas/matriz_incidencias.csv) |
| 1.920 filas con alguna observación | Unión de claves empresa-año de la matriz. | Verificada | [Matriz](salidas/matriz_incidencias.csv) |
| 915 filas al excluir la bandera interanual | 915 filas tienen al menos otra señal. De las 1.271 filas con bandera original, 1.005 solo llevan esa bandera y 266 coinciden con otras observaciones. | Verificada | [Matriz](salidas/matriz_incidencias.csv) |
| 96 filas no financieras con formatos financieros | 96 filas de 10 RPJ en DIVERSOS con prefijos distintos de `3D` bajo el filtro sectorial experimental. El significado contable oficial de los prefijos sigue por acreditar. | Parcialmente verificada. Recuento exacto e interpretación contable pendiente. | [Resumen](salidas/resumen_incidencias.csv) |
| 8 empresas con cambios de formato | 8 RPJ, 8 filas empresa-año y 16 transiciones por partida, 8 FCO y 8 CAPEX. Se compara el último código disponible, aun con huecos. | Verificada para cambios de prefijo | [Matriz](salidas/matriz_incidencias.csv) |
| 583 CAPEX iguales a cero | 583 filas en el panel, 555 bajo el filtro sectorial no financiero. | Verificada | [Resumen](salidas/resumen_incidencias.csv) |
| 247 CAPEX faltantes | 247 celdas vacías, 41 bajo el filtro sectorial no financiero. | Verificada | [Resumen](salidas/resumen_incidencias.csv) |
| 29 saltos de 100 veces o más | 29 eventos por variable en 24 filas, de 18 RPJ. En el alcance del Sprint 08 coinciden los 23 eventos, uno a uno. | Verificada | [Matriz](salidas/matriz_incidencias.csv) · [Sprint 08](../../reports/sprint_08/saltos_escala_train.csv) |
| 22 pruebas | 22 ejecutadas y aprobadas en `feb6ccc`. La revisión local añade 11 y aprueba las 33. | Verificada | [Pruebas](tests/test_verificar_dataset_smv.py) |
| 0 errores financieros confirmados | Las 2.385 señales están pendientes de comprobación. La auditoría de unidades anterior tampoco acredita errores documentados. La cantidad real de errores financieros sigue indeterminada. | Verificada como estado documentado | [Matriz](salidas/matriz_incidencias.csv) · [auditoría de unidades](../../reports/sprint_09/experimento_final/auditoria_unidades.md) |
| 0 valores financieros corregidos | Se compararon las 97.083 celdas de origen y los hashes del panel y de los XML. | Verificada | [Pruebas](tests/test_verificar_dataset_smv.py) · [manifiesto](salidas/manifiesto.json) |
| 406 de 666 pares expuestos | 38 procedimientos comparten las mismas 666 claves de empresa, moneda y año objetivo. Un total de 406 tienen una observación en t, en t+1 o en ambos. | Verificada | [Predicciones archivadas](../../reports/sprint_09/experimento_final/predicciones.csv) · [exposición](salidas/exposicion_evaluacion_externa.csv) |

## Revisión técnica y comparación de indicadores

- **Selección (K01, K07 y K09).** Antes, 4.221 claves y campos compartidos ya estaban conciliados y se conocían las 1.776 filas adicionales de la fuente. El avance automatiza las 5.997 decisiones de inclusión o exclusión mediante la regla inferida. La revisión añadió controles de claves duplicadas, esquema de 16 campos y conservación de RPJ como texto. Se observó una variante por espacios entre excluidos. Se conserva la grafía literal para confrontar ambas fuentes. [Conciliación previa](../../reports/trazabilidad_smv.json) · [verificación](salidas/verificacion_seleccion.json)
- **Faltantes y formatos (K04, K06 y K08).** Los conteos previos de 90 FCO faltantes, 247 CAPEX faltantes, 22 CAPEX positivos y 1.271 banderas de revisión se mantienen. El aporte consiste en localizarlos, distinguir los 583 CAPEX iguales a cero y registrar 96 filas de código no `3D` y las 16 transiciones por partida. Comparar dos códigos poblados permite constatar igualdad de prefijo. Acreditar la partida, el signo y la comparabilidad exige documentación oficial. [Indicadores](salidas/indicadores_antes_despues.csv) · [matriz](salidas/matriz_incidencias.csv)
- **Escala (K03 y K06).** Se reprodujo el alcance de H07 con ejercicios hasta 2020 y con alguna fila de entrenamiento del mismo segmento temporal entre t y t+3. Coinciden las 23 claves moneda/RPJ/ejercicio/variable. Los 29 eventos del panel completo incluyen 6 fuera de ese universo. El criterio de ratio absoluto FCO/activo mayor que 1 identifica 5 filas en el mismo entrenamiento no financiero elegible de la auditoría anterior y 15 en el panel completo. La cobertura ampliada es un resultado de detección. Se corrigió la atribución de reversión por variable y la aritmética de umbrales decimales. En el panel completo se verificaron 4 reversiones por variable en 3 filas. [Sprint 08](../../reports/sprint_08/resumen_auditoria.md) · [evidencia de unidades](../../reports/sprint_09/experimento_final/auditoria_unidades.md)
- **Temporalidad (K05).** La bandera de revisión interanual procede del panel y su algoritmo sigue sin trazabilidad. La etiqueta de reversión y su detalle usan t+1 explícitamente para diagnóstico retrospectivo. No se incorporaron campos al panel integrado ni a modelos. La auditoría anterior registra 0 de 26 atributos verificados, 14 con disponibilidad sin verificar y 12 con posible fuga. El piloto deberá fijar la fecha de pronóstico y contrastar fecha de presentación y versión documental. [Auditoría temporal](../../reports/sprint_08/auditoria_temporal.csv)
- **Integridad y desempeño (K10–K12).** Los 97.083 valores originales se mantuvieron; no corresponde calcular una tasa de corrección sobre modificaciones inexistentes. El avance registra exposición a banderas en años que ya se examinaron. Quedan sin evaluar el efecto sobre errores predictivos y la confirmación independiente. [Manifiesto](salidas/manifiesto.json) · [resultados históricos](../../reports/sprint_09/experimento_final/resumen_tecnico.md)

### Exposición histórica desagregada

Numeradores de la unión de pares expuestos en t o t+1 sobre pares evaluados. Cualquier par con varias señales se cuenta una sola vez en el total.

| Año objetivo | Dólares | Soles | Ambas monedas |
|---|---:|---:|---:|
| 2017 | 11/21 | 85/120 | 96/141 |
| 2018 | 16/25 | 74/113 | 90/138 |
| 2019 | 12/26 | 59/106 | 71/132 |
| 2020 | 9/24 | 61/106 | 70/130 |
| 2021 | 10/23 | 69/102 | 79/125 |
| **Total** | **58/119** | **348/547** | **406/666 (61,0 %)** |

En total hay 297 pares marcados en t, 292 en t+1 y 183 en ambos extremos. Por tipo, la revisión interanual afecta a 43 pares en dólares y 261 en soles; CAPEX cero a 16 y 137; prefijo distinto de 3D a 0 y 21; salto de escala a 4 y 11; ratio FCO/activo a 3 y 0; FCO cero a 0 y 5; CAPEX positivo a 0 y 1. Los otros cinco tipos tienen cero pares expuestos. La tabla completa abarca 234 combinaciones de tipo, moneda y año o total. [CSV de exposición](salidas/exposicion_evaluacion_externa.csv)

## Controles y evidencia para la sustentación

En `feb6ccc`, `--check` y las 22 pruebas aprobaron. En la revisión local aprobaron `--check` y 33 de 33 pruebas. Las pruebas de **integridad** comprueban hashes, preservación del panel y regeneración byte a byte. Las de **conciliación** contrastan claves, campos, incidencias, alcance H07 y exposición por moneda y año. Las **unitarias** aíslan reglas contables operativas y de escala, límites, ceros y rechazos de entradas inválidas. Las pruebas negativas incluyen cambio de categoría o valor, clave faltante o duplicada, esquema incompleto, RPJ numérico, fila CSV irregular, XML ambiguo, importe no finito, desfase o moneda incorrectos y regeneración con conciliación fallida. El control contable directo de los importes y la disponibilidad al pronosticar requieren evidencias externas.

El SHA-256 del panel coincide con el registrado antes de `feb6ccc` en la trazabilidad previa. Se cotejaron también los hashes de los 22 XML.

```text
5e27fa02d209b571c4e4e5da26137d6f12a3d7b8c2c1125f6de2d982a6ac8008
```

Para la sustentación, se puede ejecutar la verificación desde la raíz y mostrar en conjunto la selección, la matriz y un corte de exposición por año. [Guía de reproducción](README.md) · [registro de cambios](CAMBIOS_PROPUESTOS_CODEX.md)

## Próxima etapa propuesta

Se propone un piloto acotado de `obtener_FlujoEfectivo` y contraste con estados publicados por la SMV. Antes de consultar la fuente se fijaría una muestra por RPJ, ejercicio y moneda que incluya controles sin banderas y casos con CAPEX cero, faltante o positivo, cambio de familia y salto de escala. Para cada partida se registrarían fuente, tipo de estado, unidad, código, signo, fecha de presentación y versión, junto con los importes de t y el comparativo publicado en t+1 cuando exista. El resultado sería una matriz de concordancias y diferencias justificadas, con los casos sin evidencia consignados. El piloto permitiría decidir qué parte del linaje de FCO y CAPEX se puede reconstruir y si los importes eran utilizables a la fecha operativa del pronóstico. [Procedimiento SMV](../../reports/procedimiento_smv.md) · [Plan de trabajo](../../docs/mejora_dataset/PLAN_TRABAJO.md)
