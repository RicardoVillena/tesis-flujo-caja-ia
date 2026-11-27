# Plan de mejora del pronóstico de FCL preliminar a un año

## Resumen ejecutivo

El candidato con mejor respaldo en la población objetivo es la **corrección de la persistencia con HistGradientBoosting de pérdida absoluta y atributos financieros y macroeconómicos (E1)**. En 2017–2021 reduce el RMSE anual medio de 192.066,28 a 188.714,03 en dólares (−1,75 %, mejora en cinco de cinco años) y de 236.116,91 a 233.620,76 en soles (−1,06 %, mejora en cuatro de cinco). También disminuye el MAE anual medio en 4,17 % y 3,26 %, respectivamente. Los márgenes provienen de años previamente examinados y de una búsqueda entre 36 candidatos por moneda. La prueba histórica 2022–2025 también fue examinada en Sprint 06 e IA07. La superioridad sigue pendiente de confirmación independiente. [Métricas finales][final-m] · [Comparaciones finales][final-c] · [IA07][ia]

La intervención prioritaria es reconstruir una versión de los estados SMV con unidades, signos y fechas de publicación acreditados. Los errores están muy concentrados. En el candidato E1, el sector minero representa el 93,15 % del error cuadrático en dólares, y minería e industria suman el 90,58 % en soles. A continuación se propone modelar por separado los cambios del flujo operativo y del CAPEX, incorporar devengos y contrastar un bloque pequeño de precios de metales ponderados por exposición histórica. El panel trimestral se justifica como piloto con el mismo horizonte anual. La búsqueda adicional se concentra en el boosting que ya mostró señal. IA07 indica que regularizar Ridge fue más importante que cambiar de muestreador. [Predicciones finales][final-p] · [Clasificación por fila][cla] · [Auditoría de unidades][uni] · [IA07][ia]

El criterio propuesto es superar a la persistencia y al candidato vigente en las mismas filas, sin deteriorar el MAE y con mejoras repartidas entre cohortes temporales. Se congelarán antes de la prueba confirmatoria el corte informativo, la selección y las métricas. Si las mejoras de datos, atributos y ajuste no sostienen una ventaja sobre persistencia en una moneda, se abrirá allí una comparación acotada de algoritmos alternativos. Los intervalos se evaluarán por cobertura y amplitud. El estudio mantiene como etiqueta el FCL preliminar y reserva una eventual valoración DCF para una validación posterior de la definición financiera. [Protocolo final][final-pro] · [Alineación con la tesis][alin]

## 1. Diagnóstico de los resultados obtenidos

### Alcance de la revisión

Se leyeron las ocho ramas locales mediante sus referencias Git, sin cambiar de rama. Siete comparten la punta `8404fce` (`main`, `eda-2005-2025`, `feature-engineering`, `feature-engineering-semana5-presentacion`, `sprint-06-data-modeling`, `sprint-07-clasificacion-sectorial` y `sprint-08-auditoria-calidad`). `sprint-09-variantes-importancia` está en `32d459a` y contiene el antecedente `6eeac16`, el cierre del Sprint 09 y la revisión de IA07. La evidencia son las referencias en `.git` (`git for-each-ref`, `git log 8404fce..32d459a`) y el [antecedente preservado][ant]. El único cambio previo sin commit estaba en `metadata.kernelspec` de [`notebooks/02_feature_engineering.ipynb`](../notebooks/02_feature_engineering.ipynb), según el diff. Se inspeccionaron los CSV de `data/processed/`, los informes y protocolos, las fuentes de `src/`, los notebooks y el plan de tesis en PDF. El estado actual de Wilcoxon en IA07 se toma del [CSV agregado][ia-agg] y del informe actualizado, debido a que la [auditoría general](auditoria_avance_general.md) describe una revisión anterior.

### Datos, población y etiqueta

