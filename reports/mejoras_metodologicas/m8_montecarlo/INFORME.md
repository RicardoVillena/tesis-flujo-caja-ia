# M8. Simulación Monte Carlo de la distribución del FCL

**La simulación alrededor de E1 produjo una distribución mejor calibrada que la de la persistencia en ambas monedas,** y su probabilidad de FCL negativo superó a la frecuencia histórica en soles. El bootstrap de residuos superó ampliamente a la distribución normal en soles, donde los errores tienen colas pesadas.

[Protocolo preregistrado](PROTOCOLO.md) (commit `7ab5f1a`, anterior al código y a los resultados) · [Código](../../../src/m8_montecarlo.py)

## Diseño

Para cada una de las 666 observaciones no financieras de 2017–2021 se simularon 10.000 escenarios del FCL del año siguiente. Cada escenario suma al pronóstico puntual un residuo histórico elegido al azar entre los tres años objetivo previos de la misma moneda, reescalado por la raíz del activo de origen (*bootstrap escalado*). Como contraste se usó una distribución normal con la misma escala. La calidad de la distribución se mide con el CRPS, que premia a la vez la precisión y una incertidumbre bien calibrada. Valores más bajos indican una mejor distribución.

## Comparaciones predefinidas

| Moneda | Candidato | Referencia | Medida | Δ % | Años mejores | Cumple |
|---|---|---|---|---:|---:|---|
| Dólares | Monte Carlo con centro E1 | Monte Carlo con centro persistencia | CRPS | −1,44 | 4 de 5 | Sí |
| Soles | Monte Carlo con centro E1 | Monte Carlo con centro persistencia | CRPS | −2,84 | 4 de 5 | Sí |
| Dólares | Bootstrap escalado | Normal escalada | CRPS | −0,24 | 3 de 5 | No |
| Soles | Bootstrap escalado | Normal escalada | CRPS | −84,48 | 4 de 5 | Sí |
| Dólares | P(FCL < 0) simulada | Frecuencia histórica | Brier | −10,69 | 3 de 5 | No |
| Soles | P(FCL < 0) simulada | Frecuencia histórica | Brier | −17,01 | 5 de 5 | Sí |

## Calibración de los intervalos (bootstrap escalado, centro E1)

| Moneda | Cobertura 80 % | Cobertura 90 % | Cobertura 95 % | AUC de P(FCL < 0) |
|---|---:|---:|---:|---:|
| Dólares | 74,8 % | 87,4 % | 94,1 % | 0,771 |
| Soles | 78,8 % | 88,3 % | 94,7 % | 0,758 |

Las coberturas observadas están próximas a las nominales, con una ligera subcobertura al 80 %. Con la normal escalada, los intervalos en soles quedan demasiado anchos: cubren el 96–99 % cuando la cobertura nominal es del 80–95 %. Un AUC de 0,76–0,77 indica que la probabilidad simulada ordena razonablemente a las emisoras según su riesgo de tener FCL negativo.

## Interpretación

1. **El aporte de E1 se refleja también en la incertidumbre.** La distribución centrada en E1 mejora el CRPS frente a la persistencia en 4 de 5 años en ambas monedas.
2. **Los errores del FCL no son normales.** En soles, suponer normalidad infla los intervalos y multiplica el CRPS. El bootstrap de residuos históricos es la elección adecuada.
3. **La probabilidad de FCL negativo es útil para priorizar casos**, en línea con el objetivo propuesto para el accionista. En soles mejora a la frecuencia histórica todos los años. En dólares mejora en promedio, pero en 3 de 5 años.

## Limitaciones

- Exploratorio: 2017–2021 ya examinados. El criterio sobre el CRPS se fijó en este protocolo y no en los anteriores.
- El bootstrap supone que los errores de los tres años previos representan los del año evaluado. Un cambio de régimen, como el de 2020, puede romper ese supuesto.
- La simulación no modela la dependencia entre emisoras ni entre años. No es aún una simulación de trayectorias plurianuales para valoración DCF.

## Reproducción

```bash
python -m src.m8_montecarlo --check
```

[Comparaciones](salidas/comparaciones.csv) · [Resumen](salidas/resumen.csv) · [Por año](salidas/resumen_anual.csv) · [Resultados por emisora](salidas/resultados_por_fila.csv)
