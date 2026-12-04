# Matrices académicas revisadas: consistencia y operacionalización

**Maestría en Inteligencia Artificial — Universidad Nacional de Ingeniería (UNI)**  
**Documento de revisión metodológica para el profesor | Diciembre de 2026**  
**Estado:** propuesta académica, pendiente de validación con el asesor.

> **Propósito.** Presentar la última revisión de la matriz de consistencia y la operacionalización de variables de manera legible y científicamente contrastable. Este documento **no** es un informe de software ni atribuye resultados nuevos a los modelos.

## 1. Delimitación científica del estudio

| Elemento | Formulación revisada |
|:--|:--|
| **Título provisional** | **Predicción anual del flujo de caja libre preliminar y cuantificación de su incertidumbre mediante modelos predictivos en emisoras no financieras peruanas** |
| **Objeto** | Pronóstico del FCL preliminar del ejercicio siguiente y evaluación retrospectiva de su incertidumbre. |
| **Población de referencia** | Empresas emisoras no financieras con información disponible en la Superintendencia del Mercado de Valores (SMV). |
| **Unidad de observación** | Empresa-año, con información predictora disponible antes del periodo objetivo. |
| **Horizonte** | Un ejercicio anual hacia adelante: t+1. |
| **Definición efectivamente utilizada** | FCL preliminar(t+1) = FCO(t+1) + CAPEX_reportado(t+1), conservando el signo original de CAPEX en la fuente. |
| **Variables de resultado distintas** | (a) FCL preliminar observado; (b) error de pronóstico; (c) calidad de intervalos; (d) desempeño de la regla retrospectiva de revisión. |
| **Alcance** | Predicción y revisión financiera retrospectiva; **no** valoración DCF validada ni prueba de utilidad para inversiones reales. |

**Advertencia de validez de constructo.** La medida operativa del panel es **FCL preliminar** y no debe denominarse FCFF económicamente validado. El plan de tesis originalmente considera valoración por DCF; mantener DCF como objetivo central exige conciliación contable, WACC, valor terminal y demás elementos que todavía no están cubiertos por la evidencia actual. Véanse [informe de alineación](alineacion_tesis/INFORME.md) y [propuesta de objetivos](alineacion_tesis/PROPUESTA_OBJETIVOS.md).

## 2. Mapa visual de consistencia

```mermaid
flowchart TD
  P["Problema central: ¿qué desempeño predictivo y qué incertidumbre presenta el pronóstico anual del FCL preliminar?"]
  OG["Objetivo general: evaluar precisión, intervalos y capacidad de priorización retrospectiva"]
  P --> OG
  OG --> E1["OE1: precisión puntual"]
  OG --> E2["OE2: calidad de intervalos"]
  OG --> E3["OE3: clasificación para revisión"]
  OG --> E4["OE4: aporte de bloques de variables"]
  E1 --> I1["RMSE · MAE · R²"]
  E2 --> I2["Cobertura · amplitud · puntuación de intervalo"]
  E3 --> I3["Detección de negativos · carga de revisión"]
  E4 --> I4["Cambio de error por ablación"]
```

**Regla de lectura:** cada problema específico conduce a un objetivo medible; sus hipótesis se contrastan con indicadores previamente definidos. No se afirma que los resultados ya sean favorables.

## 3. Matriz de consistencia — revisión para el profesor

**Problema general (PG).** ¿Cuál es el desempeño de los procedimientos predictivos para estimar el FCL preliminar anual de emisoras no financieras peruanas y cuantificar la incertidumbre del pronóstico, en comparación con las referencias definidas?

**Objetivo general (OG).** Evaluar el desempeño de procedimientos predictivos del FCL preliminar anual y la calidad de sus estimaciones de incertidumbre, para determinar su alcance como apoyo a la revisión financiera retrospectiva.

**Hipótesis general (HG), provisional.** Al menos un procedimiento candidato obtiene una mejora predictiva fuera de muestra respecto a la referencia preespecificada, sin deterioro relevante en las métricas complementarias. **La definición de mejora y de comparación debe cerrarse antes de efectuar nuevas contrastaciones.**

