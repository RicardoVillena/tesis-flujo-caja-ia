# Avance 10. Protocolo de mejora de datos y predicción

## Dataset

Integrar los importes de FCO y CAPEX de los Avances 07–09 con fecha de publicación al 30 de abril de t+1 en dos columnas nuevas. Elegir la publicación documentada más antigua por empresa, ejercicio y moneda. Pasar a miles cuando el informe declara unidades y conservar la precisión. Cuando solo se documenta una de las partidas, se conserva el dato recuperado del Avance 05 como valor de trabajo. Mantener los FCO, CAPEX y FCL de archivo junto a sus versiones. Adjuntar los valores de inflación y PBI contemporáneos disponibles, con sus fechas y fuentes.

## Experimento exploratorio

El universo y las etiquetas de evaluación son los mismos del Sprint 09, 666 pares de la población no financiera con objetivo 2017–2021. El resultado observado sigue siendo el FCL histórico del Sprint 09. Se vuelve a construir cada atributo retrospectivo con datos hasta t. La comparación se restringe a años ya examinados y la prueba histórica 2022–2025 queda fuera del cálculo de métricas. Los insumos del panel general siguen parcialmente pendientes de validación temporal y de unidad absoluta. Los pares con evidencia completa del Avance 09 sirven como piloto documental.

- Comparadores publicados: persistencia y corrección de persistencia con boosting de pérdida absoluta E1.
- Datos del candidato: los 19 atributos financieros E0 y la inflación anual en su publicación fechada, con igual conjunto de columnas en las dos versiones. Evaluar el candidato sobre el panel original y sobre el panel documental para medir el efecto del cambio de datos con el mismo procedimiento. Fijar la población y las etiquetas también durante el entrenamiento y los pliegues internos.
- Regla del candidato: seleccionar una combinación convexa de hasta dos pronósticos. Los pronósticos disponibles son la media retrospectiva, la persistencia, la mediana del FCL corriente y hasta dos rezagos, y tres variantes del boosting absoluto del Sprint 09 con la configuración más simple de su rejilla. Las tres variantes son directa, corrección de persistencia y relativa al activo con un piso dado por el percentil 10 de activos positivos del entrenamiento. Este piso evita denominadores pequeños y se aplica también al reconstruir la escala de la predicción. Las variables financieras conservan sus definiciones.
- Cada combinación usa pesos 0,25, 0,50 o 0,75 además de los pronósticos individuales. Elegir el RMSE medio más bajo en tres años internos de ventana expansiva, sin consultar el objetivo externo durante la selección. En empate numérico se prefiere un pronóstico individual y después el orden fijo del programa. Se vuelve a ajustar en todos los años de entrenamiento anteriores al año objetivo externo.
- Reportar RMSE y MAE anual medio por moneda, cambio absoluto y porcentual, y años con error menor. Reportar todas las comparaciones definidas aun cuando aumente el error. La evaluación de 2017–2021 es exploratoria.

## Contraste posterior al primer resultado

Tras observar el deterioro del ensamble, se evalúa una combinación conservadora con pesos fijos. Se mantiene 75 % del pronóstico publicado de corrección de persistencia E1 del Sprint 09 y se añade 25 % del pronóstico relativo al activo con boosting absoluto E1. Se usa el relativo publicado para el contraste sobre el panel original. Para el contraste documental, se vuelve a ajustar solo el relativo con el panel documental y se conservan los hiperparámetros históricos del relativo por moneda y año. Las cuatro variables macroeconómicas E1 se mantienen tal como se archivaron en el Sprint 09 en ambos contrastes. Esta decisión se tomó después de ver el contraste principal y los mismos años ya se habían examinado. Se reportan ambos contrastes frente al Sprint 09 y entre sí.
