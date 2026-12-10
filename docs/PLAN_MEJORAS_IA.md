# Plan de mejoras metodológicas

Las propuestas parten de hallazgos verificados en el repositorio y se ordenan por lo que desbloquean. Antes de ejecutar cada experimento, se fija su protocolo con la regla de mejora y la población de comparación. Las filas de la tabla enlazan la evidencia o el resultado disponible.

## Prioridad 1: condiciones para que cualquier mejora sea creíble

| # | Mejora | Hallazgo que la motiva | Fuente |
|---|---|---|---|
| P1 | **Confirmación independiente**: congelar el procedimiento final y evaluarlo una sola vez en información no examinada, como el ejercicio 2026 cuando la SMV lo publique | 2017–2021 y 2022–2025 ya se examinaron | `reports/ia07/protocolo.json`; `reports/sprint_09/experimento_final/resumen_tecnico.md` |
| P2 | **Disponibilidad temporal** de estados financieros y series del BCRP | La auditoría inicial dejó 26 atributos sin verificar al corte | Cotejados los insumos de las siete emisoras del pronóstico 2026. La verificación del panel completo sigue pendiente. [Avance 14](../mejora_dataset/avance_14_evidencia_al_corte/INFORME_EVIDENCIA.md) |
| P3 | **Escala monetaria por emisor**: conciliar los casos sospechosos | CD0009 2016 (salto de ×1000), FOSSAL 2017 (ActivoTotal = 1) | `reports/sprint_09/experimento_final/auditoria_unidades.md` |
| P4 | **R² en validación** a partir de `predicciones*.csv`, declarado como cálculo nuevo | Las tablas originales de las etapas 08–09 informan RMSE y MAE | Ejecutado sobre las predicciones publicadas de 2017–2021. [Resultados](ESTADO_MODELOS.md) · [Protocolo](../reports/mejoras_metodologicas/p4_r2_validacion/protocolo.json) |

## Prioridad 2: arquitecturas de modelo con respaldo en los datos

| # | Mejora | Por qué | Estado |
|---|---|---|---|
| M1 | **Corrección de persistencia con pérdida robusta** (`persistencia\|boosting_abs`) como modelo principal; Huber como contraste | Es el único procedimiento consistente frente a la persistencia, con errores de cola pesada | Implementado en X09. Falta P1. |
| M2 | **Predicción probabilística** mediante cuantiles de residuos con calibración temporal | Atiende el objetivo de incertidumbre del plan y de la memoria del 30 de octubre | Evaluada retrospectivamente en 2017–2021, con cobertura, amplitud y puntuación por moneda y año. [Resultados](../reports/mejoras_metodologicas/m2_m4_validacion/INFORME.md) |
| M3 | **Efectos jerárquicos por sector y moneda** mediante contracción parcial | Heterogeneidad entre empresas y concentración del error | Evaluado en 2017–2021. El ajuste por moneda en USD cumplió la regla frente a E1; añadir sector elevó el MAE. [Resultados](../reports/mejoras_metodologicas/m3_sector_moneda/INFORME.md) |
| M4 | **Ensamble apilado** sobre persistencia, Ridge y boosting con pesos no negativos ajustados con predicciones de años previos | Los modelos ganan en monedas y años distintos | Evaluado retrospectivamente. El ensamble anclado redujo el RMSE frente a persistencia en PEN con la consistencia prevista. Frente a E1 queda por confirmar una mejora consistente. [Resultados](../reports/mejoras_metodologicas/m2_m4_validacion/INFORME.md) |
| M5 | Modelo fundacional tabular | Pocos datos por moneda (353 filas de entrenamiento en dólares) | Ejecutado con TabICLv2 en 2017–2021. La mezcla bajó el RMSE anual medio en USD y mejoró dos de cinco años frente a E1. Ningún procedimiento cumplió la regla. [Resultados](../reports/mejoras_metodologicas/m5_modelo_tabular/INFORME.md) |
| M6 | **Separación de mineras y precios de materias primas** (Pink Sheet del Banco Mundial), con boosting E1 y Ridge | El 93 % del error cuadrático en dólares proviene de mineras; recomendación del asesor | Evaluado con protocolo preregistrado en 2017–2021. Ninguna variante utilizable superó a E1; con el precio real del año pronosticado (oráculo) el RMSE en dólares baja menos del 2 %. [Resultados](../reports/mejoras_metodologicas/m6_mineras_exogenas/INFORME.md) |
| M7 | LSTM/GRU | ≤ 21 puntos anuales por empresa, con huecos; el plan de tesis propone LSTM | Evaluado con protocolo preregistrado en 2017–2021. Ambas redes quedaron por encima del error de E1 (RMSE en dólares +3,7 % a +5,0 %) y, en dólares, de la persistencia. Confirma el argumento de `viabilidad_pendientes.md` §1. [Resultados](../reports/mejoras_metodologicas/m7_lstm_gru/INFORME.md) |
| M8 | **Simulación Monte Carlo** de la distribución del FCL (bootstrap de residuos escalados) | El plan de tesis propone Monte Carlo para la incertidumbre | Evaluado con protocolo preregistrado. Con centro E1, el CRPS mejora frente a la persistencia en ambas monedas (4 de 5 años), con coberturas próximas a las nominales; P(FCL < 0) supera a la frecuencia histórica en soles. [Resultados](../reports/mejoras_metodologicas/m8_montecarlo/INFORME.md) |