| Código | Problema específico | Objetivo específico | Hipótesis / criterio contrastable | Indicadores y evidencia |
|:--|:--|:--|:--|:--|
| **PE1 / OE1** | ¿Cuál es la precisión del pronóstico anual de FCL preliminar por moneda y año? | Comparar los errores de pronóstico puntual con referencias comunes en las mismas observaciones. | **H1 (provisional):** el procedimiento candidato presenta menor RMSE que la referencia predefinida. | RMSE, MAE y R² fuera de muestra; comparación emparejada por empresa-año, moneda y año; referencias: persistencia y E1, según corresponda. |
| **PE2 / OE2** | ¿Qué calidad presentan los intervalos del pronóstico anual? | Evaluar cobertura y amplitud de los intervalos predictivos. | **H2 (provisional):** los intervalos ofrecen una relación cobertura-amplitud más favorable que la calibración de referencia. | Cobertura observada, amplitud media y puntuación de intervalo; niveles nominales del 80 % y 95 %, por moneda y año. |
| **PE3 / OE3** | ¿Qué proporción de flujos negativos detecta una regla de revisión basada en intervalos y cuál es su carga? | Examinar retrospectivamente la regla de priorización de casos que requieren revisión. | **Criterio descriptivo, sin hipótesis direccional obligatoria:** cuantificar conjuntamente detección y carga; no confundir detección con utilidad decisional real. | Negativos observados incluidos / total de negativos; casos señalados / total de casos. |
| **PE4 / OE4** | ¿Qué bloques de variables aportan información predictiva incremental? | Evaluar la contribución de bloques de información al error predictivo por moneda y año. | **H4 (provisional):** al menos un bloque de variables produce una reducción reproducible del error respecto al conjunto sin dicho bloque. | Diferencia de RMSE/MAE por ablación de bloques y estabilidad temporal; análisis condicionado a disponibilidad y cobertura. |

**Nota metodológica.** H1, H2 y H4 son propuestas de contraste y **no resultados demostrados**. La estructura se basa en la [propuesta de objetivos existente](alineacion_tesis/PROPUESTA_OBJETIVOS.md), que debe ser aprobada por el asesor si sustituye el alcance original de valoración DCF. El criterio de sustitución de modelos documentado en el [plan de mejora](plan_mejora_resultados.ipynb) es una regla de selección técnica; no equivale automáticamente a significación estadística.

## 4. Matriz de operacionalización de variables

### 4.1 Variable objetivo: FCL preliminar futuro

| Campo | Operacionalización |
|:--|:--|
| **Definición conceptual** | Aproximación a la generación anual de efectivo disponible después de desembolsos de inversión, **sin asumir equivalencia plena con FCFF**. |
| **Definición operacional** | FCL_preliminar(i,t+1) = FCO(i,t+1) + CAPEX_reportado(i,t+1), según codificación y signo original de la fuente. |
| **Dimensión** | Flujo de efectivo anual de la empresa. |
| **Indicador** | Importe anual observado del FCL preliminar en moneda reportada. |
| **Escala / unidad** | Cuantitativa continua; unidades monetarias de la fuente, con análisis separado en PEN y USD. |
| **Fuente** | Estados financieros SMV y panel consolidado; conciliación contable pendiente. |
| **Precaución** | No mezclar monedas; no confundir el objetivo futuro con una característica observable en t. |

### 4.2 Factores explicativos y de comparación

| Constructo / factor | Definición operacional | Dimensiones / indicadores | Escala y fuente |
|:--|:--|:--|:--|
| **Información financiera histórica** | Indicadores calculados únicamente con información conocida hasta t. | Rentabilidad, liquidez, solvencia, actividad, variaciones interanuales, rezagos y agregados temporales; especificar fórmulas exactas en diccionario de características. | Cuantitativa; EEFF SMV. |
| **Información macroeconómica** | Series agregadas disponibles en la fecha pertinente para la predicción. | Crecimiento del PBI, inflación, tipo de cambio, tasa de referencia, según disponibilidad y desfase de publicación. | Cuantitativa; BCRP. |
| **Información bursátil** | Información de mercado atribuible a la empresa y temporalmente disponible. | Indicadores de cotización/negociación efectivamente homologados; declarar cobertura reducida y ausencia estructural. | Cuantitativa; información bursátil/SMV. |
| **Procedimiento predictivo** | Familia/modelo + especificación + referencia común, evaluados fuera de muestra. | Persistencia, E1 y candidatos evaluados; configuración nominal por experimento. | Nominal; protocolo de evaluación y resultados. |
| **Moneda y año objetivo** | Estratos que definen la comparación. | PEN/USD y ejercicio objetivo. | Nominal/ordinal temporal; panel. |

Las variables financieras, macroeconómicas y bursátiles constituyen **bloques de predictores**, no dimensiones del concepto «inteligencia artificial». Su operacionalización final requiere las fórmulas del diccionario de variables, la fecha efectiva de disponibilidad y el tratamiento de datos faltantes.

### 4.3 Variables de evaluación del desempeño