| Elemento | Resultado comprobado | Archivo fuente |
|---|---|---|
| Panel anual | 4.221 filas empresa–ejercicio, 336 RPJ, 68 columnas, ejercicios 2005–2025. Dólares (`D lares`) 524 filas / 56 RPJ. Soles 3.697 / 315. El conteo por moneda permite que un RPJ aparezca en ambas. | [Panel integrado][panel] · [Auditoría sectorial][sec] |
| Elegibilidad y partición general | 3.560 filas / 309 RPJ. Entrenamiento: 2.869 / 302, años objetivo 2006–2021. Prueba histórica: 691 / 187, años objetivo 2022–2025. Dólares: 353 / 49 y 92 / 26. Soles: 2.516 / 269 y 599 / 161. Los RPJ se cuentan distintos dentro de cada grupo. | [Panel integrado][panel] · [Sprint 06][s6] · [Auditoría de atributos][s8-a] |
| Sectores SMV | Filas del panel por `TipoSector`: DIVERSOS 1.134, INDUSTRIALES 846, SERVICIOS PUBLICOS 483, MINERAS 403, BANCOS 393, SEGUROS 340, AGRICOLAS 273, FINANCIERAS 258, A.F.P. 85 e INDUSTRIALES DEL TRABAJO 6. | [Panel integrado][panel] |
| Cobertura documental alternativa | Damodaran Fase 3: 463 de 4.221 filas clasificadas en 16 industrias, 13 empresas con clasificación completa, 45 parciales y 278 pendientes. Las filas elegibles clasificadas son 331 de entrenamiento y 97 de prueba. | [Auditoría Fase 3][sec] · [Elegibilidad sectorial][sec-el] |
| Población objetivo del experimento final | Regla SMV: se excluyen BANCOS, SEGUROS, FINANCIERAS y A.F.P. (1.076 filas brutas de 74 empresas, todas en soles). Se conservan 78 emisores dudosos de DIVERSOS, con 460 filas de entrenamiento. Elegibles: entrenamiento 2.266 filas / 233 RPJ (USD 353 / 49, PEN 1.913 / 200) y prueba histórica 469 / 128 (USD 92 / 26, PEN 377 / 102). Ventanas externas usadas: 119 filas de 30 RPJ en dólares y 547 de 128 en soles, con años objetivo 2017–2021. | [Alineación][alin] · [Clasificación por fila][cla] · [Concentración final][final-e] |
| Etiqueta y escala | `FCL_preliminar(t+1) = FCO(t+1) + CAPEX_reportado(t+1)` de la misma RPJ y ejercicio siguiente exacto. Se excluye CAPEX positivo y se exige moneda consistente entre t y t+1, sin imputar etiquetas. El monto queda en la unidad reportada en cada moneda. Los XML de balance identifican moneda, pero carecen de campo de escala. Tampoco se ha acreditado una escala común entre balance y flujos. Se trata de un indicador preliminar de caja para pronóstico, con la validación como FCFF pendiente. | [Construcción de atributos][fe] · [Auditoría de atributos][s8-a] · [Auditoría de unidades][uni] |

### Qué se probó

