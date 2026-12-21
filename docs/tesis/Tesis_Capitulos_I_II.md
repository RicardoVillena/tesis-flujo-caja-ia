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

El flujo de caja libre (FCL) mide el efectivo que una empresa genera después de financiar sus inversiones de capital. Es una variable central para valorar compañías, evaluar su capacidad de pago de deuda y definir su política de dividendos. Jensen (1986) mostró que el FCL excedente genera conflictos de agencia entre gerentes y accionistas, porque los recursos que no se reinvierten ni se distribuyen pueden destinarse a proyectos que no crean valor. Anticipar el FCL con precisión es, por tanto, útil para el accionista y para el analista, que deben decidir qué empresas requieren una revisión más detallada de su generación futura de caja, y para el acreedor, que evalúa si esa caja alcanzará para atender la deuda.

Pese a esa importancia, el pronóstico del FCL suele apoyarse en procedimientos sencillos: proyecciones lineales de las partidas contables, construidas en hojas de cálculo y descontadas con una tasa obtenida del modelo de valoración de activos de capital (CAPM). Esta situación se manifiesta en dos síntomas, responde a causas identificables, tiene consecuencias previsibles y puede abordarse con un diseño que compare modelos de distinta flexibilidad.

El primer síntoma es que la práctica descansa en herramientas simples. La evidencia de campo muestra que la práctica financiera privilegia los métodos más conocidos. En una encuesta a 392 directores financieros, Graham y Harvey (2001) encontraron que las empresas grandes dependen sobre todo de las técnicas de valor presente y del CAPM, mientras que las pequeñas recurren con más frecuencia al periodo de recuperación. El 73,5 % de los encuestados declaró usar siempre o casi siempre el CAPM para estimar el costo del patrimonio, y el 74,9 % usaba el valor actual neto. En cambio, solo el 51,5 % aplicaba análisis de sensibilidad y apenas el 13,7 % empleaba simulación o valor en riesgo. Los autores concluyen que los ejecutivos aplican las técnicas que las escuelas de negocios han enseñado durante años, lo que indica que los métodos más flexibles tienen poca presencia en la práctica.

Este tipo de proyecciones se elabora, por lo general, en hojas de cálculo, herramienta de uso generalizado en las organizaciones y soporte de numerosas decisiones de alto impacto (Caulkins et al., 2007). Panko (1998) sistematizó la evidencia disponible sobre los errores en su construcción y concluyó que estos afectan a un porcentaje reducido de las celdas; sin embargo, dado que una hoja de gran tamaño contiene miles de celdas, la presencia de errores resulta prácticamente inevitable, y la cuestión relevante pasa a ser su número. Según el mismo autor, estas tasas de error son comparables a las observadas en la programación de software, con la diferencia de que el desarrollo de software se rige por disciplinas rigurosas orientadas a eliminar la mayor parte de los errores, mientras que la elaboración de hojas de cálculo se caracteriza por su informalidad y son escasas las organizaciones que cuentan con políticas para regularla. Panko (1998) sostiene, asimismo, que la verificación posterior al desarrollo resulta más determinante que las recomendaciones de diseño. En una revisión crítica de esta literatura, Powell et al. (2008) confirmaron que existe un amplio consenso sobre la frecuencia de los errores en las hojas de cálculo operativas y sobre su capacidad de inducir decisiones erróneas con costos de millones de dólares; no obstante, advirtieron que el conocimiento sobre los tipos de error, su origen y los mecanismos para detectarlos continúa siendo limitado. En la misma línea, Caulkins et al. (2007) entrevistaron a 45 ejecutivos, gerentes y analistas de los sectores privado, público y sin fines de lucro; la casi totalidad de los entrevistados afirmó que los errores son frecuentes, y la mayoría conocía casos en los que estos habían ocasionado pérdidas o decisiones inadecuadas. Los procedimientos de control de calidad eran, en general, informales, y una minoría consideraba suficiente la revisión de los resultados por una sola persona para detectar los errores graves.

El segundo síntoma es que los supuestos lineales sobre los que se construyen estas herramientas tienen un bajo desempeño empírico. El CAPM es una relación lineal entre el rendimiento esperado de un activo y un único factor de riesgo, la sensibilidad frente al mercado. Fama y French (2004) reconocen su lógica simple y que, cuatro décadas después de su formulación, continúa siendo ampliamente utilizado para estimar el costo del patrimonio y es a menudo el único modelo de valoración de activos que se enseña en los programas de MBA. Sin embargo, concluyen que su desempeño empírico es tan pobre que invalida la forma en que se aplica. Añaden que, si la dificultad para medir la cartera de mercado invalidara las pruebas del modelo, también invalidaría la mayoría de sus aplicaciones. Fernández (2015) va más allá y sostiene que los supuestos y las conclusiones del CAPM no tienen base en el mercado real, y que quienes lo usan cometen errores al valorar empresas, aceptar o rechazar proyectos y evaluar la creación de valor.

El problema no se limita a la tasa de descuento. También aparece en el pronóstico de las variables contables. Van Binsbergen et al. (2023) construyeron un pronóstico de utilidades con aprendizaje automático y lo usaron como referencia estadísticamente óptima. Encontraron que los modelos lineales de utilidades más usados en la literatura no funcionan fuera de muestra y son inferiores a los pronósticos de los analistas, y que estos, a su vez, tienen un sesgo optimista que aumenta con el horizonte. En cambio, los modelos flexibles mejoran el pronóstico de forma consistente. Gu et al. (2020) compararon métodos de aprendizaje automático para medir primas de riesgo y mostraron que los árboles de decisión y las redes neuronales llegan a duplicar el desempeño de las estrategias basadas en regresión. Chen et al. (2022) predijeron la dirección del cambio de las utilidades del año siguiente con un área bajo la curva ROC de entre 67,52 % y 68,66 %, frente al 50 % de una predicción al azar, y superaron a dos modelos convencionales de regresión logística y a los analistas profesionales. Cao y You (2024) encontraron que el aprendizaje automático produce pronósticos de utilidades más precisos que los modelos más avanzados de la literatura y que el consenso de analistas, y que la información nueva que extrae tiene valor económico: las acciones con información más favorable superaron a las de información menos favorable entre 34 y 77 puntos básicos por mes, ajustados por riesgo.

¿Por qué los modelos flexibles superan a los lineales? La literatura identifica dos causas de la ventaja de los modelos flexibles. La primera son las interacciones no lineales entre predictores, que una regresión lineal no capta. Gu et al. (2020) atribuyen a ellas la ganancia predictiva de los árboles y las redes neuronales, y Chen et al. (2022) explican la mejora frente a los modelos convencionales tanto por esas interacciones como por el uso de información financiera más detallada. La segunda es la capacidad de estos modelos para identificar predictores económicamente relevantes dentro de conjuntos amplios de datos (Cao & You, 2024). Un modelo lineal en una hoja de cálculo trabaja con pocas variables elegidas por el analista y supone que cada una influye siempre en la misma proporción. Esa simplificación es razonable cuando la relación es estable, pero pierde información cuando el efecto de una variable depende del valor de otra.

En el caso del FCL se suman cuatro dificultades propias del dato, que el proyecto documentó. La primera es la baja frecuencia y la brevedad de las series: los datos fundamentales se publican una vez al año, por lo que las muestras son pequeñas frente a las series de precios de alta frecuencia que dominan la literatura (Evdokimov et al., 2023). En el panel del estudio, cada empresa tiene como máximo 21 ejercicios. En el piloto de redes recurrentes, las secuencias de entrenamiento tuvieron en promedio entre 3,0 y 3,4 de los 4 años posibles, por la frecuencia de huecos. La segunda es la heterogeneidad de monedas y sectores: las empresas reportan en soles o en dólares, y no es válido convertir una moneda en otra sin una regla acreditada. Además, los bancos, seguros, financieras y AFP tienen un FCL de naturaleza distinta a la de las empresas productivas. En la prueba del Sprint 06 en soles, las 82 observaciones bancarias concentraron el 95,3 % del error cuadrático. La tercera es la calidad y trazabilidad del dato: la escala monetaria por emisor (unidades o miles) no está acreditada. Tampoco existen fechas de publicación ni versiones históricas (vintages) para todo el panel, de modo que un valor archivado puede diferir del que estaba disponible al pronosticar. La auditoría del Sprint 08 registró 21 hallazgos de calidad y 12 atributos con posible fuga temporal. La cuarta es la concentración del error: pocas empresas grandes explican casi todo el error cuadrático. En el experimento final del Sprint 09, tres empresas concentraron entre el 77 % y el 92 % del error en dólares y entre el 71 % y el 100 % en soles, según el procedimiento.

La unidad de análisis de este estudio es la empresa-ejercicio con información financiera anual de la Superintendencia del Mercado de Valores (SMV) entre 2005 y 2025. El Anexo 3 presenta las características del panel construido.

Las dificultades descritas se concretan en problemas del dato y del pronóstico que el proyecto documentó y que justifican el diseño metodológico; el Anexo 4 los reúne con su evidencia y su consecuencia para el estudio.

Si el pronóstico del FCL sigue basándose en extrapolaciones lineales construidas en hojas de cálculo, sin contrastarlas con alternativas más flexibles ni con referencias simples, se mantendrán tres riesgos. El primero es que el analista no puede saber cuánto error comete ni si un método mejor estaba disponible, porque no hay una comparación sistemática fuera de muestra. El segundo es que los errores de construcción de las hojas permanecen sin detectar y pueden derivar en malas decisiones (Caulkins et al., 2007; Powell et al., 2008). El tercero es que un modelo lineal que no capta las interacciones del dato desaprovecha información predictiva disponible (Gu et al., 2020; Chen et al., 2022). Las consecuencias recaen en las decisiones de inversión, de financiamiento y de revisión de empresas que se apoyan en esos pronósticos.

Con todo, la superioridad de los modelos flexibles no es automática, y la propia literatura ofrece matices. Da et al. (2012) sostienen que la evidencia contra el CAPM basada en los rendimientos de las acciones no invalida su uso para estimar el costo de capital de los proyectos, porque las acciones incorporan también las opciones de la empresa para modificar sus proyectos o emprender otros nuevos. Según su análisis, el CAPM ofrece una estimación razonable del costo de capital de un proyecto siempre que esas opciones se valoren por separado.

