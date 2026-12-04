# Indicadores de mejora del dataset SMV

**Matriz original:** versión 0.1, 2 de diciembre de 2026. [Plan de trabajo](PLAN_TRABAJO.md).


## Resultados medidos del Avance 05

| Indicador | Resultado |
|---|---|
| K02. Conciliación con fuente | FCL con ambas partidas corroboradas y fórmula consistente pasó de 3.897 a 3.986 de 4.221 filas. |
| K08. Completitud | 89 FCO y 35 CAPEX recuperados. Los pares elegibles en la población no financiera pasaron de 2.735 a 2.783 (+1,76 %). |
| K10. Trazabilidad del derivado | 124 partidas incorporadas con código y hash del XML, en 89 filas. En esas filas se calculó el FCL preliminar correspondiente. |
| K11. Integridad del panel original | SHA-256 histórico verificado antes y después de generar el derivado. |

[Informe de resultados](../../mejora_dataset/avance_05_resultados/INFORME_AVANCE_05.md) · [Cobertura antes y después](../../mejora_dataset/avance_05_resultados/salidas/cobertura_antes_despues.csv)

La matriz siguiente conserva las definiciones y metas propuestas en el plan original.

## Auditoría de disponibilidad temporal (Avance 06)

**K05.** Se fijó el 30 de abril de t+1 como fecha de corte operativa. Se auditaron las 4.221 filas y los 26 atributos del inventario histórico. La evidencia disponible acredita **0 de 26 atributos** y **0 de 3.986 FCL conciliados** al corte. El filtro temporal queda reproducible y la habilitación histórica depende de recuperar las versiones publicadas. [Informe de cierre técnico](../../mejora_dataset/avance_06_cierre_dataset/INFORME_CIERRE.md)

**Seguimiento (Avance 07).** Se recuperaron 21 años de inflación y seis de PBI real publicados al corte. En un piloto de tres emisoras, 17 atributos financieros tienen alguna coincidencia exacta al corte y seis FCL coinciden con el panel. La habilitación del panel completo sigue pendiente. [Informe de versiones históricas](../../mejora_dataset/avance_07_versiones_historicas/INFORME_VERSIONES.md)

**Seguimiento (Avance 08).** Con FCL e inflación publicados al corte, y FCL del año siguiente documentado, se obtuvieron **7 pares** sobre **2.822** orígenes no financieros con año siguiente y moneda consistente (0,25 %). La muestra queda disponible para verificar el procedimiento. [Informe de muestra histórica](../../mejora_dataset/avance_08_muestra_historica/INFORME_MUESTRA.md)

**Seguimiento (Avance 09).** Con el mismo corte y las mismas variables, la muestra se amplió de 7 a **15 pares** y de 2 a **4 emisoras**. La cobertura pasó de 0,25 % a **0,53 %** sobre los mismos 2.822 candidatos. [Informe de ampliación](../../mejora_dataset/avance_09_ampliacion/INFORME_AMPLIACION.md)

**Seguimiento (Avance 10).** El panel derivado integra 19 versiones fechadas de FCL. Conserva 4.221 filas y lleva la cobertura de FCL del 92,35 % al 94,46 % frente al original, con las recuperaciones del Avance 05. En los 666 casos de 2017–2021, la combinación 75/25 con el derivado redujo el RMSE un 4,58 % y el MAE un 2,47 % en USD. En PEN el RMSE aumentó un 0,84 % y el MAE bajó un 0,56 %. El resultado es exploratorio y conserva Sprint 09 como referencia vigente. [Informe de datos y predicción](../../mejora_dataset/avance_10_datos_prediccion/INFORME_AVANCE_10.md)

**Seguimiento (Avance 11).** La verificación histórica incorporó 11 estados auditados y elevó la muestra de 15 a **23 pares** y de 4 a **7 emisoras**. La cobertura pasó del 0,53 % al **0,82 %** sobre los mismos 2.822 candidatos. [Informe de verificación histórica](../../mejora_dataset/avance_11_verificacion_historica/INFORME_VERIFICACION.md)

