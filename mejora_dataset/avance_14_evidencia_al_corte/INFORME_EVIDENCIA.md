# Avance 14. Auditoría de insumos al corte de 2026

Se reconstruyeron los **23 predictores de E1**, el activo total y el FCL preliminar de cada una de las siete emisoras del pronóstico congelado, con corte al **30 de abril de 2026**. Se cotejaron **175 valores por panel** contra la misma reconstrucción documental. Se usaron las fórmulas de ingeniería de características del proyecto. [Pronóstico original](../avance_13_pronostico_2026/INFORME_PRONOSTICO.md) · [Matriz con fecha, fuente y diferencia de cada valor](salidas/cotejo_predictores.csv)

| Evidencia y coincidencia | Panel original | Panel documental |
|---|---:|---:|
| Coinciden con evidencia financiera oficial | 103 de 143 | 134 de 143 |
| Coinciden a la precisión publicada del BCRP | 28 de 28 | 28 de 28 |
| Coinciden con evidencia financiera complementaria | 4 de 4 | 4 de 4 |
| **Total de coincidencias según la evidencia disponible** | **135 de 175** | **166 de 175** |
| Diferencias documentadas | 40 | 9 |

Los cuatro valores con evidencia complementaria en cada panel proceden del FCO y FCL de Southern Perú de 2022 y de las dos dispersiones calculadas con ese rezago. En el panel documental, las nueve diferencias se concentran en **Hidrostal** y **Ferreycorp**. El ingreso de Hidrostal 2025 publicado por la BVL es 151.958 mil soles frente a 151.957 del panel, con efecto en cuatro predictores. Los ingresos de Ferreycorp 2024, reconstruidos con la misma definición de 2025, suman 69.323 mil soles frente a 69.324 del panel. Esa diferencia afecta al crecimiento de ingresos, y el flujo 2022 de Ferreycorp afecta a otros cuatro predictores. [Resumen de coincidencia](salidas/resumen_predictores.csv) · [Partidas 2024](partidas_2024.csv) · [Publicación BVL de Hidrostal](https://archivos.bvl.com.pe/pubdif/eeffcom/EF202512-27.htm) · [Estado de Ferreycorp](https://www.smv.gob.pe/ConsultasP8/temp/InformeFerreycorpSeparado2025.pdf#page=8)

## Rezagos de flujo

Se cotejaron FCO y FCL de 2022–2024 para cada empresa. El FCL de cada rezago usa FCO más CAPEX con el signo del estado de flujos, en miles de la moneda del informe. [Cotejo por panel, empresa y año](salidas/cotejo_rezagos.csv)

| Ejercicio | Rezagos empresa-año | Inventario previo | Evidencia con fecha y estado identificados | Evidencia complementaria |
|---|---:|---:|---:|---:|
| 2024 | 7 | 7 | 7 | 0 |
| 2023 | 7 | 6 | 7 | 0 |
| 2022 | 7 | 5 | 6 | 1 |
| **Total** | **21** | **18** | **20** | **1** |

- **Southern Perú Copper, 2023.** El comparativo 2023 publicado con el estado auditado 2024 acredita FCO de 1.845.683 y CAPEX de −309.801, en miles de USD. El FCL de 1.535.882 coincide con ambos paneles. [Aviso a la SMV](https://www.smv.gob.pe/ConsultasP8/temp/CartaB20027_2_20250327185603.pdf#page=1) · [Estado auditado](https://www.smv.gob.pe/ConsultasP8/temp/SPCC%20Aud%20A%C3%B1o%202024.pdf#page=10)
- **Ferreycorp, 2022.** El estado separado y su comparativo publicado en 2024 consignan FCO de 243.621 y CAPEX de −3.280, en miles de soles. El FCL resulta **240.341** y ambos paneles usaron **240.449**. La diferencia de **108 mil soles** corresponde al FCO. [Estado separado de 2022](https://www.smv.gob.pe/ConsultasP8/temp/InformeFerreycorpSeparado.pdf#page=13) · [Comparativo de 2022](https://www.smv.gob.pe/ConsultasP8/temp/InformeFerreycorpSeparado2023.pdf#page=13) · [Aviso de 2024](https://fcsaprdferreycorp01.blob.core.windows.net/fcsaprdferreycorp01/2024/02/CartaB60001_2_20240228184705.pdf)
- **Southern Perú Copper, 2022.** La clasificadora reportó FCO de 1.399.005 e inversión fija de −334.609, en miles de USD. Su suma coincide con ambos paneles. El aviso BVL identifica el adjunto auditado, cuyo enlace directo queda pendiente. Se registra como corroboración complementaria. El 31 de mayo de 2025 en el inventario es un límite del mes del reporte, con comité fechado el día 30. [Aviso BVL](https://documents.bvl.com.pe/hhii/B20027/20230328234601/CARTAB200279529520230328234610.PDF#page=1) · [Reporte de la clasificadora](https://www.aai.com.pe/wp-content/uploads/2025/05/SCC-1224.pdf#page=9)

Entre los 20 rezagos con evidencia formal, coinciden ambos flujos en **19 del panel documental** y **13 del panel original**. La dispersión anterior al corte se reproduce con los tres rezagos utilizados y se compara con su reconstrucción documental usando la desviación estándar muestral. La reconstrucción de Southern Perú incorpora la fuente complementaria para 2022 y queda marcada en la tabla. [Dispersión por panel y emisora](salidas/cotejo_dispersion.csv)

## Tipo de cambio interbancario de 2025

El cuadro 36 de la Nota Semanal del **16 de abril de 2026** publica los doce promedios mensuales de **venta interbancaria**. Los **12 de 12 meses** coinciden a los tres decimales de la publicación con la serie archivada PN01206PM. El promedio simple de los valores impresos es **3,56891667 S/ por USD** y el valor congelado es **3,56893206**. Ambos redondean a **3,569**. La publicación respalda el dato al corte con su precisión impresa. Los decimales adicionales del valor usado provienen de la API archivada. [Cuadro 36 del BCRP](https://www.bcrp.gob.pe/docs/Estadisticas/Cuadros-Estadisticos/2026/cuadros-estadisticos-14-2026.pdf#page=36) · [Cotejo mensual](salidas/cotejo_tc_mensual.csv)

## Alcance y reproducción

La matriz cubre todos los insumos de pronóstico de esta cohorte. Los datos reconstruidos corresponden a versiones acreditadas para el corte común de 2026, que pueden incluir columnas comparativas publicadas después del ejercicio. La certificación temporal de las filas y objetivos históricos usados en el entrenamiento y la del panel completo siguen pendientes. La confirmación predictiva de 2026 se hará con los resultados auditados según el protocolo congelado. El script verifica los hashes de ese registro y reproduce las siete tablas de este avance. [Inventario de partidas con evidencia](salidas/partidas_con_evidencia.csv)

```bash
python mejora_dataset/avance_14_evidencia_al_corte/cotejar_insumos.py --check
```
