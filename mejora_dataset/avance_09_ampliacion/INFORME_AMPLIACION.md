# Avance 09. Ampliación de la muestra histórica

**Fecha:** 2 de diciembre de 2026

La muestra pasó de **7 a 15 pares** y de **2 a 4 emisoras**. Se incorporaron Hidrostal y UNACEM y se amplió Laive. Las 15 observaciones cubren el **0,53 % de 2.822 orígenes** no financieros con año siguiente y moneda consistente. El Avance 08 cubría el **0,25 %**. El mayor historial de pares previos acreditados al corte pasó de **1 a 7 en soles** y se mantuvo en **4 en dólares**.

## Cobertura por año objetivo y moneda

| Año objetivo | Dólares antes → ahora | Soles antes → ahora | Pares adicionales |
|---|---:|---:|---:|
| 2021 | 1 → 1 | 0 → 0 | 0 |
| 2022 | 1 → 1 | 0 → 1 | 1 |
| 2023 | 1 → 1 | 0 → 3 | 3 |
| 2024 | 1 → 1 | 1 → 3 | 2 |
| 2025 | 1 → 1 | 1 → 3 | 2 |
| **Total** | **5 → 5** | **2 → 10** | **8** |

Los pares en dólares pertenecen a Cerro Verde. En soles se documentaron Hidrostal, Laive y UNACEM. La cobertura disponible permite comprobar el procedimiento y sigue siendo limitada para una evaluación representativa. [Muestra ampliada](salidas/muestra_historica.csv) · [Comparación por año y moneda](salidas/comparacion_por_cohorte.csv)

## Evidencia nueva y diferencias

Se incorporaron **10 estados anuales** con su aviso o registro de remisión, fecha y cifras de flujo. Se conservó el corte del **30 de abril de t+1**, el FCL de t y la inflación como entradas, y el FCL observado de t+1 como resultado. Se usó la compra de propiedades, planta y equipo o equivalente como CAPEX. Las cifras expresadas en unidades se dividieron entre mil para unirlas con el panel, conservando su precisión.

- **Hidrostal, ejercicios 2021–2025:** cinco informes permitieron construir cuatro pares consecutivos. Se cotejaron las convocatorias o registros de remisión y los estados auditados, incluidas reproducciones de los informes del emisor para 2022, 2023 y 2025. Para 2025 se tomó como fecha documentada el 17 de marzo de 2026, cuando está fechada la reproducción del informe. Las diferencias con el panel archivado en estas cinco filas son inferiores a **1 mil soles** en valor absoluto. [Estado 2021](https://www.smv.gob.pe/ConsultasP8/temp/Hidrostal%20S%20A%20-%20EF%202021.pdf) · [Estado 2024](https://www.smv.gob.pe/ConsultasP8/temp/Hidrostal%20EEFF%20Auditado%202024.pdf) · [Aviso de 2025](https://www.smv.gob.pe/ConsultasP8/temp/CartaB30140_2_20260316203342.pdf)
- **UNACEM, ejercicios 2022–2025:** cuatro informes separados permitieron construir tres pares. En el estado de 2022, el guion de la partida de compra de propiedades, planta y equipo indica cero. Para 2025, el informe trae **115 mil soles de compras** y **58 mil de ventas** por separado. El FCL histórico con compras asciende a **359.101 mil soles** frente a los **359.159 mil** archivados. La diferencia es igual al importe de las ventas. El origen de la regla de extracción de esa fila queda pendiente de verificar. [Estado separado 2022](https://grupounacem.com/inversionistas/wp-content/uploads/2023/06/3-EEFF-Separados-Auditados-UNACEM-Corp-2022-1.pdf) · [Estado separado 2025](https://www.smv.gob.pe/ConsultasP8/temp/3%20EEFF%20Auditado%20Separado%20Unacem%20Corp%202025.pdf#page=10)
- **Laive 2022:** la BVL registra la remisión del informe individual para el **23 de febrero de 2023**. El estado auditado da **44.754 mil soles** de FCL preliminar, igual al dato archivado. Esto añade el par con año objetivo 2023. [Registro de la BVL](https://documents.bvl.com.pe/pubdif/boldia/20230403.pdf#page=26) · [Estado auditado](https://www.smv.gob.pe/ConsultasP8/temp/Laive%2031%2012%2022-21.pdf)

[Inventario de publicaciones](publicaciones_fcl.csv) · [Cotejo de importes con el panel archivado](salidas/cotejo_publicaciones.csv)

## Reproducción

```bash
python mejora_dataset/avance_09_ampliacion/ampliar_muestra.py --check
python -m unittest discover -s mejora_dataset/avance_09_ampliacion/tests -v
```

El script vuelve a construir la muestra del Avance 08, incorpora los nuevos reportes y comprueba la preservación de las siete observaciones anteriores. En esta etapa se verificaron datos y fechas sin entrenar modelos.