**Seguimiento (Avance 12).** En 22 pares documentados de 2022–2025, la combinación 75/25 con el dataset documental redujo el RMSE un **4,45 % en USD** y un **18,03 % en PEN**, frente a la referencia E1 reajustada hasta 2021. El MAE bajó un **0,66 % en USD** y un **18,73 % en PEN**. Es una verificación retrospectiva con confirmación temporal independiente pendiente. [Informe de verificación predictiva](../../mejora_dataset/avance_12_verificacion_predictiva/INFORME_PREDICCION.md)

**Comparación ampliada (Avance 12).** Entre **388 casos** con entradas completas y FCL cotejado con los XML de la SMV, el RMSE bajó un **7,87 % en USD** y un **12,10 % en PEN** frente a E1. El MAE bajó un **6,19 % en USD** y un **8,56 % en PEN**. La muestra ampliada incluye los 22 casos con evidencia temporal y usa el FCL archivado como objetivo. [Resultados ampliados](../../mejora_dataset/avance_12_verificacion_predictiva/INFORME_PREDICCION.md#comparación-ampliada-en-388-casos-con-entradas-completas)

**Seguimiento (Avance 13).** El pronóstico de 2026 quedó congelado localmente para **7 emisoras**, con evidencia al corte del FCL y el activo total de 2025 en las siete. Los resultados anuales de 2026 siguen pendientes de incorporar. [Informe de pronóstico 2026](../../mejora_dataset/avance_13_pronostico_2026/INFORME_PRONOSTICO.md)

**Seguimiento (Avance 14).** Se cotejaron **175 valores por panel** para las siete emisoras del pronóstico 2026, correspondientes a 23 predictores E1 más el activo y el FCL de origen. Con la evidencia oficial, a precisión publicada y complementaria, coinciden **166** valores del panel documental y **135** del original. Se acreditaron **20 de 21** rezagos de flujo con documentos fechados y se corroboró el restante con una fuente complementaria. Los **12 valores mensuales** del tipo de cambio 2025 coinciden a los tres decimales del BCRP. El cotejo se circunscribe a las entradas de pronóstico de las siete emisoras. [Cotejo de insumos](../../mejora_dataset/avance_14_evidencia_al_corte/INFORME_EVIDENCIA.md)

## Reglas de medición

- Toda tasa se calcula como **100 × numerador / denominador**, identificando el universo, la unidad y la versión de fuente. Cuando el denominador sea cero o no esté acreditado, consignar «no calculable»; no inventar un 100 %.
- Diferenciar **cobertura de revisión**, **porcentaje verificado**, **porcentaje no resuelto** y **errores confirmados**. Un valor extremo nunca es un error por definición.
- Registrar evidencia por empresa, ejercicio, moneda y versión de la fuente cuando corresponda; informar tanto el total como los subgrupos relevantes.
- Mantener inalterados los archivos históricos y separar los indicadores de calidad de los de desempeño predictivo. Los resultados 2017–2021 y 2022–2025 ya fueron examinados; no son una nueva prueba independiente.
- Los valores de línea base se extraen de los informes citados, **no** de una nueva auditoría. Las metas se someterán a revisión antes de operar.

## Matriz operacional de indicadores

| Código | Indicador y definición | Fórmula / unidad | Línea base documentada | Meta propuesta y criterio de aceptación | Evidencia y fase |
|---|---|---|---|---|---|
| **K01** | **Conciliación del universo SMV**. Explicación documentada de la selección entre fuente y panel | 100 × registros del panel cuya inclusión/exclusión tiene regla y fuente verificables / total de registros del universo a conciliar; % y conteos de discrepancias | 5.997 registros únicos por archivo fuente y 4.221 filas de panel coincidentes en campos compartidos; **1.776 registros adicionales** cuya selección no está completamente documentada; cobertura de reglas pendiente | Identificar y justificar el 100 % de las decisiones de inclusión/exclusión **o mantener cada diferencia no resuelta explícita, sin declarar conciliación completa** | `reports/procedimiento_smv.md`, `reports/trazabilidad_smv.json`; F1/F2 |
| **K02** | **Linaje reproducible FCO/CAPEX**. Proporción de pares empresa-año-moneda con origen y transformaciones acreditados | 100 × pares FCO/CAPEX reconstruibles y conciliados desde fuente identificada / pares del panel con FCO o CAPEX; % por componente y moneda | **No acreditado**: faltan respuestas históricas de FlujoEfectivo y código original de consolidación; proporción no calculada | Proceso reproducible y conciliado para cobertura que se determine tras inventario; toda ausencia se documenta y no se imputa como éxito | `reports/procedimiento_smv.md`, `data/README.md`; F1/F2 |
| **K03** | **Unidades y escalas monetarias**. Porcentaje de importes críticos con unidad/escala documentada | 100 × registros financieros críticos con unidad y escala respaldadas / registros financieros críticos revisados; % por variable y emisor | Escala declarada **no acreditada**; casos sospechosos CD0009 y FOSSAL; porcentaje pendiente de medición | Evidencia documental por emisor-ejercicio para cada corrección propuesta; dudas registradas sin corrección | `reports/sprint_09/experimento_final/auditoria_unidades.md`; F3 |
| **K04** | **Signo y definición contable FCO/CAPEX**. Cobertura de partidas con regla contable y validación documental | 100 × partidas/filas auditadas con regla de signo, código y fuente contrastados / partidas/filas definidas para auditoría; % | `FCL_preliminar = FCO + CAPEX_reportado` figura en el panel; origen de FCO/CAPEX y signos históricos no completamente reproducibles; cobertura pendiente | Documentar el 100 % de las reglas de signos usadas para generar nueva versión; discrepancias observadas se clasifican sin cambios automáticos | `reports/procedimiento_smv.md`, `reports/sprint_08/resumen_auditoria.md`; F2/F3 |
| **K05** | **Disponibilidad temporal de atributos**. Proporción de variables verificadas conforme a una fecha operativa de pronóstico | 100 × variables con fecha de publicación, vintage y disponibilidad verificables / 26 atributos auditados; % | **0/26 verificados**, 14 no verificados y 12 con **posible** fuga temporal; no se ha probado fuga | Definir primero la fecha operativa de pronóstico; verificar documentalmente las variables utilizables y señalar explícitamente las no acreditadas; no convertir incertidumbre en certeza | `reports/sprint_08/auditoria_temporal.csv`; F3 |
| **K06** | **Resolución documental de incidencias**. Porcentaje de casos con decisión sustentada | 100 × incidencias con resolución documentada (error confirmado, plausible o no concluyente con motivo) / incidencias inventariadas; % y conteos por estado | **17 filas** con ratios extremos bajo los criterios auditados y **0 errores confirmados**; universo ampliado pendiente | Registrar decisión, evidencia y límite de verificación del 100 % de casos **incluidos en inventario aprobado**; no exige corregir ni excluir todos | `reports/sprint_09/experimento_final/auditoria_unidades.md`; F1/F3 |
| **K07** | **Integridad y unicidad de claves**. Recuento de duplicados y fallos de integridad | Duplicados de clave compuesta y violaciones de reglas / filas; conteo y % | Panel 4.221 filas, 336 empresas; **sin duplicados** reportados en el panel histórico | **0 duplicados injustificados** en cualquier versión derivada; variación de filas explicada y trazable | `docs/ESTADO_MODELOS.md`, `reports/sprint_08/resumen_auditoria.md`; F4 |
| **K08** | **Completitud y explicación de faltantes**. Celdas faltantes con causa verificada | 100 × faltantes con causa documentada / total faltantes en campos auditados; % separado por «estructural», «regla» y «fuente» | Auditoría del Sprint 08: **8.285 celdas faltantes en train, 0 sin explicación según reglas reconstruidas**; ello no demuestra ausencia de faltantes en el origen | Reproducir causas de cada ausencia y discriminar regla vs ausencia de fuente; no imputar objetivo y no imponer 0 % de faltantes | `reports/sprint_08/resumen_auditoria.md`; F1/F4 |
| **K09** | **Reproducibilidad técnica de la transformación**. Porcentaje de pasos críticos reconstruibles y verificables | 100 × transformaciones críticas con código, insumo, parámetro, versión y prueba / pasos críticos inventariados; % | Ingeniería de características reproducible desde panel; consolidación original hacia `panel_fcl_preliminar.csv` **no acreditada**; porcentaje global pendiente | **100 % de pasos declarados reproducibles** con ejecución y pruebas; pasos no recuperables quedan señalados, nunca inventados | `reports/procedimiento_smv.md`, `docs/ARQUITECTURA_PROYECTO.md`; F2/F4 |
| **K10** | **Conciliación entre versión original y derivada**. Cambios con motivo y fuente | 100 × modificaciones con identificador, antes/después, causa, fuente y decisión / total de modificaciones; %; diferencias por campo | **No existe** versión corregida validada que permita línea base de cambios | **100 % de cambios registrados y justificados**, originales intactos; diferencias no justificadas = 0 para aprobación de F4 | `data/README.md`; F4 |
| **K11** | **Preservación de evidencias históricas**. Control de integridad de archivos protegidos | Cantidad de archivos originales/históricos modificados sin autorización; conteo + verificación SHA-256 cuando exista registro | Resultados y datos históricos existentes con controles de hashes; no se fija cifra total sin inventario congelado | **0 modificaciones** de `data/raw/`, `data/processed/` y resultados/protocolos históricos durante F0-F3; en F4, nuevo derivado separado | `docs/EXPERIMENTOS_Y_RESULTADOS.md`; todas |
| **K12** | **Desempeño predictivo comparable**. Diferencias de error sólo entre experimentos compatibles | ΔRMSE% = 100 × (RMSE_nuevo − RMSE_referencia)/RMSE_referencia; análogamente MAE, más número de años favorables | Exploratorio, 2017–2021: persistencia→boosting_abs E1, RMSE USD 192.066,28→188.714,03 (−1,75 %); PEN 236.116,91→233.620,76 (−1,06 %) | **No fijar mejora numérica anticipada**. Preservar monedas, unidades, población, filas, objetivo, horizonte y criterio; si cambian, separar los resultados. Confirmación sólo con información no examinada y protocolo congelado | `docs/ESTADO_MODELOS.md`, `reports/sprint_09/experimento_final/resumen_tecnico.md`; F5, previa aprobación |

## Prioridad prevista en el plan original

1. **F0:** validar definiciones, denominadores, metas y pertinencia con el alcance. Ningún valor nuevo se declara medido.
2. **F1:** calcular universos efectivos y coberturas K01, K02, K06, K08 y K09 donde la auditoría documental lo permita.
3. **F2–F3 (requieren aprobación):** acreditar procedencia y evidencias para K02–K05.
4. **F4 (requiere aprobación):** demostrar K07, K09–K11 sobre **nueva versión derivada**, sin alterar históricos.
5. **F5 (requiere aprobación separada):** medir K12; cualquier resultado obtenido sobre años ya examinados es exploratorio.

## Preguntas obligatorias para la revisión crítica de Claude

- ¿Hay indicadores que incentiven a descartar casos, maquillar anomalías o certificar sin sustento? ¿Cómo corregirlos?
- ¿Se confunde «100 % de decisiones documentadas» con «100 % de datos correctos o confirmados»?
- ¿Los denominadores de K01, K02, K04, K06, K08 y K09 están suficientemente delimitados para operar? Si no, indicar la mínima precisión necesaria.
- ¿La secuencia F2/F3 necesita invertirse o intercalarse según dependencias de fuentes? Sustentar con el código y los documentos.
- ¿Las metas y el alcance se corresponden con el plan de la rama `plan-de-mejoras`? Toda ampliación requiere fuente, justificación, coste y aceptación humana.

**No sustituir este documento ni implementar el plan durante la revisión.** Entregar dictamen independiente.
