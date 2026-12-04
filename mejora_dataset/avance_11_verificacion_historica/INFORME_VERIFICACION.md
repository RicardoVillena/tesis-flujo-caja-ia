# Ampliación de la verificación histórica del dataset SMV

La muestra de FCL con insumos y objetivo documentados pasó de **15 a 23 pares** y de **4 a 7 emisoras**. Se añadieron ocho pares sobre los mismos 2.822 orígenes candidatos. La cobertura subió del **0,53 % al 0,82 %**. Southern Perú Copper, Sucursal del Perú, aporta el primer par en dólares de una emisora distinta a Cerro Verde.

| Moneda | Orígenes candidatos | Pares previos | Pares verificados | Pares nuevos | Cobertura actual |
|---|---:|---:|---:|---:|---:|
| Dólares | 461 | 5 | 6 | 1 | 1,30 % |
| Soles | 2.361 | 10 | 17 | 7 | 0,72 % |
| **Total** | **2.822** | **15** | **23** | **8** | **0,82 %** |

Un par requiere el FCL de t y la inflación de t acreditados al **30 de abril de t+1**, la fila del año siguiente en la misma moneda y el FCL de t+1 documentado después del corte del pronóstico. Se verificaron 11 estados individuales o separados para construir los ocho pares nuevos. Los importes de FCL se calcularon como flujo operativo menos compras de propiedades, planta y equipo, en miles de la moneda de cada informe. [Inventario con fuentes por ejercicio](publicaciones_fcl.csv) · [Muestra ampliada](salidas/muestra_historica.csv) · [Comparación por año y moneda](salidas/comparacion_por_cohorte.csv)

## Emisoras y versiones verificadas

- **Aceros Arequipa** aportó cuatro pares con años objetivo de 2022 a 2025. Para el ejercicio 2022, el informe remitido en febrero de 2023 da **197.923 mil soles de FCO**. El comparativo publicado al año siguiente muestra **197.842 mil soles**, igual al dato archivado. Con el mismo CAPEX, usar la versión disponible al corte cambia el FCL en **81 mil soles**. [Aviso de 2022](https://www.smv.gob.pe/ConsultasP8/temp/CartaCI0003_2_20230223234454.pdf) · [Estado del ejercicio 2022](https://www.smv.gob.pe/ConsultasP8/temp/EEFF%20Auditados%20Separados%20CAASA%202022.pdf#page=12) · [Comparativo publicado después](https://www.smv.gob.pe/ConsultasP8/temp/EEFF%20Auditados%20Separados%20CAASA%202023.pdf#page=12)
- **Ferreycorp** aportó dos pares con años objetivo 2024 y 2025. El FCL documental de 2023 es **991 mil soles mayor** que el archivado. El estado separado muestra una compra de propiedades de inversión de 990 mil soles en una partida distinta a muebles, enseres y equipo. El cálculo del piloto usa solo esta última y el FCO publicado, que difiere en 1 mil soles. En 2025 la diferencia de **277 mil soles** corresponde al flujo operativo total. [Estado separado de 2023](https://www.smv.gob.pe/ConsultasP8/temp/InformeFerreycorpSeparado2023.pdf#page=13) · [Aviso de 2025](https://www.smv.gob.pe/ConsultasP8/temp/CartaB60001_2_20260225172642.pdf) · [Estado separado de 2025](https://www.smv.gob.pe/ConsultasP8/temp/InformeFerreycorpSeparado2025.pdf#page=3)
- **Southern Perú Copper, Sucursal del Perú**, aportó un par con año objetivo 2025. Los dos FCL coinciden con los importes archivados. La ampliación comienza en el ejercicio 2024, para el que se vinculó el aviso de remisión con el estado del mismo ejercicio. [Aviso de 2024](https://www.smv.gob.pe/ConsultasP8/temp/CartaB20027_2_20250327185603.pdf) · [Estado de 2024](https://www.smv.gob.pe/ConsultasP8/temp/SPCC%20Aud%20A%C3%B1o%202024.pdf#page=10) · [Estado de 2025](https://www.smv.gob.pe/ConsultasP8/temp/SPCC%20EEFF%20AUD%202025.pdf#page=10)
- **Laive** aportó un par con año objetivo 2022, al acreditar el estado de 2021. Su FCL de **54.376 mil soles** coincide con el archivado. [Aviso de 2021](https://www.smv.gob.pe/ConsultasP8/temp/CartaCI0011_2_20220224181115.pdf) · [Estado de 2021](https://www.smv.gob.pe/ConsultasP8/temp/Laive%2031%2012%2021-20.pdf)

Ocho de los once FCL verificados coinciden con el archivo. Los otros tres conservan el importe documentado y la diferencia en el cotejo. La muestra acredita FCL e inflación y sigue siendo un piloto de disponibilidad histórica. Las demás variables del modelo requieren su propia verificación al corte. La confirmación de RMSE y MAE requiere un período independiente y queda pendiente. [Cotejo por estado publicado](salidas/cotejo_publicaciones.csv) · [Estudio predictivo previo](../avance_10_datos_prediccion/INFORME_AVANCE_10.md)

## Reproducción

Desde la raíz del repositorio, el script comprueba los cuatro CSV y verifica que los quince pares anteriores conservan sus fuentes, fechas e importes.

```bash
python mejora_dataset/avance_11_verificacion_historica/verificar_historia.py --check
```