## Prioridad 3: alineación con el plan de tesis

- El plan (`notebooks/Trabajo_de_investigacion_final.pdf`) busca el valor intrínseco con DCF, LSTM y Monte Carlo. Un DCF de firma necesita FCFF, y el panel no tiene EBIT, depreciación, impuestos ni capital de trabajo (`viabilidad_pendientes.md` §2). Hay que decidir con el asesor si el objetivo pasa a ser la predicción del FCL con incertidumbre (M2) o si se amplía la extracción de la SMV.
- Se reconstruyeron dos aproximaciones documentales de FCFF para dos emisoras en 2021 y se probó una regla de revisión basada en los intervalos de FCL. La propuesta de objetivos orientados al accionista queda documentada para revisión con el asesor. [Piloto de alineación](../reports/mejoras_metodologicas/alineacion_tesis/INFORME.md) · [Objetivos propuestos](../reports/mejoras_metodologicas/alineacion_tesis/PROPUESTA_OBJETIVOS.md)

## Cómo debe trabajar un agente con este plan

1. Usar `reports/sprint_09/experimento_final/protocolo.json` como plantilla del protocolo.
2. No tocar `data/processed/` ni la prueba 2022–2025.
3. Comparar siempre con la persistencia y con `persistencia|boosting_abs:E1`, usando las mismas filas (119 en dólares y 547 en soles en la población no financiera).

## Seguimiento de la Línea B del plan original

B1, B2, B3 y B4 quedaron ejecutados y evaluados en las 666 observaciones históricas del Sprint 09. B3 redujo el RMSE y el MAE de Ridge en ambas monedas. Se conserva boosting absoluto con E1 como modelo principal. [Informe de cierre](../reports/mejoras_metodologicas/linea_b_feature_engineering/INFORME.md) · [Notebook con código y resultados](../reports/mejoras_metodologicas/linea_b_feature_engineering/linea_b_codigo_y_resultados.ipynb)

## Seguimiento de la Línea C del plan original

C1, C2 y C3 quedaron ejecutados en las mismas 666 observaciones de 2017–2021. Se evaluaron 6.000 intentos de boosting con TPE y búsqueda aleatoria, tres criterios de selección interna y 720 intentos de ElasticNet y Huber. En soles, la selección por MAE mejoró el RMSE de TPE frente a seleccionar por RMSE. Se conserva boosting absoluto con E1 como modelo principal en ambas monedas. [Informe de cierre](../reports/mejoras_metodologicas/linea_c_hiperparametros/INFORME.md) · [Notebook con código y resultados](../reports/mejoras_metodologicas/linea_c_hiperparametros/linea_c_codigo_y_resultados.ipynb)

## Seguimiento de la Línea D del plan original

Se evaluaron LightGBM, XGBoost y ensambles con regresión robusta sobre 666 observaciones históricas de 2017–2021. Las alternativas D1–D3 quedaron por debajo del criterio de sustitución frente a E1 y persistencia. Como candidato por moneda, se verificó y aplicó la calibración M3 en dólares, con una reducción del RMSE anual medio del 1,004 % y del MAE del 0,20 % frente a E1. Se conserva E1 para soles. El candidato queda pendiente de confirmación independiente. [Informe y notebook](../reports/mejoras_metodologicas/linea_d_algoritmos/INFORME.md) · [Predicciones del candidato](../reports/mejoras_metodologicas/linea_d_algoritmos/candidato_por_moneda.csv)

## Último sprint

Se ejecutaron la ablación de E1 por grupos de variables y la curva de tamaño del entrenamiento, con protocolo previo. Ningún grupo resultó prescindible y el beneficio marginal de más emisoras no alcanzó el 1 %. Se mantiene E1. [Experimentos](../reports/ultimo_sprint/EXPERIMENTOS_ULTIMO_SPRINT.md) · [Plan de despliegue mínimo](../reports/ultimo_sprint/PLAN_DESPLIEGUE.md)
