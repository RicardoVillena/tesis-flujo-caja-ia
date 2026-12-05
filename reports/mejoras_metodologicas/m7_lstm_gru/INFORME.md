# M7. Piloto de redes recurrentes LSTM y GRU

**Las redes LSTM y GRU no superaron a E1 ni a la persistencia.** Su error fue mayor en ambas monedas, sobre todo en el MAE. Combinadas con E1 (75/25), el resultado fue prácticamente igual al de E1.

[Protocolo preregistrado](PROTOCOLO.md) (commit `e902f15`, anterior al código y a los resultados) · [Código](../../../src/m7_lstm_gru.py)

## Diseño

Se evaluaron las mismas 666 observaciones no financieras de 2017–2021 (119 en dólares y 547 en soles), con ventanas expansivas por moneda y la formulación de E1: la red pronostica el cambio del FCL respecto de la persistencia. Cada observación se representa con la secuencia de los cuatro ejercicios t−3 a t de la emisora. Cada paso contiene seis partidas monetarias, el apalancamiento, cuatro variables macroeconómicas y un indicador de presencia del año. Cada red tiene una capa de 16 unidades, se entrenó con pérdida absoluta durante 150 épocas, y la predicción es el promedio de cinco semillas. Nada se ajustó después de ver los resultados.

En promedio, las secuencias de entrenamiento tuvieron 3,0 a 3,4 de los 4 años presentes, lo que confirma las series cortas y con huecos del panel.

## Resultados

| Moneda | Procedimiento | Referencia | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
|---|---|---|---:|---:|---:|---|
| Dólares | LSTM | E1 | +3,65 | +7,28 | 1 | No |
| Dólares | GRU | E1 | +5,04 | +8,40 | 2 | No |
| Dólares | 75 % E1 + 25 % LSTM | E1 | −0,09 | +0,10 | 3 | No |
| Dólares | 75 % E1 + 25 % GRU | E1 | +0,72 | +0,74 | 2 | No |
| Dólares | LSTM | Persistencia | +1,84 | +2,80 | 1 | No |
| Dólares | GRU | Persistencia | +3,21 | +3,87 | 2 | No |
| Soles | LSTM | E1 | +1,09 | +4,40 | 3 | No |
| Soles | GRU | E1 | +0,41 | +6,44 | 3 | No |
| Soles | 75 % E1 + 25 % LSTM | E1 | −0,01 | −0,27 | 3 | No |
| Soles | 75 % E1 + 25 % GRU | E1 | −0,21 | −0,02 | 3 | No |
| Soles | LSTM | Persistencia | +0,02 | +0,99 | 2 | No |
| Soles | GRU | Persistencia | −0,65 | +2,97 | 2 | No |

**Sensibilidad sin la emisora dominante** (Cerro Verde en dólares, Shougang en soles). Ninguna variante cumplió la regla. La mezcla 75/25 con LSTM en dólares redujo el RMSE en 0,98 % con 4 de 5 años favorables, por debajo del umbral del 1 %.

## Interpretación

1. **La evidencia confirma el argumento de viabilidad.** Con series de pocos años y huecos frecuentes, las redes recurrentes no disponen de trayectorias suficientes para aprender dinámicas que el boosting no capture ya con los rezagos explícitos de E1.
2. **En dólares, las redes son peores que repetir el FCL del año anterior.** Con 234 a 330 filas de entrenamiento, el modelo secuencial se sobreajusta.
3. **La combinación con E1 no aporta.** Su efecto queda dentro de ±0,7 % del RMSE de E1.

## Limitaciones

- Una sola arquitectura fija por tipo de red, sin búsqueda de hiperparámetros. Es intencional, para no sobreajustar a los años de evaluación ya examinados, pero no descarta que otra configuración rinda distinto.
- Los datos trimestrales (propuesta A4) darían secuencias más largas. No están disponibles en el panel actual.

## Reproducción

```bash
python -m src.m7_lstm_gru --check   # requiere PyTorch (CPU); unos 2 minutos
```

[Comparaciones](salidas/comparaciones_resumen.csv) · [Por año](salidas/comparaciones_anuales.csv) · [Sin emisora dominante](salidas/comparaciones_sin_emisora_dominante.csv) · [Pliegues](salidas/pliegues.csv)
