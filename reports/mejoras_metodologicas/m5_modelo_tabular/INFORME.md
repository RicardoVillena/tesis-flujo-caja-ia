# M5. Evaluación de TabICLv2 para pronosticar el FCL

Se evaluó TabICLv2 como modelo fundacional tabular alternativo a TabPFN, según el alcance del plan. El cálculo se hizo en CPU, con el checkpoint oficial de regresión cuya huella fija el protocolo. Se usaron los 23 predictores E1 de las mismas **666 observaciones** no financieras de 2017–2021. Cada ajuste utilizó los objetivos de la misma moneda con años anteriores al evaluado. [Protocolo](protocolo.json) · [Checkpoint oficial de TabICLv2](https://huggingface.co/jingang/TabICL/blob/main/tabicl-regressor-v2-20260212.ckpt)

## Resultados frente a E1

| Moneda | Procedimiento | Cambio del RMSE anual medio | Cambio del MAE anual medio | Años de menor RMSE |
|---|---|---:|---:|---:|
| USD | TabICL, corrección de persistencia | +6,83 % | +10,41 % | 1 de 5 |
| USD | TabICL, FCL relativo al activo | −1,14 % | +3,86 % | 1 de 5 |
| USD | Mezcla fija, 75 % E1 y 25 % TabICL relativo | **−3,28 %** | **−2,49 %** | 2 de 5 |
| PEN | TabICL, corrección de persistencia | +18,46 % | +7,91 % | 1 de 5 |
| PEN | TabICL, FCL relativo al activo | +494,53 % | +587,54 % | 1 de 5 |
| PEN | Mezcla fija, 75 % E1 y 25 % TabICL relativo | +77,54 % | +103,30 % | 1 de 5 |

La regla del Sprint 09 exige reducir el RMSE anual medio al menos 1 %, bajar el RMSE en cuatro de cinco años y conservar o bajar el MAE anual medio. Seis comparaciones por moneda, frente a E1 y a persistencia simple, quedan por debajo de ese criterio. En PEN, **85,97 %** de la suma de errores cuadrados de la formulación relativa se concentra en 2021. Esa concentración se conserva en la evaluación de todas las filas. E1 sigue como referencia vigente. [Comparación por año](salidas/comparaciones_por_anio.csv) · [Resumen de las comparaciones](salidas/comparaciones_resumen.csv) · [Predicciones por fila](salidas/predicciones.csv)

## Reproducción

El cálculo usó TabICL 2.2.0, einops 0.8.2, PyTorch 2.13.0, NumPy 2.5.2, pandas 3.0.5, scikit-learn 1.9.0 y SciPy 1.18.1. Se conserva el entorno de tesis y los paquetes extra se instalaron en un directorio temporal. El checkpoint se abre desde una ruta local después de verificar su SHA-256. [Documentación de TabICL](https://tabicl.readthedocs.io/en/latest/api.html#tabicl.TabICLRegressor) · [Paquete TabICL 2.2.0](https://pypi.org/project/tabicl/2.2.0/)

```bash
python reports/mejoras_metodologicas/m5_modelo_tabular/evaluar.py /ruta/al/tabicl-regressor-v2-20260212.ckpt --check
```
