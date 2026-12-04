# Pronóstico de flujo de caja libre para 2026

El 2 de diciembre de 2026 quedaron registrados los pronósticos para **siete emisoras, dos en dólares y cinco en soles**. El registro incluye la referencia E1 del Sprint 09, la combinación 75/25 con cada uno de los dos datasets y la persistencia del FCL de 2025 publicado al corte. Los modelos se ajustaron con objetivos hasta 2021 y conservaron la configuración del Avance 12. [Pronósticos](congelado/pronosticos.csv) · [Configuración](congelado/ajustes.csv) · [Protocolo congelado](congelado/PROTOCOLO.md)

## Insumos al 30 de abril de 2026

- El FCL y el activo total de 2025 tienen respaldo documental en las siete emisoras. También coincidieron los siete pasivos y las siete utilidades netas. Los ingresos de Hidrostal difieren en **1 mil soles** entre el panel y el importe publicado por la BVL. El pronóstico conserva el valor del panel para aplicar el método registrado. [Cotejo de partidas](congelado/cotejo_partidas_2025.csv) · [Publicación de la BVL](https://archivos.bvl.com.pe/pubdif/eeffcom/EF202512-27.htm)
- Se documentaron los flujos rezagados de siete emisoras en 2024, seis en 2023 y cinco en 2022. Las demás partidas históricas que intervienen en las razones y variaciones de E1 conservan cobertura documental parcial. [Evidencia de flujos y rezagos](congelado/evidencia_flujos_y_rezagos.csv) · [Insumos usados](congelado/insumos_usados.csv)
- La inflación, el crecimiento del PBI y la tasa de referencia coinciden a la precisión de las fuentes disponibles al corte. Para el tipo de cambio, la publicación fechada muestra el promedio nominal anual, mientras que E1 usa el promedio simple de los doce valores mensuales de venta interbancaria. La versión exacta de este último indicador al corte queda pendiente. [Cotejo macroeconómico](congelado/cotejo_macro_2025.csv) · [Tipo de cambio publicado por el BCRP](https://www.bcrp.gob.pe/docs/Estadisticas/Cuadros-Estadisticos/2026/cuadros-estadisticos-09-2026.pdf#page=40)

El conjunto de insumos se reconstruyó después del corte del 30 de abril, antes del cierre del año objetivo. El manifiesto comprueba la integridad **local** del pronóstico, del protocolo y de las tablas. [Manifiesto SHA-256](congelado/manifiesto.json)

## Evaluación al publicarse los resultados

Quedó preparada una plantilla con las siete claves fijas. La evaluación admite los primeros estados anuales individuales o separados auditados de 2026 con aviso de publicación hasta el **30 de abril de 2027**. El evaluador muestra la cobertura por moneda durante la recolección. Calcula RMSE y MAE únicamente cuando las siete emisoras tienen FCL observado con fecha, fuente y escala, y pronósticos válidos de todos los métodos. Hoy hay **0 de 7 resultados anuales** ingresados y las métricas están pendientes. [Plantilla de resultados](congelado/plantilla_resultados_2026.csv)

```bash
python mejora_dataset/avance_13_pronostico_2026/congelar.py --check
python mejora_dataset/avance_13_pronostico_2026/congelar.py --evaluar ruta/al/archivo_de_resultados.csv
```
