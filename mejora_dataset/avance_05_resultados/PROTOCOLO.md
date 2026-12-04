# Protocolo del Avance 05

**Fecha:** 2 de diciembre de 2026. Protocolo formulado antes de ejecutar los modelos de este avance. Evaluación retrospectiva y exploratoria sobre años ya examinados.

## Reconstrucción

- Generar un derivado del panel 2005–2025 a partir de los XML de flujo conservados en los Avances 02 y 04, verificando sus hashes. Usar la partida `Monto1` del reporte del mismo ejercicio, con clave RPJ literal. Las copias corresponden a la consulta de diciembre de 2026 y carecen de versiones históricas verificadas.
- Completar solo FCO faltante con `3D08ST` cuando el reporte de formato D carece de `3D01ST`. Para las plantillas B y S con familia única usar `3B0401` o `3S0401` para FCO, y `3B0503` o `3S0505` para el CAPEX de inmuebles, muebles y equipos. Exigir coincidencia de ejercicio y un `Monto1` válido. Usar el signo reportado.
- Calcular FCL preliminar cuando ambos componentes estén presentes y CAPEX sea menor o igual a cero, y regenerar ratios, rezagos y objetivos con el procedimiento del proyecto. La elegibilidad mantiene el criterio histórico que invalida FCL con CAPEX positivo y exige el año exacto siguiente en la misma moneda.
- Conservar las cifras existentes, incluida la discrepancia de FCO de J40989 2025 y el caso de escala CD0009 2015–2016. Dejar vacías las cuentas ausentes. Los ceros explícitos y los códigos de CAPEX ya presentes conservan su tratamiento. El CAPEX sigue siendo una aproximación basada en las cuentas reportadas y su alcance puede variar por plantilla.
- Medir completitud de FCO, CAPEX y FCL, filas con cambios y pares supervisados elegibles, tanto globalmente como para el universo no financiero del Sprint 09. Publicar la procedencia de cada cambio y medir la nueva cobertura por cohorte y moneda.

## Pronóstico

El origen de pronóstico supone disponibles los estados anuales de t para predecir FCL de t+1. Las fechas de publicación y las versiones disponibles históricamente siguen pendientes de acreditar. Reproducir las variables macroeconómicas E1 tal como se usaron en Sprint 09. Excluir las revisiones observadas en t+1 y los indicadores retrospectivos de los predictores.

- **Comparación principal.** Usar los mismos pares, objetivos, monedas, años 2017–2021, población no financiera, fórmula de cambio respecto de persistencia e hiperparámetros por año y moneda de `persistencia|boosting_abs:E1` del Sprint 09. Entrenar la línea base y el derivado sobre las mismas filas históricas elegibles del panel original, con objetivo estrictamente anterior al año evaluado. Ajustar ambos en el mismo entorno y verificar la reproducción de la referencia publicada. Mantener fijas las etiquetas en ambas muestras.
- **Sensibilidad de entrenamiento.** Ampliar solo el entrenamiento del modelo derivado con los pares que ahora tienen una etiqueta válida. Preservar los hiperparámetros y los pares y etiquetas de evaluación de la comparación principal. Medir el efecto incremental de los pares añadidos.
- **Referencias simples.** Comparar también contra persistencia original y persistencia con datos recuperados, ambas con respaldo de media del objetivo de su entrenamiento sobre la muestra histórica común.
- Medir RMSE y MAE por año, promedio simple de los cinco valores anuales por moneda, cambio absoluto, reducción porcentual `100 × (referencia − candidato) / referencia` y recuento de años con menor error. Evaluar el modelo original, los dos ajustes con datos recuperados y las referencias sobre las mismas 666 etiquetas. Medir también cuántas filas evaluadas tienen cambios en atributos E1 o en el FCL disponible en t. Reportar todos los resultados.

## Análisis complementario tras la primera ejecución

El procedimiento con hiperparámetros congelados elevó el error medio en ambas monedas. Quedó abierta la posibilidad de que la configuración elegida para el panel original no se adapte al recuperado. Se añade un único contraste exploratorio sobre el entrenamiento ampliado. Para cada moneda y año externo se elige la configuración con la misma rejilla, tres pliegues internos expansivos y regla de selección por RMSE del Sprint 09. Los años externos se usan para puntuar el ajuste correspondiente después de seleccionar sus hiperparámetros, y se conservan las 666 etiquetas históricas. Se contrasta contra el modelo ampliado con configuración congelada, el modelo original y la persistencia original. La decisión de añadir este análisis se tomó tras ver la comparación principal y sus resultados mantienen carácter exploratorio.