En el propio proyecto, el modelo lineal Ridge obtuvo un R² negativo en su primera evaluación (Sprint 06). No obstante, en dólares, la persistencia, que adopta el FCL del año actual como pronóstico del siguiente, obtuvo un RMSE menor que Ridge y que boosting en el Sprint 08 (Anexo 4). En consecuencia, el modelo lineal resultó impreciso y el modelo flexible no logró un error menor que la referencia más simple, de modo que la ventaja del aprendizaje automático requiere demostrarse frente a referencias simples y no puede asumirse.

A partir de lo expuesto, la revisión de antecedentes muestra tres vacíos de conocimiento. Primero, la evidencia de que los modelos flexibles superan a los lineales proviene sobre todo del pronóstico de utilidades y de rendimientos bursátiles (Gu et al., 2020; Chen et al., 2022; van Binsbergen et al., 2023; Cao & You, 2024). La evidencia sobre el FCL es escasa y se apoya en una sola empresa o en muestras reducidas (Evdokimov et al., 2023; Zhu et al., 2022). Segundo, los trabajos con modelos de ensamble y redes profundas reportan mejoras frente a métodos clásicos (Singh & Gupta, 2025; Yang, 2025), pero no siempre las contrastan con referencias ingenuas como la persistencia. Tercero, en la revisión realizada no se identificaron comparaciones sistemáticas con datos de la SMV que combinen auditoría de la calidad del dato, validación temporal sin fuga de información y reglas de decisión fijadas de antemano.

Para controlar el pronóstico descrito, esta investigación aborda el problema por el lado del flujo de caja. Compara un modelo lineal regularizado (Ridge) con un modelo flexible (boosting de gradiente) y con dos referencias simples, la media histórica y la persistencia, para pronosticar el FCL preliminar del ejercicio siguiente, con validación temporal y por separado en cada moneda. Las reglas para decidir si un modelo mejora se fijan antes de evaluar, y la calidad del dato se audita antes de modelar. La investigación no estima la tasa de descuento ni contrasta el CAPM: ambos se mencionan solo como parte de la práctica que motiva el estudio.

El problema es, por tanto, establecer si la información financiera, macroeconómica y bursátil, procesada con aprendizaje automático, reduce el error de predicción del FCL de empresas peruanas frente a referencias simples. Determinar en qué condiciones el modelo flexible reduce el error tiene valor científico, porque evita atribuir a un modelo complejo una mejora que no existe. También tiene valor práctico para analistas e inversionistas que priorizan la revisión de empresas.

#### 1.1.1 Formulación del problema general

De lo expuesto se desprende el problema general de la investigación: ¿en qué porcentaje varía la raíz del error cuadrático medio (RMSE) anual de la predicción del flujo de caja libre preliminar del ejercicio siguiente de las empresas peruanas no financieras que reportan a la SMV cuando se emplea un modelo de aprendizaje automático con información financiera, macroeconómica y bursátil, frente a la media histórica y la persistencia, en los años de evaluación 2017 a 2021 y por separado en soles y en dólares?

#### 1.1.2 Formulación de los problemas específicos

Este problema general se descompone en siete problemas específicos. El primero es de carácter descriptivo: ¿qué cobertura del FCL, qué proporción de datos faltantes y cuántos hallazgos de calidad presenta el panel empresa-ejercicio construido con datos de la SMV, el BCRP y el mercado bursátil entre 2005 y 2025? El segundo se refiere al algoritmo: ¿en qué porcentaje varía el RMSE anual medio del modelo boosting frente a Ridge, con hiperparámetros elegidos en validación temporal anidada, en cada moneda? El tercero y el cuarto se refieren a la información externa: ¿en qué porcentaje varía el RMSE anual medio al incorporar el bloque macroeconómico frente al uso exclusivo de variables financieras?, y ¿en qué porcentaje varía al incorporar el bloque bursátil frente a las variables financieras y frente a las financieras con macroeconómicas? El quinto precisa el aporte de cada componente: ¿en qué porcentaje aumenta el RMSE al retirar cada atributo y cada bloque del modelo, en cada uno de los cinco años de evaluación? El sexto se refiere a la selección de atributos: ¿en qué porcentaje varía el RMSE anual medio con la selección interna de atributos frente al uso de todos los atributos, en el panel completo de empresas? Por último, el séptimo integra los anteriores: ¿qué combinación de formulación del objetivo, algoritmo y conjunto de atributos obtiene el menor RMSE anual medio en cada moneda y en qué porcentaje varía ese error frente a la media histórica y la persistencia?

### 1.2 Objetivos

#### 1.2.1 Formulación del objetivo general

En correspondencia con el problema general, el objetivo general es cuantificar la variación porcentual del RMSE anual de la predicción del flujo de caja libre preliminar del ejercicio siguiente de las empresas peruanas no financieras que reportan a la SMV cuando se emplea un modelo de aprendizaje automático con información financiera, macroeconómica y bursátil, frente a la media histórica y la persistencia, en los años de evaluación 2017 a 2021 y por separado en soles y en dólares.

#### 1.2.2 Formulación de los objetivos específicos

Para alcanzarlo se plantean siete objetivos específicos, cada uno en correspondencia con el problema específico del mismo orden. El primero es cuantificar la cobertura del FCL, la proporción de datos faltantes y el número de hallazgos de calidad del panel empresa-ejercicio integrado con datos de la SMV, el BCRP y el mercado bursátil entre 2005 y 2025. El segundo es cuantificar la variación porcentual del RMSE anual medio del modelo boosting frente a Ridge, con hiperparámetros elegidos en validación temporal anidada, en cada moneda. El tercero es cuantificar la variación porcentual del RMSE anual medio al incorporar el bloque macroeconómico frente al uso exclusivo de variables financieras. El cuarto es cuantificar la variación porcentual del RMSE anual medio al incorporar el bloque bursátil frente a las variables financieras y frente a las financieras con macroeconómicas. El quinto es medir el aumento porcentual del RMSE al retirar cada atributo y cada bloque, con reajuste del modelo, en cada uno de los cinco años de evaluación. El sexto es cuantificar la variación porcentual del RMSE anual medio con la selección interna de atributos frente al uso de todos los atributos, en el panel completo de empresas. El séptimo es determinar, en cada moneda, la combinación de formulación del objetivo, algoritmo y conjunto de atributos con menor RMSE anual medio, y cuantificar su variación porcentual frente a la media histórica y la persistencia.

### 1.3 Hipótesis y variables

#### 1.3.1 Formulación de la hipótesis general

Las hipótesis se contrastan con una misma regla de decisión, fijada antes de ejecutar los experimentos: un procedimiento mejora a su comparador cuando reduce el RMSE anual medio en 1 % o más, obtiene un RMSE menor en al menos cuatro de los cinco años de evaluación y no aumenta el error absoluto medio (MAE) anual medio. La regla es exploratoria y no equivale a una prueba de significancia estadística. Con ese criterio, la hipótesis general sostiene que, en las empresas peruanas no financieras que reportan a la SMV, al menos una combinación de formulación del objetivo, algoritmo y conjunto de atributos financieros, macroeconómicos y bursátiles reduce en 1 % o más el RMSE anual medio de la predicción del flujo de caja libre preliminar del ejercicio siguiente frente a la media histórica y frente a la persistencia, en los años de evaluación 2017 a 2021 y en cada moneda.

#### 1.3.2 Formulación de las hipótesis específicas

Las hipótesis específicas siguen el orden de los problemas y objetivos específicos. El primer problema es descriptivo y, por eso, no se acompaña de hipótesis: se responde con la cobertura del FCL, la proporción de datos faltantes y el número de hallazgos de calidad del panel. Las seis hipótesis restantes se contrastan con la regla de decisión anterior. La segunda hipótesis sostiene que el modelo boosting reduce el RMSE anual medio en 1 % o más frente a Ridge con el mismo conjunto de atributos, en cada moneda. La tercera sostiene que la incorporación del bloque macroeconómico (conjunto E1) reduce el RMSE anual medio en 1 % o más frente al uso exclusivo de variables financieras (conjunto E0), con el mismo algoritmo; como sensibilidad, se contrasta también con los atributos externos rezagados un año. La cuarta sostiene que la incorporación del bloque bursátil reduce el RMSE anual medio en 1 % o más frente a las variables financieras (E3 frente a E0) y frente a las financieras con macroeconómicas (E2 frente a E1), con el mismo algoritmo. La quinta sostiene que existe al menos un atributo o bloque cuyo retiro, con reajuste del modelo, aumenta el RMSE en 1 % o más en al menos cuatro de los cinco años de evaluación. La sexta sostiene que la selección interna de atributos (E4) reduce el RMSE anual medio en 1 % o más frente al uso de todos los atributos (E2), con el mismo algoritmo, en el panel completo de empresas. La séptima sostiene que la combinación de formulación del objetivo, algoritmo y conjunto de atributos con menor RMSE anual medio en cada moneda reduce ese error en 1 % o más frente a la media histórica y frente a la persistencia.

El Cuadro 1 resume la correspondencia entre problemas, objetivos, hipótesis y variables.

**Cuadro 1.** *Matriz de alineación entre problemas, objetivos, hipótesis y variables*

| **Problema** | **Objetivo** | **Hipótesis** | **Variables** |
|----|----|----|----|
| PG: ¿en qué porcentaje varía el RMSE del modelo frente a la media histórica y la persistencia? | OG: cuantificar la variación porcentual del RMSE frente a ambas referencias | HG: al menos una combinación reduce el RMSE 1 % o más frente a ambas referencias, en cada moneda | VI: atributos financieros, macro y bursátiles; VD: FCL preliminar (t+1) |
| PE1: ¿qué cobertura, faltantes y hallazgos de calidad presenta el panel? | OE1: cuantificar la cobertura, los faltantes y los hallazgos de calidad del panel | No aplica: problema descriptivo | Cobertura, faltantes y calidad del panel |
| PE2: ¿en qué porcentaje varía el RMSE de boosting frente a Ridge? | OE2: cuantificar la variación porcentual del RMSE de boosting frente a Ridge | HE2: boosting reduce el RMSE 1 % o más frente a Ridge | Factor: algoritmo; VD: error de predicción |
| PE3: ¿en qué porcentaje varía el RMSE al incorporar el bloque macroeconómico? | OE3: cuantificar la variación porcentual del RMSE al incorporar el bloque macroeconómico | HE3: E1 reduce el RMSE 1 % o más frente a E0 | VI: bloque macro; VD: error |
| PE4: ¿en qué porcentaje varía el RMSE al incorporar el bloque bursátil? | OE4: cuantificar la variación porcentual del RMSE al incorporar el bloque bursátil | HE4: E3 frente a E0 y E2 frente a E1 reducen el RMSE 1 % o más | VI: bloque bursátil; VD: error |
| PE5: ¿en qué porcentaje aumenta el RMSE al retirar cada atributo y bloque? | OE5: medir el aumento porcentual del RMSE al retirar cada atributo y bloque | HE5: al menos un retiro aumenta el RMSE 1 % o más en 4 de 5 años | VI: atributo o bloque retirado; respuesta: ΔRMSE |
| PE6: ¿en qué porcentaje varía el RMSE con la selección interna, en el panel completo? | OE6: cuantificar la variación porcentual del RMSE con la selección interna, en el panel completo | HE6: E4 reduce el RMSE 1 % o más frente a E2 | Factor: conjunto de atributos (E4 y E2); VD: error |
| PE7: ¿qué combinación de formulación, algoritmo y atributos logra el menor RMSE y cuánto varía frente a las referencias? | OE7: determinar esa combinación y cuantificar su variación frente a ambas referencias | HE7: la combinación de menor RMSE lo reduce 1 % o más frente a ambas referencias | Factores: algoritmo y atributos; referencias: media histórica y persistencia |