| Etapa | Diseño y resultados relevantes | Archivo fuente |
|---|---|---|
| Sprint 06 | Ridge α=1 con mediana y StandardScaler, por moneda. E0/E1/E2 con 19/23/26 predictores. Sensibilidades con externos t−1 y RobustScaler. Con regularización posterior se probaron α=0,1/1/10/100/1.000/10.000, clipping de ratios p1–p99 y especificaciones con/sin niveles de t y rezago de externos. Cuatro ventanas expansivas, dos en bancos. La política sectorial seleccionada pasó, frente a Ridge E0, de RMSE 804.755,46 a 323.976,81 en dólares y de 1.424.709,07 a 2.118.786,26 en soles. | [Experimentos][s6] · [Mejoras][s6-mej] · [Métricas del baseline](sprint_06/resultados_experimentos.csv) |
| Sprint 08 | Ablación individual a α=1 y revisión temporal anidada. Ridge reducido cambió el RMSE anual medio −2,73 % en dólares (mejoró en un año) y 0,00 % en soles. Se conservaron los 26 atributos. Ridge probó α = 0,1/1/10/100/1.000/10.000/100.000/1.000.000. Elastic Net probó α ∈ {0,001; 0,01; 0,1; 1}, `l1_ratio` ∈ {0,1; 0,5; 0,9}, objetivo estandarizado, máximo 10.000 iteraciones y tolerancia 0,0001. Boosting cuadrático probó 8 combinaciones, descritas abajo. | [Cierre Sprint 08][s8] · [Configuración][s8-conf] · [Ablación revisada](sprint_08/ablacion_revision/decision_final.csv) |
| Sprint 09 y alineación | E0 financiero (19), E1 E0 + inflación, tipo de cambio, tasa y crecimiento del PBI (23), E2 E1 + rentabilidad, volatilidad y monto agregado bursátil (26), E3 E0 + bursátiles (22), E4 eliminación interna hacia atrás (hasta cinco retiradas), y E1–E3 con externos rezagados. El bloque financiero contiene razones, crecimientos, rezagos 1–3 y volatilidad previa de FCO/FCL. E4 empeoró 7,91 % frente a E2 con Ridge en dólares. En la población no financiera se probaron también E0T/E2T con ln(activo) y una sensibilidad de clasificación por CIIU. Las variantes directas pierden frente a persistencia en ambas monedas. | [Sprint 09][s9] · [Alineación][alin] |
| Experimento final | 3 formulaciones: directa, cambio respecto a `base(t)`, y FCL(t+1)/activo(t). `base(t)` es FCL(t) válido o, si falta, la media del entrenamiento del pliegue. Media histórica = media de etiquetas del entrenamiento del pliegue. E0–E3, Ridge con la rejilla del Sprint 08 e HistGradientBoosting cuadrático o absoluto: profundidad {2, 3}, iteraciones {100, 300}, L2 {0, 10}, tasa 0,05, mínimo 20 por hoja, semilla 0 y `early_stopping=False`. Se minimiza RMSE monetario tras reconstruir, en los tres años internos previos con al menos ocho años de historia. Son 38 procedimientos por moneda, incluidas las dos referencias. | [Protocolo final][final-pro] · [Ajustes por pliegue][final-h] |
| IA07 | Ridge SVD, cuatro especificaciones por cada una de cuatro cohortes, 16 estudios. Random Search vs. Optuna TPE con α log-uniforme [0,01; 10.000.000], StandardScaler/RobustScaler, recorte de ratios ninguno/p01–p99/p05–p95. 60 ensayos por semilla, 20 semillas por método, 19.200 ensayos por método. Primeros 10 ensayos pareados idénticos y una semilla evaluada en prueba. Mediana del RMSE de validación cae 51 % al regularizar frente a α=1. La mejora de TPE frente a la rejilla fue inferior a 1,5 % en cada estudio. A 60 ensayos, solo 1 de 16 estudios sostiene la diferencia pareada tras Holm. En prueba, TPE ganó 8 estudios, Random Search 7 y empataron en uno. | [Informe IA07][ia] · [Comparación agregada][ia-agg] · [Configuraciones congeladas](ia07/seleccion_congelada.csv) |

**Ajustes efectivos del candidato final E1.** En orden 2017–2021, la tupla (profundidad, iteraciones, L2) es (2, 100, 0), (2, 300, 10) y (3, 300, 10) en los tres años siguientes en dólares. En soles es (3, 300, 10) en los cuatro primeros años y (2, 300, 0) en 2021. La unidad de comparación es el procedimiento de selección temporal. [Ajustes por pliegue][final-h]

### Métricas frente a las referencias

**Experimento final, población no financiera, años objetivo 2017–2021.** RMSE y MAE son medias simples de las métricas anuales. Se calculó R² concatenado a partir de las predicciones archivadas, como 1 − SSE/SST con la media de los valores reales del conjunto externo de cada moneda. Es descriptivo y utiliza otra agregación que los errores medios anuales. Errores en unidades reportadas, redondeados a dos decimales. [Métricas finales][final-m] · [Predicciones finales][final-p]

| Moneda (n) | Procedimiento | RMSE anual medio | MAE anual medio | R² concatenado |
|---|---|---:|---:|---:|
| Dólares (119) | Media histórica | 288.695,50 | 151.261,37 | −0,006929 |
| Dólares (119) | Persistencia | 192.066,28 | 89.316,41 | 0,569224 |
| Dólares (119) | Corrección absoluta E0 | 191.344,22 | 87.996,00 | 0,568962 |
| Dólares (119) | **Corrección absoluta E1** | **188.714,03** | **85.587,75** | 0,579945 |
| Dólares (119) | Corrección absoluta E3 | 190.037,75 | 87.490,47 | 0,575768 |
| Dólares (119) | Relativa, boosting cuadrático E1 | 171.286,33 | 87.015,22 | 0,642496 |
| Soles (547) | Media histórica | 295.516,02 | 108.587,30 | −0,017570 |
| Soles (547) | Persistencia | 236.116,91 | 77.871,54 | 0,302654 |
| Soles (547) | Corrección absoluta E0 | 235.340,18 | 75.841,40 | 0,312773 |
| Soles (547) | **Corrección absoluta E1** | **233.620,76** | **75.331,16** | 0,323138 |
| Soles (547) | Corrección absoluta E3 | 234.934,11 | 75.741,17 | 0,319603 |

