# Avance 07. Recuperación de versiones históricas publicadas

**Fecha:** 2 de diciembre de 2026

**Seguimiento:** el [Avance 08](../avance_08_muestra_historica/INFORME_MUESTRA.md) amplía el inventario y construye la muestra histórica piloto.

El Avance 06 fijó el corte operativo en el 30 de abril de t+1. Esta ejecución recupera evidencia fechada para dos series macroeconómicas y hace una verificación financiera piloto en tres emisoras. El panel completo sigue pendiente de habilitación histórica. La ejecución se limita al dataset.

## Series macroeconómicas

| Serie | Años publicados al corte | Filas empresa-año con valor | Coincidencias a la precisión publicada | Diferencias a esa precisión |
|---|---:|---:|---:|---:|
| Inflación de Lima, diciembre contra diciembre | 21 de 21 (2005–2025) | 4.221 | 21 | 0 |
| Crecimiento del PBI real | 6 de 21 (2020–2025) | 1.090 | 1 | 5 |

Se transcriben los valores de publicaciones fechadas y se conserva su precisión original. En inflación se usan dos decimales. En crecimiento del PBI se usa un decimal. La coincidencia de inflación a dos decimales acredita la cifra publicada y deja sin acreditar la precisión adicional de la serie calculada. El panel derivado contiene ambos valores por separado y conserva vacíos los años de PBI sin fuente fechada incorporada.

En PBI, por ejemplo, la publicación de febrero de 2024 registra **−0,6 % para 2023** y la serie archivada en el proyecto equivale a **−0,4 %** a un decimal. La publicación de febrero de 2025 registra **3,3 % para 2024** y la serie archivada equivale a **3,5 %**. El derivado usa la cifra de la publicación fechada. [BCRP, actividad económica 2023](https://www.bcrp.gob.pe/docs/Publicaciones/Nota-Semanal/2024/resumen-informativo-2024-02-22.pdf) · [BCRP, actividad económica 2024](https://www.bcrp.gob.pe/docs/Publicaciones/Notas-Estudios/2025/nota-de-estudios-14-2025.pdf)

[Citas y fechas por año](publicaciones_bcrp.csv) · [Comparación con la serie archivada](salidas/versiones_por_anio.csv) · [Panel macroeconómico al corte](salidas/panel_macro_al_corte.csv). Para 2005 se usa el 7 de febrero de 2006 como fecha de difusión del reporte del BCRP, documentada en su memoria anual. [Memoria 2006](https://www.bcrp.gob.pe/docs/Publicaciones/Memoria/Memoria-BCRP-2006.pdf#page=112)

## Verificación financiera piloto

Se contrastaron **129 valores derivados de reportes fechados** de Cerro Verde, Laive y Fossal. **17 de los 19 atributos financieros** tienen al menos un valor del panel acreditado al corte en estas emisoras. El universo del inventario sigue siendo 26 atributos, incluidos los externos. Los dos indicadores de desviación estándar móvil de Cerro Verde difieren del cálculo sobre el panel por menos de 0,000000002 unidades, y el control de igualdad exacta conserva esas observaciones como diferencias numéricas.

Se obtuvieron **siete FCL preliminares** calculados con el FCO y la compra de propiedades y equipos de estados publicados al corte. **Seis coinciden con el panel conciliado** y uno presenta una discrepancia:

- **Cerro Verde 2021–2025.** Cinco FCL coinciden. El dato de 2020 también coincide, pero la versión revisada para esta auditoría es el comparativo que se difundió en febrero de 2022, después del corte de abril de 2021. [Aviso de 2021](https://www.smv.gob.pe/ConsultasP8/documento.aspx?vidDoc=%7B40F41E7F-0000-C31C-84B0-848BB515AA5B%7D) · [Aviso de 2025](https://www.smv.gob.pe/ConsultasP8/temp/CartaCM0006_2_20260223192305.pdf)
- **Laive 2024.** El FCL de **23.261 miles de soles** coincide. [Estado financiero 2024 en BVL](https://documents.bvl.com.pe/hhii/CI0011/20250227191501/LAIVE3231321232244523.PDF)
- **Laive 2023.** El estado auditado difundido el **22 de febrero de 2024** arroja **9.007 miles de soles** (24.763 de FCO menos 15.756 de compra de propiedades y equipos), frente a **12.465** en el panel conciliado con el XML. La diferencia es de **3.458 miles de soles**. Se guarda el valor del estado auditado en la salida histórica y permanece visible la diferencia con el archivo base. [Aviso de difusión](https://documents.bvl.com.pe/hhii/CI0011/20240222184901/CARTACI00119529520240222184441.PDF) · [Estado financiero 2023](https://documents.bvl.com.pe/hhii/CI0011/20240222184901/LAIVE3231321232234522.PDF)
- **Fossal 2024–2025.** Se verificaron valores del balance y del FCO con los estados separados publicados. El CAPEX queda sin acreditar en el piloto porque los estados consultados solo muestran aportes a la subsidiaria en las actividades de inversión. [Estados separados 2024](https://www.smv.gob.pe/ConsultasP8/temp/EEFF%20Fossal%20Separados%20al%2031122024.pdf) · [Estados separados 2025](https://www.smv.gob.pe/ConsultasP8/temp/Fossal%20al%20311225.pdf)

**Expertia 2025.** Se localizó el aviso de la BVL del **19 de marzo de 2026** que enumera el mismo informe auditado identificado en el Avance 06. Esto acredita la difusión de la versión que informa **−613.070 USD** de FCO, compatible con el −613 histórico al expresarlo en miles. El XML archivado contiene 453 en unidades reportadas. El documento acredita el FCO histórico y la fecha de la versión. La diferencia con el XML queda abierta y el caso permanece fuera del conteo de FCL por falta de cotejo equivalente del CAPEX. [Aviso de difusión en BVL](https://documents.bvl.com.pe/hhii/J40989/20260319210801/CARTAJ409899529520260319193507.PDF) · [Estado separado auditado](https://www.smv.gob.pe/ConsultasP8/temp/Informe%20Expertia%20Travel%20SA%202025.pdf)

[Inventario de avisos y estados financieros](publicaciones_smv.csv) · [Auditoría por atributo del piloto](salidas/evidencia_smv_evaluada.csv) · [FCL de los reportes disponibles al corte](salidas/FCL_publicado_al_corte.csv)

## Estado antes de una evaluación histórica

Quedan por recuperar publicaciones financieras del resto de las emisoras, las series fechadas de tipo de cambio y tasa de referencia, y los datos bursátiles archivados al corte. El piloto tiene **cero filas con todos los atributos y el FCL de referencia acreditados**. Se pueden seguir incorporando fuentes con el mismo criterio de identificación de versión, fecha y valor. Durante esta ejecución se conservaron los archivos base.

Para reproducir el contraste a partir de las transcripciones:

```bash
python mejora_dataset/avance_07_versiones_historicas/construir_versiones.py --check
```