*Nota.* Elaboración propia a partir de la matriz de consistencia del Sprint 09. PG: problema general; OG: objetivo general; VI: variable independiente; VD: variable dependiente; ΔRMSE: aumento del RMSE al retirar el atributo.

#### 1.3.3 Variables

El estudio tiene tres variables independientes, una variable dependiente, un factor experimental y tres variables de control. La primera variable independiente es la información financiera histórica de la empresa. En sentido conceptual, es la información que presentan los estados financieros sobre los activos, pasivos, patrimonio, ingresos y gastos de la entidad, cuyo propósito es servir para evaluar las perspectivas de entradas netas de efectivo futuras (International Accounting Standards Board [IASB], 2018, párr. 3.2); el mismo marco señala que la información sobre los flujos de efectivo de un periodo ayuda a evaluar la capacidad de la entidad para generar entradas netas de efectivo futuras (IASB, 2018, párr. 1.20). En esta tesis se mide con 19 atributos calculados para cada empresa-ejercicio t a partir de los estados financieros anuales individuales reportados a la SMV, y cuando el denominador de un cociente no es positivo el atributo queda como faltante. Sus dimensiones son el endeudamiento, la rentabilidad, la actividad, el flujo operativo y la inversión, el crecimiento y la variación, y la historia y volatilidad del flujo; entre sus indicadores están el cociente entre pasivo y activo, el margen neto, la rotación del activo, el FCO sobre el activo, los valores del FCO y del FCL de t−1 a t−3 y su desviación estándar en los tres años previos. Los cocientes son adimensionales y los niveles se expresan en la moneda reportada, ambos en escala de razón, y el instrumento de recolección son los estados financieros publicados por la SMV, procesados con el código de construcción de atributos del repositorio del proyecto.

La segunda variable independiente es la información macroeconómica, que reúne indicadores de las condiciones económicas agregadas del país, comunes a todas las empresas en un mismo ejercicio. Sus definiciones siguen el glosario de términos económicos del banco central: la tasa de crecimiento económico es la variación porcentual de la producción medida por el PBI real; la inflación es el aumento continuo, sustancial y general del nivel de precios, que en la práctica se estima como el cambio porcentual del índice de precios al consumidor; el tipo de cambio nominal es el precio al cual una moneda se intercambia por otra, expresado en unidades de moneda nacional por unidad de moneda extranjera; y la tasa de interés de referencia es la que el BCRP fija para orientar las operaciones interbancarias (Banco Central de Reserva del Perú [BCRP], s. f.). Se mide con cuatro atributos anuales que se unen al panel por año: el crecimiento del PBI real, la inflación de Lima Metropolitana de diciembre a diciembre, el promedio anual del tipo de cambio interbancario y el promedio anual de la tasa de referencia. El experimento principal usa el valor del año t y la sensibilidad usa el de t−1. Sus dimensiones son la actividad económica, los precios y las condiciones cambiarias y monetarias; sus unidades son el porcentaje y los soles por dólar, en escala de razón, y el instrumento es la interfaz de consulta de series de BCRPData.

La tercera variable independiente es la información bursátil, que describe el comportamiento agregado del mercado de valores peruano, entendido como el mercado en el que oferentes y demandantes de títulos valores realizan sus transacciones (BCRP, s. f.). Su referente es el índice general de la Bolsa de Valores de Lima, en el sentido de los índices bursátiles como indicadores que expresan la tendencia promedio de los valores más representativos de un mercado (BCRP, s. f.). Se mide con tres atributos anuales unidos al panel por año: la rentabilidad anual del índice, su volatilidad diaria anualizada, que sigue la noción de volatilidad como desviación estándar que indica la tendencia de una variable a presentar cambios bruscos en un periodo (BCRP, s. f.), y el monto anual negociado en renta variable. Sus dimensiones son el rendimiento, el riesgo y la negociación; se expresan en porcentaje y en millones de soles, en escala de razón, y el instrumento son las series de la Bolsa de Valores de Lima distribuidas por BCRPData.

La variable dependiente es el flujo de caja libre preliminar del ejercicio siguiente. Jensen (1986) define el flujo de caja libre como el flujo de caja que excede lo necesario para financiar todos los proyectos con valor presente neto positivo, descontados al costo de capital pertinente (p. 323). Como esa definición exige conocer las oportunidades de inversión de cada empresa, la tesis usa una aproximación contable basada en la NIC 7, que clasifica los flujos de efectivo en actividades de operación, de inversión y de financiación, y define las actividades de inversión como las de adquisición y disposición de activos a largo plazo (IASB, 2019, párr. 6). En términos operativos, el FCL preliminar es la suma del flujo de efectivo de las actividades de operación y de la inversión de capital reportada con signo negativo en t+1, para la misma empresa, en el ejercicio consecutivo y en la misma moneda del ejercicio t; la observación es inválida si la inversión de capital aparece con signo positivo y el valor no se imputa. La variable tiene dos dimensiones. La primera es el flujo futuro, cuyo indicador es el FCL preliminar en t+1 en la moneda reportada. La segunda es la precisión de la predicción, que se mide a partir del error de pronóstico, entendido como la diferencia entre el valor observado y su pronóstico (Hyndman & Athanasopoulos, 2021), y cuyos indicadores son el RMSE anual medio, el MAE anual medio, la variación porcentual del RMSE frente al comparador, el número de años con menor RMSE y el aumento porcentual del RMSE al retirar un atributo o bloque. Como el RMSE y el MAE están en la misma escala de los datos y no permiten comparar series con unidades distintas (Hyndman & Athanasopoulos, 2021), se calculan por separado en soles y en dólares. Todos los indicadores están en escala de razón; el instrumento del flujo son los estados de flujos de efectivo de la SMV y el de la precisión son las predicciones de la validación temporal anidada de 2017 a 2021, generadas con el código del repositorio.

El procedimiento de predicción es un factor del experimento computacional y no una variable observada en las empresas. Se define como la combinación de método y datos con la que se genera cada predicción y se opera mediante opciones fijadas en el protocolo antes de ejecutar los experimentos. Sus dimensiones son la formulación del objetivo, que puede ser directa, de corrección de la persistencia o relativa al activo; el algoritmo, que puede ser Ridge o boosting de gradiente con pérdida cuadrática o absoluta; el conjunto de atributos, de E0 a E4, junto con la versión con atributos externos rezagados un año; y la referencia de comparación. Las referencias son dos métodos simples: la media histórica, que pronostica con el promedio de los datos históricos, y la persistencia, que corresponde al método ingenuo, en el que el pronóstico es igual a la última observación (Hyndman & Athanasopoulos, 2021). Todas sus dimensiones están en escala nominal, y el instrumento es el protocolo versionado de cada etapa experimental, junto con el código que lo ejecuta.

La moneda, el año objetivo y el tipo de sector actúan como variables de control. La moneda, soles o dólares, separa los modelos porque no se convierten los importes de una moneda a otra; el año objetivo, t+1 entre 2006 y 2025, define los pliegues de la validación temporal; y el tipo de sector asignado por la SMV delimita la población no financiera, que excluye bancos, seguros, financieras y AFP. La moneda y el tipo de sector están en escala nominal y el año en escala de intervalo. Su instrumento es el registro de identificación de cada empresa-ejercicio en la información de la SMV, y ninguna de ellas ingresa a la matriz de atributos del modelo.

El Anexo 2 resume estas definiciones en la matriz de operacionalización de variables, los Cuadros 2 y 3 detallan cada atributo con su fórmula y fuente, el Cuadro 4 define las variantes de atributos, el Cuadro 5 describe las variables de control, el Cuadro 6 registra las variables del plan inicial que no se pudieron medir y el Cuadro 7 resume los indicadores de evaluación.

El algoritmo (Ridge o boosting), el conjunto de atributos (E0 a E4) y el rezago externo son factores del experimento computacional; no representan causas económicas intervenidas sobre las empresas. RMSE y MAE evalúan la predicción y no sustituyen al FCL como variable dependiente. El objetivo es un FCL preliminar y no un FCFF validado; la disponibilidad efectiva de los datos al pronosticar, las revisiones históricas y la escala monetaria no están acreditadas, y un rezago externo no prueba por sí solo disponibilidad real.

**Atributos financieros.** La ingeniería de atributos generó 22 predictores: 8 ratios, 4 variaciones y 10 atributos temporales. Se excluyeron tres que son combinaciones lineales exactas de otros (`fcl_activo`, `FCO_mean3_previa` y `FCL_preliminar_mean3_previa`), de modo que E0 usa los 19 del Cuadro 2. Todo denominador debe ser positivo; en caso contrario, el atributo queda faltante y no se imputa en el panel.

**Cuadro 2.** *Atributos financieros de la variante E0 (19)*

