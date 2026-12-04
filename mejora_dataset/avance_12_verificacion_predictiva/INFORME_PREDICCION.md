# Verificación retrospectiva de la predicción de flujo de caja libre

La combinación 75/25 con el dataset documental **redujo el RMSE y el MAE en las dos monedas** frente a la referencia E1 del Sprint 09 reajustada. Se evaluaron **22 pares con FCL observado documentado de 2022 a 2025**, cinco en dólares y 17 en soles. El ajuste terminó en 2021 y se mantuvo fijo para todos los años evaluados.

## Resultados frente a la referencia

| Moneda | Indicador | Referencia E1 | Combinación 75/25 con dataset documental | Cambio |
|---|---|---:|---:|---:|
| Dólares, 5 pares | RMSE | 451.900,18 | 431.807,07 | −4,45 % |
| Dólares, 5 pares | MAE | 308.277,36 | 306.253,29 | −0,66 % |
| Soles, 17 pares | RMSE | 311.097,01 | 255.004,01 | −18,03 % |
| Soles, 17 pares | MAE | 180.056,80 | 146.330,90 | −18,73 % |

Los errores se calculan sobre todos los pares de cada moneda, en miles de la moneda indicada. La combinación documental también redujo ambos errores frente a la persistencia del FCL documentado. Frente a E1, el RMSE y el MAE bajaron en **dos de cuatro años en dólares** y **cuatro de cuatro en soles**. El error absoluto bajó en dos de cinco pares en dólares y en 13 de 17 en soles. [Comparaciones completas](salidas/comparaciones.csv) · [Resultados por año](salidas/metricas_por_anio.csv)

## Aporte del dataset documental

Con la misma combinación 75/25, pasar del panel original al documental redujo en dólares el RMSE **2,75 %** y el MAE **1,51 %**. En soles, el cambio de panel elevó el RMSE **0,69 %** y el MAE **0,26 %**. La reducción de error en soles frente a E1 también aparece con el panel original, que obtuvo el menor RMSE y MAE en esa moneda. [Indicadores por modelo](salidas/metricas.csv)

## Datos y alcance

Se reconstruyó la referencia con el método E1 del Sprint 09 y las configuraciones de su último año externo, 2021. La combinación mantuvo **75 %** de esa referencia y **25 %** del pronóstico relativo al activo. Se ajustaron los componentes con los objetivos archivados hasta 2021, con 353 filas en dólares y 1.913 en soles. Para evaluar, se usó el FCL de los estados auditados del Avance 11. En ocho casos de soles, ese FCL difiere del valor archivado. La muestra de 2021 quedó en el período de ajuste. [Protocolo](PROTOCOLO.md) · [Configuraciones y tamaños de ajuste](salidas/ajustes.csv) · [Predicciones por observación](salidas/predicciones.csv)

El resultado verifica la reducción en esta muestra retrospectiva. El período 2022–2025 ya se había examinado y los 22 casos corresponden a siete emisoras. La disponibilidad histórica de FCL e inflación está documentada en los pares. Las fechas y unidades de otros insumos E1 y de las etiquetas de ajuste siguen parcialmente pendientes. Para confirmar la mejora se requiere un período nuevo con pronósticos y criterios fijados antes de conocer el resultado. [Estado de la prueba histórica](../../docs/ESTADO_MODELOS.md) · [Muestra con fuentes](../avance_11_verificacion_historica/INFORME_VERIFICACION.md)

## Comparación ampliada en 388 casos con entradas completas

Se evaluaron **388 pares de 107 emisoras** para 2022–2025, 69 en dólares y 319 en soles. Cada caso tiene los 23 predictores E1 completos en los dos paneles, activo positivo, moneda consistente y FCL de ambos ejercicios conciliado con los XML de la SMV. Se aplicó el mismo método, con los pesos y las configuraciones fijados en el Avance 12. Se conservaron 388 de 493 orígenes no financieros del tramo. [Criterios aplicados a cada caso](salidas_ampliadas/cobertura.csv)

| Moneda | Casos | Métrica | Referencia E1 | Combinación 75/25 documental | Cambio |
|---|---:|---|---:|---:|---:|
| Dólares | 69 | RMSE | 393.692,67 | 362.714,89 | −7,87 % |
| Dólares | 69 | MAE | 187.144,80 | 175.555,62 | −6,19 % |
| Soles | 319 | RMSE | 376.950,13 | 331.348,14 | −12,10 % |
| Soles | 319 | MAE | 121.276,24 | 110.898,16 | −8,56 % |

Con la misma combinación, el panel documental redujo el RMSE un 1,75 % y el MAE un 1,17 % en dólares frente al panel original. En soles, el RMSE aumentó un 0,12 % y el MAE bajó un 0,35 %. [Comparaciones completas](salidas_ampliadas/comparaciones.csv) · [Pronósticos por caso](salidas_ampliadas/predicciones.csv)

Los 388 casos incluyen los 22 del piloto, evaluados aquí con el FCL archivado conciliado con la SMV. El piloto anterior usa los importes de las versiones fechadas y conserva sus propios resultados. La ampliación comprueba el efecto sobre una población mayor con entradas completas. La acreditación de las versiones disponibles al corte sigue limitada a los casos documentados. [Métricas de la muestra ampliada](salidas_ampliadas/metricas.csv)

## Reproducción

```bash
python mejora_dataset/avance_12_verificacion_predictiva/verificar_prediccion.py --check
python mejora_dataset/avance_12_verificacion_predictiva/ampliar_comparacion.py --check
```
