# Experimentos del último sprint

**Proyecto:** pronóstico del flujo de caja libre (FCL) del año siguiente en empresas no financieras registradas en la SMV.
**Tipo de tesis según el catálogo:** Machine Learning con datos tabulares.

## Resumen

| Experimento | Familia | Resultado |
|---|---|---|
| **1. Ablación por grupos de variables** (obligatorio) | Ablación | En dólares, la historia del flujo y las variables macroeconómicas tienen un aporte estable. En soles, ningún grupo alcanza el criterio |
| **2. Entrenamiento con 25 %, 50 %, 75 % y 100 % de las emisoras** (opcional) | Escalabilidad | Pasar de 75 % a 100 % reduce el RMSE 0,81 % en dólares y 0,95 % en soles, por debajo del 1 % fijado como relevante |

**Conclusión.** E1 se mantiene como configuración estable: ningún grupo de variables resultó prescindible. Más empresas reducen el error, pero poco. Ampliar la base con otra bolsa de valores debe probarse primero con un piloto.

## 1. Diseño

**Configuración de referencia.** E1, la mejor configuración estable del sprint anterior. Es un gradient boosting con pérdida absoluta que corrige la persistencia (repetir el FCL del año anterior) con 23 variables.

**Condiciones comunes**

- **Casos:** las mismas 666 observaciones de 2017–2021, 119 en dólares y 547 en soles.
- **Validación cronológica:** cada año se predice con modelos entrenados solo con años anteriores.
- **Hiperparámetros:** los elegidos en el Sprint 09 con validación interna. No se usó la evaluación para ajustarlos.
- **Métricas:** RMSE y MAE, promediados por año. Δ % positivo indica que el error aumenta frente a E1.
- **Control:** E1 reentrenado reproduce las 666 predicciones publicadas.

El [protocolo](PROTOCOLO.md) se registró antes del código y de los resultados. Los años 2017–2021 ya se habían examinado en sprints anteriores, por lo que la evidencia es exploratoria.

## 2. Experimento 1: ablación por grupos de variables

**Pregunta.** ¿Qué aporta cada grupo de variables al desempeño de E1?

**Procedimiento.** Se retira un grupo, se reentrena el modelo y se evalúa en los mismos casos. Un grupo tiene **aporte estable** si al retirarlo el RMSE medio aumenta al menos 1 % y aumenta en al menos 4 de los 5 años.

### Dólares

| Configuración | RMSE | Δ RMSE % | IC 95 % | Δ MAE % | Años en que aumenta el RMSE | Resultado |
|---|---:|---:|---|---:|---:|---|
| **E1 completo (referencia)** | 188.714 | 0,00 | | 0,00 | | |
| Sin estructura y rentabilidad | 189.335 | +0,33 | −1,41 a +1,61 | +0,31 | 3 de 5 | No concluyente |
| Sin generación de caja e inversión | 191.171 | +1,30 | −0,47 a +4,21 | +2,35 | 3 de 5 | No concluyente |
| Sin crecimiento y variaciones | 190.720 | +1,06 | −0,51 a +2,53 | +1,87 | 3 de 5 | No concluyente |
| Sin historia del flujo | 190.617 | +1,01 | −0,38 a +2,90 | +1,74 | 5 de 5 | **Aporte estable** |
| Sin macroeconómicas | 191.417 | +1,43 | +0,23 a +3,30 | +2,52 | 5 de 5 | **Aporte estable** |
| Persistencia (sin modelo) | 192.066 | +1,78 | +0,72 a +4,31 | +4,36 | 5 de 5 | |

### Soles

