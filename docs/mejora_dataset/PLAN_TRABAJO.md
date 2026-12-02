# Arquitectura propuesta de mejora del dataset SMV (2005-2025)

**Estado:** propuesta de planificación para revisión crítica por Claude y aprobación humana. **Versión:** 0.1 — 2 de diciembre de 2026. **No ejecutada.**

## 1. Propósito y límites

Mejorar la **calidad, trazabilidad, reproducibilidad y disponibilidad temporal** del dataset financiero que sustenta la predicción del **FCL preliminar del año siguiente (t+1)**. El trabajo empieza por las fuentes SMV y por el linaje de FCO y CAPEX; después examina unidades, signos, revisiones, faltantes y fechas de publicación. La mejora de datos precede a nuevos algoritmos.

No se pretende, en esta fase, sustituir el objetivo de la tesis, convertir el FCL preliminar en FCFF validado, realizar una valoración DCF, ampliar el estudio a un panel trimestral, incorporar precios de metales, entrenar redes neuronales, crear aplicaciones de software ni alterar resultados históricos. Esas líneas pueden estudiarse por separado si se justifica una ampliación de alcance y el investigador la aprueba.

**Principio rector:** una mejora de integridad documental o reproducibilidad no implica, por sí sola, una mejora predictiva.

## 2. Bases documentales que deben contrastarse

