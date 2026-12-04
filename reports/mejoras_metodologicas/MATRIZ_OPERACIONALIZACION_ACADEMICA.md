# MATRIZ DE OPERACIONALIZACIÓN DE VARIABLES

**Tesis de Maestría en Inteligencia Artificial — UNI**  
**Versión académica para revisión del profesor · Diciembre de 2026**  
**Estado: propuesta metodológica, sujeta a aprobación del asesor.**

**Título provisional:** Predicción anual del flujo de caja libre preliminar y cuantificación de la incertidumbre mediante modelos predictivos en emisoras no financieras peruanas.

> **Criterio de construcción:** en una matriz de operacionalización se especifican, por cada variable, su definición conceptual y operacional, dimensiones, indicadores, medición, escala y fuente/instrumento. Los algoritmos concretos son **categorías de la estrategia predictiva** y los ratios empresariales son **predictores observados**, no dimensiones de la inteligencia artificial.

## I. Identificación y clasificación de las variables

| Código | Variable / constructo | Papel en el estudio | Naturaleza y escala |
|:--|:--|:--|:--|
| **VI** | Estrategia de modelamiento predictivo | Factor de comparación entre procedimientos; no asignación experimental aleatoria | Categórica, nominal |
| **VD** | Desempeño de predicción del FCL preliminar | Resultado principal de la comparación de métodos | Cuantitativa continua; razón para errores, índice adimensional para R² |
| **VO** | Flujo de caja libre preliminar anual observado en t+1 | Variable objetivo cuyo valor se predice; **distinta de la VD de desempeño** | Cuantitativa continua, monetaria |
| **VC** | Conjunto de información predictora disponible hasta t | Covariables y bloques de información; factores en el análisis incremental | Cuantitativas y algunas categóricas |
| **VR** | Calidad de intervalos y desempeño de priorización retrospectiva | Resultados secundarios vinculados a OE2 y OE3 | Cuantitativas continuas y proporciones |

**Advertencia:** esta clasificación explicita el diseño comparativo de procedimientos; no afirma una relación causal entre aplicar IA y generar más efectivo en las empresas. El estudio compara **errores de pronóstico**, no los efectos de un tratamiento sobre el FCL real.

## II. Matriz de operacionalización de la variable independiente (VI)

**Variable:** Estrategia de modelamiento predictivo.  
**Definición conceptual:** conjunto de procedimientos estadísticos o de aprendizaje que transforma información observada previamente en una estimación del FCL futuro, cuya utilidad se determina por desempeño fuera de muestra.  
**Definición operacional:** procedimiento aplicado a la misma unidad empresa-año y horizonte de predicción, bajo los cortes temporales, universo y criterios comparativos establecidos, identificado por su familia y configuración documentada.

| Dimensión | Indicador | Medición / categoría operativa | Escala | Técnica e instrumento | Fuente |
|:--|:--|:--|:--|:--|:--|
| **Modelo de referencia** | Tipo de procedimiento de referencia | Persistencia histórica y otras referencias efectivamente documentadas; no incorporar algoritmos no ejecutados como resultados | Nominal | Análisis documental y evaluación computacional; protocolo de comparación | Repositorio, especificaciones y salidas de evaluación |
| **Procedimiento candidato** | Familia y especificación del modelo | E1 y demás candidatos realmente evaluados, con identificación de versión | Nominal | Revisión de configuración y resultados; ficha de extracción técnica | Registros de experimentos |
| **Condiciones de evaluación** | Estrategia temporal y horizonte | Ventanas expansivas; horizonte anual t+1; evaluación por moneda y año | Nominal / tiempo | Ficha metodológica de extracción | Protocolo de evaluación |
| **Información incorporada** | Bloques de predictores usados por modelo | Financiero; macroeconómico; bursátil, según disponibilidad documentada | Nominal (presencia/ausencia por bloque) | Ficha de especificaciones de modelos | Diccionario de variables y configuración |

**No confundir:** un nombre comercial o técnico de algoritmo es un **nivel nominal** de VI; MAE y RMSE son indicadores de VD, no dimensiones de VI.

## III. Matriz de operacionalización de la variable dependiente (VD)

**Variable:** Desempeño predictivo del FCL preliminar.  
**Definición conceptual:** grado de concordancia entre las estimaciones de un modelo y los valores de FCL preliminar posteriormente observados, evaluado en datos no utilizados para ajustar el procedimiento.  
**Definición operacional:** métricas calculadas sobre los mismos pares empresa-año de evaluación, identificando moneda y año objetivo, utilizando predicciones \(\hat y_{i,t+1}\) y valores observados \(y_{i,t+1}\).

