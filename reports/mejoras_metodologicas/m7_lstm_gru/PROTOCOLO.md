# M7. Piloto de redes recurrentes LSTM y GRU: protocolo preregistrado

**Fecha:** 5 de diciembre de 2026. Este protocolo se registra en un commit anterior al código y a cualquier resultado.

## 1. Motivación

El plan de tesis propone redes LSTM para pronosticar trayectorias de flujos. Hasta ahora se habían excluido por un argumento de viabilidad: series de 5 a 21 años por empresa, con huecos (`viabilidad_pendientes.md` §1). Este piloto las evalúa empíricamente, en las mismas condiciones que E1, para sustituir ese argumento por evidencia.

## 2. Carácter

**Exploratorio.** Los años 2017–2021 ya se examinaron. La arquitectura y el entrenamiento se fijan aquí y no se ajustan tras ver resultados. La prueba 2022–2025 no se usa.

## 3. Datos y evaluación

- Las mismas 666 observaciones no financieras de 2017–2021 (119 en dólares y 547 en soles), con ventanas expansivas por moneda: cada año objetivo se predice con un modelo entrenado solo con años objetivo anteriores.
- **Formulación:** la misma de E1, corrección de la persistencia. La red pronostica el cambio FCL(t+1) − base(t), con base(t) definida igual que en E1, y la predicción final es base(t) + cambio pronosticado.
- **Secuencia de entrada:** los cuatro ejercicios t−3, t−2, t−1 y t de la misma emisora, moneda y segmento temporal, tomados del panel completo (solo información disponible en t). Cada paso contiene:
  - FCO, CAPEX válido (≤ 0), FCL válido, ActivoTotal, TotalIngreso y UtilidadNeta;
  - pasivo/activo;
  - inflación, tipo de cambio, tasa de referencia y crecimiento del PBI del año;
  - un indicador de presencia del año. Los años ausentes toman valor 0 con presencia 0.
- **Escalado** (ajustado solo con el entrenamiento de cada pliegue): las variables monetarias se transforman con asinh(x / s), donde s es la mediana de |x| en el entrenamiento. Pasivo/activo se recorta a los percentiles 1 y 99 y se estandariza, y las macroeconómicas se estandarizan. Los faltantes dentro de un año presente toman 0 tras escalar.
- **Objetivo escalado:** cambio / e, donde e es el percentil 75 de |cambio| en el entrenamiento, igual que en la Línea D.

## 4. Arquitectura y entrenamiento (fijos)

| Elemento | Valor |
|---|---|
| Arquitecturas | LSTM y GRU, 1 capa, 16 unidades ocultas, salida lineal sobre el último estado |
| Pérdida | Absoluta (L1), coherente con la pérdida de E1 |
| Optimizador | Adam, tasa 0,001, decaimiento de pesos 0,0001 |
| Entrenamiento | 150 épocas, lotes de 64, sin detención temprana |
| Semillas | 5 (0 a 4); la predicción es el promedio de las cinco redes |
| Reproducibilidad | PyTorch CPU con algoritmos deterministas y un hilo |

## 5. Procedimientos y comparaciones

| Código | Descripción |
|---|---|
| LSTM | Red LSTM sola |
| GRU | Red GRU sola |
| E1_LSTM_75_25 | 75 % E1 publicado + 25 % LSTM |
| E1_GRU_75_25 | 75 % E1 publicado + 25 % GRU |

Cada procedimiento se compara con E1 publicado (`persistencia|boosting_abs:E1`) y con la persistencia, con la regla del proyecto: RMSE anual medio al menos 1 % menor, RMSE menor en al menos 4 de 5 años y MAE anual medio no mayor. Se repite sin la emisora con mayor error cuadrático de la persistencia en cada moneda. Se informan todos los resultados.
