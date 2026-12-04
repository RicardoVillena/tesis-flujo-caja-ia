# Avance 08. Muestra histórica con datos disponibles al corte

**Fecha:** 2 de diciembre de 2026

**Seguimiento:** el [Avance 09](../avance_09_ampliacion/INFORME_AMPLIACION.md) amplió la muestra de 7 a 15 pares. Este informe documenta el piloto inicial.

**Resultado:** se construyó una muestra piloto de **7 pares empresa-año**, **5 en dólares** y **2 en soles**. Los siete tienen FCL e inflación publicados al corte y un FCL observado del ejercicio siguiente documentado. Representan **0,25 %** de los 2.822 orígenes no financieros con una fila del año siguiente en la misma moneda. La muestra sirve para verificar el procedimiento temporal. Su cobertura limita una evaluación representativa del panel.

## Diseño

- **Entradas al 30 de abril de t+1, al cierre del día en Lima.** FCL preliminar de t e inflación de Lima de diciembre contra diciembre de t. Se usan dos variables con evidencia fechada para los pares del piloto. Los 26 atributos del inventario conservan su propia auditoría.
- **Resultado observado.** FCL preliminar de t+1 de la misma empresa y moneda, reconstruido con el FCO y la compra de propiedades y equipos de un estado publicado después del corte de pronóstico. En el inventario actual se elige la publicación documentada más antigua por empresa, ejercicio y moneda. Cada fila conserva la fecha, versión y fuente de los dos valores de FCL y de la inflación.
- **Historia utilizable.** Se cuentan los pares de la misma moneda de años objetivo anteriores cuyo FCL observado ya estaba publicado al corte de cada fila. Esta comprobación evita que un resultado conocido después del corte entre en la historia disponible. El procedimiento se limita al dataset.

## Evidencia incorporada

Se recuperó el estado auditado de **Cerro Verde 2020**, difundido el 26 de febrero de 2021, con FCL preliminar de **459.316 miles de USD**. Esta versión permite usar 2020 como origen. El comparativo que se había localizado en el Avance 07 se publicó después del corte de abril de 2021. [Aviso de difusión](https://www.smv.gob.pe/ConsultasP8/temp/CartaCM0006_2_20210226175622.pdf) · [Estado auditado](https://www.smv.gob.pe/ConsultasP8/temp/Informe%20Cerro%20Verde%2031%2012%2020%2019%20Espa%C3%B1ol.pdf)

También se recuperó el estado auditado de **Laive 2025**, difundido el 26 de febrero de 2026, con FCL preliminar de **36.273 miles de soles**. Este valor se usa como resultado observado del pronóstico que habría empezado con los datos de 2024. Para el origen Laive 2023 se usa el FCL auditado de **9.007 miles de soles**, con la discrepancia frente al panel base registrada en el Avance 07. [Aviso de difusión de Laive](https://www.smv.gob.pe/ConsultasP8/temp/CartaCI0011_2_20260226084843.pdf) · [Estado auditado de 2025](https://www.smv.gob.pe/ConsultasP8/temp/INFORM%20LAIVE.pdf) · [Cotejo de Laive 2023](../avance_07_versiones_historicas/INFORME_VERSIONES.md)

## Pares documentados y cobertura

| Año objetivo | Dólares | Soles |
|---|---:|---:|
| 2021 | 1 | 0 |
| 2022 | 1 | 0 |
| 2023 | 1 | 0 |
| 2024 | 1 | 1 |
| 2025 | 1 | 1 |
| **Total** | **5** | **2** |

Los pares en dólares pertenecen a Cerro Verde y los de soles a Laive. El máximo historial documentado al corte es de **4 pares previos en dólares** y **1 en soles**. De los 3.145 orígenes no financieros, 323 carecen de una fila del ejercicio siguiente en la misma moneda. Entre los 2.822 restantes, 2.815 siguen sin FCL de t acreditado al corte con el inventario actual. Los orígenes de 2025 de Cerro Verde y Laive tienen FCL publicado, pero quedan pendientes de observar el objetivo 2026 en el panel.

**Dictamen:** la regla de admisibilidad ya se puede ejecutar y su cobertura quedó medida. La reconstrucción de una muestra con cobertura suficiente por empresa, año y moneda sigue pendiente.

[Muestra con fechas y fuentes](salidas/muestra_historica.csv) · [Cobertura completa por cohorte](salidas/cobertura_por_cohorte.csv) · [Orígenes con FCL documentado](salidas/origenes_con_fcl_publicado.csv) · [Publicaciones incorporadas](publicaciones_adicionales.csv)

## Reproducción

```bash
python mejora_dataset/avance_08_muestra_historica/construir_muestra.py --check
python -m unittest discover -s mejora_dataset/avance_08_muestra_historica/tests -v
```