| **N.º** | **Atributo** | **Fórmula** | **Unidad** | **Grupo** |
|----|----|----|----|----|
| 1 | pasivo_activo | PasivoTotal(t) / ActivoTotal(t) | Adimensional | Endeudamiento |
| 2 | margen_neto | UtilidadNeta(t) / TotalIngreso(t) | Adimensional | Rentabilidad |
| 3 | rentabilidad_activo_cierre | UtilidadNeta(t) / ActivoTotal(t) | Adimensional | Rentabilidad |
| 4 | rotacion_activo_cierre | TotalIngreso(t) / ActivoTotal(t); ingreso > 0 | Adimensional | Actividad |
| 5 | fco_activo | FCO(t) / ActivoTotal(t) | Adimensional | Flujo operativo |
| 6 | fco_ingresos | FCO(t) / TotalIngreso(t) | Adimensional | Flujo operativo |
| 7 | inversion_capex_activo | −CAPEX(t) / ActivoTotal(t); solo CAPEX ≤ 0 | Adimensional | Inversión |
| 8 | crecimiento_ActivoTotal | (ActivoTotal(t) − ActivoTotal(t−1)) / ActivoTotal(t−1) | Adimensional | Crecimiento |
| 9 | crecimiento_TotalIngreso | (TotalIngreso(t) − TotalIngreso(t−1)) / TotalIngreso(t−1) | Adimensional | Crecimiento |
| 10 | cambio_FCO_activo_previo | (FCO(t) − FCO(t−1)) / ActivoTotal(t−1) | Adimensional | Variación del flujo |
| 11–13 | FCO_lag1, FCO_lag2, FCO_lag3 | FCO(t−1), FCO(t−2), FCO(t−3) | Moneda reportada | Historia del FCO |
| 14 | FCO_std3_previa | Desviación estándar de FCO(t−3) a FCO(t−1), ddof = 1 | Moneda reportada | Volatilidad del FCO |
| 15 | cambio_FCL_preliminar_activo_previo | (FCL(t) − FCL(t−1)) / ActivoTotal(t−1) | Adimensional | Variación del flujo |
| 16–18 | FCL_preliminar_lag1, lag2, lag3 | FCL(t−1), FCL(t−2), FCL(t−3) | Moneda reportada | Historia del FCL |
| 19 | FCL_preliminar_std3_previa | Desviación estándar de FCL(t−3) a FCL(t−1), ddof = 1 | Moneda reportada | Volatilidad del FCL |

*Nota.* Elaboración propia a partir de `reports/diccionario_features.md` y `reports/sprint_09/protocolo.json`. FCL: FCL preliminar = FCO + CAPEX reportado, invalidado si el CAPEX de su año es positivo. Los valores monetarios conservan la moneda y escala reportadas.

**Atributos externos.** Las series macroeconómicas se obtienen de la API de BCRPData y las bursátiles de series de la Bolsa de Valores de Lima distribuidas por el BCRP. Se unen al panel por año y son iguales para todas las empresas de un mismo ejercicio (Cuadro 3).

**Cuadro 3.** *Atributos macroeconómicos y bursátiles*

| **Bloque** | **Atributo** | **Serie de origen** | **Transformación anual** | **Unidad** |
|----|----|----|----|----|
| Macroeconómico | crecimiento_pbi_real_pct | PM04863AA (BCRP) | Variación anual oficial del PBI real | % |
| Macroeconómico | inflacion_lima_dic_dic_pct | PN38705PM, IPC Lima Metropolitana | 100 × (IPC dic(t) / IPC dic(t−1) − 1) | % |
| Macroeconómico | tipo_cambio_promedio_soles_usd | PN01206PM, interbancario venta | Media de 12 observaciones mensuales | S/ por US$ |
| Macroeconómico | tasa_referencia_promedio_pct | PD04722MM, tasa de política monetaria | Media de 12 observaciones mensuales | % |
| Bursátil | rentabilidad_indice_anual_pct | PN01142MM, índice general BVL | 100 × (índice dic(t) / índice dic(t−1) − 1) | % |
| Bursátil | volatilidad_diaria_anualizada_pct | PD04694MD, variación diaria del índice | 100 × desviación estándar de los rendimientos logarítmicos diarios × √252; al menos 200 días | % anualizado |
| Bursátil | monto_renta_variable_anual_millones_pen | PM06345MA | Valor anual original | Millones de S/ |

*Nota.* Elaboración propia a partir de `reports/diccionario_macroeconomia_bcrp.csv` y `reports/bursatil_diccionario_indicadores.csv`. Las series son la versión revisada consultada, no versiones históricas; su fecha efectiva de publicación no está verificada.

**Cuadro 4.** *Variantes de atributos del experimento*

| **Variante** | **Composición** | **N.º de atributos** | **Contraste que permite** |
|----|----|----|----|
| E0 | Financieros (Cuadro 2) | 19 | Línea base con información de la empresa |
| E1 | E0 + 4 macroeconómicos | 23 | Aporte macroeconómico (E1 frente a E0) |
| E2 | E1 + 3 bursátiles | 26 | Aporte bursátil sobre E1 y conjunto completo |
| E3 | E0 + 3 bursátiles | 22 | Aporte bursátil (E3 frente a E0) |
| E4 | Selección dentro de cada entrenamiento externo, a partir de E2 | Variable | Efecto de seleccionar atributos (E4 frente a E2) |
| E1, E2 y E3 con rezago | Los 7 externos se reemplazan por su valor de t−1 | 23, 26 y 22 | Sensibilidad a la disponibilidad temporal |

*Nota.* Elaboración propia a partir del informe del Sprint 09. En E4 se aplica eliminación hacia atrás con los hiperparámetros de E2 congelados; una retirada se acepta si reduce el error en al menos 1 % en 2 de 3 años internos, con un máximo de 5 retiradas, y luego se reajustan los hiperparámetros.

**Cuadro 5.** *Variables de control y de identificación*

| **Variable** | **Uso en el estudio** | **Tratamiento** |
|----|----|----|
| Moneda | Separa los modelos en soles y en dólares | No se convierte una moneda en otra |
| Año objetivo (t+1) | Define particiones y pliegues temporales | Entrenamiento hasta 2021; prueba 2022–2025 reservada |
| TipoSector | Define la población no financiera | Se excluyen BANCOS, SEGUROS, FINANCIERAS y A.F.P. |
| RPJ, RUC y nombre | Identifican a la empresa y la trazabilidad | No ingresan a la matriz predictiva |
| CIIU y clasificación sectorial | Análisis del error por grupo (Sprint 07) | No ingresan a la matriz predictiva |
| FCL(t) | Predicción de la persistencia y base de la corrección de persistencia | Comparador ingenuo |

*Nota.* Elaboración propia a partir de `reports/diccionario_features.md`, el Sprint 07 y `src/alineacion_investigacion.py`.

**Cuadro 6.** *Variables del plan inicial que no se pudieron medir*

| **Variable planeada** | **Situación en el repositorio** | **Implicancia** |
|----|----|----|
| Efectivo de la empresa | No existe en los datos del panel | Su efecto sobre el FCL o el valor no se evalúa |
| Componentes del FCFF (EBIT, impuestos, depreciación, capital de trabajo, deuda financiera) | No están en el panel; el pasivo total incluye pasivos no financieros | El objetivo es un FCL preliminar, no un FCFF; solo hay un piloto FCFF 2021 de dos empresas |
| Precio y acciones por emisor | Solo hay agregados del mercado; la API histórica de la BVL figura como no verificada | No se compara el valor estimado con el precio de mercado |
| Índices de incertidumbre global | No se incorporaron | La interacción incertidumbre × tamaño no se evalúa |
| Tasa libre de riesgo, riesgo país, beta y costo de deuda locales | Solo hay betas sectoriales de EE. UU. (Damodaran, enero de 2026), sin uso validado | No se estima una tasa de descuento |
| Explicabilidad tipo SHAP y gobernanza con intervención humana | Solo hay importancia por retirada con reajuste | La gobernanza de la IA queda fuera del alcance |

*Nota.* Elaboración propia a partir de `reports/sprint_09/alineacion_investigacion/informe_alineacion.md` y `viabilidad_pendientes.md`.

**Cuadro 7.** *Indicadores de evaluación*

| **Indicador** | **Cálculo o medición** | **Interpretación** |
|----|----|----|
| RMSE | Raíz del promedio del error al cuadrado, por año y moneda; luego promedio simple de años | Menor error predictivo es mejor |
| MAE | Promedio del valor absoluto del error, por año y moneda; luego promedio simple de años | Menor error predictivo es mejor |
| R² | 1 − suma de errores al cuadrado / suma de cuadrados respecto a la media | Indicador complementario; inestable con pocas filas por año |
| Cambio porcentual de error | 100 × (error del candidato / error del comparador − 1) | Un valor negativo indica reducción del error |
| Estabilidad temporal | Número de años externos con RMSE menor que el comparador | Evita identificar una mejora promedio con una mejora estable |
| Importancia predictiva por retirada | RMSE sin el atributo o bloque − RMSE completo, con reajuste según el protocolo | Un valor positivo indica que retirarlo perjudica la predicción; no demuestra causalidad |
| Concentración del error | Proporción del error cuadrático explicada por las tres empresas con mayor error | Identifica resultados que dependen de pocas empresas |

*Nota.* Elaboración propia a partir de la matriz de operacionalización del Sprint 09 y del experimento final. La regla de mejora (al menos 1 % menos de RMSE anual medio, mejora en al menos 4 de 5 años y MAE no mayor) es un criterio exploratorio y no una prueba de significancia.

### 1.4 Metodología

La investigación adopta un enfoque cuantitativo, porque las preguntas se responden con magnitudes de error medidas sobre datos numéricos, y es de tipo aplicada, ya que busca un procedimiento de pronóstico que puedan emplear analistas, inversionistas y acreedores. Su nivel es predictivo: el propósito es anticipar el FCL preliminar del ejercicio siguiente y no explicar sus causas. El diseño es no experimental, longitudinal y de panel, puesto que las variables no se manipulan y se observan las mismas empresas a lo largo de varios ejercicios; dentro de ese diseño, las comparaciones entre algoritmos y conjuntos de atributos se ejecutan como experimentos computacionales sobre los mismos datos, lo que no altera el carácter observacional de la información. Se sigue el método hipotético-deductivo, porque cada hipótesis específica se traduce en una regla de decisión fijada antes de ejecutar los experimentos y se contrasta con el error medido fuera de muestra. Este diseño responde al problema general, que pregunta en qué porcentaje varía el RMSE anual medio del modelo de aprendizaje automático frente a la media histórica y la persistencia, y a los objetivos específicos, que cuantifican la calidad del panel (OE1), la variación del error según el algoritmo (OE2), según el bloque de información macroeconómica o bursátil (OE3 y OE4), según cada atributo (OE5), según la selección de atributos (OE6) y frente a las referencias simples (OE7). La Figura 1 resume la secuencia del diseño, desde las fuentes de datos hasta el contraste de las hipótesis.

**Figura 1.** *Diseño metodológico de la investigación*

