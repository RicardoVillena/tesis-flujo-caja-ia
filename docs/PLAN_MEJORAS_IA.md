# Plan de mejoras metodológicas

Son propuestas, no resultados. Cada una parte de un hallazgo verificado en el repositorio, y ninguna se ha ejecutado. Antes de ejecutar cualquiera hay que congelar su protocolo, con la misma regla de mejora y las mismas filas. Se ordenan por lo que desbloquean.

## Prioridad 1: condiciones para que cualquier mejora sea creíble

| # | Mejora | Hallazgo que la motiva | Fuente |
|---|---|---|---|
| P1 | **Confirmación independiente**: congelar el procedimiento final y evaluarlo una sola vez en información no examinada, como el ejercicio 2026 cuando la SMV lo publique | 2017–2021 y 2022–2025 ya se examinaron | `reports/ia07/protocolo.json`; `reports/sprint_09/experimento_final/resumen_tecnico.md` |
| P2 | **Disponibilidad temporal**: fechas de publicación de los estados (SMV) y vintages del BCRP | 0 atributos verificados y 12 con posible fuga | `reports/sprint_08/auditoria_temporal.csv` |
| P3 | **Escala monetaria por emisor**: conciliar los casos sospechosos | CD0009 2016 (salto de ×1000), FOSSAL 2017 (ActivoTotal = 1) | `reports/sprint_09/experimento_final/auditoria_unidades.md` |
| P4 | **R² en validación**: añadirlo a las tablas desde `predicciones*.csv`, declarado como cálculo nuevo | Las etapas 08–09 solo informan RMSE y MAE | `docs/ESTADO_MODELOS.md` |

## Prioridad 2: arquitecturas de modelo con respaldo en los datos

| # | Mejora | Por qué | Estado |
|---|---|---|---|
| M1 | **Corrección de persistencia con pérdida robusta** (`persistencia\|boosting_abs`) como modelo principal; Huber como contraste | Es el único procedimiento consistente frente a la persistencia, con errores de cola pesada | Implementado en X09. Falta P1. |
| M2 | **Predicción probabilística**: cuantiles y conformal temporal (cobertura y amplitud por año) | Atiende el objetivo de incertidumbre del plan y de la memoria del 30 de octubre | Propuesto. La viabilidad se evalúa en `viabilidad_pendientes.md`. |
| M3 | **Efectos jerárquicos por sector y moneda** (efectos aleatorios o pooling parcial) | Heterogeneidad entre empresas; 3 empresas concentran entre el 71 % y el 100 % del error | Propuesto |
| M4 | **Ensamble apilado** (Super Learner con pesos no negativos) sobre persistencia, Ridge y boosting, con pesos aprendidos en los pliegues internos | Los modelos ganan en monedas y años distintos | Propuesto |
| M5 | TabPFN u otro modelo fundacional tabular | Pocos datos por moneda (353 filas en dólares) | Exploratorio; aplicar solo después de M1–M4 |
| — | LSTM/GRU | ≤ 21 puntos anuales por empresa, con huecos | **No recomendado** (`viabilidad_pendientes.md` §1) |

## Prioridad 3: alineación con el plan de tesis

- El plan (`notebooks/Trabajo_de_investigacion_final.pdf`) busca el valor intrínseco con DCF, LSTM y Monte Carlo. Un DCF de firma necesita FCFF, y el panel no tiene EBIT, depreciación, impuestos ni capital de trabajo (`viabilidad_pendientes.md` §2). Hay que decidir con el asesor si el objetivo pasa a ser la predicción del FCL con incertidumbre (M2) o si se amplía la extracción de la SMV.
- La propuesta de objetivos orientados al accionista sigue pendiente (`reports/memoria_investigacion.md`, 30 de octubre de 2026).

## Cómo debe trabajar un agente con este plan

1. Usar `reports/sprint_09/experimento_final/protocolo.json` como plantilla del protocolo.
2. No tocar `data/processed/` ni la prueba 2022–2025.
3. Comparar siempre con la persistencia y con `persistencia|boosting_abs:E1`, usando las mismas filas (119 en dólares y 547 en soles en la población no financiera).