| Dimensión | Indicador | Fórmula o criterio de cálculo | Escala / interpretación | Técnica e instrumento | Fuente |
|:--|:--|:--|:--|:--|:--|
| **Exactitud absoluta** | Error absoluto medio (MAE) | MAE = (1/n) Σ abs(y − ŷ) | Razón, unidades monetarias; **menor es mejor** | Análisis cuantitativo; matriz de resultados de evaluación | FCL observado y pronósticos |
| **Exactitud cuadrática** | Raíz del error cuadrático medio (RMSE) | RMSE = sqrt[(1/n) Σ (y − ŷ)²] | Razón, unidades monetarias; **menor es mejor** | Análisis cuantitativo; matriz de resultados de evaluación | FCL observado y pronósticos |
| **Ajuste predictivo fuera de muestra** | Coeficiente R² de prueba | R² = 1 − Σ(y − ŷ)² / Σ(y − promedio observado de evaluación)² | Índice adimensional, puede ser negativo; **mayor es mejor** | Análisis cuantitativo; matriz de resultados de evaluación | FCL observado y pronósticos |
| **Mejora frente a referencia** | Variación relativa del error | ΔRMSE (%) = 100 × (RMSE_candidato / RMSE_referencia − 1) | Porcentaje; negativo implica menor error del candidato | Comparación emparejada; ficha de contraste | Resultados candidatos y referencias |
| **Consistencia temporal** | Error por año y moneda | MAE/RMSE por estrato temporal y monetario, con las mismas observaciones | Razón; comparación estratificada | Análisis longitudinal; matriz comparativa | Salidas de validación |

**Regla metodológica:** no comparar directamente RMSE en soles con RMSE en dólares como si fueran magnitudes homogéneas. No interpretar un R² negativo como porcentaje de precisión.

## IV. Matriz de operacionalización de la variable objetivo (VO)

**Variable:** Flujo de caja libre preliminar del año siguiente.  
**Definición conceptual:** aproximación a la generación de caja después de inversiones de capital. La definición operativa **todavía no se ha conciliado como flujo de caja libre para la firma (FCFF)**.  
**Definición operacional:** \(FCL_{preliminar,i,t+1}=FCO_{i,t+1}+CAPEX_{reportado,i,t+1}\), respetando el signo que registra la fuente.

| Dimensión | Indicador | Procedimiento de medición | Escala / unidad | Técnica / instrumento / fuente |
|:--|:--|:--|:--|:--|
| **Flujo de operación** | FCO anual observado | Importe anual del flujo de efectivo operativo reportado | Cuantitativa continua; PEN o USD | Revisión documental / ficha de extracción de EEFF SMV |
| **Inversión de capital** | CAPEX reportado anual | Partida de inversión identificada en la fuente, con signo documentado | Cuantitativa continua; PEN o USD | Revisión documental / ficha de extracción y trazabilidad contable SMV |
| **Flujo preliminar anual** | FCL preliminar (t+1) | Suma algebraica de FCO y CAPEX reportado bajo la convención de signos utilizada en el panel | Cuantitativa continua; PEN o USD | Cálculo documental / panel financiero y conciliación pendiente |

**Validez de constructo pendiente:** se requiere acreditar la escala y las unidades, el tratamiento de CAPEX y la conciliación entre el indicador preliminar, FCFF y el objetivo originalmente formulado como valoración mediante DCF. Esta matriz **no** declara ese problema resuelto.

## V. Matriz de operacionalización de los bloques de covariables (VC)

**Variable / factor:** Información explicativa disponible para el pronóstico.  
**Definición conceptual:** información financiera y del entorno que puede contener señales para anticipar el comportamiento de los flujos de caja de las empresas.  
**Definición operacional:** variables observadas o derivadas que estén disponibles como máximo hasta el momento de formulación del pronóstico; las fórmulas exactas y exclusiones deben remitirse al diccionario del repositorio.

| Dimensión | Indicadores académicos / familias observables | Operacionalización resumida | Escala | Técnica / instrumento y fuente |
|:--|:--|:--|:--|:--|
| **Situación financiera de la empresa** | Liquidez, endeudamiento, rentabilidad, márgenes y actividad | Ratios derivados de estados financieros; especificación exacta según diccionario | Razón o índice continuo | Análisis documental / ficha de EEFF SMV |
| **Dinámica financiera temporal** | Rezagos, cambios interanuales y agregados móviles | Atributos calculados solo con observaciones t y anteriores | Continua, según indicador | Análisis de series / panel longitudinal SMV |
| **Entorno macroeconómico** | Crecimiento PBI, inflación, tipo de cambio, tasa de referencia | Series BCRP alineadas según fecha de disponibilidad y frecuencia | Continua; % o unidades por serie | Análisis documental / fichas BCRP |
| **Información bursátil** | Indicadores de precio o negociación que se hayan podido homologar | Datos identificados por emisor e instrumento; disponibilidad y cobertura por verificar | Continua; unidades según indicador | Análisis documental / fichas de fuente bursátil |
| **Características de control** | Moneda, año objetivo y grupo de empresas | Estratificación, no predictores futuros encubiertos | Nominal / temporal | Diccionario de panel y protocolo |