![Diseño metodológico de la investigación](figuras/figura_1.png)
*Nota.* Elaboración propia con base en el diseño de la investigación. OE: objetivo específico; HG: hipótesis general; HE: hipótesis específicas.

La unidad de análisis es la empresa-ejercicio, es decir, la observación anual de una empresa que reporta información financiera a la SMV. La población está formada por las empresas con estados financieros anuales en la SMV entre 2005 y 2025, que suman 4.221 observaciones de 336 empresas (Anexo 3). No se extrae una muestra probabilística, sino que se trabaja con todas las observaciones elegibles, de modo que la muestra es censal. Son elegibles las observaciones que tienen FCL observado en t+1 y la misma moneda en t y t+1, condición que cumplen 3.560 observaciones de 309 empresas. Esta población se emplea en las comparaciones de algoritmos y de variables. En el experimento final se excluyen los bancos, seguros, financieras y AFP, según la clasificación sectorial de la SMV, porque su flujo de caja tiene una naturaleza distinta a la de las empresas productivas, y se evalúan 666 observaciones no financieras (547 en soles y 119 en dólares). Las 78 empresas con clasificación sectorial dudosa se documentan y no se excluyen para mejorar los resultados. La Figura 2 muestra la distribución de las observaciones por ejercicio y moneda: las empresas que reportan en soles predominan en todos los años, y el número de observaciones desciende de forma gradual desde 2018.

**Figura 2.** *Observaciones del panel por ejercicio y moneda de reporte, 2005–2025*

![Observaciones del panel por ejercicio y moneda de reporte, 2005–2025](figuras/figura_2.png)
*Nota.* Elaboración propia con base en el panel de información financiera de la SMV (4.221 observaciones de 336 empresas).

La información financiera proviene del servicio web de información financiera de la SMV, del que se obtienen el estado de situación financiera, el estado de resultados y el estado de flujos de efectivo. Las series macroeconómicas (inflación, tipo de cambio, tasa de referencia y crecimiento del PBI real) y las series bursátiles con las que se calculan la rentabilidad del índice, la volatilidad diaria anualizada y el monto negociado en renta variable provienen de BCRPData. El instrumento de recolección es una ficha de registro de datos automatizada, implementada en scripts de Python que consultan las fuentes, registran la trazabilidad de cada valor y lo incorporan a un panel único. La medición sigue la matriz de operacionalización del Anexo 2: los montos se expresan en la unidad monetaria reportada por cada empresa, sin conversión entre monedas, y cada moneda se modela por separado, con 2.516 observaciones de entrenamiento de 269 empresas en soles y 353 de 49 empresas en dólares. La calidad del dato se documenta con una auditoría de 26 atributos que clasifica cada hallazgo como comprobado o como sospecha pendiente. Todas las fuentes son públicas, no contienen datos personales y se emplean con fines académicos, con la cita correspondiente.

El procedimiento se desarrolla en una secuencia que puede repetirse con los materiales del repositorio del proyecto. En primer lugar, se extraen los datos, se registra su trazabilidad y se calculan 22 predictores financieros, de los que se conservan 19 tras retirar tres combinaciones lineales exactas de otros. A continuación, se define la variable dependiente como FCL(t+1) = FCO(t+1) + CAPEX(t+1) y se fijan las particiones por año objetivo: el entrenamiento comprende los años objetivo 2006 a 2021, y la prueba, los años 2022 a 2025. Sobre esa base se construyen cinco variantes de atributos, de E0 a E4, que combinan los bloques financiero, macroeconómico y bursátil, como muestra la Figura 3. En cada variante se ajustan dos referencias simples, la media histórica y la persistencia, y tres algoritmos: Ridge, Elastic Net y HistGradientBoosting. Elastic Net se incluye como segundo comparador lineal regularizado, mientras que las hipótesis contrastan Ridge con boosting. En los modelos lineales, la imputación de faltantes por la mediana y la estandarización de los atributos se ajustan solo con los datos de entrenamiento de cada pliegue; el boosting trata los faltantes de forma nativa y no requiere estandarización.

**Figura 3.** *Composición de las variantes de atributos E0 a E4*

![Composición de las variantes de atributos E0 a E4](figuras/figura_3.png)
*Nota.* Elaboración propia. Las celdas oscuras indican los bloques incluidos; en E4, la selección se realiza dentro de cada entrenamiento sobre los 26 atributos de E2.

La evaluación emplea una validación anidada con ventana expansiva, cuyo esquema presenta la Figura 4. En el bucle externo, cada año de 2017 a 2021 se pronostica con un modelo entrenado solo con los años objetivo anteriores; en el bucle interno, los hiperparámetros se eligen con los tres años previos al año externo, cada uno con al menos ocho años de historia. Las rejillas de hiperparámetros se fijaron antes de ejecutar: ocho configuraciones para Ridge, doce para Elastic Net y ocho para HistGradientBoosting, este último con semilla aleatoria fija y sin parada temprana. Todos los procedimientos se evalúan sobre las mismas filas externas: 119 en dólares y 829 en soles en el panel completo, y 119 y 547, respectivamente, en la población no financiera. El desempeño se mide con el MAE, el RMSE y el R² de cada año externo, y el promedio simple de los cinco años constituye el RMSE anual medio. Para el OE1 se miden la cobertura del FCL, la proporción de datos faltantes y el número de hallazgos de calidad, y para el OE5, el aumento porcentual del RMSE al retirar un atributo o bloque y reajustar el modelo. Un candidato se recomienda solo si reduce el RMSE anual medio en 1 % o más, obtiene un RMSE menor en al menos cuatro de los cinco años y no aumenta el MAE anual medio. Esta regla es un criterio exploratorio fijado de antemano y no una prueba de significancia estadística; se prefirió porque, con cinco años externos, una prueba formal contaría con muy pocos puntos de comparación.

**Figura 4.** *Esquema de validación anidada con ventana expansiva*

![Esquema de validación anidada con ventana expansiva](figuras/figura_4.png)
*Nota.* Elaboración propia. Cada fila corresponde a un año externo; los años posteriores al año evaluado no intervienen en el entrenamiento.

La validez del estudio se sustenta en la correspondencia entre cada objetivo, su método y su evidencia, que presenta el Cuadro 8. Se reconocen cuatro amenazas principales. La primera es la reutilización de los años 2017 a 2021 en varias etapas y la consulta previa de la partición 2022 a 2025 en el Sprint 06, por lo que los resultados tienen carácter exploratorio. La segunda es la ausencia de fechas de publicación y de versiones históricas de los estados financieros, que impide descartar por completo la fuga temporal. La tercera es que la escala monetaria por emisor no está acreditada, lo que obliga a interpretar con cautela las magnitudes absolutas. La cuarta es la concentración del error en pocas empresas grandes. A ellas se suman dos sesgos: el de supervivencia, porque las empresas que dejan de reportar a la SMV salen del panel, y el de selección, porque solo ingresan las observaciones con FCL observado en dos ejercicios consecutivos. Como controles, los hiperparámetros se eligen solo en pliegues internos, las reglas de decisión se fijan antes de ejecutar, no se excluyen empresas para mejorar los resultados y se informan también los resultados adversos. La reproducibilidad se garantiza con el código, los reportes y las pruebas automatizadas versionados en el repositorio del proyecto (RicardoVillena/tesis-flujo-caja-ia), ejecutados con Python 3.12, scikit-learn 1.9.1, NumPy 2.5.4 y pandas 3.0.6.

**Cuadro 8.** *Vinculación entre objetivos, método y evidencia*

| **Objetivo** | **Método** | **Evidencia en el repositorio** | **Criterio de logro** |
|----|----|----|----|
| OE1 | Integración del panel y auditoría de 26 atributos | Notebooks 02 a 06; reportes de auditoría; Sprints 07 y 08; mejora del dataset | Panel integrado y hallazgos de calidad clasificados |
| OE2 | Ridge y boosting con validación anidada y optimización de alpha | Sprints 06, 08 y 09; sesión IA07 | Regla de mejora de boosting frente a Ridge, por moneda |
| OE3 | Contraste E1 frente a E0 y E2 frente a E3, con rezago t-1 | Sprint 09 | Reducción del RMSE de 1 % o más, 4 de 5 años y MAE no mayor |
| OE4 | Contraste E3 frente a E0 y E2 frente a E1 | Sprint 09 | Misma regla de mejora |
| OE5 | Importancia por retirada y reajuste | Sprint 09; último sprint | Aumento del RMSE de 1 % o más en 4 de 5 años |
| OE6 | Selección interna E4 frente a E2 | Sprint 09 | Regla de mejora de E4 frente a E2 |
| OE7 | Comparación con media histórica y persistencia | Sprints 08 y 09; experimento final | Regla de mejora frente a ambas referencias |

*Nota.* Elaboración propia a partir de los reportes de los Sprints 06 a 09, del experimento final, de la sesión IA07 y de la rama `mejora-de-sprint`. OE: objetivo específico.

## CAPÍTULO II. MARCO TEÓRICO

### 2.1 Antecedentes de la investigación

Se revisaron antecedentes de los últimos cinco años sobre pronóstico de flujo de caja y variables cercanas. Jensen (1986) se incluye como fundamento teórico, por ser la referencia clásica sobre el FCL y los costos de agencia.

En el pronóstico directo del FCL, Zhu et al. (2022) propusieron una red neuronal de retropropagación optimizada con un algoritmo genético y la aplicaron a una empresa tecnológica durante seis meses. Evdokimov et al. (2023) compararon nueve algoritmos de aprendizaje automático con ARIMA en 100 empresas de EE. UU. y encontraron que la mayoría supera a la referencia, y que k-NN obtiene el mejor desempeño aun con 33 observaciones.

En variables cercanas, Özlem y Tan (2022) mostraron que XGBoost supera a la regresión lineal, k-NN y SVR al predecir la tenencia de efectivo en Borsa Istanbul. Yang (2025) obtuvo un R2 de 0,411 con un híbrido CNN-LSTM sobre más de 54.000 observaciones de empresas chinas, y Singh y Gupta (2025) reportaron mejoras de hasta 30 % al combinar modelos de series de tiempo y ensambles con indicadores económicos externos. Mishra y Pattnaik (2026) y Jiang (2025) aplican SHAP y LIME al pronóstico de precios de acciones. En una economía emergente, Shawakha (2025) comparó un modelo de árboles potenciados con GMM para predecir flujos de caja futuros a partir de flujos operativos y utilidades pasados de doce empresas industriales de la Bolsa de Palestina (2014-2021). El modelo no lineal mostró un alto poder predictivo, mientras que GMM no arrojó resultados estadísticamente significativos.

