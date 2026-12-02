# Protocolo preregistrado — Piloto de `obtener_FlujoEfectivo` (Avance 02)

**Estado:** registrado y versionado **antes** de cualquier consulta a `obtener_FlujoEfectivo`. El commit que contiene este archivo y `muestra_congelada.csv` precede al commit de descarga; el orden puede comprobarse con `git log`.
**Fecha:** 2 de diciembre de 2026 · **Rama:** `feature/mejora-dataset-smv-avance-01` · **Antecedente:** [dictamen de Codex](../avance_01/AUDITORIA_CODEX_AVANCE_01.md), sección «Próxima etapa propuesta».

## 1. Pregunta del piloto

¿Reproduce la respuesta actual del servicio oficial `obtener_FlujoEfectivo` los valores de FCO y CAPEX del panel `data/processed/panel_fcl_preliminar.csv`, y con qué versión de la cifra (la del reporte del propio ejercicio o la comparativa publicada un año después)?

El piloto debe informar si conviene reconstruir el linaje completo de FCO y CAPEX. **No** corrige el panel ni reentrena modelos.

## 2. Hecho que condiciona el diseño

El WSDL público del servicio, consultado el 2 de diciembre de 2026 (`https://mvnet.smv.gob.pe/ws_od_eeff/WebServiceInfoFinanciera.asmx?WSDL`), declara para `obtener_FlujoEfectivo` solo tres parámetros: `Ejercicio`, `Periodo` y `Tipo`. **No admite filtrar por empresa.**

La unidad mínima de consulta es, por tanto, un ejercicio completo. La muestra por RPJ propuesta por Codex no puede restringir la descarga. Se sustituye por una **muestra de ejercicios**, dentro de la cual se analizan todas las filas del panel. Las filas con observaciones del Avance 01 se informan como subgrupos.

## 3. Muestra congelada

| Ejercicio consultado | Justificación (casos del Avance 01, fijados antes de consultar) |
|---|---|
| 2009 | Período con CAPEX faltante (30 filas); comparativo disponible en el reporte de 2010 |
| 2010 | Cambio de formato `3D→3A` en 4 AFP; 34 CAPEX faltantes; 101 revisiones marcadas |
| 2015 | Período sin CAPEX faltante; 3 saltos de escala; comparativo disponible en el reporte de 2016 |
| 2016 | CD0009 (salto ×1.111 con reversión); Edyficar `3F→3D`; FOSSAL (activo = 1); comparativo en el reporte de 2017 |
| 2017 | Reversión de CD0009; año objetivo de la evaluación externa 2017–2021 |

Parámetros fijos: `Periodo=A`, `Tipo=I` (anual individual, igual que el panel y que `src/ingestion/ingest_smv.py`). Son **5 consultas de 21 posibles**, con una pausa mínima de un segundo entre consultas. No se consultan otros ejercicios ni otras operaciones.

El archivo `muestra_congelada.csv` enumera las filas del panel de esos ejercicios (clave, moneda, códigos, importes de FCO y CAPEX, bandera de revisión y observaciones del Avance 01) y lleva su SHA-256 en `muestra_congelada.sha256`.

## 4. Comparaciones preregistradas

Para cada fila de la muestra y cada partida (FCO y CAPEX), con su código del panel (`codigo_FCO`, `codigo_CAPEX`):

| Id | Comparación | Disponible para |
|---|---|---|
| C1 | Importe del panel frente al importe del **ejercicio corriente** en el reporte de t | 2009, 2010, 2015, 2016, 2017 |
| C2 | Importe del panel frente al importe **comparativo** de t en el reporte de t+1 | 2009, 2015, 2016 |
| C3 | Importe corriente del reporte de t frente al comparativo de t en el reporte de t+1 (¿hubo reexpresión?) | 2009, 2015, 2016 |
| C4 | Para CAPEX = 0 o vacío en el panel: ¿la cuenta existe en la fuente con valor 0, existe con otro valor o no existe? | todos |
| C5 | ¿El código contable del panel existe en la fuente para esa empresa y ejercicio? | todos |

**Tolerancia:** igualdad exacta en las unidades reportadas, después de interpretar el número. Toda diferencia distinta de cero se informa con su magnitud; no se fija un umbral de aceptación.

**Hipótesis de trazabilidad (H-REV), declarada antes de consultar.** La bandera `revision_interanual` del panel sería `True` cuando C3 detecta diferencia. Se informará la tabla de contingencia bandera × C3 para 2009, 2015 y 2016, cualquiera que sea el resultado.

## 5. Estados de resultado por partida

`IDENTICO_CORRIENTE` · `IDENTICO_COMPARATIVO` (coincide solo con la cifra publicada en t+1) · `IDENTICO_AMBOS` · `DIFIERE` · `CODIGO_AUSENTE_EN_FUENTE` · `EMPRESA_AUSENTE_EN_FUENTE` · `PANEL_VACIO` · `NO_CONSULTADO`.

Ningún estado se interpreta como error confirmado del panel. Una diferencia puede deberse a una revisión posterior de la fuente: la consulta de 2026 no garantiza los bytes históricos (`reports/procedimiento_smv.md` L81-82).

## 6. Reglas de conducta

1. Las respuestas se guardan byte a byte en `fuente/`, con `descargas.jsonl` (fecha UTC, parámetros, estado HTTP, SHA-256 y tamaño). Nunca se sobrescribe un archivo existente.
2. No se modifica `data/`, `reports/`, `notebooks/`, `src/`, `scripts/` ni `tests/`.
3. No se corrige ningún importe y no se entrena ningún modelo.
4. Se informan todos los resultados preregistrados, incluidos los desfavorables.
5. La decisión de ampliar a los 21 ejercicios corresponde al investigador. El piloto solo aporta la evidencia.

## 7. Licencia

Las respuestas del servicio pertenecen al dataset «Estado de Flujo de Efectivo» de la SMV, publicado bajo ODbL 1.0 ([ficha](https://mvnet.smv.gob.pe/SMV.OpenData.Web/Views/Datasets/FluEfe.aspx); ver [data/README.md](../../data/README.md)).