E1 supera a la media histórica en RMSE/MAE en 34,63 %/43,42 % en dólares y 20,94 %/30,63 % en soles. Frente a persistencia, las reducciones exactas redondeadas a cuatro decimales son 1,7454 %/4,1747 % y 1,0572 %/3,2623 %. El peor año en soles empeora el RMSE 7,5437 %. El criterio exploratorio exige al menos 1 % de reducción de RMSE, cuatro de cinco años favorables y MAE no mayor. E3 también cumple en dólares (−1,0562 % de RMSE, cuatro de cinco). La formulación relativa E1 logra el menor RMSE observado en dólares (−10,8192 %), con dos de cinco años favorables y un peor año de +22,0060 %, además de la escala sin acreditar. Las 312 comparaciones del protocolo aumentan el riesgo de selección. [Comparaciones finales][final-c] · [Resumen técnico][final-t]

**IA07, prueba histórica 2022–2025.** RMSE, MAE y R² concatenados, redondeados a dos, dos y seis decimales. Se muestran ganadores seleccionados en validación y referencias. La cohorte «no bancaria» elimina únicamente BANCOS, por lo que conserva otros sectores financieros y difiere de la población objetivo final. [Métricas de prueba IA07][ia-m] · [Conteos de cohortes](sprint_06/mejoras/conteos_muestra.csv)

| Moneda/cohorte (n) | Procedimiento | RMSE | MAE | R² |
|---|---|---:|---:|---:|
| Dólares, todas (92) | Media de entrenamiento | 464.780,61 | 225.128,72 | −0,010829 |
| Dólares, todas (92) | Persistencia | 345.072,95 | 150.235,04 | 0,442810 |
| Dólares, todas (92) | Ridge Random Search | 316.367,47 | 144.246,73 | 0,531656 |
| Dólares, todas (92) | Ridge TPE | 310.895,29 | 138.871,66 | 0,547717 |
| Soles, todas (599) | Media de entrenamiento | 907.106,08 | 310.160,20 | −0,009454 |
| Soles, todas (599) | Persistencia | 1.204.777,09 | 346.717,32 | −0,780672 |
| Soles, todas (599) | Ridge Random Search | 1.527.178,79 | 397.474,63 | −1,861213 |
| Soles, todas (599) | Ridge TPE | 1.539.277,80 | 399.017,76 | −1,906728 |
| Soles, no bancaria (517) | Media de entrenamiento | 389.050,96 | 177.588,98 | −0,038122 |
| Soles, no bancaria (517) | Persistencia | 377.176,59 | 134.273,13 | 0,024281 |
| Soles, no bancaria (517) | Ridge Random Search | 280.231,07 | 119.576,83 | 0,461201 |
| Soles, no bancaria (517) | Ridge TPE | 276.267,79 | 122.826,33 | 0,476525 |
| Soles, bancaria (82) | Media de entrenamiento | 2.231.691,38 | 1.198.726,23 | −0,000046 |
| Soles, bancaria (82) | Persistencia | 3.115.421,39 | 1.686.145,10 | −0,948881 |
| Soles, bancaria (82) | Ridge Random Search | 5.890.436,22 | 4.472.641,35 | −5,967012 |
| Soles, bancaria (82) | Ridge TPE | 5.528.767,85 | 4.139.118,36 | −5,137738 |

En Sprint 08, sobre toda la población, los RMSE anuales medios de media, persistencia, Ridge, Elastic Net y boosting fueron 288.695,50 / 192.066,28 / 247.884,60 / 259.556,35 / 234.080,70 en dólares (119 filas) y 933.387,08 / 1.310.531,50 / 919.862,14 / 943.621,64 / 911.069,06 en soles (829 filas). Al aplicar el filtro no financiero en Sprint 09, la persistencia pasa a tener el menor RMSE en soles entre las referencias y las formulaciones directas. Por eso las cifras globales de soles y los resultados de IA07 no estiman el rendimiento del procedimiento final. [Métricas Sprint 08](sprint_08/comparacion_modelos/resumen_procedimientos.csv) · [Alineación][alin]

### Concentración del error y limitaciones prioritarias

Las cuotas son porcentajes de SSE sobre todas las predicciones externas de la moneda. Los agregados sectoriales se recalcularon uniendo predicciones y clasificación por `id_fila`. [Predicciones finales][final-p] · [Clasificación por fila][cla] · [Concentración por empresa][final-e] · [Auditoría de unidades][uni]

