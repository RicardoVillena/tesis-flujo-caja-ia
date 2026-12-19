<div align="center">

**UNIVERSIDAD NACIONAL DE INGENIERÍA**

**UNIDAD DE POSGRADO DE LA FACULTAD DE INGENIERÍA INDUSTRIAL Y DE SISTEMAS**

<img src="media/image1.png" width="200" alt="Escudo de la Universidad Nacional de Ingeniería" />

**TESIS**

# “Predicción del Flujo de Caja Libre mediante Inteligencia Artificial”

PARA OBTENER EL GRADO ACADÉMICO DE<br>
MAESTRO EN CIENCIAS CON MENCIÓN EN:<br>
**INTELIGENCIA ARTIFICIAL**

ELABORADA POR:<br>
**VILLENA PRESENTACION RICARDO**

ASESOR:<br>
**Glen Dario Rodriguez Rafael**

LIMA, PERÚ<br>
2026

</div>

---

## ÍNDICE

- [CAPÍTULO I. PROTOCOLO DE LA INVESTIGACIÓN](#capítulo-i-protocolo-de-la-investigación)
  - [1.1 Identificación y descripción del problema de estudio](#11-identificación-y-descripción-del-problema-de-estudio)
    - [1.1.1 Formulación del problema general](#111-formulación-del-problema-general)
    - [1.1.2 Formulación de los problemas específicos](#112-formulación-de-los-problemas-específicos)
  - [1.2 Objetivos](#12-objetivos)
    - [1.2.1 Formulación del objetivo general](#121-formulación-del-objetivo-general)
    - [1.2.2 Formulación de los objetivos específicos](#122-formulación-de-los-objetivos-específicos)
  - [1.3 Hipótesis y variables](#13-hipótesis-y-variables)
    - [1.3.1 Formulación de la hipótesis general](#131-formulación-de-la-hipótesis-general)
    - [1.3.2 Formulación de las hipótesis específicas](#132-formulación-de-las-hipótesis-específicas)
    - [1.3.3 Variables](#133-variables)
  - [1.4 Metodología](#14-metodología)
- [CAPÍTULO II. MARCO TEÓRICO](#capítulo-ii-marco-teórico)
  - [2.1 Antecedentes de la investigación](#21-antecedentes-de-la-investigación)
  - [2.2 Bases teóricas](#22-bases-teóricas)
  - [2.3 Definición de términos](#23-definición-de-términos)
- [REFERENCIAS](#referencias)

---

## CAPÍTULO I. PROTOCOLO DE LA INVESTIGACIÓN

### 1.1 Identificación y descripción del problema de estudio

El flujo de caja libre (FCL) mide el efectivo que una empresa genera después de financiar sus inversiones de capital. Es una variable central para valorar compañías, evaluar su capacidad de pago de deuda y definir su política de dividendos. Jensen (1986) mostró que el FCL excedente genera conflictos de agencia entre gerentes y accionistas, lo que vuelve relevante anticiparlo con precisión.

Predecir el FCL es difícil. Los datos fundamentales se publican con baja frecuencia, por lo que las muestras son pequeñas frente a las series de precios de alta frecuencia que dominan la literatura (Evdokimov et al., 2023). En el Perú, además, el historial público es corto, las empresas reportan en soles y en dólares y los estados financieros pueden haber sido reexpresados. La unidad de análisis es la empresa-ejercicio con información financiera anual de la Superintendencia del Mercado de Valores (SMV), entre 2005 y 2025.

El panel construido reúne 4.221 observaciones de 336 empresas. De ellas, 3.560 observaciones de 309 empresas son elegibles para predecir el FCL preliminar del ejercicio siguiente. La partición temporal asigna 2.869 observaciones al entrenamiento (años objetivo 2006-2021) y 691 a la prueba (2022-2025). Soles y dólares se modelan por separado.

La revisión de antecedentes permite identificar la brecha de conocimiento. Primero, la evidencia sobre predicción del FCL es escasa y se apoya en una empresa o en muestras reducidas (Evdokimov et al., 2023; Zhu et al., 2022). Segundo, los trabajos con modelos de ensamble y redes profundas reportan mejoras frente a métodos clásicos (Singh & Gupta, 2025; Yang, 2025), pero no siempre las contrastan con referencias ingenuas como la persistencia. Tercero, en la revisión realizada no se identificaron comparaciones sistemáticas con datos de la SMV que combinen auditoría de la calidad del dato, validación temporal sin fuga de información y reglas de decisión fijadas de antemano.

El problema es, por tanto, establecer si la información financiera, macroeconómica y bursátil, procesada con aprendizaje automático, reduce el error de predicción del FCL de empresas peruanas frente a referencias simples. Los resultados exploratorios del propio proyecto refuerzan su relevancia: en dólares, repetir el FCL del año actual superó a los modelos con atributos, de modo que la ventaja del aprendizaje automático no puede darse por supuesta. Delimitar cuándo ayuda y cuándo no tiene valor científico y práctico para analistas e inversionistas.

#### 1.1.1 Formulación del problema general

**PG.** ¿Un modelo de aprendizaje automático basado en información financiera, macroeconómica y bursátil predice el flujo de caja libre preliminar del ejercicio siguiente de las empresas peruanas con menor error que la media histórica y la persistencia?

#### 1.1.2 Formulación de los problemas específicos

**PE1.** ¿Qué cobertura y calidad tiene el panel empresa-ejercicio construido con datos de la SMV, el BCRP y el mercado bursátil?

**PE2.** ¿Reduce el error de predicción el modelo boosting frente a Ridge, con hiperparámetros elegidos en validación temporal, en cada moneda?

**PE3.** ¿Reduce el error de predicción el bloque macroeconómico frente al uso exclusivo de variables financieras?

**PE4.** ¿Reduce el error de predicción el bloque bursátil frente a las variables financieras y a las financieras con macroeconómicas?

**PE5.** ¿Qué atributos y bloques aportan de forma estable a la predicción del FCL preliminar?

**PE6.** ¿Reduce el error de predicción la selección interna de atributos frente al uso de todos los atributos?

**PE7.** ¿Qué combinación de algoritmo y conjunto de atributos presenta menor error por moneda frente a la media histórica y la persistencia?

### 1.2 Objetivos

#### 1.2.1 Formulación del objetivo general

**OG.** Determinar si un modelo de aprendizaje automático basado en variables financieras, macroeconómicas y bursátiles predice el flujo de caja libre preliminar del ejercicio siguiente de las empresas peruanas con menor error que la media histórica y la persistencia, mediante validación temporal por moneda.

#### 1.2.2 Formulación de los objetivos específicos

**OE1 (PE1).** Construir el panel empresa-ejercicio con datos de la SMV, el BCRP y el mercado bursátil (2005-2025) y diagnosticar la calidad de sus atributos.

**OE2 (PE2).** Determinar si el modelo boosting reduce el error de predicción frente a Ridge, con hiperparámetros elegidos en validación temporal anidada, en cada moneda.

**OE3 (PE3).** Determinar si el bloque macroeconómico reduce el error de predicción frente al uso exclusivo de variables financieras.

**OE4 (PE4).** Determinar si el bloque bursátil reduce el error de predicción frente a las variables financieras y a las financieras con macroeconómicas.

**OE5 (PE5).** Identificar los atributos y bloques con aporte estable a la predicción mediante su retiro y el reajuste del modelo.

**OE6 (PE6).** Determinar si la selección interna de atributos reduce el error de predicción frente al uso de todos los atributos.

**OE7 (PE7).** Seleccionar, por moneda, la combinación de algoritmo y atributos de menor error frente a la media histórica y la persistencia, bajo una regla de decisión predefinida.

### 1.3 Hipótesis y variables

#### 1.3.1 Formulación de la hipótesis general

**HG.** Al menos una combinación de algoritmo y conjunto de atributos financieros, macroeconómicos y bursátiles reduce el RMSE anual medio en 1 % o más, con menor RMSE en al menos 4 de los 5 años externos y con MAE anual medio no mayor frente a la media histórica y frente a la persistencia, en cada moneda.

Las reglas de decisión de todas las hipótesis son exploratorias y no constituyen pruebas de significancia estadística. Una hipótesis se considera respaldada si cumple la regla en las combinaciones indicadas y no respaldada en caso contrario.

#### 1.3.2 Formulación de las hipótesis específicas

**HE1 (PE1, OE1).** La pregunta es descriptiva y no requiere hipótesis; se responde con indicadores de cobertura, datos faltantes y calidad del panel.

**HE2 (PE2, OE2).** El modelo boosting reduce el RMSE anual medio en 1 % o más, con menor RMSE en al menos 4 de los 5 años externos y con MAE anual medio no mayor frente a Ridge con el mismo conjunto de atributos, en cada moneda.

**HE3 (PE3, OE3).** El conjunto E1 (financieros y macroeconómicos) reduce el RMSE anual medio en 1 % o más, con menor RMSE en al menos 4 de los 5 años externos y con MAE anual medio no mayor frente a E0 (financieros), con el mismo algoritmo. Se contrasta también con los atributos externos rezagados un año.

**HE4 (PE4, OE4).** El conjunto E3 (financieros y bursátiles) frente a E0, y el conjunto E2 (todos) frente a E1, cumplen la regla anterior con el mismo algoritmo.

**HE5 (PE5, OE5).** Existe al menos un atributo o bloque con aporte estable: retirarlo aumenta el RMSE en 1 % o más en al menos 4 de los 5 años externos.

**HE6 (PE6, OE6).** La selección interna E4 reduce el RMSE anual medio en 1 % o más, con menor RMSE en al menos 4 de los 5 años externos y con MAE anual medio no mayor frente a E2, con el mismo algoritmo.

**HE7 (PE7, OE7).** La combinación de menor RMSE reduce el RMSE anual medio en 1 % o más, con menor RMSE en al menos 4 de los 5 años externos y con MAE anual medio no mayor frente a la media histórica y frente a la persistencia, en cada moneda.

El Cuadro 1 resume la correspondencia entre problemas, objetivos, hipótesis y variables.

**Cuadro 1.** *Matriz de alineación entre problemas, objetivos, hipótesis y variables*

| **Problema** | **Objetivo** | **Hipótesis** | **Variables** |
|----|----|----|----|
| PG: ¿un modelo de aprendizaje automático predice el FCL con menor error que las referencias simples? | OG: determinar si el modelo predice con menor error que la media histórica y la persistencia | HG: al menos una combinación reduce el RMSE 1 % o más frente a ambas referencias | VI: atributos financieros, macro y bursátiles; VD: FCL preliminar (t+1) |
| PE1: cobertura y calidad del panel | OE1: construir el panel y diagnosticar su calidad | HE1: no aplica (descriptiva) | Cobertura, faltantes y calidad del panel |
| PE2: ¿boosting reduce el error frente a Ridge? | OE2: determinar si boosting reduce el error frente a Ridge | HE2: boosting reduce el RMSE 1 % o más frente a Ridge | Factor: algoritmo; VD: error de predicción |
| PE3: ¿el bloque macro reduce el error? | OE3: determinar el aporte del bloque macroeconómico | HE3: E1 reduce el RMSE frente a E0 | VI: bloque macro; VD: error |
| PE4: ¿el bloque bursátil reduce el error? | OE4: determinar el aporte del bloque bursátil | HE4: E3 frente a E0 y E2 frente a E1 reducen el RMSE | VI: bloque bursátil; VD: error |
| PE5: ¿qué atributos y bloques aportan de forma estable? | OE5: identificar atributos y bloques con aporte estable | HE5: existe aporte estable (ΔRMSE de 1 % o más en 4 de 5 años) | VI: atributo o bloque retirado; respuesta: ΔRMSE |
| PE6: ¿la selección interna reduce el error? | OE6: determinar el efecto de la selección interna | HE6: E4 reduce el RMSE frente a E2 | Factor: conjunto de atributos (E4 y E2); VD: error |
| PE7: ¿qué combinación presenta menor error por moneda? | OE7: seleccionar la combinación de menor error | HE7: la combinación de menor RMSE supera a ambas referencias | Factores: algoritmo y atributos; referencias: media histórica y persistencia |

*Nota.* Elaboración propia a partir de la matriz de consistencia del Sprint 09. PG: problema general; OG: objetivo general; VI: variable independiente; VD: variable dependiente; ΔRMSE: aumento del RMSE al retirar el atributo.

#### 1.3.3 Variables

El Cuadro 2 presenta la matriz de operacionalización de las variables y el Cuadro 3 los indicadores de evaluación. El algoritmo (Ridge o boosting), el conjunto de atributos (E0 a E4) y el rezago externo son factores del experimento computacional; no representan causas económicas intervenidas sobre las empresas. RMSE y MAE evalúan la predicción y no sustituyen al FCL como variable dependiente. El objetivo es un FCL preliminar y no un FCFF validado; la disponibilidad efectiva de los datos al pronosticar, las revisiones históricas y la escala monetaria no están acreditadas, y un rezago externo no prueba por sí solo disponibilidad real.

**Cuadro 2.** *Operacionalización de variables*

| **Variable y papel** | **Definición conceptual** | **Dimensión e indicadores** | **Definición operacional** |
|----|----|----|----|
| Información financiera histórica (independiente) | Situación financiera de la empresa | Endeudamiento, rentabilidad y actividad: pasivo/activo, margen neto, rentabilidad sobre activo y rotación del activo | Ratios del ejercicio t según las reglas de ingeniería de atributos existentes |
| Información financiera histórica (independiente) | Capacidad de generación de efectivo e inversión | Flujo operativo e inversión: FCO/activo, FCO/ingresos y CAPEX/activo | Cocientes del ejercicio t; CAPEX con su signo reportado; reglas de denominadores y faltantes según la implementación |
| Información financiera histórica (independiente) | Evolución y variabilidad financiera | Crecimiento y memoria temporal: crecimiento de activo e ingresos, cambios de ratios, rezagos 1 a 3 y desviaciones históricas de FCO y FCL preliminar | Construcción por empresa y ejercicio con antecedentes disponibles; ventanas y fórmulas del código y del diccionario vigentes |
| Información macroeconómica (independiente) | Entorno económico agregado | Actividad económica: crecimiento del PBI real | Variación porcentual anual oficial; año t en el experimento principal y t-1 en la sensibilidad |
| Información macroeconómica (independiente) | Condiciones de precios, cambio y política monetaria | Precios y condiciones monetarias: inflación Lima dic/dic, tipo de cambio promedio y tasa de referencia promedio | Inflación diciembre/diciembre; promedios mensuales anualizados según el diccionario del BCRP; unión por año |
| Información bursátil (independiente) | Comportamiento agregado del mercado de valores | Rendimiento, riesgo y negociación: rentabilidad anual del índice, volatilidad diaria anualizada y monto negociado anual en renta variable | Agregaciones del año t según la extracción bursátil; sensibilidad con t-1 |
| FCL preliminar del siguiente ejercicio (dependiente) | Aproximación al efectivo generado por la operación después de la inversión reportada | Flujo anual futuro de la empresa: objetivo_fcl_t1 | FCO(t+1) + CAPEX reportado(t+1); misma empresa, ejercicio consecutivo exacto y misma moneda; inválido si el CAPEX es positivo; objetivo no imputado |

*Nota.* Elaboración propia a partir de la matriz de operacionalización de variables del Sprint 09 (propuesta para revisión académica). Unidad de análisis: empresa-ejercicio; horizonte: un ejercicio; soles y dólares se analizan por separado. FCO: flujo de caja operativo; CAPEX: inversión de capital.

**Cuadro 3.** *Indicadores de evaluación*

| **Indicador** | **Cálculo o medición** | **Interpretación** |
|----|----|----|
| RMSE | Raíz del promedio del error al cuadrado, por año y moneda; luego promedio simple de años | Menor error predictivo es mejor |
| MAE | Promedio del valor absoluto del error, por año y moneda; luego promedio simple de años | Menor error predictivo es mejor |
| Cambio porcentual de error | 100 × (error del candidato / error del comparador − 1) | Un valor negativo indica reducción del error |
| Estabilidad temporal | Número de años externos con RMSE menor que el comparador | Evita identificar una mejora promedio con una mejora estable |
| Importancia predictiva por retirada | RMSE sin el atributo o bloque − RMSE completo, con reajuste según el protocolo | Un valor positivo indica que retirarlo perjudica la predicción; no demuestra causalidad |

*Nota.* Elaboración propia a partir de la matriz de operacionalización del Sprint 09. La regla de mejora (al menos 1 % menos de RMSE anual medio, mejora en al menos 4 de 5 años y MAE no mayor) es un criterio exploratorio y no una prueba de significancia.

### 1.4 Metodología

**Diseño.** El estudio es cuantitativo, predictivo, longitudinal y observacional, con experimentos computacionales sobre variantes de atributos y algoritmos. Se adopta el método hipotético-deductivo: las hipótesis se formulan con reglas de decisión fijadas antes de ejecutar los experimentos, y los resultados describen capacidad predictiva, no causalidad.

**Datos e instrumentos.** La población es el conjunto de empresas con información financiera anual en la SMV entre 2005 y 2025; no se extrae una muestra, sino que se usan todas las observaciones elegibles (3.560 de 309 empresas). La información financiera proviene del servicio web de información financiera de la SMV, consumido con scripts en Python, y se complementa con series macroeconómicas del BCRP e indicadores bursátiles. Las monedas se modelan por separado: soles (2.516 observaciones de entrenamiento, 269 empresas) y dólares (353, 49 empresas). La calidad del dato se documenta con una auditoría de 26 atributos que clasifica sus hallazgos como comprobados o sospechas pendientes.

**Procedimiento y evaluación.** (1) Se extraen y trazan los datos y se calculan 22 predictores, de los cuales se conservan 19 tras retirar tres redundancias lineales exactas. (2) Se define el objetivo FCL(t+1) = FCO(t+1) + CAPEX(t+1) y se fijan las particiones por año objetivo. (3) Se construyen las variantes E0 a E4. (4) Se ajustan Ridge, Elastic Net y HistGradientBoosting, con rejillas fijadas antes de ejecutar, imputación por mediana y estandarización ajustadas solo con el entrenamiento. (5) La validación es anidada con ventana expansiva: años externos 2017-2021, tres años internos con al menos ocho años de historia, y las mismas filas para todos los procedimientos (119 en dólares y 829 en soles). (6) Se comparan los procedimientos con la media histórica y la persistencia mediante MAE, RMSE y R2. Un candidato se recomienda solo si reduce el RMSE anual medio en 1 % o más, tiene menor RMSE en al menos 4 de 5 años y no empeora el MAE anual medio.

**Validez y reproducibilidad.** El Cuadro 4 vincula cada objetivo con su método y evidencia. Las principales amenazas a la validez son las siguientes: los años 2017-2021 se reutilizaron en varias etapas y la partición 2022-2025 ya se consultó en el Sprint 06, por lo que los resultados son exploratorios; no existen fechas de publicación ni versiones históricas de los estados financieros; la escala monetaria por emisor no está acreditada; y el error se concentra en pocas empresas. Como controles, la selección de hiperparámetros usa solo pliegues internos, las reglas se fijan antes de ejecutar, no se excluyen empresas para mejorar resultados y se reportan los resultados adversos. El código, los reportes y las pruebas automatizadas están versionados en el repositorio del proyecto (RicardoVillena/tesis-flujo-caja-ia), y los experimentos se ejecutaron con Python 3.12, scikit-learn 1.9.1, NumPy 2.5.4 y pandas 3.0.6.

**Cuadro 4.** *Vinculación entre objetivos, método y evidencia*

| **Objetivo** | **Método** | **Evidencia en el repositorio** | **Criterio de logro** |
|----|----|----|----|
| OE1 | Integración del panel y auditoría de 26 atributos | Notebooks 02 a 06; reportes de auditoría; Sprints 07 y 08 | Panel integrado y hallazgos de calidad clasificados |
| OE2 | Ridge y boosting con validación anidada y optimización de alpha | Sprints 06, 08 y 09; sesión IA07 | Regla de mejora de boosting frente a Ridge, por moneda |
| OE3 | Contraste E1 frente a E0 y E2 frente a E3, con rezago t-1 | Sprint 09 | Reducción del RMSE de 1 % o más, 4 de 5 años y MAE no mayor |
| OE4 | Contraste E3 frente a E0 y E2 frente a E1 | Sprint 09 | Misma regla de mejora |
| OE5 | Importancia por retirada y reajuste | Sprint 09 | Aumento del RMSE de 1 % o más en 4 de 5 años |
| OE6 | Selección interna E4 frente a E2 | Sprint 09 | Regla de mejora de E4 frente a E2 |
| OE7 | Comparación con media histórica y persistencia | Sprints 08 y 09 | Regla de mejora frente a ambas referencias |

*Nota.* Elaboración propia a partir de los reportes de los Sprints 06 a 09 y de la sesión IA07. OE: objetivo específico.

---

## CAPÍTULO II. MARCO TEÓRICO

### 2.1 Antecedentes de la investigación

Se revisaron antecedentes de los últimos cinco años sobre pronóstico de flujo de caja y variables cercanas. Jensen (1986) se incluye como fundamento teórico, por ser la referencia clásica sobre el FCL y los costos de agencia.

En el pronóstico directo del FCL, Zhu et al. (2022) propusieron una red neuronal de retropropagación optimizada con un algoritmo genético y la aplicaron a una empresa tecnológica durante seis meses. Evdokimov et al. (2023) compararon nueve algoritmos de aprendizaje automático con ARIMA en 100 empresas de EE. UU. y encontraron que la mayoría supera a la referencia, con el mejor desempeño de k-NN incluso con 33 observaciones.

En variables cercanas, Özlem y Tan (2022) mostraron que XGBoost supera a la regresión lineal, k-NN y SVR al predecir la tenencia de efectivo en Borsa Istanbul. Yang (2025) obtuvo un R2 de 0,411 con un híbrido CNN-LSTM sobre más de 54.000 observaciones de empresas chinas, y Singh y Gupta (2025) reportaron mejoras de hasta 30 % al combinar modelos de series de tiempo y ensambles con indicadores económicos externos. Mishra y Pattnaik (2026) y Jiang (2025) aplican SHAP y LIME al pronóstico de precios de acciones. En una economía emergente, Shawakha (2025) comparó un modelo de árboles potenciados con GMM para predecir flujos de caja futuros a partir de flujos operativos y utilidades pasados de doce empresas industriales de la Bolsa de Palestina (2014-2021). El modelo no lineal mostró un alto poder predictivo, mientras que GMM no arrojó resultados estadísticamente significativos.

El Cuadro 5 compara los antecedentes. Ninguno aborda el FCL de empresas peruanas con datos de la SMV, ni contrasta de forma sistemática los modelos con referencias ingenuas bajo una regla de decisión fijada de antemano. Esa es la brecha que esta tesis busca cubrir: aporta un panel reproducible, un diagnóstico de la calidad del dato, la comparación con la media histórica y la persistencia y la medición del aporte de los bloques macroeconómico y bursátil.

**Cuadro 5.** *Comparación de antecedentes*

| **Estudio** | **Enfoque y datos** | **Resultado o evidencia** | **Límite y pertinencia** |
|----|----|----|----|
| Zhu et al. (2022) | Red neuronal de retropropagación con algoritmo genético; FCL diario de una empresa tecnológica (enero a junio de 2019) | Errores de prueba entre 0,105 y 0,148 según población y unidades ocultas | Una empresa y seis meses; sin referencias simples. Pertinente por la variable (FCL) |
| Evdokimov et al. (2023) | Nueve algoritmos de aprendizaje automático frente a ARIMA; 100 empresas de EE. UU.; tasa de crecimiento del FCL | La mayoría supera a ARIMA; k-NN logra la mayor precisión con solo 33 observaciones | Estima crecimiento y no nivel; otro mercado. Pertinente por las muestras pequeñas |
| Özlem y Tan (2022) | Algoritmos supervisados para predecir tenencia de efectivo; empresas de Borsa Istanbul, 2006-2019 | XGBoost: RMSE de 0,06 y R2 de 0,73, superior a regresión lineal, k-NN y SVR | Variable distinta del FCL; mercado emergente. Respalda el uso de ensambles |
| Yang (2025) | CNN-LSTM con análisis de componentes principales y SHAP; empresas chinas (CSMAR, 2000-2023), 54 indicadores y 54.389 observaciones | R2 de 0,411, superior a ARIMA, Random Forest, XGBoost y LSTM | R2 moderado; indicadores financieros generales, no el FCL |
| Singh y Gupta (2025) | Híbrido de LSTM, ARIMA y XGBoost con indicadores económicos externos en sistemas ERP | Hasta 30 % de mejora en la precisión del pronóstico de flujo de caja, según simulaciones y casos de estudio | Contexto corporativo interno; no es un panel de empresas. Pertinente por los indicadores externos |
| Mishra y Pattnaik (2026) | LSTM con SHAP y LIME para pronosticar precios de acciones | Marco explicable con importancia global (SHAP) y local (LIME) | Precios y no fundamentales. Respalda la línea de explicabilidad futura |
| Shawakha (2025) | Árboles potenciados (Boosted Tree) frente a GMM; 12 empresas industriales de la Bolsa de Palestina, 2014-2021; flujos operativos y utilidades pasados como predictores | El modelo de árboles potenciados mostró alto poder predictivo; GMM no fue estadísticamente significativo | Muestra de 12 empresas y otro mercado. Pertinente por la economía emergente y los datos limitados |

*Nota.* Elaboración propia a partir de los estudios citados. Las métricas no son comparables entre sí, porque cada estudio usa variables, muestras y periodos distintos.

### 2.2 Bases teóricas

**Flujo de caja libre y teoría de agencia.** El FCL es el efectivo disponible tras cubrir las inversiones de capital. Jensen (1986) sostiene que, cuando el FCL excede las oportunidades rentables de inversión, los gerentes tienden a retenerlo o gastarlo en proyectos de bajo retorno, lo que genera costos de agencia. De ahí la relevancia de predecirlo. La fórmula conceptual del FCL a la firma (FCFF) es EBIT(1 − t) + depreciación − CAPEX − variación del capital de trabajo. Esta tesis usa un FCL preliminar, FCO + CAPEX reportado, porque el panel disponible no permite reconstruir el FCFF completo; por eso no se presenta como un FCFF validado.

**Referencias simples de pronóstico.** La media histórica pronostica con el promedio del objetivo en el entrenamiento, y la persistencia usa el FCL del año actual como pronóstico del siguiente. Ambas definen el umbral que un modelo debe superar para justificar su complejidad, principio que también adoptan Evdokimov et al. (2023) al usar ARIMA como referencia. Hyndman y Athanasopoulos (2021) recomiendan comparar todo método nuevo con estos métodos simples y señalan que el método ingenuo, que usa el último valor observado, funciona notablemente bien en muchas series económicas y financieras.

**Regresión regularizada.** La regresión Ridge añade una penalización L2 a los mínimos cuadrados, lo que estabiliza los coeficientes cuando los predictores son colineales (Hoerl & Kennard, 1970). Elastic Net combina las penalizaciones L1 y L2 y permite seleccionar variables (Zou & Hastie, 2005). Como los rezagos y la volatilidad de FCO y FCL son altamente colineales en el panel, se justifica la regularización, y el parámetro alpha se elige en pliegues internos.

**Boosting de árboles.** El gradient boosting construye un modelo aditivo de árboles que ajustan de forma secuencial el gradiente de la pérdida (Friedman, 2001). Se usa la implementación HistGradientBoostingRegressor de scikit-learn (Pedregosa et al., 2011), que maneja valores faltantes de forma nativa. Su inclusión responde a que los ensambles de árboles obtuvieron buenos resultados en variables cercanas al flujo de caja (Özlem & Tan, 2022).

**Optimización de hiperparámetros.** Los hiperparámetros no se aprenden de los datos y deben buscarse. Bergstra y Bengio (2012) muestran, empírica y teóricamente, que los ensayos elegidos al azar son más eficientes que los de una rejilla, y proponen la búsqueda aleatoria como referencia natural para juzgar métodos adaptativos. Optuna es un marco de optimización con una interfaz que define el espacio de búsqueda de forma dinámica y estrategias eficientes de búsqueda y poda (Akiba et al., 2019). En esta tesis, la sesión IA07 compara la búsqueda aleatoria con el muestreador TPE de Optuna sobre el modelo Ridge, con el mismo presupuesto de ensayos.

**Validación temporal anidada.** En datos de panel con orden cronológico, la validación aleatoria filtra información del futuro al pasado. Por eso se usa una ventana expansiva: el entrenamiento incluye solo años anteriores al año evaluado y los hiperparámetros se eligen en pliegues internos, que también respetan el orden temporal. El diseño anidado evita seleccionar el modelo con los datos que luego se usan para evaluarlo. Bergmeir y Benítez (2012) advierten que la validación cruzada aleatoria ignora la dependencia temporal de los datos y proponen formas de validación cruzada por bloques como procedimiento estándar para evaluar predictores de series de tiempo.

**Métricas de error.** El MAE es el promedio de los errores absolutos y el RMSE es la raíz del promedio de los errores al cuadrado, que penaliza más los errores grandes. El R2 mide la proporción de varianza explicada y es negativo cuando el modelo predice peor que el promedio. Como el FCL tiene valores extremos, el RMSE está dominado por pocas empresas, y por eso se reporta la concentración del error.

**Importancia e interpretabilidad.** La importancia por retirada mide el cambio del RMSE al excluir un atributo o bloque y reajustar el modelo; indica aporte predictivo condicional al modelo, no causalidad. Es una aproximación a los métodos de explicabilidad como SHAP y LIME, que descomponen cada predicción en contribuciones de los atributos (Jiang, 2025; Mishra & Pattnaik, 2026) y que quedan como extensión futura. Entre ellos, SHAP, propuesto por Lundberg y Lee (2017), asigna a cada atributo un valor de importancia para una predicción particular y unifica seis métodos previos de atribución aditiva.

### 2.3 Definición de términos

**Flujo de caja libre (FCL).** Efectivo que genera una empresa después de cubrir sus inversiones de capital. Es la parte del flujo que queda disponible para pagar deuda, distribuir dividendos o reinvertir, y por eso su nivel y su estabilidad son centrales para valorar a la empresa (Jensen, 1986). En esta tesis es la variable que se predice.

**Costos de agencia del flujo de caja libre.** Pérdidas de valor que aparecen cuando los gerentes retienen o gastan el FCL excedente en proyectos de bajo retorno en lugar de devolverlo a los accionistas (Jensen, 1986). Justifican el interés práctico de anticipar el FCL.

**Flujo de caja operativo (FCO).** Efectivo generado por las operaciones del negocio, tal como se reporta en el estado de flujo de efectivo que las empresas presentan a la SMV. Es el primer componente del FCL preliminar y también la base de varios atributos del modelo, como los rezagos de FCO y la relación FCO/activo.

**CAPEX.** Inversión en activos de capital (propiedades, planta, equipos y similares). En el flujo de efectivo se reporta con signo negativo, y la tesis conserva ese signo original. Si el CAPEX de un ejercicio aparece con signo positivo, la observación se considera inválida y no se corrige ni se imputa.

**FCL preliminar.** Variable dependiente de esta tesis: la suma del FCO y el CAPEX reportado del ejercicio t+1 de la misma empresa y en la misma moneda. Es una aproximación al FCL porque el panel no permite reconstruir todos los componentes del FCFF. Por eso no debe interpretarse como un FCFF económicamente validado ni como el flujo disponible para el accionista.

**FCFF (flujo de caja libre a la firma).** Medida económica del flujo que genera la operación para todos los proveedores de capital: EBIT(1 − t) + depreciación − CAPEX − variación del capital de trabajo. Requiere datos de impuestos, depreciación y capital de trabajo que no están disponibles de forma consistente en el panel, por lo que su validación queda como trabajo futuro.

**Empresa-ejercicio (unidad de análisis).** Observación anual de una empresa. El panel reúne 4.221 observaciones de 336 empresas entre 2005 y 2025. Una observación es elegible cuando existe el objetivo del ejercicio siguiente y la moneda es la misma en t y t+1, lo que deja 3.560 observaciones de 309 empresas.

**Panel desbalanceado.** Conjunto de datos con varias empresas observadas en varios años, pero sin que todas tengan los mismos años. Aquí cada empresa tiene como máximo 21 años de historia, y muchas tienen menos, lo que limita el uso de modelos que requieren series largas.

**Moneda de reporte (soles y dólares).** Unidad monetaria en la que cada empresa presenta sus estados financieros. Los soles y los dólares se modelan y evalúan por separado, no se convierten entre sí y sus errores nunca se suman, porque no se dispone de una conversión validada ni de un ajuste por inflación.

**Escala monetaria.** Unidad en que se expresan los montos (unidades, miles u otra). En el panel no está acreditada por emisor, de modo que las cifras absolutas deben leerse como unidades monetarias reportadas, y los extremos pueden dominar el RMSE.

**Año objetivo y ejercicio.** El ejercicio es el año de los atributos (t) y el año objetivo es el año del FCL que se predice (t+1). Las particiones se definen por año objetivo: el entrenamiento llega hasta 2021 y la prueba cubre 2022-2025.

**Partición temporal.** División cronológica de los datos en entrenamiento y prueba. Evita que información del futuro se use para aprender el pasado, algo que ocurriría con una división aleatoria en datos que dependen del tiempo (Bergmeir & Benítez, 2012).

**Media histórica.** Referencia simple que pronostica el FCL con el promedio del objetivo en el entrenamiento, calculado por moneda. Indica el desempeño que se obtendría sin usar ningún atributo y forma parte de los métodos de referencia que Hyndman y Athanasopoulos (2021) recomiendan como punto de comparación.

**Persistencia.** Referencia simple que pronostica el FCL de t+1 con el FCL observado en t; equivale al método ingenuo descrito por Hyndman y Athanasopoulos (2021), que funciona notablemente bien en muchas series económicas y financieras. Suele ser difícil de superar cuando el flujo cambia poco de un año a otro. Si el FCL de t no es válido o falta, el pronóstico se respalda con la media histórica.

**Línea base (baseline).** Procedimiento sencillo con el que se compara un modelo para decidir si su complejidad se justifica (Hyndman & Athanasopoulos, 2021). En esta tesis son la media histórica, la persistencia y el modelo Ridge. Evdokimov et al. (2023) siguen el mismo principio al usar ARIMA como referencia.

**Aprendizaje automático.** Conjunto de métodos que aprenden relaciones entre variables a partir de datos para predecir un resultado. Aquí se usan la regresión regularizada y el boosting de árboles, sin llegar a modelos de aprendizaje profundo.

**Regularización y alpha.** Penalización que se añade a un modelo para reducir su varianza y evitar el sobreajuste. El parámetro alpha controla su intensidad: valores mayores producen coeficientes más pequeños y estables. En esta tesis alpha se elige en los pliegues internos de validación.

**Ridge.** Regresión lineal con penalización L2, que estabiliza los coeficientes cuando los predictores están muy correlacionados (Hoerl & Kennard, 1970). Es el modelo base del estudio.

**Elastic Net.** Regresión lineal con una penalización que combina L1 y L2. Puede reducir algunos coeficientes a cero y, por tanto, seleccionar variables (Zou & Hastie, 2005).

**Boosting y HistGradientBoosting.** Modelo aditivo que construye árboles de decisión de forma secuencial, de modo que cada uno corrige el error del anterior (Friedman, 2001). La implementación HistGradientBoostingRegressor de scikit-learn (Pedregosa et al., 2011) maneja los valores faltantes de forma nativa.

**Hiperparámetro.** Parámetro del modelo que no se aprende de los datos y debe fijarse antes del ajuste, como alpha, la profundidad de los árboles o el número de iteraciones. Se elige en pliegues internos, nunca con los años que luego se usan para evaluar. Bergstra y Bengio (2012) analizan cómo buscarlos de forma eficiente.

**Búsqueda aleatoria (Random Search).** Método de optimización de hiperparámetros que prueba configuraciones elegidas al azar dentro de un espacio definido. Bergstra y Bengio (2012) muestran que es más eficiente que la búsqueda en rejilla con el mismo presupuesto. En la sesión IA07 se usa como referencia para comparar a Optuna.

**Optuna y TPE.** Optuna es un marco de optimización de hiperparámetros con espacio de búsqueda definido de forma dinámica y estrategias de búsqueda y poda (Akiba et al., 2019). TPE es uno de sus muestreadores adaptativos, que se compara en esta tesis con la búsqueda aleatoria sobre Ridge.

**Validación anidada.** Esquema con un bucle externo de evaluación y un bucle interno de selección de hiperparámetros. Evita que los datos usados para evaluar un modelo intervengan en la elección de su configuración. En series de tiempo, ambos bucles deben respetar el orden cronológico (Bergmeir & Benítez, 2012).

**Validación cruzada por bloques.** Variante de la validación cruzada en la que los datos se dividen de forma secuencial y no aleatoria. Bergmeir y Benítez (2012) la proponen como procedimiento estándar para evaluar predictores de series de tiempo porque conserva la dependencia temporal y aprovecha toda la información disponible.

**Ventana expansiva.** Forma de entrenamiento que acumula todos los años anteriores al año evaluado. Respeta el orden cronológico y hace que cada evaluación use solo información disponible hasta ese momento.

**Años externos.** Años 2017 a 2021, que se usan como evaluación en el bucle externo de la validación anidada. Como se reutilizaron en varias etapas, los resultados que se obtienen con ellos son exploratorios.

**RMSE, MAE y R2.** Métricas de error. El RMSE es la raíz del promedio de los errores al cuadrado y penaliza más los errores grandes. El MAE es el promedio de los errores absolutos. El R2 mide la proporción de varianza explicada y resulta negativo cuando el modelo predice peor que el promedio.

**Cambio porcentual del error.** Medida de comparación entre un candidato y un comparador: 100 × (error del candidato / error del comparador − 1). Un valor negativo indica que el candidato reduce el error.

**Regla de mejora.** Criterio exploratorio fijado antes de ejecutar los experimentos: reducir el RMSE anual medio en 1 % o más, tener menor RMSE en al menos 4 de 5 años y no empeorar el MAE anual medio. No es una prueba de significancia estadística.

**Variantes E0 a E4.** Conjuntos de atributos comparados: E0 con los 19 financieros; E1 con los financieros y 4 macroeconómicos; E2 con los financieros, macroeconómicos y 3 bursátiles; E3 con los financieros y bursátiles; y E4 con selección interna de atributos dentro de cada entrenamiento.

**Bloques de atributos.** Grupos de variables con una misma naturaleza: financieros (19), macroeconómicos (4: inflación, tipo de cambio, tasa de referencia y crecimiento del PBI real) y bursátiles (3: rentabilidad del índice, volatilidad diaria anualizada y monto negociado en renta variable).

**Importancia por retirada.** Medida del aporte de un atributo o bloque: se retira, se reajusta el modelo y se calcula la diferencia entre el RMSE sin el atributo y el RMSE completo. Un valor positivo indica que el atributo aporta a la predicción. No demuestra causalidad.

**SHAP (explicabilidad).** Marco que asigna a cada atributo un valor de importancia para una predicción concreta y unifica seis métodos previos de atribución aditiva (Lundberg & Lee, 2017). En esta tesis solo se usa la importancia por retirada; SHAP queda como extensión futura.

**Multicolinealidad y VIF.** Correlación alta entre predictores. El factor de inflación de la varianza (VIF) la cuantifica. En el panel es alta entre los rezagos y la volatilidad de FCO y FCL, lo que motiva el uso de regularización.

**Imputación y estandarización.** Imputación por mediana para completar valores faltantes y estandarización para llevar los atributos a una escala comparable. Ambos pasos se ajustan solo con los datos de entrenamiento y se aplican después a la prueba, para evitar fuga de información.

**Concentración del error.** Proporción del error cuadrático total que explican pocas empresas. En el panel, las tres empresas con más error acumulan entre el 80 % y el 90 % del error externo, por lo que las conclusiones dependen de ellas.

**Fuga temporal.** Uso de información que no estaría disponible al momento de pronosticar. En esta tesis se controla con particiones cronológicas, pero la disponibilidad real de los estados financieros en la fecha de pronóstico no está acreditada.

**Versión histórica (vintage) y reexpresión.** Un vintage es el valor de una serie tal como estaba publicado en una fecha dada. Una reexpresión es la revisión posterior de un estado financiero. Sin vintages no puede asegurarse que los datos usados fueran los que existían al pronosticar.

**Superintendencia del Mercado de Valores (SMV).** Regulador del mercado de valores del Perú. Su servicio web de información financiera es la fuente principal de los estados financieros anuales del panel.

**Banco Central de Reserva del Perú (BCRP).** Institución que publica, a través de BCRPData, las series macroeconómicas usadas en el estudio: inflación, tipo de cambio, tasa de referencia y crecimiento del PBI real.

---

## REFERENCIAS

Akiba, T., Sano, S., Yanase, T., Ohta, T., & Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. En *Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining* (pp. 2623-2631). ACM. https://doi.org/10.1145/3292500.3330701

Bergmeir, C., & Benítez, J. M. (2012). On the use of cross-validation for time series predictor evaluation. *Information Sciences, 191*, 192-213. https://doi.org/10.1016/j.ins.2011.12.028

Bergstra, J., & Bengio, Y. (2012). Random search for hyper-parameter optimization. *Journal of Machine Learning Research, 13*, 281-305.

Evdokimov, I., Kampouridis, M., & Papastylianou, T. (2023). Application of machine learning algorithms to free cash flows growth rate estimation. *Procedia Computer Science, 222*, 529-538. https://doi.org/10.1016/j.procs.2023.08.191

Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. *The Annals of Statistics, 29*(5), 1189-1232.

Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: Biased estimation for nonorthogonal problems. *Technometrics, 12*(1), 55-67.

Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and practice* (3.ª ed.). OTexts. https://otexts.com/fpp3/

Jensen, M. C. (1986). Agency costs of free cash flow, corporate finance, and takeovers. *The American Economic Review, 76*(2), 323-329.

Jiang, H. (2025). Stock price prediction using FinBERT-enhanced sentiment with SHAP explainability and differential privacy. *Mathematics, 13*(17), Article 2747. https://doi.org/10.3390/math13172747

Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. En *Advances in Neural Information Processing Systems 30 (NIPS 2017)*.

Mishra, M. K., & Pattnaik, S. (2026). Explainable deep sequential learning for stock price forecasting: An LSTM-based XAI framework using SHAP and LIME. *Development and Sustainability in Economics and Finance, 12*, Article 100169. https://doi.org/10.1016/j.dsef.2026.100169

Özlem, Ş., & Tan, O. F. (2022). Predicting cash holdings using supervised machine learning algorithms. *Financial Innovation, 8*, Article 44. https://doi.org/10.1186/s40854-022-00351-8

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825-2830.

Shawakha, M. J. (2025). Beyond the numbers: Machine learning forecasting of cash flows in emerging markets. *International Journal of Accounting and Economics Studies, 12*(2).

Singh, V., & Gupta, P. (2025). AI-driven cash flow forecasting in ERP systems: Integrating economic indicators. *Journal of Information Systems Engineering and Management, 10*(42s).

Yang, A. (2025). Big data-driven corporate financial forecasting and decision support: A study of CNN-LSTM machine learning models. *Frontiers in Applied Mathematics and Statistics, 11*, Article 1566078. https://doi.org/10.3389/fams.2025.1566078

Zhu, L., Yan, M., & Bai, L. (2022). Prediction of enterprise free cash flow based on a backpropagation neural network model of the improved genetic algorithm. *Information, 13*(4), Article 172. https://doi.org/10.3390/info13040172

Zou, H., & Hastie, T. (2005). Regularization and variable selection via the elastic net. *Journal of the Royal Statistical Society: Series B, 67*(2), 301-320.
