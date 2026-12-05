# M8. Simulación Monte Carlo de la distribución del FCL: protocolo preregistrado

**Fecha:** 5 de diciembre de 2026. Este protocolo se registra en un commit anterior al código y a cualquier resultado.

## 1. Motivación

El plan de tesis propone una simulación Monte Carlo para cuantificar la incertidumbre y el riesgo de cola. M2 obtuvo intervalos a partir de cuantiles de residuos. M8 simula la **distribución completa** del FCL del año siguiente, lo que permite:

1. Evaluar la distribución con una regla de puntuación propia, el CRPS (*continuous ranked probability score*).
2. Estimar la **probabilidad de FCL negativo** de cada emisora, insumo de la regla de priorización para el accionista propuesta en `alineacion_tesis/PROPUESTA_OBJETIVOS.md`.

## 2. Carácter

**Exploratorio.** Años objetivo 2017–2021, ya examinados. La prueba 2022–2025 no se usa. M8 no modifica el pronóstico puntual de E1.

## 3. Datos

- Las mismas 666 observaciones no financieras de 2017–2021 (119 en dólares y 547 en soles).
- Predicciones fuera de muestra de E1 y de la persistencia de 2014–2021, tomadas de `m2_m4_validacion/salidas/predicciones.csv`. Las de 2014–2016 son el calentamiento de M2.
- **Calibración:** para cada año objetivo y moneda se usan los residuos de los **tres años objetivo anteriores**, igual que en M2. Nunca se usan residuos del año evaluado ni posteriores.

## 4. Simulación

Para cada observación *i* con centro ŷ_i (pronóstico puntual), se generan **10.000 escenarios** con semilla fija:

| Método | Escenario |
|---|---|
| **Bootstrap escalado** (principal) | ŷ_i + r_j · √(A_i / A_j), con *j* elegido al azar en la calibración, r_j el residuo y A el activo de origen |
| **Normal escalada** (contraste) | ŷ_i + σ · √A_i · z, con z ~ N(0, 1) y σ la desviación típica de r_j / √A_j en la calibración |

El escalado por el activo replica el método que mejor puntuó en M2.

Centros evaluados: **E1** (principal) y **persistencia** (referencia).

## 5. Medidas

- Cobertura y amplitud media de los intervalos centrales al 80 %, 90 % y 95 %, a partir de los cuantiles de los escenarios.
- CRPS medio, con el estimador muestral sobre los 10.000 escenarios.
- Probabilidad de FCL negativo, P(FCL < 0) = proporción de escenarios negativos. Se evalúa con la puntuación de Brier y el AUC. La referencia es la frecuencia de FCL negativos en los años de calibración de la misma moneda.

## 6. Comparaciones predefinidas

| Candidato | Referencia | Medida |
|---|---|---|
| Bootstrap escalado con centro E1 | Bootstrap escalado con centro persistencia | CRPS |
| Bootstrap escalado con centro E1 | Normal escalada con centro E1 | CRPS |
| P(FCL < 0), bootstrap con centro E1 | Frecuencia histórica de negativos | Brier |

**Criterio de mejora:** media anual menor y mejor resultado en al menos cuatro de los cinco años, por moneda. Se informan todos los resultados, cumplan o no el criterio.
