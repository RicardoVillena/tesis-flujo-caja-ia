# M2 y M4. Ensamble temporal e intervalos de predicción del FCL

Se evaluaron las mismas **666 observaciones no financieras** de los años objetivo 2017–2021 del Sprint 09, con 119 casos en USD y 547 en PEN. Los pesos del ensamble y la calibración de los intervalos se obtuvieron por moneda con datos de años anteriores a cada pronóstico. Los resultados son retrospectivos y los dos tramos de evaluación posteriores conservan sus protocolos. [Protocolo del experimento](protocolo.json)

## M4. Reducción del error puntual

| Moneda | Procedimiento | Comparador | Cambio RMSE anual medio | Cambio MAE anual medio | Años con menor RMSE | Cumple la regla del Sprint 09 |
|---|---|---|---:|---:|---:|---|
| PEN | Ensamble anclado a E1 | Persistencia | **−2,16 %** | **−4,74 %** | 4 de 5 | Sí |
| PEN | Ensamble anclado a E1 | E1 | **−1,12 %** | **−1,52 %** | 3 de 5 | Pendiente de consistencia |
| USD | Ensamble anclado a E1 | E1 | +3,18 % | +1,90 % | 1 de 5 | Pendiente de mejora |
| USD | Mezcla fija 75/25 | E1 | **−4,32 %** | **−2,88 %** | 2 de 5 | Pendiente de consistencia |

La regla exige una reducción del RMSE anual medio de al menos 1 %, un MAE anual medio igual o menor y un RMSE menor en cuatro de los cinco años. La mezcla fija 75/25 ya se había estudiado en el Avance 10. En PEN, el ensamble anclado aprende esos mismos pesos en los cinco años evaluados, con 75 % de E1 y 25 % del boosting relativo al activo. El ensamble sin ancla elevó el RMSE frente a E1 en ambas monedas. E1 sigue como referencia vigente. [Comparaciones anuales](salidas/comparacion_por_anio.csv) · [Resumen de todas las comparaciones](salidas/comparacion_resumen.csv) · [Pesos por año](salidas/pesos.csv)

Los modelos base usan las predicciones externas publicadas del Sprint 09. Para disponer de historia antes de 2017 se generaron predicciones de 2014–2016 con entrenamiento expansivo y la primera configuración de cada rejilla, fijada en el protocolo. Los ensambles usan pesos no negativos con suma uno. La versión anclada asigna al menos 75 % a E1. Cada conjunto de pesos se ajusta con las predicciones externas disponibles hasta el año anterior.

## M2. Intervalos y cobertura

Los límites se obtienen con cuantiles de residuos de los tres años previos. El método escalado divide cada error por la raíz del activo de origen y usa esa escala para reconstruir el intervalo. La puntuación de intervalo penaliza tanto la amplitud como la distancia de los valores que quedan fuera. Los valores más bajos indican una mejor puntuación.

| Moneda y centro del intervalo | Nivel nominal | Cobertura sin escala | Cobertura con escala | Cambio en puntuación con escala |
|---|---:|---:|---:|---:|
| USD, E1 | 80 % | 79,8 % | 78,2 % | −18,78 % |
| USD, E1 | 95 % | 95,8 % | **95,8 %** | **−51,35 %** |
| PEN, ensamble anclado | 80 % | 78,2 % | 80,1 % | −15,91 % |
| PEN, ensamble anclado | 95 % | 94,7 % | **94,7 %** | **−23,90 %** |

Al 95 %, el escalado reduce la amplitud media un **52,45 % en USD** y un **35,47 % en PEN** con los centros de la tabla, manteniendo la misma cobertura observada. Al 80 % los intervalos escalados son más anchos en estos dos casos y obtienen mejor puntuación. La cobertura varía por año; la evidencia corresponde a la validación retrospectiva. [Cobertura, amplitud y puntuación por moneda](salidas/intervalos_resumen.csv) · [Métricas anuales](salidas/intervalos_por_anio.csv)

## Reproducción

El script compara los hashes de las fuentes, coteja las claves y etiquetas con E1 y conserva la regla de evaluación del Sprint 09. La certificación de la disponibilidad histórica de todos los predictores y la confirmación independiente siguen pendientes.

```bash
python reports/mejoras_metodologicas/m2_m4_validacion/evaluar.py --check
```

[Notebook con código y resultados](evaluacion_m2_m4.ipynb)