**Importante:** esta tabla no implica que todos los indicadores estén presentes en cada experimento ni en todas las empresas. La operacionalización cerrada requiere enumerar las columnas efectivamente usadas y sus fórmulas verificadas.

## VI. Resultados complementarios (VR)

**Variable:** Calidad de las predicciones por intervalo y desempeño de la regla retrospectiva de revisión.  
**Definición conceptual:** fiabilidad y concentración de incertidumbre del pronóstico, junto con el alcance de una regla destinada a señalar casos para revisión financiera.  
**Definición operacional:** intervalos al 80 % y 95 % y regla documentada que señala un caso si el límite inferior del intervalo es cero o negativo.

| Dimensión | Indicador | Cálculo / medición | Escala | Técnica / instrumento y fuente |
|:--|:--|:--|:--|:--|
| **Calibración del intervalo** | Cobertura empírica | Nº de observados dentro del intervalo / nº evaluados × 100 | Razón (%) | Matriz de intervalos y observados |
| **Precisión del intervalo** | Amplitud media | Promedio(límite superior − límite inferior) | Razón, moneda | Matriz de intervalos |
| **Calidad conjunta** | Puntuación de intervalo | Puntuación predefinida que penalice amplitud y falta de cobertura | Cuantitativa; fórmula exacta según protocolo | Protocolo y resultados de evaluación |
| **Sensibilidad retrospectiva a FCL negativo** | Negativos señalados | Nº FCL observados negativos incluidos en lista / nº FCL observados negativos × 100 | Razón (%) | Tabla retrospectiva de alertas |
| **Carga de revisión** | Proporción de casos señalados | Nº casos marcados / nº casos evaluados × 100 | Razón (%) | Tabla retrospectiva de alertas |

**Interpretación restringida:** un caso señalado no acredita una pérdida económica futura, ni una recomendación de inversión. Los valores ya documentados corresponden a una evaluación retrospectiva, no a validación prospectiva.

## VII. Técnica, instrumento y consistencia final

| Elemento | Especificación de la investigación |
|:--|:--|
| **Técnica de obtención de datos** | Análisis documental de estados financieros y series oficiales. |
| **Instrumento de registro** | Ficha estructurada/diccionario de extracción de variables con trazabilidad empresa, periodo, unidad, fuente y fecha de disponibilidad. |
| **Técnica de análisis** | Evaluación cuantitativa longitudinal y comparativa de pronósticos fuera de muestra. |
| **Instrumento de evaluación** | Matriz de resultados empresa-año que vincula y observado, y pronosticado, errores, intervalos, procedimiento y periodo. |
| **Unidad de observación** | Empresa-año. |
| **Horizonte** | t+1 anual. |
| **Condiciones de comparabilidad** | Mismo conjunto de casos por comparación; moneda evaluada por separado; control de fugas temporales. |

### Correspondencia con la matriz de consistencia

| Objetivo específico | Variable(s) operacionalizada(s) | Indicadores |
|:--|:--|:--|
| **OE1. Exactitud puntual** | VI + VD + VO | MAE, RMSE, R², variación relativa |
| **OE2. Calidad de intervalos** | VI + VR + VO | Cobertura, amplitud, puntuación |
| **OE3. Regla retrospectiva** | VR + VO | Detección de flujos negativos y carga |
| **OE4. Contribución incremental de información** | VC + VI + VD | Diferencia de errores por ablación y estratos |

## VIII. Referencias y comprobaciones pendientes

**Fuentes del proyecto efectivamente revisadas:**
- [Informe de alineación con la tesis](alineacion_tesis/INFORME.md).
- [Propuesta de objetivos para el asesor](alineacion_tesis/PROPUESTA_OBJETIVOS.md).
- [Documento visual de consistencia](MATRICES_ACADEMICAS_FCL.md).

**Literatura para fundamentación, sujeta a revisión bibliográfica formal:** Dechow, Kothari y Watts (1998); Barth, Cram y Nelson (2001); literatura de valoración por flujos descontados (Damodaran). Se deben verificar referencias completas y correspondencia de cada indicador con las fuentes primarias antes de cerrar el capítulo metodológico.

**Pendiente de aprobación docente:** (1) alcance oficial de la tesis: DCF o pronóstico de FCL; (2) validación de FCFF; (3) especificación exacta de predictores y sus fórmulas; (4) protocolo de contrastes y cobertura muestral por comparación.

---
**Documento exclusivamente metodológico.** No modifica ni reentrena modelos. No presume que la inclusión de una técnica de IA cause cambios en el flujo de caja real.
