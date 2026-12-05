# M6. Separación de mineras y precios de materias primas: protocolo preregistrado

**Fecha:** 5 de diciembre de 2026. Este protocolo se registra en un commit anterior al código del experimento y a cualquier resultado.

## 1. Pregunta

El error de E1 en 2017–2021 se concentra en emisoras ligadas a materias primas. En dólares, las mineras explican el 93,2 % del error cuadrático, y Cerro Verde y Southern Perú (cobre) explican el 81,9 %. En soles, Shougang Hierro Perú explica el 45,6 %. El experimento responde dos preguntas:

1. ¿Reduce el error añadir variables exógenas de precios internacionales de materias primas?
2. ¿Reduce el error estimar modelos separados para mineras y no mineras?

El experimento responde a una recomendación del asesor. La separación por sector ya se probó en el Sprint 06 y en M3 sin mejora, y aquí se evalúa de nuevo con un modelo alternativo.

## 2. Carácter

**Exploratorio.** Los años 2017–2021 ya se examinaron. Los grupos y las variables se definieron después de conocer dónde se concentra el error, de modo que cualquier mejora puede estar sobreestimada por sesgo de selección. La prueba 2022–2025 no se usa. La confirmación corresponde al ejercicio 2026.

## 3. Datos y población

- Las mismas 666 observaciones de la población no financiera del Sprint 09 (119 en dólares y 547 en soles), años objetivo 2017–2021, con la formulación de corrección de la persistencia.
- Ventanas expansivas: cada año objetivo se predice con modelos entrenados solo con años objetivo anteriores, por moneda.
- **Hiperparámetros fijos:** se reutilizan las configuraciones seleccionadas en el Sprint 09 para cada moneda y año (`configuraciones_seleccionadas.csv`). No hay búsqueda nueva de hiperparámetros.
- **Precios:** promedios anuales nominales en dólares del Pink Sheet del Banco Mundial (`fuente/CMO-Historical-Data-Annual.xlsx`, SHA-256 en `fuente/descargas.jsonl`): cobre, oro, plata, zinc, estaño, mineral de hierro, roca fosfórica y crudo promedio.
- **Asignación de materia prima:** `mapeo_materias_primas.csv`, con un producto principal por emisora y su grado de certeza. Las emisoras ausentes de la tabla no tienen precio asociado.

## 4. Variables exógenas

Para una fila de la emisora *i* en el ejercicio *t* (origen del pronóstico de t+1), con P el precio anual de su materia prima:

| Variable | Definición | Uso |
|---|---|---|
| `var_precio_t` | ln(P_t / P_{t−1}) | Disponible al corte: el promedio anual de t se conoce en enero de t+1 |
| `exposicion_precio_t` | `var_precio_t` × TotalIngreso(t) | Disponible al corte; traslada la variación del precio a la escala monetaria de la emisora |
| `var_precio_t1` | ln(P_{t+1} / P_t) | **Oráculo, no disponible al pronosticar** |
| `exposicion_precio_t1` | `var_precio_t1` × TotalIngreso(t) | **Oráculo, no disponible al pronosticar** |

Las emisoras sin materia prima asignada toman valor 0. Si falta TotalIngreso(t), la exposición queda vacía y se trata como cualquier faltante del modelo.

Las variantes con oráculo **no son pronósticos válidos**. Solo miden el techo: cuánto error podría explicar el precio si se conociera de antemano.

## 5. Procedimientos

Para cada algoritmo:
- **Boosting E1:** HistGradientBoosting con pérdida absoluta y las configuraciones del Sprint 09.
- **Ridge E1 (modelo alternativo):** mediana, StandardScaler y Ridge con el alfa del Sprint 09. Al ser lineal, puede extrapolar el efecto del precio, cosa que los árboles no hacen.

| Código | Modelo | Variables |
|---|---|---|
| G0 | General, un modelo por moneda | 23 de E1 |
| G1 | General | E1 + `var_precio_t` + `exposicion_precio_t` |
| S0 | Separado: mineras (`TipoSector` = MINERAS) y no mineras, por moneda | 23 de E1 |
| S1 | Separado | E1 + exógenas de t |
| G1_oraculo | General | E1 + exógenas de t y de t+1 |
| S1_oraculo | Separado | E1 + exógenas de t y de t+1 |

**Regla de respaldo para la separación:** si un subgrupo tiene menos de 30 filas de entrenamiento en un pliegue, sus filas se predicen con el modelo general de la misma variante. El número de casos se reporta.

G0 con boosting debe reproducir exactamente las predicciones publicadas de E1. Si no las reproduce, el experimento se detiene.

## 6. Comparaciones y regla

- **Referencia principal:** E1 publicado (`persistencia|boosting_abs:E1`). También se compara con la persistencia.
- **Regla de sustitución, la misma de todo el proyecto:** RMSE anual medio al menos 1 % menor, RMSE menor en al menos 4 de 5 años y MAE anual medio no mayor, en la misma moneda.
- **Sensibilidad predefinida:** repetir las comparaciones sin la emisora con mayor error cuadrático de la persistencia en cada moneda, con las predicciones ya fijadas.
- **Descriptivo:** métricas solo en las filas mineras.

## 7. Qué se informará

Todos los procedimientos y comparaciones anteriores, cumplan o no la regla. Las variantes con oráculo se presentan aparte y con la advertencia de que no son pronósticos.