| Moneda | Persistencia | Corrección absoluta E1 |
|---|---|---|
| Dólares | Cerro Verde (CM0006) 59,94 %, Southern y Buenaventura completan un 89,27 % de SSE; MINERAS 92,40 %. | Cerro Verde 60,88 %, tres mayores 89,86 %; MINERAS 93,15 %. |
| Soles | Shougang (CM0004) 43,55 %, Backus y Aceros Arequipa completan un 86,74 % de SSE; INDUSTRIALES 46,30 % y MINERAS 43,76 %. | Shougang 45,62 %, tres mayores 87,56 %; MINERAS 45,76 % e INDUSTRIALES 44,82 %. |

Al omitir de la evaluación al emisor de mayor SSE de la persistencia, con modelos ya ajustados, la ventaja de E1 pasa a 2,78 % en dólares y 2,07 % en soles. Se mantiene la muestra completa para la conclusión principal. [Sensibilidad final](sprint_09/experimento_final/resumen_comparaciones_sin_empresa_dominante.csv)

1. **La ventaja frente a persistencia es estrecha y sensible a la formulación.** Ni la selección automática ni el tamaño en logaritmos mostraron un aporte repetible. En el candidato final, retirar `FCO_lag2` en dólares elevó el RMSE anual medio de las comparaciones de retirada en 2,27 %, con deterioro en cuatro de cinco años. E0 ofrece un control para medir el valor de nuevos bloques. [Sprint 09][s9] · [Alineación][alin] · [Importancia final][final-i]
2. **Escala, CAPEX y extremos pendientes.** CD0009 registra un salto de activo de ≈1.111 veces en 2016 y FOSSAL un activo de 1 ese año, con ratio objetivo de ≈385. La auditoría encontró 17 filas con alguno de los ratios extremos definidos y cero errores confirmados documentalmente. La extracción histórica de FCO y CAPEX carece de reproducción y el efectivo y equivalentes no está disponible. [Auditoría de unidades][uni] · [Linaje SMV](procedimiento_smv.md) · [Alineación][alin]
3. **Concentración y clasificación incompleta.** Volatilidad plausible, heterogeneidad sectorial y casos de unidad incierta pueden producir el mismo patrón de SSE. La vigencia histórica de `TipoSector` es incierta, y el CIIU reciente usado en la sensibilidad no estaba disponible en los primeros ejercicios. [Clasificación][cla] · [Auditoría Fase 3][sec] · [Protocolo final][final-pro]
4. **Poca variación macro y temporal.** Los externos son agregados repetidos por emisor, con 16 años distintos en entrenamiento. En el experimento final hubo 5/36 comparaciones externas favorables en dólares y 1/36 en soles, cinco de ellas en el objetivo relativo de escala pendiente. La macro de E1 agrega −1,3746 % de RMSE frente a E0 en dólares y −0,7306 % en soles. La cobertura del panel anual y la transición bursátil de mayo de 2015 limitan la extrapolación. [Auditoría de atributos][s8-a] · [Comparaciones finales][final-c] · [Resumen técnico][final-t]
5. **Búsqueda de boosting estrecha.** La tasa y el tamaño mínimo de hoja son fijos. En Sprint 08 Elastic Net alcanzó el máximo de α en cinco de cinco pliegues de dólares y cuatro de cinco de soles. IA07 ya buscó ampliamente en Ridge. Su mediana de correlación entre pérdida de la primera ventana y la final fue 0,21, lo que desaconseja podar configuraciones según el primer año. [Cierre Sprint 08][s8] · [Protocolo final][final-pro] · [IA07][ia]
6. **Años reutilizados y disponibilidad sin acreditar.** La auditoría temporal clasificó 0 atributos con disponibilidad verificada, 14 no verificados y 12 con posible fuga. La prueba 2022–2025 aparece en los notebooks 07, 08 e IA07. El FCL(t) de persistencia también requiere un estado ya difundido. El subconjunto externo de dólares solo tiene de 21 a 26 filas al año. [Auditoría de atributos][s8-a] · [IA07][ia] · [Métricas anuales finales](sprint_09/experimento_final/metricas_por_anio.csv)
7. **Sin evaluación probabilística ni explicación confirmada.** La importancia actual se obtiene retirando atributos con configuraciones fijadas. Quedan por medir la cobertura de intervalos y la estabilidad de las atribuciones por año y empresa. Las hipótesis originales sobre LSTM, Monte Carlo, valoración y gobernanza siguen abiertas. [Importancia final][final-i] · [Alineación][alin] · [Plan original](../notebooks/Trabajo_de_investigacion_final.pdf)