| Configuración | RMSE | Δ RMSE % | IC 95 % | Δ MAE % | Años en que aumenta el RMSE | Resultado |
|---|---:|---:|---|---:|---:|---|
| **E1 completo (referencia)** | 233.621 | 0,00 | | 0,00 | | |
| Sin estructura y rentabilidad | 233.799 | +0,08 | −0,45 a +1,04 | +0,20 | 3 de 5 | No concluyente |
| Sin generación de caja e inversión | 233.811 | +0,08 | −1,50 a +3,09 | +1,08 | 3 de 5 | No concluyente |
| Sin crecimiento y variaciones | 233.740 | +0,05 | −0,89 a +1,81 | +1,06 | 2 de 5 | No concluyente |
| Sin historia del flujo | 235.692 | +0,89 | +0,14 a +4,17 | +2,01 | 4 de 5 | No concluyente |
| Sin macroeconómicas | 233.735 | +0,05 | −0,87 a +0,32 | −0,21 | 2 de 5 | No concluyente |
| Persistencia (sin modelo) | 236.117 | +1,07 | +0,26 a +5,41 | +3,37 | 4 de 5 | |

RMSE en miles de la moneda indicada. IC: intervalo de confianza por remuestreo de emisoras.

![Efecto de retirar cada grupo de variables](graficos/ablacion_grupos.png)

### Interpretación

- **Ningún grupo es prescindible.** Retirar cualquiera de ellos no redujo el RMSE medio en ninguna moneda.
- **La historia del flujo es el grupo más consistente entre monedas.** Aporta en dólares y es el de mayor efecto en soles, donde queda cerca del umbral (0,89 %).
- **Las variables macroeconómicas aportan en dólares, pero no en soles.** En dólares, la mayor parte de su efecto se observa en 2020 (+4,83 %) y 2021 (+2,19 %).
- **Los efectos son pequeños.** El FCL del año anterior, que se mantiene en todas las variantes, contiene la mayor parte de la información. En dólares, el aporte de la historia del flujo cumple el criterio por poco y su intervalo incluye el cero.
- **Los efectos no se suman**, porque los grupos comparten información.

**Antecedente.** El Sprint 09 ya había retirado cada variable y los bloques financiero y macroeconómico. Este experimento divide el bloque financiero en cuatro grupos. El resultado sin macroeconómicas coincide con el publicado.

## 3. Experimento 2: tamaño del entrenamiento

**Pregunta.** ¿Cuánto se reduce el error al disponer de más empresas?

**Procedimiento.** E1 se entrena con parte de las emisoras, en subconjuntos anidados y con 20 semillas. El beneficio marginal es relevante si el RMSE con el 100 % es al menos 1 % menor que con el 75 %.

| Moneda | Emisoras | Observaciones de entrenamiento | RMSE (± desviación) | Δ RMSE % frente a E1 | Δ MAE % frente a E1 | Semillas que superan a la persistencia |
|---|---:|---:|---:|---:|---:|---:|
| Dólares | 25 % (12) | 73 | 192.727 ± 1.392 | +2,13 | +5,14 | 7 de 20 |
| Dólares | 50 % (23) | 144 | 191.556 ± 1.315 | +1,51 | +3,38 | 14 de 20 |
| Dólares | 75 % (35) | 214 | 190.250 ± 1.349 | +0,81 | +2,03 | 17 de 20 |
| Dólares | **100 % (46)** | 281 | **188.714** | 0,00 | 0,00 | Sí |
| Soles | 25 % (49) | 402 | 235.346 ± 696 | +0,74 | +2,22 | 15 de 20 |
| Soles | 50 % (97) | 800 | 235.834 ± 1.447 | +0,95 | +1,32 | 11 de 20 |
| Soles | 75 % (146) | 1.200 | 235.857 ± 1.319 | +0,96 | +1,03 | 13 de 20 |
| Soles | **100 % (194)** | 1.593 | **233.621** | 0,00 | 0,00 | Sí |

Emisoras y observaciones: promedio de los cinco años.

![Error según la proporción de emisoras](graficos/curva_tamano.png)

### Interpretación

