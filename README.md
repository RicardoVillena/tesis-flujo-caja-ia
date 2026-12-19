# tesis-flujo-caja-ia
# Predicción del Flujo de Caja Libre mediante Inteligencia Artificial

Repositorio de la tesis de Maestría en Ciencias con mención en Inteligencia Artificial (UNI). Predice el **flujo de caja libre preliminar del ejercicio siguiente**, FCL(t+1) = FCO(t+1) + CAPEX(t+1), de empresas peruanas con información financiera anual de la SMV (2005–2025), y compara modelos de aprendizaje automático con referencias simples bajo validación temporal sin fuga de información.

> **Estado al 19 de diciembre de 2026.** Este README describe lo **implementado**. El plan inicial (ARIMA, LSTM, SHAP, Monte Carlo, Streamlit) se conserva al final como anexo histórico. La rama más reciente es [`mejora-de-sprint`](https://github.com/RicardoVillena/tesis-flujo-caja-ia/tree/mejora-de-sprint/) (commit `ea915e1`, 10 de diciembre de 2026), que contiene todos los sprints, la mejora del dataset y los procedimientos complementarios. `main` llega hasta el 29 de octubre de 2026 (`8404fce`).

## Contenido

1. [Documento de tesis](#documento-de-tesis)
2. [Pregunta e hipótesis](#pregunta-e-hipótesis)
3. [Datos](#datos)
4. [Variables](#variables)
5. [Pipeline implementado](#pipeline-implementado)
6. [Diseño experimental](#diseño-experimental)
7. [Experimentos y resultados](#experimentos-y-resultados)
8. [Estructura del repositorio](#estructura-del-repositorio)
9. [Ramas](#ramas)
10. [Cómo reproducir](#cómo-reproducir)
11. [Limitaciones](#limitaciones)
12. [Autor](#autor)
13. [Anexo A. Plan inicial (histórico)](#anexo-a-plan-inicial-histórico)

## Documento de tesis

- Carátula, Capítulo I (protocolo) y Capítulo II (marco teórico) en Markdown: [docs/tesis/Tesis_Capitulos_I_II.md](docs/tesis/Tesis_Capitulos_I_II.md).
- Título: «Predicción del Flujo de Caja Libre mediante Inteligencia Artificial». Asesor: Glen Dario Rodriguez Rafael.
- El Capítulo III (resultados) está pendiente.

## Pregunta e hipótesis

**Problema general.** ¿Un modelo de aprendizaje automático basado en información financiera, macroeconómica y bursátil predice el flujo de caja libre preliminar del ejercicio siguiente de las empresas peruanas con menor error que la media histórica y la persistencia?

| Hipótesis | Contraste |
|---|---|
| HE1 | Descriptiva: cobertura, faltantes y calidad del panel |
| HE2 | Boosting frente a Ridge, por moneda |
| HE3 | E1 (financieros + macro) frente a E0; también con rezago t−1 |
| HE4 | E3 frente a E0 y E2 frente a E1 (aporte bursátil) |
| HE5 | Al menos un atributo o bloque con aporte estable |
| HE6 | Selección interna E4 frente a E2 |
| HE7 | Mejor combinación frente a la media histórica y la persistencia |

**Regla de decisión (fijada antes de ejecutar).** Un candidato mejora a su comparador si reduce el RMSE anual medio en al menos 1 %, tiene menor RMSE en al menos 4 de 5 años externos y no empeora el MAE anual medio. Es una regla exploratoria, no una prueba de significancia.

## Datos

| Elemento | Valor |
|---|---|
| Panel canónico | `data/processed/panel_financiero_macro_bursatil.csv`: 4.221 filas × 68 columnas, 336 empresas, 2005–2025 |
| Observaciones elegibles | 3.560 de 309 empresas (FCL observado en t+1 y misma moneda) |
| Entrenamiento (años objetivo ≤ 2021) | 2.869: 2.516 en soles y 353 en dólares |
| Prueba reservada (2022–2025) | 691: 599 en soles y 92 en dólares |
| Población no financiera evaluada (2017–2021) | 666: 547 en soles y 119 en dólares (excluye bancos, seguros, financieras y AFP) |
| Faltantes | 7,2 % de las celdas del panel; 11,1 % de las celdas E2 en entrenamiento |
| Cobertura del FCL | 92,35 % → 94,46 % tras la mejora documental (filas sin FCL: 323 → 234) |

**Fuentes originales** (con manifiestos y SHA-256 en `data/raw/`):

| Carpeta | Fuente | Archivos |
|---|---|---|
| `smv/` | SMV, servicio de información financiera (ODbL) | 22 XML, 5.997 registros |
| `bcrp/` | API de BCRPData: PBI, IPC Lima, tipo de cambio, tasa de referencia | 8 |
| `bvl/` | Series bursátiles BCRP/BVL y consultas SMV por emisor | 1.062 |
| `damodaran/` | Vocabulario de industrias (enero de 2026) | 3 |

Detalle: [docs/DATASETS_Y_TRAZABILIDAD.md](https://github.com/RicardoVillena/tesis-flujo-caja-ia/blob/mejora-de-sprint/docs/DATASETS_Y_TRAZABILIDAD.md).

## Variables

- **Dependiente:** `objetivo_fcl_t1` = FCO(t+1) + CAPEX reportado(t+1). Es inválida si el CAPEX es positivo y nunca se imputa. No es un FCFF validado.
- **Financieras (19):** pasivo/activo, margen neto, rentabilidad sobre activo, rotación del activo, FCO/activo, FCO/ingresos, −CAPEX/activo, crecimiento de activo e ingresos, cambio del FCO y del FCL relativos al activo, rezagos 1–3 de FCO y de FCL y sus desviaciones estándar de 3 años. Se generaron 22 y se retiraron 3 redundancias lineales exactas. Fórmulas: [reports/diccionario_features.md](reports/diccionario_features.md).
- **Macroeconómicas (4):** crecimiento del PBI real (PM04863AA), inflación Lima dic/dic (PN38705PM), tipo de cambio promedio (PN01206PM) y tasa de referencia promedio (PD04722MM).
- **Bursátiles (3):** rentabilidad anual del índice general (PN01142MM), volatilidad diaria anualizada (PD04694MD) y monto negociado en renta variable (PM06345MA).

| Variante | Atributos | N.º |
|---|---|---:|
| E0 | Financieros | 19 |
| E1 | E0 + macroeconómicos | 23 |
| E2 | E1 + bursátiles | 26 |
| E3 | E0 + bursátiles | 22 |
| E4 | Selección interna desde E2 | variable |

## Pipeline implementado

```text
SMV (XML) ─┐
BCRPData ──┼─► panel empresa-ejercicio ─► ingeniería de atributos (22 → 19)
BVL/BCRP ──┘          │                          │
                      ▼                          ▼
            auditoría de calidad        variantes E0–E4
            (26 atributos, Sprint 08)            │
                                                 ▼
                     validación anidada con ventana expansiva (2017–2021)
                     Ridge · boosting (cuadrático y absoluto) · media · persistencia
                                                 │
                                                 ▼
                 regla de decisión · importancia por retirada · sensibilidades
                                                 │
                                                 ▼
            intervalos y Monte Carlo (M2, M4, M8) · pronóstico 2026 congelado
```

## Diseño experimental

- **Validación anidada:** años externos 2017–2021; para cada uno se entrena con los años anteriores y se eligen hiperparámetros con los 3 años previos (al menos 8 años de historia). Todas las variantes usan las mismas filas.
- **Rejillas (8 configuraciones por modelo):** Ridge `alpha` de 0,1 a 1.000.000; boosting `max_depth` {2, 3}, `max_iter` {100, 300}, `l2_regularization` {0, 10}, con `learning_rate` 0,05, `min_samples_leaf` 20 y `random_state` 0.
- **Formulaciones del objetivo (experimento final):** directa, corrección de persistencia (aprende FCL(t+1) − FCL(t)) y relativa al activo.
- **Preprocesamiento:** imputación por mediana y estandarización ajustadas solo con el entrenamiento de cada pliegue.
- **Sensibilidades:** rezago t−1 de los 7 externos, exclusión de la empresa dominante y corte operativo al 30 de abril de t+1.

## Experimentos y resultados

RMSE en la unidad monetaria reportada. Detalle completo: [docs/EXPERIMENTOS_Y_RESULTADOS.md](https://github.com/RicardoVillena/tesis-flujo-caja-ia/blob/mejora-de-sprint/docs/EXPERIMENTOS_Y_RESULTADOS.md).

| ID | Etapa | Qué se evaluó | Resultado principal |
|---|---|---|---|
| X01 | Sprint 06 | Ridge E0–E2, alpha = 1 | R² de prueba negativo (USD −2,03; PEN −1,49) |
| X02 | Sprint 06 | alpha por CV, recorte y política sectorial | USD R² 0,509; PEN −4,51 por el sector bancario |
| X03 | Sprint 07 | Clasificación sectorial trazable | Jerarquía sectorial versionada |
| X04 | Sprint 08 | Auditoría de 26 atributos | 21 hallazgos; 0 con disponibilidad verificada, 12 con posible fuga |
| X05 | Sprint 08 | Ablación | Se conservan los 26 atributos |
| X06 | Sprint 08 | Comparación de modelos | USD: gana la persistencia (192.066); PEN: boosting 911.069 frente a Ridge 919.862 |
| X07 | Sprint 09 | Variantes E0–E4, t−1, importancia | Sin aporte estable de macro ni bursátil; E4 no mejora |
| X08 | Alineación | Población no financiera | PEN: persistencia 236.117 frente a 262.107 de los modelos directos |
| X09 | Experimento final | 38 procedimientos por moneda | `persistencia\|boosting_abs:E1` supera a la persistencia: USD 188.714 (−1,75 %, 5 de 5 años); PEN 233.621 (−1,06 %, 4 de 5) |
| X10 | Importancia final | Retirada de atributos | Aportan sobre todo los rezagos de FCO y FCL |
| X11 | IA07 | Optimización de alpha | Mediana −51 % frente a alpha fijo; el método de búsqueda cambia menos de 1,5 % |

Procedimientos complementarios (rama `mejora-de-sprint`, carpeta [reports/mejoras_metodologicas/](https://github.com/RicardoVillena/tesis-flujo-caja-ia/tree/mejora-de-sprint/reports/mejoras_metodologicas)):

| Código | Qué se evaluó | Resultado frente a `persistencia\|boosting_abs:E1` |
|---|---|---|
| Línea B | Atributos alternativos, recorte y asinh | Mejora a Ridge (USD −10,71 %, PEN −46,51 %), no a E1 |
| Línea C | 6.000 intentos TPE frente a aleatoria; Elastic Net y Huber | Sin ganador |
| Línea D | LightGBM y XGBoost (640 configuraciones) | No superan a E1 |
| M2/M4 | Ensamble anclado e intervalos escalados | PEN −2,16 % frente a la persistencia; al 95 %, intervalos 52,45 % (USD) y 35,47 % (PEN) más angostos |
| M3 | Corrección por moneda y sector | Solo la corrección por moneda en USD cumple (−1,00 %) |
| M5 | TabICLv2 | No mejora |
| M6 | Precios de metales para mineras | No mejora |
| M7 | LSTM y GRU (secuencias t−3 a t, 5 semillas) | Peores (LSTM USD +3,65 %) |
| M8 | Monte Carlo, 10.000 escenarios por bootstrap | CRPS −1,44 % (USD) y −2,84 % (PEN) frente a Monte Carlo centrado en la persistencia; AUC de P(FCL<0) 0,76–0,77 |
| Último sprint | Ablación por grupos y curva de tamaño | USD: historia del flujo (+1,01 %) y macro (+1,43 %) aportan 5 de 5; 75 % → 100 % de datos reduce el RMSE < 1 % |

**Mejora del dataset** ([mejora_dataset/](https://github.com/RicardoVillena/tesis-flujo-caja-ia/tree/mejora-de-sprint/mejora_dataset), avances 01–14): linaje de FCO y CAPEX confirmado con una sola contradicción en 6.047 casos (J40989, 2025); cobertura del FCL de 94,46 %; corte operativo al 30 de abril de t+1; 23 pares verificados con insumos fechados (0,82 % de 2.822 orígenes); pronóstico 2026 congelado para 7 emisoras.

**Lectura conjunta.** La persistencia es una referencia difícil de superar. La única mejora consistente en ambas monedas es pequeña (−1,75 % y −1,06 %) y proviene de corregir la persistencia con boosting de pérdida absoluta. Las variables externas no muestran un aporte general estable. Los resultados son exploratorios, porque los años 2017–2021 se examinaron en varias etapas.

## Estructura del repositorio

```text
data/
  raw/            originales SMV, BCRP, BVL y Damodaran con manifiestos SHA-256
  processed/      panel base, atributos y paneles integrados
src/              módulos: ingesta SMV, ingeniería, auditoría, sprints, líneas B–D, M6–M8, último sprint
notebooks/        02–09, EDA, sprint_07/08/09 e ia07
scripts/          reproduce_*.py, uno por etapa
tests/            pruebas automatizadas (unittest)
reports/          salidas por etapa: sprint_06 … sprint_09, ia07, mejoras_metodologicas, ultimo_sprint
mejora_dataset/   avances 01–14 de verificación documental de la SMV
docs/             índice, estado, experimentos, datasets, reproducibilidad y tesis/
```

Punto de entrada técnico: [docs/INDICE_PARA_AGENTES_IA.md](https://github.com/RicardoVillena/tesis-flujo-caja-ia/blob/mejora-de-sprint/docs/INDICE_PARA_AGENTES_IA.md). Nota: `docs/ESTADO_MODELOS.md` se escribió antes de M7 y M8; LSTM, GRU y Monte Carlo ya están implementados como pilotos en `mejora-de-sprint`.

## Ramas

| Rama | Contenido | Último commit |
|---|---|---|
| `main` (y `sprint-06/07/08`, `eda`, `feature-engineering`) | Hasta el Sprint 08 | `8404fce`, 29-10-2026 |
| `sprint-09-variantes-importancia` | Sprint 09, experimento final, IA07 | `013316b`, 27-11-2026 |
| `feature/plan-mejora-dataset-smv-2026` | Plan de mejora del dataset | `9b72c70`, 02-12-2026 |
| `feature/matrices-academicas-fcl` | Matrices de consistencia y operacionalización | `ab08e79`, 03-12-2026 |
| `mejora-de-sprint` | Todo lo anterior + líneas B–D, M2–M8, mejora del dataset y último sprint | `ea915e1`, 10-12-2026 |
| `tesis-capitulos-i-ii` | Documento de tesis en Markdown y este README | — |

## Cómo reproducir

Guía completa: [docs/GUIA_REPRODUCIBILIDAD.md](https://github.com/RicardoVillena/tesis-flujo-caja-ia/blob/mejora-de-sprint/docs/GUIA_REPRODUCIBILIDAD.md). Resumen:

```bash
git clone -b mejora-de-sprint https://github.com/RicardoVillena/tesis-flujo-caja-ia.git
cd tesis-flujo-caja-ia
python3.12 -m venv ~/.venvs/tesis-fcl
~/.venvs/tesis-fcl/bin/pip install -r requirements-feature-engineering.txt -r requirements-ia07.txt
export OMP_NUM_THREADS=1
python -m unittest discover -s tests              # 151 de 154 pasan (3 fallos históricos de integridad)
python scripts/reproduce_features.py --check      # atributos byte a byte
python scripts/reproduce_sprint_09.py             # ~7 min
python scripts/reproduce_experimento_final.py     # exige el protocolo versionado
```

Versiones: Python 3.12, pandas 3.0.6, NumPy 2.5.4, scikit-learn 1.9.1, optuna 4.9.0. En la auditoría de reproducibilidad coincidieron 4.582 huellas SHA-256. No se guardan modelos serializados: los resultados se regeneran con los scripts.

## Limitaciones

- El objetivo es un FCL preliminar, no un FCFF: el panel no tiene EBIT, impuestos, depreciación, capital de trabajo ni deuda financiera.
- No hay fechas de publicación ni versiones históricas para todo el panel; la disponibilidad temporal se aproxima con el rezago t−1 y el corte al 30 de abril.
- La escala monetaria por emisor no está acreditada (casos CD0009 2016 y FOSSAL 2017).
- El error se concentra en pocas empresas (Cerro Verde explica el 60 % del error de la persistencia en dólares).
- Los años 2017–2021 se reutilizaron y la prueba 2022–2025 se consultó en el Sprint 06: no hay confirmación independiente.
- El script que consolidó el panel base desde la SMV no está versionado; la mejora del dataset reprodujo sus filas desde los XML oficiales.

## Autor

Ricardo Villena

Maestría en Inteligencia Artificial  
Universidad Nacional de Ingeniería – UNI  
Lima, Perú  
2026

---

# Anexo A. Plan inicial (histórico)

> Esta sección es el plan original del proyecto. Varias técnicas y carpetas (`models/`, `results/`, `app/`, Streamlit, SHAP) no se implementaron; el estado real está en las secciones anteriores.

## Descripción del proyecto

Este proyecto corresponde al desarrollo de una tesis de Maestría en Inteligencia Artificial orientada a la predicción del Flujo de Caja Libre (Free Cash Flow, FCL) mediante técnicas de Machine Learning, Deep Learning e Inteligencia Artificial Explicable.

La investigación busca desarrollar y evaluar modelos capaces de mejorar la estimación del flujo de caja libre utilizando información financiera histórica, variables empresariales y, cuando corresponda, variables macroeconómicas.

El sistema permitirá comparar modelos financieros tradicionales con modelos basados en inteligencia artificial y determinar si estos últimos permiten obtener mejores resultados predictivos.

---

## Objetivo general

Desarrollar un modelo basado en inteligencia artificial para la predicción del Flujo de Caja Libre de empresas, evaluando su precisión frente a métodos tradicionales de estimación financiera.

---

## Objetivos específicos

1. Analizar y preparar los datos financieros históricos utilizados en la investigación.

2. Identificar las variables financieras con mayor relación con el comportamiento del Flujo de Caja Libre.

3. Desarrollar modelos tradicionales, de Machine Learning y Deep Learning para la predicción financiera.

4. Comparar el desempeño de los modelos mediante métricas estadísticas y predictivas.

5. Aplicar técnicas de Inteligencia Artificial Explicable para identificar la influencia de las variables sobre las predicciones.

6. Generar escenarios financieros y estimaciones de incertidumbre mediante simulación.

---

## Variable objetivo

La variable principal de la investigación es el Flujo de Caja Libre.

Su cálculo general se representa mediante:

FCL = EBIT × (1 − Tasa de impuesto) + Depreciación − CAPEX − Δ Capital de Trabajo

Los principales componentes considerados son:

EBIT  
Tasa de impuesto  
Depreciación y amortización  
CAPEX  
Capital de trabajo  
Ventas  
Costos  
Márgenes operativos  
Variables financieras históricas  
Variables macroeconómicas

---

## Técnicas utilizadas

### 1. Análisis Exploratorio de Datos

Se realizará un análisis exploratorio para conocer las principales características de los datos.

Se analizarán:

Distribución de variables  
Tendencias históricas  
Correlaciones  
Valores faltantes  
Valores atípicos  
Estacionalidad  
Comportamiento temporal de las variables financieras

---

## 2. Preprocesamiento de datos

El proceso de preparación incluirá:

Limpieza de datos  
Tratamiento de valores faltantes  
Detección y tratamiento de outliers  
Normalización o estandarización  
Transformación de variables  
Codificación cuando corresponda  
Organización cronológica de las observaciones

---

## 3. Ingeniería de características

Se crearán nuevas variables que puedan mejorar la capacidad predictiva de los modelos.

Entre ellas:

Rezagos temporales  
Promedios móviles  
Tasas de crecimiento  
Variaciones porcentuales  
Ratios financieros  
Margen operativo  
ROA  
ROE  
Nivel de endeudamiento  
Capital de trabajo  
CAPEX  
Crecimiento de ventas  
Variables macroeconómicas

---

## 4. Modelos de referencia

Se utilizarán modelos tradicionales como línea base de comparación.

Entre los modelos considerados se encuentran:

Regresión lineal  
ARIMA  
Modelos financieros tradicionales de proyección

Estos modelos servirán como benchmark para evaluar las mejoras obtenidas mediante inteligencia artificial.

---

## 5. Machine Learning

Los principales algoritmos considerados son:

Random Forest  
XGBoost  
LightGBM  
Support Vector Regression  
Regresión regularizada

Estos modelos permitirán identificar relaciones no lineales entre las variables financieras.

---

## 6. Deep Learning

Para el análisis de series temporales podrán evaluarse modelos de redes neuronales como:

LSTM  
GRU  
Redes neuronales multicapa

LSTM y GRU permitirán capturar dependencias temporales presentes en los datos financieros.

---

## 7. Validación temporal

Debido a la naturaleza temporal de los datos financieros, no se realizará únicamente una división aleatoria de entrenamiento y prueba.

Se utilizarán técnicas como:

Train-Test temporal  
Time Series Cross Validation  
Walk-Forward Validation

Esto permitirá evitar la fuga de información del futuro hacia el entrenamiento del modelo.

---

## 8. Métricas de evaluación

Los modelos serán evaluados mediante diferentes métricas.

MAE – Mean Absolute Error

RMSE – Root Mean Squared Error

MAPE – Mean Absolute Percentage Error

sMAPE – Symmetric Mean Absolute Percentage Error

R² – Coeficiente de determinación

Las métricas permitirán determinar qué modelo ofrece mayor precisión en la predicción del Flujo de Caja Libre.

---

## 9. Inteligencia Artificial Explicable

Se utilizarán técnicas de Explainable Artificial Intelligence para interpretar las predicciones realizadas por los modelos.

La principal técnica considerada es:

SHAP – SHapley Additive exPlanations

SHAP permitirá identificar:

Variables más importantes  
Impacto de cada variable  
Dirección de la influencia  
Explicación global del modelo  
Explicación individual de cada predicción

---

## 10. Simulación Monte Carlo

La simulación Monte Carlo permitirá incorporar incertidumbre dentro de las proyecciones financieras.

Se podrán generar múltiples escenarios modificando variables como:

Ventas  
Costos  
Margen operativo  
CAPEX  
Capital de trabajo  
Tasa de crecimiento

Como resultado se obtendrá una distribución probabilística del Flujo de Caja Libre en lugar de una única predicción puntual.

---

## 11. Análisis de escenarios

El sistema permitirá generar diferentes escenarios financieros.

Escenario optimista  
Escenario base  
Escenario pesimista  
Escenario de estrés

Estos escenarios podrán utilizarse como apoyo para la toma de decisiones financieras.

---

## Metodología de ingesta de datos (propuesta; implementación parcial)

La investigación empleará un proceso de ingesta estructurado, reproducible y trazable para integrar información financiera proveniente principalmente de la Superintendencia del Mercado de Valores (SMV), complementada posteriormente con información bursátil de la Bolsa de Valores de Lima (BVL) y variables macroeconómicas oficiales.

### Fuente principal: Superintendencia del Mercado de Valores

La SMV será utilizada como fuente principal para la obtención de información financiera histórica de las empresas consideradas en la investigación.

La ingesta comprenderá principalmente información proveniente de:

- Estado de Situación Financiera
- Estado de Resultados
- Estado de Flujos de Efectivo
- Información financiera complementaria

Las principales variables a recuperar serán:

- Ventas
- EBIT o utilidad operativa
- Impuesto a la renta
- Depreciación y amortización
- Activo corriente
- Pasivo corriente
- Efectivo
- Cuentas por cobrar
- Inventarios
- Propiedad, planta y equipo
- CAPEX
- Flujo de efectivo operativo



### Servicio Web de Información Financiera de la SMV

La automatización de la ingesta de datos financieros se realizará mediante el Web Service oficial de Información Financiera de la Superintendencia del Mercado de Valores (SMV), disponible en https://mvnet.smv.gob.pe/ws_od_eeff/WebServiceInfoFinanciera.asmx. Este servicio permite consultar programáticamente diferentes estados financieros mediante las operaciones `obtener_BalanceGeneral`, `obtener_CambiosPatrimonio`, `obtener_EFData`, `obtener_FlujoEfectivo`, `obtener_GanciaPerdida`, `obtener_InfoFinanciera` y `obtener_ResultadosIntegrales`.

Para esta investigación se priorizarán las operaciones `obtener_InfoFinanciera`, para identificar empresas y periodos disponibles; `obtener_BalanceGeneral`, para recuperar información de activos, pasivos, patrimonio y capital de trabajo; `obtener_GanciaPerdida`, para obtener ventas, utilidad operativa, EBIT e impuesto; y `obtener_FlujoEfectivo`, para recuperar información relacionada con flujos operativos, actividades de inversión y componentes vinculados con el CAPEX.

El proceso de ingesta realizará consultas automáticas por ejercicio, periodo y tipo de información financiera mediante scripts desarrollados en Python. Estos scripts enviarán solicitudes al Web Service de la SMV, recibirán respuestas en formato XML/SOAP, extraerán los registros y los convertirán a una estructura tabular adecuada para su procesamiento.

La información recopilada se organizará en tres etapas. En la primera se conservarán los datos originales obtenidos de las fuentes oficiales, sin alterar su contenido. En la segunda se efectuarán los procedimientos de depuración, homologación, normalización y validación de los registros. Finalmente, se integrarán las variables financieras, macroeconómicas y bursátiles en un conjunto de datos estructurado para el cálculo del Flujo de Caja Libre y el desarrollo de los modelos predictivos.

El proceso comprenderá la consulta automatizada de los servicios de información financiera de la SMV, la recuperación de los estados financieros, la recepción y transformación de los registros XML/SOAP, el almacenamiento de los archivos originales, la depuración y validación de los datos y la construcción del conjunto de información consolidado. Posteriormente, se incorporarán las variables macroeconómicas y bursátiles disponibles, y se preparará el conjunto de datos para el entrenamiento y evaluación de los modelos de inteligencia artificial.

Para garantizar la trazabilidad y reproducibilidad del proceso, cada consulta almacenará metadatos como fecha de ingesta, fuente, operación utilizada, ejercicio, periodo, tipo de información, empresa, estado de la consulta, número de registros y archivo de origen.

### Proceso de adquisición, preparación e integración de datos

El procesamiento de la información comprende tres etapas:

1. Adquisición de datos: recuperación y almacenamiento de los registros originales procedentes de las fuentes oficiales, conservando su estructura y procedencia.

2. Preparación y validación: depuración de registros, homologación de variables, estandarización de formatos y verificación de consistencia temporal y financiera.

3. Integración de datos: consolidación de las variables empresariales, macroeconómicas y bursátiles en un conjunto de información longitudinal destinado al análisis estadístico y al desarrollo de modelos predictivos.

---

# Pipeline de la investigación

Datos financieros históricos

↓

Limpieza y preprocesamiento

↓

Análisis Exploratorio de Datos

↓

Ingeniería de características

↓

Selección de variables

↓

Modelos tradicionales

↓

Machine Learning

↓

Deep Learning

↓

Validación temporal

↓

Evaluación de métricas

↓

Selección del mejor modelo

↓

Inteligencia Artificial Explicable – SHAP

↓

Simulación Monte Carlo

↓

Generación de escenarios

↓

Predicción del Flujo de Caja Libre

↓

Apoyo a la toma de decisiones financieras

---

# Arquitectura propuesta

```text
FUENTES DE DATOS
       |
       v
INGESTA DE DATOS
       |
       v
PREPROCESAMIENTO
       |
       v
EDA
       |
       v
FEATURE ENGINEERING
       |
       v
SELECCIÓN DE VARIABLES
       |
       +-----------------------------+
       |              |              |
       v              v              v
    ARIMA          XGBoost        LSTM / GRU
       |              |              |
       +--------------+--------------+
                      |
                      v
              COMPARACIÓN DE MODELOS
                      |
                      v
               MEJOR MODELO
                      |
             +--------+--------+
             |                 |
             v                 v
           SHAP          MONTE CARLO
             |                 |
             +--------+--------+
                      |
                      v
                ESCENARIOS
                      |
                      v
            PREDICCIÓN DEL FCL
```

---

# Tecnologías

Python

Pandas

NumPy

Scikit-learn

XGBoost

LightGBM

TensorFlow / Keras

Statsmodels

SHAP

Matplotlib

Jupyter Notebook

Streamlit

---

# Estructura del proyecto

```text
tesis_flujo_caja_ia/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
│
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_preprocesamiento.ipynb
│   ├── 03_feature_engineering.ipynb
│   ├── 04_modelo_baseline.ipynb
│   ├── 05_machine_learning.ipynb
│   ├── 06_deep_learning.ipynb
│   ├── 07_validacion.ipynb
│   ├── 08_shap.ipynb
│   └── 09_monte_carlo.ipynb
│
├── src/
│   ├── data_processing.py
│   ├── feature_engineering.py
│   ├── models.py
│   ├── evaluation.py
│   ├── explainability.py
│   └── simulation.py
│
├── models/
│
├── results/
│   ├── figures/
│   ├── metrics/
│   └── predictions/
│
├── app/
│   └── app.py
│
├── requirements.txt
│
└── README.md
```

---

# Flujo de ejecución

El proyecto seguirá aproximadamente la siguiente secuencia:

```text
01_eda.ipynb

02_preprocesamiento.ipynb

03_feature_engineering.ipynb

04_modelo_baseline.ipynb

05_machine_learning.ipynb

06_deep_learning.ipynb

07_validacion.ipynb

08_shap.ipynb

09_monte_carlo.ipynb
```

---

# Resultados esperados

Se espera determinar si los modelos basados en inteligencia artificial permiten obtener una mayor precisión en la predicción del Flujo de Caja Libre frente a los métodos tradicionales.

También se espera identificar las variables que tienen mayor influencia sobre el comportamiento del FCL y desarrollar una herramienta que permita realizar predicciones, análisis de escenarios y estimaciones de riesgo.

---

# Aplicación final

Como producto complementario se podrá desarrollar una aplicación en Streamlit que permita:

Cargar información financiera  
Ejecutar el modelo predictivo  
Visualizar la predicción del FCL  
Comparar escenarios  
Mostrar métricas del modelo  
Mostrar gráficos históricos  
Mostrar explicaciones SHAP  
Ejecutar simulaciones Monte Carlo  
Exportar resultados

---


---

# Anexo B. Bitácora de la Semana 5 (histórico)


## Semana 5 — Feature Engineering implementado

El notebook [`notebooks/02_feature_engineering.ipynb`](notebooks/02_feature_engineering.ipynb) prepara la predicción de **FCL_preliminar(t+1)** con información de t y anteriores. Este objetivo cumple `FCO + CAPEX_reportado` con el signo original; **no constituye un FCFF económicamente validado**.

El panel observado contiene 4.221 registros anuales de 336 empresas entre 2005 y 2025. Se generan **22 predictores**: ocho ratios financieros, cuatro variaciones y diez características temporales (rezagos 1–3, medias y desviaciones móviles). Las ventanas se interrumpen ante huecos o cambios de moneda. No se convierten monedas, completan años ni imputan objetivos.

Se conservan 4.221 filas en `data/processed/features_financieras.csv`, con 57 columnas que distinguen fuentes, predictores y controles. Hay **3.560 pares elegibles de 309 empresas** con objetivo anual siguiente observado y moneda consistente: 2.869 de entrenamiento (año objetivo hasta 2021) y 691 de prueba (2022–2025). De esos pares, 2.251 tienen los 22 predictores observados. La exportación conserva faltantes; la imputación mediana y RobustScaler en un Pipeline ilustrativo se ajustan solo con entrenamiento, por moneda, en memoria. No se entrenan modelos.

Para reproducir, con el entorno Conda `tesis-fcl` ya disponible:

```bash
conda activate tesis-fcl
python -m unittest discover -s tests -v
python scripts/execute_feature_engineering.py
```

Se requiere Python 3.12.x; ejecución verificada con 3.12.15. Las versiones verificadas están en [`requirements-feature-engineering.txt`](requirements-feature-engineering.txt); este flujo no instala paquetes. Jupyter necesita comunicación local con el kernel. También puede ejecutarse el notebook completo desde Jupyter seleccionando `tesis-fcl`.

- Cálculo reproducible: [`src/feature_engineering.py`](src/feature_engineering.py).
- Pruebas automatizadas: [`tests/test_feature_engineering.py`](tests/test_feature_engineering.py).
- Diccionario completo: [`reports/diccionario_features.md`](reports/diccionario_features.md).
- Resultados y límites: [`reports/resumen_feature_engineering.md`](reports/resumen_feature_engineering.md).
- Evidencia de ejecución y hashes de archivos protegidos: `reports/validacion_ejecucion.json`.

La selección de predictores es explícita en `PREDICTORS`; las columnas objetivo, moneda futura, elegibilidad, partición y demás controles **no forman X**. Las correlaciones se exploran solo en entrenamiento. El notebook conserva el EDA anterior y los datos originales.

Persisten limitaciones: escala monetaria no acreditada para el panel, etiqueta `D lares` deteriorada, códigos FCO/CAPEX pendientes de validación, ausencia de fechas de publicación y versiones históricas, sectores financieros heterogéneos e historiales de hasta 21 años. El corte por ejercicio es retrospectivo: antes de entrenar se debe auditar la publicación efectiva de las etiquetas en la frontera temporal. El Excel complementario no se integró sin homologación. Los resultados no acreditan capacidad predictiva.

### Correcciones de la auditoría independiente (Antigravity)

Se atendieron HAL-01–HAL-12, con detalle en [`reports/correcciones_antigravity.md`](reports/correcciones_antigravity.md). Se mantienen 22 características exportadas y se define `PREDICTORS_NO_COLINEALES` de 19 variables: excluye `fcl_activo` y las dos medias móviles, redundantes con otros predictores. El rango y VIF se verifican únicamente con entrenamiento; persiste correlación alta entre algunas características y deben evaluarse regularización y explicaciones agrupadas en la siguiente etapa.

CAPEX positivo invalida internamente todas las derivaciones de FCL y su etiqueta futura, preservando las columnas fuente. Rotación y crecimiento de ingresos exigen ingreso actual positivo. La preparación usa `SimpleImputer` y `RobustScaler` dentro de un Pipeline ajustado por moneda; hay que clonarlo y reajustarlo en cada pliegue temporal, sin reutilizar matrices transformadas globalmente.

El notebook cuantifica el sesgo de los casos completos con tablas por año y moneda y Mann-Whitney exploratorio. **No usar `dropna()` sobre predictores para modelado.** También incluye estratificación por revisión interanual y una sensibilidad de escala en memoria: rezagos/ventanas y objetivo divididos por activos positivos de t, con moneda consistente para el objetivo. No se amplía la lista de 22 ni se cambia el objetivo principal. La evaluación predictiva de estas sensibilidades queda para Semana 6; no se entrenan modelos aquí.


### Entrega completa al profesor — Semana 5

La rama de entrega es `feature-engineering`. Se incluyen:

- [Panel original: 4.221 filas](data/processed/panel_fcl_preliminar.csv).
- [Cálculos completos: 4.221 filas, 57 columnas y 22 características](data/processed/features_financieras.csv), sin eliminar NaN ni banderas.
- [Notebook ejecutado](notebooks/02_feature_engineering.ipynb), con fórmulas, tablas, gráficos e interpretaciones.
- [Funciones de cálculo](src/feature_engineering.py), [diccionario](reports/diccionario_features.md) y [trazabilidad individual de las 22 variables y los objetivos](reports/trazabilidad_variables.md).
- [Validación de cálculos](reports/validacion_calculos.json), [resumen académico](reports/resumen_feature_engineering.md), pruebas en `tests/` y evidencia de ejecución en `reports/validacion_ejecucion.json`.
- 22 XML de la SMV en `data/raw/smv/`, con [inventario y SHA-256](reports/trazabilidad_smv.json). Licencia y atribución: [data/README.md](data/README.md).

Las fichas específicas de principales cuentas y flujo de efectivo de la SMV
indican ODbL. Los XML y la base adaptada se entregan con los avisos correspondientes.
El Excel complementario y el informe interno de auditoría permanecen locales.

Para crear el entorno y reproducir desde un clon de esta rama:

```bash
conda env create -f environment-feature-engineering.yml
conda activate tesis-fcl
python -m ipykernel install --user --name tesis-fcl --display-name tesis-fcl
python -m unittest discover -s tests -v
python scripts/reproduce_features.py --check
python scripts/execute_feature_engineering.py
python scripts/reproduce_features.py --check
```

`python scripts/reproduce_features.py` regenera el dataset sin Jupyter.
`--check` exige igualdad byte a byte y preservación de NaN frente al CSV entregado.
Los faltantes se escriben como campos vacíos y se recuperan con `pd.read_csv`;
RPJ y RUC se leen como texto. No se convierten monedas ni se imputa el dataset.

El [procedimiento completo y sus límites](reports/procedimiento_smv.md) distingue
lo implementado de lo pendiente. **Feature Engineering es reproducible desde el
panel incluido. La reconstrucción histórica del panel desde fuentes oficiales
sigue incompleta**: faltan las respuestas de detalle FCO/CAPEX y el código de
selección, revisiones y consolidación. Los XML de resumen no contienen FCO/CAPEX.

Publicación remota y autenticación: [entrega y publicación](reports/entrega_semana5.md).

Revisión previa a publicación: [matriz de trazabilidad, examen del Excel y estado de entrega](reports/revision_entrega_semana5.md). Esta revisión no ejecuta operaciones de publicación.

