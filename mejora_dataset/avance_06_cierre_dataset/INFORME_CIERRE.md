# Avance 06. Cierre técnico de la auditoría del dataset

**Fecha:** 2 de diciembre de 2026

**Seguimiento:** el [Avance 07](../avance_07_versiones_historicas/INFORME_VERSIONES.md) añadió publicaciones fechadas del BCRP y de tres emisoras. Los resultados de este informe corresponden al inventario previo.

**Estado:** auditoría reproducible y tratamiento documentado de las excepciones. La habilitación del panel para evaluación histórica queda pendiente de evidencia fechada.

## Regla de corte

Para pronosticar el flujo de caja libre (FCL) del ejercicio **t+1**, se fija como corte operativo el **30 de abril de t+1, al cierre del día en Lima**. Por ejemplo, para pronosticar el FCL de 2021 con datos de 2020, el corte es el 30 de abril de 2021. Es una decisión metodológica del estudio. El horizonte restante empieza después del corte y el objetivo sigue siendo el FCL del ejercicio completo.

Para acreditar un valor, se requiere la fecha en que estuvo disponible la versión exacta, su identificador, su fuente y el valor publicado o reproducido con sus insumos. Los derivados con varios insumos necesitan la fecha de disponibilidad del último insumo de la versión declarada. La fecha de descarga, la aprobación interna de un estado y el año contable por sí solos dejan pendiente ese control. Los catálogos abiertos de la SMV describen el ejercicio y los valores del reporte, y su fecha de publicación corresponde al dataset del catálogo. La ficha del BCRP indica la última actualización de cada serie. [Flujo de Efectivo de la SMV](https://mvnet.smv.gob.pe/SMV.OpenData.Web/Views/Datasets/FluEfe.aspx) · [Información Financiera de la SMV](https://mvnet.smv.gob.pe/SMV.OpenData.Web/Views/Datasets/Informacion_Financiera.aspx) · [Series anuales del BCRP](https://estadisticas.bcrp.gob.pe/estadisticas/series/anuales)

## Resultado de disponibilidad histórica

| Indicador | Resultado |
|---|---:|
| Filas empresa-año auditadas | 4.221 |
| Atributos del inventario histórico auditados | 26 |
| Atributos con algún valor acreditado al corte | 0 de 26 |
| FCL conciliados con los XML archivados | 3.986 |
| FCL conciliados con la versión acreditada al corte | 0 de 3.986 |
| Filas con los 26 atributos y el FCL de referencia acreditados al corte | 0 de 4.221 |

Los 3.986 FCL conciliados figuran como pendientes de evidencia fechada. Los 235 casos restantes carecen de un FCL conciliado según el Avance 05. Los ceros indican ausencia de evidencia suficiente en el inventario auditado. La disponibilidad histórica efectiva sigue por determinar. El corte define la admisibilidad de las entradas del pronóstico. Un futuro diseño de evaluación también deberá acreditar la versión de los objetivos usados para entrenar y congelar los objetivos con los que puntúe. [Disponibilidad por atributo](salidas/disponibilidad_por_atributo.csv) · [Disponibilidad por fila](salidas/disponibilidad_por_fila.csv) · [Cotejo del Avance 05](../avance_05_resultados/INFORME_AVANCE_05.md)

## Decisiones financieras documentadas

| Caso | Evidencia y tratamiento |
|---|---|
| **22 filas con CAPEX positivo** | Se conserva el importe informado y el FCL permanece vacío según la regla de cálculo documentada. |
| **CD0009, 2015 y 2016** | Se conservan los importes con una alerta por la diferencia de escala del activo frente al comparativo posterior. La unidad absoluta queda pendiente de acreditar. La alerta se usa en la auditoría retrospectiva. |
| **FOSSAL, 2016–2017** | El activo de 1 en 2016 y de 269.794 en 2017 coincide con el balance de cada ejercicio y con su comparativo siguiente. Se conserva con la observación de cambio pronunciado. El cotejo acredita consistencia documental del importe. |
| **J40989, 2025** | El estado financiero separado auditado muestra un FCO de **−613.070 USD**, compatible al redondearlo en miles con **−613** en el panel histórico. El XML archivado contiene **453** en unidades reportadas. Se conserva el histórico, la discrepancia permanece explícita y el campo de FCL conciliado con el XML sigue vacío. La autorización de emisión del 19 de marzo de 2026 figura en el PDF. La fecha de publicación de esa versión y la causa de la discrepancia siguen pendientes. |

[Decisiones por fila](salidas/decisiones_financieras.csv) · [Cotejo de balance del Avance 04](../avance_04_panel_completo/salidas/escala_por_fila.csv) · [Estados financieros separados auditados de Expertia, estado de flujos y nota 1](https://www.smv.gob.pe/ConsultasP8/temp/Informe%20Expertia%20Travel%20SA%202025.pdf)

## Reproducción

Desde la raíz del repositorio:

```bash
python mejora_dataset/avance_06_cierre_dataset/cerrar_dataset.py --check
python -m unittest discover -s mejora_dataset/avance_06_cierre_dataset/tests -v
```

La plantilla [evidencia_temporal.csv](evidencia_temporal.csv) admite una versión seleccionada por empresa, ejercicio, moneda y variable. Usa fechas ISO `AAAA-MM-DD` y consigna el valor en la unidad que usa el panel. El programa contrasta claves, valor y corte. La comprobación documental de la fuente y de la versión precede a la incorporación de cada fila en la plantilla. Para auditar un catálogo nuevo sin sustituir la ejecución documentada:

```bash
python mejora_dataset/avance_06_cierre_dataset/cerrar_dataset.py --evidencia ruta/evidencia.csv --salida ruta/auditoria
```