El Cuadro 9 compara los antecedentes. Ninguno aborda el FCL de empresas peruanas con datos de la SMV, ni contrasta de forma sistemática los modelos con referencias ingenuas bajo una regla de decisión fijada de antemano. Esa es la brecha que esta tesis busca cubrir: aporta un panel reproducible, un diagnóstico de la calidad del dato, la comparación con la media histórica y la persistencia y la medición del aporte de los bloques macroeconómico y bursátil.

**Cuadro 9.** *Comparación de antecedentes*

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

El fundamento económico de la investigación es la teoría de agencia del flujo de caja libre. Jensen (1986) define el FCL como el flujo de caja que excede lo requerido para financiar todos los proyectos con valor presente neto positivo y sostiene que, cuando ese excedente es grande, los gerentes tienden a retenerlo o a invertirlo en proyectos de bajo retorno, lo que genera costos de agencia. Predecir el FCL permite anticipar dónde se acumulará ese excedente y, por tanto, dónde los accionistas y acreedores deben ejercer mayor vigilancia. En la valoración de empresas, el FCL a la firma (FCFF) se calcula como EBIT(1 − t) más la depreciación, menos el CAPEX y menos la variación del capital de trabajo. El panel de la SMV no permite reconstruir de forma confiable todos esos componentes, por lo que la tesis emplea un FCL preliminar igual al FCO más el CAPEX reportado en el estado de flujos de efectivo, que la NIC 7 obliga a presentar (IASB, 2019). La Figura 5 muestra la relación entre ambas medidas: el FCO ya incorpora los impuestos pagados, las partidas no monetarias y la variación del capital de trabajo, de modo que el FCL preliminar aproxima el FCFF a partir de la información reportada. Como la norma permite clasificar los intereses pagados como actividad de operación o de financiamiento, la medida no se presenta como un FCFF validado.

**Figura 5.** *Relación entre el FCL a la firma y el FCL preliminar*

![Relación entre el FCL a la firma y el FCL preliminar](figuras/figura_5.png)
*Nota.* Elaboración propia con base en Jensen (1986) e IASB (2019).

La posibilidad de predecir el flujo de caja a partir de la información contable tiene respaldo en la investigación contable. Dechow et al. (1998) desarrollaron un modelo en el que las utilidades actuales, y no los flujos de caja operativos actuales, son mejores predictores de los flujos de caja operativos futuros, porque los devengos corrigen los desfases temporales del efectivo. Barth et al. (2001) mostraron que desagregar las utilidades en flujo de caja y en los componentes principales de los devengos mejora de forma significativa la predicción de los flujos de caja futuros. Estos resultados justifican que el bloque financiero incluya, además del FCO y sus rezagos, ratios de rentabilidad, endeudamiento, rotación e inversión construidos con el estado de situación financiera y el estado de resultados.

La inclusión de información macroeconómica y bursátil se apoya en que el flujo de caja de las empresas responde al ciclo económico y a las condiciones del mercado. Gu et al. (2020) incorporaron predictores macroeconómicos agregados que interactúan con las características de cada empresa, y Singh y Gupta (2025) integraron indicadores económicos en el pronóstico del flujo de caja en sistemas ERP. Sin embargo, como los atributos macroeconómicos y bursátiles son comunes a todas las empresas de un mismo año, su aporte depende de que el modelo pueda combinarlos con las características de cada empresa, lo que vincula esta base con la elección de los algoritmos.

Esa elección responde al contraste entre modelos lineales y flexibles planteado en el problema. La regresión Ridge añade una penalización L2 a los mínimos cuadrados, lo que estabiliza los coeficientes cuando los predictores están correlacionados (Hoerl & Kennard, 1970), y Elastic Net combina las penalizaciones L1 y L2, de modo que además puede seleccionar variables (Zou & Hastie, 2005). Ambos conservan el supuesto lineal de las proyecciones en hoja de cálculo, aunque controlan mejor la colinealidad, que en el panel es alta entre los rezagos y la volatilidad del FCO y del FCL. El gradient boosting, en cambio, construye un modelo aditivo de árboles que ajustan de forma secuencial el gradiente de la pérdida (Friedman, 2001), lo que le permite captar no linealidades e interacciones sin especificarlas de antemano. Grinsztajn et al. (2022) compararon modelos basados en árboles y redes neuronales profundas en un conjunto amplio de bases de datos tabulares y encontraron que los primeros siguen siendo el estado del arte en datos de tamaño medio, en parte porque aprenden con facilidad funciones irregulares y son robustos frente a atributos no informativos. Por ello se emplea la implementación HistGradientBoostingRegressor de scikit-learn (Pedregosa et al., 2011), que además trata de forma nativa los valores faltantes, frecuentes en el panel, y cuya pertinencia se refuerza porque los ensambles de árboles obtuvieron buenos resultados en variables cercanas al flujo de caja (Özlem & Tan, 2022).

Ninguno de estos algoritmos se juzga en abstracto, sino frente a referencias simples. La media histórica pronostica con el promedio del objetivo en el entrenamiento, y la persistencia usa el FCL del año actual como pronóstico del siguiente. Hyndman y Athanasopoulos (2021) recomiendan comparar todo método nuevo con estos métodos simples y señalan que el método ingenuo, que repite el último valor observado, funciona notablemente bien en muchas series económicas y financieras; Evdokimov et al. (2023) adoptan el mismo principio al emplear ARIMA como referencia. Ambas referencias fijan, por tanto, el umbral que un modelo debe superar para justificar su complejidad.

Los hiperparámetros, como el parámetro alpha de la regularización o la profundidad de los árboles, no se aprenden de los datos y deben buscarse. Bergstra y Bengio (2012) muestran, empírica y teóricamente, que los ensayos elegidos al azar son más eficientes que los de una rejilla, y proponen la búsqueda aleatoria como referencia natural para juzgar métodos adaptativos. Optuna es un marco de optimización que define el espacio de búsqueda de forma dinámica e incorpora estrategias eficientes de búsqueda y poda (Akiba et al., 2019); en esta tesis se compara la búsqueda aleatoria con su muestreador TPE sobre el modelo Ridge, con el mismo presupuesto de ensayos.

La validez de cualquier comparación depende de que el error se mida fuera de muestra y respetando el orden temporal. Tashman (2000) muestra que las pruebas fuera de muestra con origen móvil, en las que el origen del pronóstico avanza y el modelo se reajusta, ofrecen una evaluación más confiable que una única partición. Bergmeir y Benítez (2012) advierten que la validación cruzada aleatoria ignora la dependencia temporal de los datos y proponen esquemas por bloques como procedimiento estándar para evaluar predictores de series de tiempo. A ello se suma el sesgo de selección: cuando los mismos datos se usan para elegir los hiperparámetros y para estimar el error, la estimación resulta optimista. Varma y Simon (2006) mostraron que la validación cruzada anidada produce una estimación del error casi insesgada, y Cawley y Talbot (2010) demostraron que el sobreajuste en la selección del modelo puede alcanzar una magnitud comparable a las diferencias de desempeño entre algoritmos. Estas razones fundamentan la validación anidada con ventana expansiva descrita en la metodología.

Las métricas de error se eligen según la naturaleza de la variable. El MAE es el promedio de los errores absolutos, y el RMSE, la raíz del promedio de los errores al cuadrado, que penaliza más los errores grandes; el R² mide la proporción de varianza explicada y es negativo cuando el modelo predice peor que el promedio. Hyndman y Koehler (2006) clasifican el MAE y el RMSE como medidas dependientes de la escala, útiles para comparar métodos sobre los mismos datos, pero no entre series con escalas distintas. Por eso las comparaciones se realizan dentro de cada moneda y en términos de cambio porcentual del error, y se informa la concentración del error, ya que en el FCL pocos valores extremos dominan el RMSE.

Finalmente, la interpretación del aporte de cada atributo se apoya en la importancia por retirada. Breiman (2001) propuso medir la importancia de una variable por el aumento del error al permutar aleatoriamente sus valores; la variante empleada aquí retira el atributo o bloque y reajusta el modelo, de modo que mide su aporte predictivo condicional al resto de atributos y no una relación causal. Los métodos de explicabilidad local, como SHAP, asignan a cada atributo una contribución para cada predicción y unifican seis métodos previos de atribución aditiva (Lundberg & Lee, 2017); se han aplicado en el pronóstico financiero (Jiang, 2025; Mishra & Pattnaik, 2026) y quedan como extensión futura. La Figura 6 integra estas bases teóricas y muestra qué hipótesis sustenta cada una.

**Figura 6.** *Relación entre las bases teóricas, las hipótesis y la variable dependiente*

![Relación entre las bases teóricas, las hipótesis y la variable dependiente](figuras/figura_6.png)
*Nota.* Elaboración propia con base en las fuentes citadas en esta sección. HG: hipótesis general; HE: hipótesis específicas.

### 2.3 Definición de términos

**Flujo de caja libre (FCL).** Efectivo que genera una empresa después de cubrir sus inversiones de capital. Es la parte del flujo que queda disponible para pagar deuda, distribuir dividendos o reinvertir, y por eso su nivel y su estabilidad son centrales para valorar a la empresa (Jensen, 1986). En esta tesis es la variable que se predice.

**Costos de agencia del flujo de caja libre.** Pérdidas de valor que aparecen cuando los gerentes retienen o gastan el FCL excedente en proyectos de bajo retorno en lugar de devolverlo a los accionistas (Jensen, 1986). Justifican el interés práctico de anticipar el FCL.

**Flujo de caja operativo (FCO).** Efectivo generado por las operaciones del negocio, tal como se reporta en el estado de flujo de efectivo que las empresas presentan a la SMV. Es el primer componente del FCL preliminar y también la base de varios atributos del modelo, como los rezagos de FCO y la relación FCO/activo.

**CAPEX.** Inversión en activos de capital (propiedades, planta, equipos y similares). En el flujo de efectivo se reporta con signo negativo, y la tesis conserva ese signo original. Si el CAPEX de un ejercicio aparece con signo positivo, la observación se considera inválida y no se corrige ni se imputa.

**FCL preliminar.** Variable dependiente de esta tesis: la suma del FCO y el CAPEX reportado del ejercicio t+1 de la misma empresa y en la misma moneda. Es una aproximación al FCL porque el panel no permite reconstruir todos los componentes del FCFF; en consecuencia, no debe interpretarse como un FCFF económicamente validado ni como el flujo disponible para el accionista.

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

