# Alineación con la tesis. Flujo de la firma y alertas para revisión

El objetivo registrado en el plan de tesis es valorar empresas mediante DCF y aprendizaje automático. Lo implementado permite pronosticar el FCL preliminar anual y estimar intervalos. El piloto documenta dos aproximaciones de flujo libre para la firma (FCFF) y prueba un uso de los intervalos como apoyo para revisar la generación de caja. [Plan de tesis, capítulo 2](../../../notebooks/Trabajo_de_investigacion_final.pdf#page=13) · [Memoria de objetivos orientados al accionista](../../memoria_investigacion.md) · [Protocolo](protocolo.json)

## Piloto contable de 2021

Se usaron los estados separados de Aceros Arequipa y Laive, en miles de soles. El FCO y las compras de propiedades, planta y equipo (PPE) coinciden con los importes de origen que usa el panel para calcular el FCL preliminar de ambas empresas.

| Emisora | FCL del panel | FCFF por EBIT, piloto | FCFF por puente de caja, piloto | Brecha EBIT menos caja |
|---|---:|---:|---:|---:|
| Aceros Arequipa | −904.272 | −1.022.675 | −905.464 | −117.211 |
| Laive | 54.376 | 59.751 | 55.134 | 4.617 |

El cálculo por EBIT incorpora el impuesto nominal de 29,5 %, la depreciación de PPE y de derechos de uso, la amortización identificada, las compras de PPE e intangibles en efectivo y la variación del capital de trabajo comercial. Este último incluye inventarios y cuentas comerciales por cobrar y pagar de los rubros principales. Los saldos separados de vinculadas, otros componentes operativos y las inversiones sin desembolso quedan fuera de esta aproximación. [Fórmula de FCFF](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/definitions.html) · [Tasa nominal del régimen general](https://orientacion.sunat.gob.pe/03-tasas-para-la-determinacion-del-impuesto-la-renta-anual) · [Partidas y localizadores de los estados](partidas_2021.csv)

El puente de caja parte del FCO auditado, incorpora los intereses pagados en operación después del efecto fiscal nominal y descuenta PPE e intangibles. Laive registró **4.510 mil soles** de intereses en operación, mientras que Aceros Arequipa registró **22.036 mil soles** de intereses en financiamiento. Para Aceros también se calculó una sensibilidad excluyendo del EBIT el ingreso por Contugas de **92.490 mil soles**. El FCFF piloto por EBIT pasa a **−1.087.881 mil soles** en esa sensibilidad. [Estado de Aceros Arequipa](https://www.smv.gob.pe/ConsultasP8/temp/EEFF%20Auditados%20Separados%20CAASA%202021.pdf#page=8) · [Estado de Laive](https://www.smv.gob.pe/ConsultasP8/temp/Laive%2031%2012%2021-20.pdf) · [Cotejo reproducible](salidas/cotejo_fcff_2021.csv)

Las brechas muestran dónde debe profundizar la conciliación antes de usar FCFF en una valoración. Queda por documentar la base de impuestos operativos efectivos, la variación de las demás partidas operativas y el tratamiento de los arrendamientos y otras inversiones sin desembolso. Una valoración DCF requeriría además proyecciones de FCFF, WACC, deuda y activos no operativos en una fecha de valoración común, y supuestos de valor terminal.

## Prueba retrospectiva de una lista de revisión

Con los intervalos ya calculados para E1, el caso se envía a revisión cuando el límite inferior es cero o negativo. Si todo el intervalo está debajo de cero se emite una alerta de FCL negativo. Si contiene cero se señala incertidumbre sobre el signo. Los 666 casos y los niveles de 80 % y 95 % corresponden a los años evaluados 2017–2021.

| Nivel nominal | Moneda | Casos a revisar | FCL negativos observados incluidos en revisión |
|---|---|---:|---:|
| 80 % | USD | 90 de 119 | 31 de 32 |
| 80 % | PEN | 412 de 547 | 154 de 169 |
| 95 % | USD | 112 de 119 | 32 de 32 |
| 95 % | PEN | 501 de 547 | 167 de 169 |

La regla al 80 % señaló **502 de 666 casos** e incluyó **185 de 201** FCL negativos observados. Al 95 % seleccionó **613 casos** e incluyó **199 de 201**. La diferencia permite medir la carga de revisión que acompaña a una mayor detección. El resultado describe una ayuda para priorizar el análisis financiero en años ya evaluados. [Resumen de revisión](salidas/revision_resumen.csv) · [Alertas por fila](salidas/alertas_por_fila.csv)

## Decisión de alcance

La línea de trabajo respaldada por los resultados disponibles es **pronosticar el FCL preliminar con incertidumbre para apoyar la revisión financiera del accionista**. Mantener la valoración DCF como objetivo central requeriría ampliar la extracción y completar la conciliación del FCFF. La [propuesta de objetivos para el asesor](PROPUESTA_OBJETIVOS.md) documenta el alcance medible con el estudio actual.

```bash
python reports/mejoras_metodologicas/alineacion_tesis/calcular.py --check
```
