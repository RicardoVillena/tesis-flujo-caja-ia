# M3. Corrección por moneda y sector del pronóstico de FCL

Se evaluaron los mismos **666 casos no financieros** del Sprint 09 en 2017–2021. La corrección se calculó a partir de residuos fuera de muestra de E1 de años anteriores. Se estimó un efecto por moneda y uno por sector dentro de cada moneda, con contracción hacia la media de la moneda para grupos pequeños. El contraste robusto limitó los residuos históricos a sus percentiles 10 y 90 antes de estimar los efectos. [Protocolo](protocolo.json) · [Efectos estimados por año](salidas/efectos.csv)

## Resultados frente a E1

| Moneda | Corrección | Cambio del RMSE anual medio | Cambio del MAE anual medio | Años de menor RMSE | Cumple la regla |
|---|---|---:|---:|---:|---|
| USD | Solo moneda | **−1,004 %** | **−0,20 %** | **4 de 5** | Sí |
| USD | Moneda y sector | −0,80 % | +0,49 % | 4 de 5 | No |
| USD | Moneda y sector, robusta | −0,82 % | +0,28 % | 4 de 5 | No |
| PEN | Solo moneda | +16,04 % | +63,81 % | 1 de 5 | No |
| PEN | Moneda y sector | +33,19 % | +92,54 % | 1 de 5 | No |
| PEN | Moneda y sector, robusta | −0,11 % | +0,48 % | 3 de 5 | No |

El ajuste **solo por moneda en USD** también superó a la persistencia simple. Redujo el RMSE anual medio **2,73 %**, el MAE **4,37 %** y mejoró el RMSE en cinco de cinco años frente a esa referencia. El resultado frente a E1 queda apenas por encima del umbral práctico del 1 %. Los efectos por sector aportaron una mejora de RMSE menor en USD y elevaron el MAE frente a E1. En PEN, la corrección robusta superó la regla frente a persistencia simple, mientras que E1 sigue siendo la referencia para decidir si el ajuste aporta. [Comparaciones completas](salidas/comparaciones_resumen.csv) · [Métricas por sector](salidas/metricas_por_sector.csv)

Se conserva E1 como referencia vigente. Los años evaluados ya habían sido examinados y la clasificación histórica por sector sigue parcialmente documentada.

```bash
python reports/mejoras_metodologicas/m3_sector_moneda/evaluar.py --check
```