**Ridge.** Regresión lineal con penalización L2, que estabiliza los coeficientes cuando los predictores presentan alta correlación (Hoerl & Kennard, 1970). Es el modelo base del estudio.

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

Banco Central de Reserva del Perú. (s. f.). *Glosario de términos económicos*. https://www.bcrp.gob.pe/docs/Publicaciones/Glosario/Glosario-BCRP.pdf

Barth, M. E., Cram, D. P., & Nelson, K. K. (2001). Accruals and the prediction of future cash flows. *The Accounting Review, 76*(1), 27-58. https://doi.org/10.2308/accr.2001.76.1.27

Bergmeir, C., & Benítez, J. M. (2012). On the use of cross-validation for time series predictor evaluation. *Information Sciences, 191*, 192-213. https://doi.org/10.1016/j.ins.2011.12.028

Bergstra, J., & Bengio, Y. (2012). Random search for hyper-parameter optimization. *Journal of Machine Learning Research, 13*, 281-305.

Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5-32. https://doi.org/10.1023/A:1010933404324

Cao, K., & You, H. (2024). Fundamental analysis via machine learning. *Financial Analysts Journal, 80*(2), 74-98. https://doi.org/10.1080/0015198X.2024.2313692

Caulkins, J. P., Morrison, E. L., & Weidemann, T. (2007). Spreadsheet errors and decision making: Evidence from field interviews. *Journal of Organizational and End User Computing, 19*(3), 1-23. https://doi.org/10.4018/joeuc.2007070101

Cawley, G. C., & Talbot, N. L. C. (2010). On over-fitting in model selection and subsequent selection bias in performance evaluation. *Journal of Machine Learning Research, 11*(70), 2079-2107. https://jmlr.org/papers/v11/cawley10a.html

Chen, X., Cho, Y. H., Dou, Y., & Lev, B. (2022). Predicting future earnings changes using machine learning and detailed financial data. *Journal of Accounting Research, 60*(2), 467-515. https://doi.org/10.1111/1475-679X.12429

Da, Z., Guo, R.-J., & Jagannathan, R. (2012). CAPM for estimating the cost of equity capital: Interpreting the empirical evidence. *Journal of Financial Economics, 103*(1), 204-220. https://doi.org/10.1016/j.jfineco.2011.08.011

Dechow, P. M., Kothari, S. P., & Watts, R. L. (1998). The relation between earnings and cash flows. *Journal of Accounting and Economics, 25*(2), 133-168. https://doi.org/10.1016/S0165-4101(98)00020-2

Evdokimov, I., Kampouridis, M., & Papastylianou, T. (2023). Application of machine learning algorithms to free cash flows growth rate estimation. *Procedia Computer Science, 222*, 529-538. https://doi.org/10.1016/j.procs.2023.08.191

Fama, E. F., & French, K. R. (2004). The capital asset pricing model: Theory and evidence. *Journal of Economic Perspectives, 18*(3), 25-46. https://doi.org/10.1257/0895330042162430

Fernández, P. (2015). CAPM: An absurd model. *Business Valuation Review, 34*(1), 4-23. https://doi.org/10.5791/0882-2875-34.1.4

Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. *The Annals of Statistics, 29*(5), 1189-1232.

Graham, J. R., & Harvey, C. R. (2001). The theory and practice of corporate finance: Evidence from the field. *Journal of Financial Economics, 60*(2-3), 187-243. https://doi.org/10.1016/S0304-405X(01)00044-7

Grinsztajn, L., Oyallon, E., & Varoquaux, G. (2022). Why do tree-based models still outperform deep learning on typical tabular data? En *Advances in Neural Information Processing Systems 35* (pp. 507-520). Curran Associates. https://doi.org/10.52202/068431-0037

Gu, S., Kelly, B., & Xiu, D. (2020). Empirical asset pricing via machine learning. *The Review of Financial Studies, 33*(5), 2223-2273. https://doi.org/10.1093/rfs/hhaa009

Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: Biased estimation for nonorthogonal problems. *Technometrics, 12*(1), 55-67.

Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and practice* (3.ª ed.). OTexts. https://otexts.com/fpp3/

Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting, 22*(4), 679-688. https://doi.org/10.1016/j.ijforecast.2006.03.001

International Accounting Standards Board. (2018). *Conceptual framework for financial reporting*. IFRS Foundation. https://www.ifrs.org/content/dam/ifrs/publications/html-standards/english/2026/issued/cf.html

International Accounting Standards Board. (2019). *Norma Internacional de Contabilidad 7: Estado de flujos de efectivo*. IFRS Foundation; Ministerio de Economía y Finanzas. https://www.mef.gob.pe/contenidos/conta_publ/con_nor_co/vigentes/nic/SpanishRedBV2019_NIC07_GVT.pdf

Jensen, M. C. (1986). Agency costs of free cash flow, corporate finance, and takeovers. *The American Economic Review, 76*(2), 323-329.

Jiang, H. (2025). Stock price prediction using FinBERT-enhanced sentiment with SHAP explainability and differential privacy. *Mathematics, 13*(17), Article 2747. https://doi.org/10.3390/math13172747

Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. En *Advances in Neural Information Processing Systems 30 (NIPS 2017)*.

Mishra, M. K., & Pattnaik, S. (2026). Explainable deep sequential learning for stock price forecasting: An LSTM-based XAI framework using SHAP and LIME. *Development and Sustainability in Economics and Finance, 12*, Article 100169. https://doi.org/10.1016/j.dsef.2026.100169

Özlem, Ş., & Tan, O. F. (2022). Predicting cash holdings using supervised machine learning algorithms. *Financial Innovation, 8*, Article 44. https://doi.org/10.1186/s40854-022-00351-8

Panko, R. R. (1998). What we know about spreadsheet errors. *Journal of Organizational and End User Computing, 10*(2), 15-21. https://doi.org/10.4018/joeuc.1998040102

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825-2830.

Powell, S. G., Baker, K. R., & Lawson, B. (2008). A critical review of the literature on spreadsheet errors. *Decision Support Systems, 46*(1), 128-138. https://doi.org/10.1016/j.dss.2008.06.001

Shawakha, M. J. (2025). Beyond the numbers: Machine learning forecasting of cash flows in emerging markets. *International Journal of Accounting and Economics Studies, 12*(2), 252-260. https://doi.org/10.14419/bcj6vk15

Singh, V., & Gupta, P. (2025). AI-driven cash flow forecasting in ERP systems: Integrating economic indicators and real-time transaction data using LSTM-based time-series models. *Journal of Information Systems Engineering and Management, 10*(42s), 238-248. https://doi.org/10.52783/jisem.v10i42s.7879

Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review. *International Journal of Forecasting, 16*(4), 437-450. https://doi.org/10.1016/S0169-2070(00)00065-0

van Binsbergen, J. H., Han, X., & Lopez-Lira, A. (2023). Man versus machine learning: The term structure of earnings expectations and conditional biases. *The Review of Financial Studies, 36*(6), 2361-2396. https://doi.org/10.1093/rfs/hhac085

Varma, S., & Simon, R. (2006). Bias in error estimation when using cross-validation for model selection. *BMC Bioinformatics, 7*, Artículo 91. https://doi.org/10.1186/1471-2105-7-91

Yang, A. (2025). Big data-driven corporate financial forecasting and decision support: A study of CNN-LSTM machine learning models. *Frontiers in Applied Mathematics and Statistics, 11*, Article 1566078. https://doi.org/10.3389/fams.2025.1566078

Zhu, L., Yan, M., & Bai, L. (2022). Prediction of enterprise free cash flow based on a backpropagation neural network model of the improved genetic algorithm. *Information, 13*(4), Article 172. https://doi.org/10.3390/info13040172

Zou, H., & Hastie, T. (2005). Regularization and variable selection via the elastic net. *Journal of the Royal Statistical Society: Series B, 67*(2), 301-320.

---

## ANEXOS

**Anexo 1.** *Matriz de consistencia*

| **Problemas** | **Objetivos** | **Hipótesis** | **Variables e indicadores** | **Metodología** |
|----|----|----|----|----|
| General: ¿en qué porcentaje varía el RMSE anual de la predicción del FCL preliminar del ejercicio siguiente de las empresas peruanas no financieras que reportan a la SMV con un modelo de aprendizaje automático con información financiera, macroeconómica y bursátil, frente a la media histórica y la persistencia, en 2017–2021 y en cada moneda? | General: cuantificar la variación porcentual del RMSE anual de esa predicción frente a la media histórica y la persistencia, en 2017–2021 y en cada moneda. | General: al menos una combinación de formulación del objetivo, algoritmo y conjunto de atributos reduce en 1 % o más el RMSE anual medio frente a la media histórica y frente a la persistencia, en cada moneda. | VI: información financiera, macroeconómica y bursátil (t). VD: FCL preliminar (t+1); indicadores: RMSE y MAE anuales medios. | Tipo: cuantitativo, predictivo, longitudinal y observacional. Método: hipotético-deductivo. Diseño: experimentos computacionales sobre variantes de atributos y algoritmos. Población: empresas con información financiera anual en la SMV, 2005–2025; se usan todas las observaciones elegibles (3.560 de 309 empresas). Unidad de análisis: empresa-ejercicio. Instrumentos: servicio web de información financiera de la SMV, BCRPData y código del repositorio. Validación: temporal anidada con ventana expansiva, años 2017–2021, por moneda. Regla de decisión: −1 % o más de RMSE anual medio, menor RMSE en 4 de 5 años y MAE no mayor. |
| PE1: ¿qué cobertura del FCL, qué proporción de faltantes y cuántos hallazgos de calidad presenta el panel 2005–2025? | OE1: cuantificar la cobertura del FCL, la proporción de faltantes y el número de hallazgos de calidad del panel. | No aplica (problema descriptivo). | Cobertura del FCL (%); faltantes (%); hallazgos de calidad (n). |  |
| PE2: ¿en qué porcentaje varía el RMSE anual medio de boosting frente a Ridge, en cada moneda? | OE2: cuantificar la variación porcentual del RMSE anual medio de boosting frente a Ridge, en cada moneda. | HE2: boosting reduce el RMSE anual medio en 1 % o más frente a Ridge con los mismos atributos. | Factor: algoritmo. VD: RMSE y MAE. |  |
| PE3: ¿en qué porcentaje varía el RMSE anual medio al incorporar el bloque macroeconómico? | OE3: cuantificar la variación porcentual del RMSE anual medio al incorporar el bloque macroeconómico. | HE3: E1 reduce el RMSE anual medio en 1 % o más frente a E0. | VI: información macroeconómica. VD: RMSE y MAE. |  |
| PE4: ¿en qué porcentaje varía el RMSE anual medio al incorporar el bloque bursátil? | OE4: cuantificar la variación porcentual del RMSE anual medio al incorporar el bloque bursátil. | HE4: E3 frente a E0 y E2 frente a E1 reducen el RMSE anual medio en 1 % o más. | VI: información bursátil. VD: RMSE y MAE. |  |
| PE5: ¿en qué porcentaje aumenta el RMSE al retirar cada atributo y bloque, en cada año? | OE5: medir el aumento porcentual del RMSE al retirar cada atributo y bloque, con reajuste. | HE5: al menos un retiro aumenta el RMSE en 1 % o más en 4 de 5 años. | VI: atributo o bloque retirado. VD: aumento del RMSE (%). |  |
| PE6: ¿en qué porcentaje varía el RMSE anual medio con la selección interna de atributos, en el panel completo? | OE6: cuantificar la variación porcentual del RMSE anual medio con la selección interna, en el panel completo. | HE6: E4 reduce el RMSE anual medio en 1 % o más frente a E2. | Factor: conjunto de atributos (E4 y E2). VD: RMSE y MAE. |  |
| PE7: ¿qué combinación de formulación, algoritmo y atributos logra el menor RMSE y cuánto varía frente a las referencias? | OE7: determinar esa combinación en cada moneda y cuantificar su variación porcentual frente a ambas referencias. | HE7: esa combinación reduce el RMSE anual medio en 1 % o más frente a ambas referencias. | Factores: formulación, algoritmo y atributos. Referencias: media histórica y persistencia. |  |