- **El beneficio marginal no alcanza el 1 % en ninguna moneda.** Es de 0,81 % en dólares y 0,95 % en soles.
- **En dólares, el error baja en cada paso.** La base es pequeña y la curva aún no se estabiliza. Aun así, cuadruplicar las emisoras redujo el RMSE solo 2,1 %.
- **En soles, el RMSE no muestra una tendencia clara.** Se mantiene casi igual entre 25 % y 75 %, y la diferencia final es similar a dos desviaciones entre muestras o menor.
- **El MAE sí disminuye en ambas monedas** al aumentar las emisoras: más datos mejoran el error típico más que los errores grandes.

**Implicancia.** Reunir más empresas de otra bolsa podría ayudar sobre todo en dólares, pero estos datos no permiten esperar una reducción grande.

## 4. Conclusiones actualizadas

1. **Se mantiene E1 con sus 23 variables.** Ningún grupo puede retirarse con una mejora demostrada.
2. **El aporte de las variables depende de la moneda.** En dólares contribuyen la historia del flujo y las macroeconómicas. En soles, ningún grupo alcanza el criterio por sí solo.
3. **Se modera la propuesta de ampliar la base con otra bolsa.** La curva muestra un beneficio pequeño con empresas de la misma SMV. Conviene un piloto con pocas emisoras, comparado con E1, antes de una extracción completa.
4. **El resultado del plan de mejoras no cambia.** No se obtuvo una reducción consistente del error en los dos periodos evaluados.

## 5. Limitaciones

- Pocas empresas concentran el error: dos emisoras reúnen más del 80 % del error cuadrático de E1 en cada moneda.
- Los hiperparámetros se eligieron para el modelo completo. Una nueva búsqueda podría favorecer a las variantes reducidas.
- El 100 % es un único conjunto de emisoras, por lo que no tiene desviación entre muestras.
- Las emisoras excluidas del entrenamiento pueden estar entre las evaluadas. La curva combina tener menos empresas con no conocer la historia de algunas.
- La curva no mide qué ocurriría con empresas de otro país, que pueden tener otro comportamiento y otras normas contables.

## 6. Experimentos anteriores del catálogo

Se realizaron en sprints previos y no se cuentan como parte de este:

| Familia | Experimento | Evidencia |
|---|---|---|
| Ablación | Retiro individual de 23 variables y dos bloques en E1 | [Resultados](../sprint_09/experimento_final/importancia_procedimiento_final/importancia_resumen.csv) |
| Sensibilidad y estabilidad | Hiperparámetros con cinco semillas | [Línea C](../mejoras_metodologicas/linea_c_hiperparametros/INFORME.md) |
| Generalización | Evaluación en 2022–2025 | [Plan de mejoras](../mejoras_metodologicas/plan_de_mejoras/plan_de_mejoras.ipynb) |

## 7. Código y evidencia de ejecución

| Elemento | Enlace |
|---|---|
| Código | [src/ultimo_sprint.py](../../src/ultimo_sprint.py) |
| Protocolo previo | [PROTOCOLO.md](PROTOCOLO.md) |
| Registro de ejecución y verificación | [registro_ejecucion.txt](registro_ejecucion.txt) |
| Resultados de la ablación | [Resumen, con Δ por año](salidas/ablacion_resumen.csv) · [Predicciones](salidas/ablacion_predicciones.csv) |
| Resultados de la curva | [Resumen](salidas/curva_resumen.csv) · [Detalle por semilla](salidas/curva_detalle.csv) |
| Plan de despliegue mínimo | [PLAN_DESPLIEGUE.md](PLAN_DESPLIEGUE.md) |

Se ejecutó dos veces en un entorno recién creado y la segunda ejecución coincidió con la primera. Todo el cálculo tarda unos 10 segundos en un equipo de 24 núcleos, sin GPU.

```bash
pip install -r requirements-linea-d.txt matplotlib
python -m src.ultimo_sprint           # ejecuta los experimentos
python -m src.ultimo_sprint --check   # los repite y compara con los resultados guardados
```