| Resultado medido | Definición operacional | Indicadores | Unidad / interpretación |
|:--|:--|:--|:--|
| **Precisión puntual** | Diferencia entre el FCL observado y el pronosticado en idénticos casos. | MAE; RMSE; R² fuera de muestra. | MAE/RMSE: unidad monetaria; menor es mejor. R²: adimensional; puede ser negativo. |
| **Calidad del intervalo** | Concordancia del intervalo pronosticado con el valor observado y su amplitud. | Cobertura empírica, amplitud media, puntuación de intervalo. | %; moneda; puntuación (menor, según definición). |
| **Detección retrospectiva** | Caso a revisión si el límite inferior del intervalo es ≤ 0. | Negativos observados señalados / negativos observados totales. | Porcentaje; mide detección retrospectiva, no eficacia clínica ni financiera. |
| **Carga de revisión** | Porcentaje de observaciones marcadas por la regla. | Casos marcados / casos totales. | Porcentaje; menor carga no implica mejor detección. |
| **Aporte incremental de predictores** | Variación del error al retirar un bloque y mantener la evaluación comparable. | ΔRMSE y ΔMAE respecto a la especificación de referencia. | % de variación o diferencia absoluta; verificar estabilidad por año y moneda. |

## 5. Diseño metodológico y validez

| Elemento | Especificación revisada |
|:--|:--|
| **Enfoque** | Cuantitativo. |
| **Finalidad** | Aplicada, orientada a pronóstico financiero. |
| **Alcance** | Predictivo y comparativo, con componente descriptivo de priorización retrospectiva. |
| **Diseño observacional** | No experimental, longitudinal y retrospectivo; comparación computacional de procedimientos. |
| **Unidad** | Empresa-año (observaciones repetidas por empresa). |
| **Separación temporal** | Entrenamiento con información anterior al año evaluado; ventanas expansivas en la evaluación documentada. |
| **Control de validez** | Mismas observaciones por comparación, evaluación por moneda y año; control de fuga de información y disponibilidad temporal. |
| **Inferencia** | Si se prueba superioridad estadística, considerar dependencia por empresa y año; evitar tratar 666 observaciones correlacionadas como ensayos independientes. |

### Evidencia del último sprint — contexto, no nueva prueba de hipótesis

En el [informe de alineación existente](alineacion_tesis/INFORME.md) se documenta una revisión retrospectiva de **666 observaciones correspondientes a 2017–2021**: **119 USD y 547 PEN**. La regla al 80 % señaló **502 de 666** casos e incluyó **185 de 201** flujos negativos observados; al 95 %, señaló **613 de 666** e incluyó **199 de 201**. Esto muestra un compromiso entre detección y carga de revisión; **no prueba** utilidad para decisiones reales de inversión.

> **Diferenciación esencial:** el periodo histórico general del repositorio (2005–2025) y la ventana concreta de validación descrita arriba (2017–2021) no deben presentarse como si fueran una misma muestra experimental. La población final, los criterios de inclusión y las distintas ventanas de prueba deben documentarse por separado.

## 6. Decisiones metodológicas que debe validar el profesor

- [ ] **Alcance de tesis:** confirmar si se reemplaza el objetivo original de valoración DCF por predicción del FCL preliminar con incertidumbre, o si se conservará DCF como objetivo principal con un desarrollo adicional.
- [ ] **Validez del FCL:** revisar y conciliar FCO, CAPEX y FCFF; definir tratamiento de los signos y de los sectores financieros.
- [ ] **Contrastes:** aprobar o reformular H1, H2 y H4 y fijar comparaciones antes de nuevos experimentos.
- [ ] **Periodo y muestra:** declarar universos, exclusiones y tamaños de muestra para cada evaluación, evitando extrapolar la ventana de 666 casos.
- [ ] **Definiciones finales:** completar fórmulas, fuentes, unidades, desfases de publicación y referencias bibliográficas de los indicadores.

## 7. Sustento y trazabilidad

**Fuentes internas revisadas en la rama de origen `mejoras`:**
1. [Informe de alineación de la tesis y piloto FCFF](alineacion_tesis/INFORME.md).
2. [Propuesta de objetivos para revisión con el asesor](alineacion_tesis/PROPUESTA_OBJETIVOS.md).
3. [Notebook de plan de mejora de resultados](plan_mejora_resultados.ipynb).
4. [Resumen técnico Sprint 09](../sprint_09/experimento_final/resumen_tecnico.md).

**Fundamentación conceptual a integrar en la versión formal de tesis:** literatura sobre predicción del flujo de efectivo mediante datos contables (por ejemplo, Dechow, Kothari y Watts, 1998; Barth, Cram y Nelson, 2001), valoración por flujo de caja libre (Damodaran) y evaluación temporal fuera de muestra. **Las referencias definitivas, páginas y DOI deben verificarse contra las fuentes bibliográficas utilizadas en la tesis antes de la entrega formal.**

---

**Uso docente.** Las dos matrices anteriores son una **revisión académica visual** y no un nuevo resultado experimental ni un cambio automático del plan de tesis aprobado. Preparado exclusivamente para revisión del profesor.