Autor: Villena Presentacion Ricardo  
Elaboración: propia, a partir de las secciones 1.2 a 1.4.

**Anexo 2.** *Matriz de operacionalización de variables*

| **Variable** | **Definición conceptual** | **Definición operacional** | **Dimensiones** | **Indicadores** | **Escala de medición** | **Fuente** |
|----|----|----|----|----|----|----|
| V. independiente 1: información financiera histórica | Información de los estados financieros sobre activos, pasivos, patrimonio, ingresos, gastos y flujos de efectivo, útil para evaluar las entradas netas de efectivo futuras (IASB, 2018) | Atributos de cada empresa-ejercicio t calculados de los estados financieros anuales individuales; si el denominador no es positivo, el atributo queda faltante | Endeudamiento | Pasivo total / activo total | Razón | SMV |
|  |  |  | Rentabilidad | Utilidad neta / ingresos; utilidad neta / activo total | Razón | SMV |
|  |  |  | Actividad | Ingresos / activo total | Razón | SMV |
|  |  |  | Flujo operativo e inversión | FCO / activo total; FCO / ingresos; −CAPEX / activo total | Razón | SMV |
|  |  |  | Crecimiento y variación | Crecimiento del activo y de los ingresos; cambio del FCO y del FCL sobre el activo previo | Razón | SMV |
|  |  |  | Historia y volatilidad del flujo | FCO y FCL de t−1 a t−3; desviación estándar de FCO y FCL en los tres años previos | Razón | SMV |
| V. independiente 2: información macroeconómica | Indicadores de las condiciones económicas agregadas del país, comunes a todas las empresas en un mismo ejercicio: producción, precios, tipo de cambio y tasa de referencia (BCRP, s. f.) | Variaciones y promedios anuales de series oficiales del BCRP, unidos al panel por año (t; t−1 en la sensibilidad) | Actividad económica | Crecimiento del PBI real (%) | Razón | BCRPData |
|  |  |  | Precios | Inflación de Lima Metropolitana, diciembre a diciembre (%) | Razón | BCRPData |
|  |  |  | Condiciones cambiarias y monetarias | Tipo de cambio interbancario promedio (S/ por US$); tasa de referencia promedio (%) | Razón | BCRPData |
| V. independiente 3: información bursátil | Comportamiento agregado del mercado de valores peruano, expresado por la tendencia promedio de sus valores más representativos, su volatilidad y su negociación (BCRP, s. f.) | Agregaciones anuales de series de la Bolsa de Valores de Lima distribuidas por el BCRP, unidas al panel por año (t; t−1 en la sensibilidad) | Rendimiento | Rentabilidad anual del índice general (%) | Razón | BVL, vía BCRPData |
|  |  |  | Riesgo | Volatilidad diaria anualizada del índice (%) | Razón | BVL, vía BCRPData |
|  |  |  | Negociación | Monto anual negociado en renta variable (millones de S/) | Razón | BVL, vía BCRPData |
| V. dependiente: FCL preliminar del ejercicio siguiente | Flujo de caja que excede lo necesario para financiar los proyectos con VPN positivo (Jensen, 1986), aproximado con los flujos de operación e inversión de la NIC 7 (IASB, 2019) | FCO(t+1) + CAPEX reportado(t+1), misma empresa, ejercicio consecutivo y misma moneda; inválido si el CAPEX es positivo; no se imputa | Flujo futuro | FCL preliminar en t+1, en la moneda reportada | Razón | SMV |
|  |  |  | Precisión de la predicción | RMSE anual medio; MAE anual medio; variación porcentual del RMSE frente al comparador; años con menor RMSE; aumento porcentual del RMSE al retirar un atributo o bloque | Razón | Validación temporal anidada 2017–2021 |
| Factor del experimento: procedimiento de predicción | Combinación de método y datos con la que se genera la predicción | Opciones fijadas en el protocolo antes de ejecutar los experimentos | Formulación del objetivo | Directa; corrección de persistencia; relativa al activo | Nominal | Protocolo del experimento |
|  |  |  | Algoritmo | Ridge; boosting con pérdida cuadrática; boosting con pérdida absoluta | Nominal | Protocolo del experimento |
|  |  |  | Conjunto de atributos | E0 a E4; externos rezagados (t−1) | Nominal | Protocolo del experimento |
|  |  |  | Referencia de comparación | Media histórica; persistencia | Nominal | Protocolo del experimento |
| Variables de control | Características que separan los modelos y delimitan la población | Campos de identificación del panel; no ingresan a la matriz predictiva | Moneda | Soles; dólares | Nominal | SMV |
|  |  |  | Año objetivo | Ejercicio t+1 (2006–2025) | Intervalo | SMV |
|  |  |  | Tipo de sector | Clasificación sectorial de la SMV (se excluyen bancos, seguros, financieras y AFP) | Nominal | SMV |

Autor: Villena Presentacion Ricardo  
Elaboración: propia. A partir del diccionario de atributos, los diccionarios del BCRP y de la BVL y el protocolo del experimento final del repositorio del proyecto. FCO: flujo de caja operativo; CAPEX: inversión de capital; FCL: flujo de caja libre preliminar; RMSE: raíz del error cuadrático medio; MAE: error absoluto medio. Soles y dólares se analizan por separado.

**Anexo 3.** *Caracterización del panel empresa-ejercicio*

| **Característica** | **Valor** | **Observación** |
|----|----|----|
| Observaciones y empresas | 4.221 filas de 336 empresas | Ejercicios 2005–2025; 68 columnas en el panel de entrenamiento |
| Observaciones elegibles | 3.560 de 309 empresas | Cuentan con FCL observado en t+1 y la misma moneda en t y t+1 |
| Entrenamiento (años objetivo 2006–2021) | 2.869: 2.516 en soles y 353 en dólares | 269 empresas en soles y 49 en dólares |
| Prueba (años objetivo 2022–2025) | 691: 599 en soles y 92 en dólares | Partición consultada en el Sprint 06; carácter no confirmatorio |
| Observaciones con los 22 predictores completos | 2.251 de 3.560 | Las filas con datos faltantes se conservan |
| Datos faltantes | 7,2 % de las celdas del panel; 11,1 % de las celdas E2 en entrenamiento | Causas identificadas en la auditoría del Sprint 08 |
| Cobertura del FCL preliminar | 92,35 % en el panel original y 94,46 % tras la mejora documental | Las filas sin FCL se redujeron de 323 a 234 (Avance 05) |
| Población no financiera evaluada (2017–2021) | 666 observaciones: 547 en soles y 119 en dólares | Excluye bancos, seguros, financieras y AFP |
| Orígenes no financieros con año siguiente | 2.822: 2.361 en soles y 461 en dólares | Base de la verificación histórica al corte |

*Nota.* Elaboración propia con base en el registro de trazabilidad del conjunto de datos, el resumen de ingeniería de atributos y los avances 05 y 11 de mejora del conjunto de datos del repositorio del proyecto.

**Anexo 4.** *Problemas del dato y del pronóstico identificados en el proyecto*

| **Problema** | **Evidencia** | **Consecuencia para el estudio** |
|----|----|----|
| Referencia ingenua de difícil mejora | En dólares, la persistencia (RMSE 192.066) obtuvo un error menor que Ridge (247.885) y que boosting (234.081) en el Sprint 08 | Toda mejora se mide frente a la persistencia y la media histórica |
| Sector financiero heterogéneo | En el Sprint 06, 82 filas bancarias concentraron el 95,3 % del error cuadrático de prueba en soles | Las etapas finales emplean la población no financiera |
| Escala monetaria no acreditada | Casos sospechosos sin conciliar, como CD0009 2016 y FOSSAL 2017 | Se modela en la unidad reportada y por moneda, sin convertir |
| Disponibilidad temporal no verificada | 0 de 26 atributos con disponibilidad acreditada y 12 con posible fuga | Se fija un corte operativo al 30 de abril de t+1 |
| Linaje de FCO y CAPEX | Una sola contradicción en 6.047 casos evaluables (J40989, FCO 2025); FCO coincide en 4.130 de 4.131 y CAPEX en 3.974 de 3.974 | Se acredita el linaje y se documenta la excepción |
| Verificación histórica limitada | 23 pares con insumos fechados al corte, 0,82 % de 2.822 orígenes | La confirmación independiente queda pendiente |
| Concentración del error | Cerro Verde concentra el 60 % del error de la persistencia en dólares; Shougang y Backus, el 44 % y 38 % en soles | Se reporta una sensibilidad sin la empresa dominante |
| Reutilización de años de evaluación | 2017–2021 se examinaron en varias etapas | Los resultados se declaran exploratorios |

*Nota.* Elaboración propia con base en los reportes de los Sprints 06, 08 y 09 y en los avances 04 y 11 de mejora del conjunto de datos del repositorio del proyecto.
