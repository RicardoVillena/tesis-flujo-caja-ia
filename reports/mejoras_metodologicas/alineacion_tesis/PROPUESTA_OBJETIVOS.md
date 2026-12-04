# Propuesta de objetivos para revisión con el asesor

## Problema y decisión del usuario

Un accionista o analista necesita identificar qué empresas requieren una revisión más detallada de su generación futura de caja. Para esa decisión, se propone estimar el FCL preliminar del año siguiente y mostrar un intervalo que permita distinguir si el signo esperado del flujo es claro o si exige revisión.

## Objetivo general propuesto

Desarrollar y evaluar un procedimiento que pronostique el flujo de caja libre preliminar del año siguiente de emisoras no financieras y cuantifique su incertidumbre, para apoyar al accionista en la priorización de casos que requieren revisión de caja.

## Objetivos específicos e indicadores

| Objetivo específico | Indicador y comparación |
|---|---|
| Evaluar la precisión del pronóstico de FCL anual por moneda | RMSE, MAE y R² sobre las mismas filas, con persistencia y E1 como referencias |
| Medir la calidad de los intervalos del pronóstico | Cobertura y amplitud por moneda y año, con puntuación de intervalo frente a la calibración simple |
| Medir el desempeño de la regla que prioriza casos para revisión | Proporción de FCL negativos observados incluidos en la lista y proporción de casos que deben revisarse |
| Identificar los grupos de variables que aportan información al pronóstico | Variación de error al retirar bloques de variables y estabilidad del resultado por moneda y año |

La evidencia disponible se limita a la predicción del FCL preliminar y a la revisión retrospectiva de sus alertas. La utilidad para una decisión real de inversión requiere una evaluación adicional. La alternativa de conservar el objetivo oficial de valoración necesita validar un FCFF para más emisoras y completar los insumos del DCF. [Piloto y límites](INFORME.md) · [Conclusiones del Sprint 09 sobre atributos](../../sprint_09/experimento_final/resumen_tecnico.md)