- Plan original de mejora, rama **plan-de-mejoras**: [reports/plan_mejoras_resultados.md](https://github.com/RicardoVillena/tesis-flujo-caja-ia/blob/plan-de-mejoras/reports/plan_mejoras_resultados.md). Su primera intervención es reconstruir una versión SMV con unidades, signos y fechas de publicación acreditados.
- [Plan metodológico consolidado](../PLAN_MEJORAS_IA.md), especialmente P1-P3.
- [Procedimiento y brechas de reproducción SMV](../../reports/procedimiento_smv.md).
- [Inventario de trazabilidad SMV](../../reports/trazabilidad_smv.json).
- [Auditoría de 26 atributos](../../reports/sprint_08/resumen_auditoria.md) y [auditoría temporal](../../reports/sprint_08/auditoria_temporal.csv).
- [Auditoría de unidades](../../reports/sprint_09/experimento_final/auditoria_unidades.md).
- [Estado de modelos](../ESTADO_MODELOS.md) y [experimentos](../EXPERIMENTOS_Y_RESULTADOS.md).

Los documentos son evidencia de partida, no sustituyen la comprobación de los archivos y del código por Claude durante una futura auditoría autorizada.

## 3. Línea base conocida

- Panel canónico: **4.221 observaciones empresa-año, 336 empresas, 68 columnas, 2005-2025**; 3.560 observaciones elegibles, 2.869 para entrenamiento y 691 en la prueba histórica.
- Fuente InfoFinanciera: **22 XML** conservados, una copia de 2025 idéntica por SHA-256; **5.997 registros** sin duplicar el archivo. Los 4.221 registros del panel concuerdan con los campos compartidos de los XML; no está documentado por completo por qué se seleccionaron esas 4.221 filas y no las 5.997.
- Los XML InfoFinanciera no contienen FCO ni CAPEX; falta acreditar la extracción histórica desde FlujoEfectivo, las reglas de consolidación y el origen de la etiqueta FCL preliminar.
- Auditoría temporal: **0 de 26 atributos con disponibilidad verificada**, 14 no verificados y 12 con posible fuga temporal; esto **no prueba** que haya fugas.
- Auditoría de unidades: **17 filas con ratios extremos** bajo las reglas examinadas; **0 errores contables o de escala confirmados documentalmente**. No excluir casos solo por ser extremos.
- Resultados de referencia exploratorios, no confirmatorios: corrección de persistencia con boosting de pérdida absoluta E1: RMSE anual medio 188.714,03 frente a 192.066,28 en dólares, y 233.620,76 frente a 236.116,91 en soles, con años externos 2017-2021. La prueba histórica 2022-2025 ya fue examinada.

## 4. Arquitectura de trabajo, dependencias y puertas de decisión

| Fase | Objetivo | Actividades delimitadas | Entregable previsto | Puerta de aprobación |
|---|---|---|---|---|
| **F0. Planificación** | Fijar arquitectura e indicadores antes de trabajar sobre datos | Revisar alcance, fuentes, riesgos, fórmulas y metas; contrastar con plan previo | Este documento, INDICADORES_MEJORA.md y MATRIZ_SEGUIMIENTO.csv | **G0:** Claude emite una revisión crítica fundamentada; el investigador decide |
| **F1. Auditoría de linaje y fuentes** | Determinar qué puede reconstruirse y dónde se interrumpe el linaje | Inventariar fuentes, comparar claves y campos, rastrear selección 5.997→4.221; verificar código y procedencia de FCO/CAPEX | Informe de diagnóstico, inventario y matriz de brechas | **G1:** cada hallazgo importante presenta evidencia o estado pendiente |
| **F2. Reconstrucción de FCO/CAPEX** | Hacer reproducible el origen del flujo y de las transformaciones | Identificar fuente oficial, parámetros, códigos contables, revisiones y reglas; reconstruir **solo en área derivada** una vez autorizada | Scripts versionados, datos derivados, pruebas de conciliación | **G2:** conciliación por empresa-ejercicio-moneda y diferencias explicadas |
| **F3. Validación financiera y temporal** | Acreditar unidades, signos, disponibilidad histórica y excepciones | Contrastar documentación original; reglas de signo, escala, vintages, fechas de publicación, casos extremos y faltantes | Matrices de evidencia y decisiones sobre incidencias | **G3:** decisiones trazables, sin corrección basada solo en outliers |
| **F4. Versión derivada validada** | Crear una versión reproducible sin sustituir la fuente histórica | Versionar reglas de transformación, hashes y controles; generar un panel nuevo separado del canónico | Dataset derivado, diccionario y registro de diferencias | **G4:** invariantes y conciliaciones aprobadas, originales intactos |
| **F5. Evaluación de efectos** | Medir calidad/reproducibilidad y, de manera separada, el posible efecto predictivo | Comparación de indicadores y eventual experimento con protocolo congelado y filas, población, monedas y fechas comparables | Informe de calidad y evaluación experimental **solo si se autoriza** | **G5:** no declarar mejora de RMSE ni confirmación independiente sin evidencia |

**Secuencia:** F0 → G0 → F1 → G1 → F2/F3 (según dependencias documentadas) → G2/G3 → F4 → G4 → F5 → G5. Ninguna puerta de decisión se supera automáticamente por crear archivos o por pasar pruebas de código.

## 5. Controles transversales

1. **Inmutabilidad:** no sobrescribir data/raw, data/processed ni los reportes y protocolos experimentales previos. Las reconstrucciones futuras serán derivadas, con nombres y hashes nuevos.
2. **Linaje por clave:** RPJ (texto), ejercicio, moneda, frecuencia, tipo de estado y versión de publicación cuando exista.
3. **Distinción de estados:** verificado con evidencia / inferido / sospechoso / no disponible; una anomalía numérica no equivale a un error.
4. **Sin fuga temporal:** declarar fecha operativa de pronóstico antes de verificar los atributos y las versiones de información financiera y macroeconómica.
5. **Comparabilidad:** no mezclar métricas de distintas poblaciones, monedas, ventanas, horizontes, unidades o protocolos.
6. **Gobernanza:** cambios de alcance solo mediante propuesta documentada, evidencia, análisis de riesgos y aprobación humana.
7. **Integridad científica:** 2017-2021 y 2022-2025 ya fueron examinados; ninguna reutilización puede presentarse como confirmación independiente.

## 6. Indicadores y criterios

Los indicadores K01-K12, sus líneas base, reglas de cálculo y metas propuestas están en [INDICADORES_MEJORA.md](INDICADORES_MEJORA.md). Su aplicación por fase se registra en [MATRIZ_SEGUIMIENTO.csv](MATRIZ_SEGUIMIENTO.csv).

La meta **100 %** se propone solo donde se exige cobertura de un universo definido de registros/decisiones; **no significa** que deban resolverse artificialmente todos los valores inciertos. «Pendiente de medición» y «no acreditado» son resultados legítimos.

## 7. Encargo de revisión a Claude: no implementar

Claude debe examinar esta arquitectura **contra el plan de la rama plan-de-mejoras, las auditorías existentes, el objetivo experimental real y los datos disponibles**. No debe aceptar el documento por inercia ni reescribirlo a conveniencia.

Se solicita un dictamen estructurado que incluya:

- **Alineación:** qué actividades y entregables están sustentados por el plan original y cuáles son inferencias de planificación.
- **Desviaciones:** por cada fase, dependencia, actividad o indicador que exceda o contradiga el alcance, citar el texto preciso, la fuente y la razón de la objeción.
- **Justificación:** si propone ampliar, eliminar o reordenar etapas, explicar problema que resuelve, evidencia verificable, impacto metodológico, costo/riesgo y alternativa mínima.
- **Indicadores:** revisar fórmulas, denominadores, líneas base, metas y riesgo de incentivos indebidos; no inventar cifras.
- **Resultado:** clasificar cada parte como «mantener», «ajustar con fundamento», «retirar» o «escalar a decisión académica».
- **Dictamen:** «alineada», «alineada con observaciones» o «requiere replanteamiento», diferenciando hallazgos críticos y menores.

**En esta revisión no ejecutar auditoría completa, descargas, reconstrucción de datos, correcciones, experimentos ni entrenamientos. No modificar la arquitectura original sin decisión humana.** Puede guardar un dictamen separado en la misma rama solo si se le solicita explícitamente.

## 8. Estado y siguiente decisión

La arquitectura está **propuesta, no aprobada ni implementada**. El siguiente paso es la **revisión crítica de Claude (G0)** y después la decisión del investigador sobre el alcance. El detalle operativo de F1-F5 se perfecciona únicamente si la revisión demuestra que es necesario.
