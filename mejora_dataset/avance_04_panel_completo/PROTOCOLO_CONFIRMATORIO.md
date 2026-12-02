# Protocolo preregistrado — Avance 04: verificación confirmatoria en el panel completo 2005–2025

**Estado:** versionado **antes** de consultar los 16 ejercicios restantes.
**Fecha:** 2 de diciembre de 2026 · **Rama:** `feature/mejora-dataset-smv-avance-01`.
**Antecedentes:** [piloto de flujos](../avance_02_piloto_flujo/INFORME_PILOTO.md) y [verificación de escala](../avance_03_escala/INFORME_ESCALA.md), ambos sobre 2009, 2010, 2015, 2016 y 2017.

## 1. Diseño: años generadores y años de prueba

- **Años generadores (5):** 2009, 2010, 2015, 2016 y 2017. Las hipótesis siguientes se formularon después de observarlos.
- **Años de prueba (16):** 2005–2008, 2011–2014 y 2018–2025, con 3.148 filas del panel. Ninguna respuesta oficial de estos años se ha consultado hasta la fecha de este protocolo.
- **Prueba confirmatoria.** Las hipótesis se evalúan **solo con los años de prueba**. Los 21 años se informan juntos únicamente como descripción.
- **Mismo código, mismas reglas.** Se reutilizan sin cambios las funciones de [conciliar_flujo_piloto.py](../avance_02_piloto_flujo/conciliar_flujo_piloto.py) (C1–C5) y de [verificar_escala.py](../avance_03_escala/verificar_escala.py) (E1–E4). Solo se amplían la lista de ejercicios y los pares t→t+1.

Muestra: `muestra_panel_completo.csv` (4.221 filas, SHA-256 en `muestra_panel_completo.sha256`), construida igual que la del Avance 02.

## 2. Consultas

`obtener_FlujoEfectivo` y `obtener_BalanceGeneral`, con `Periodo=A` y `Tipo=I`, para los 16 años de prueba: **32 consultas**. Se mantiene el resguardo del Avance 02: gzip sin pérdida, SHA-256 de los bytes originales y ningún archivo se sobrescribe. Los reportes de los años generadores se reutilizan sin descargarse de nuevo.

## 3. Hipótesis confirmatorias (años de prueba)

| Id | Hipótesis | Se refuta si |
|---|---|---|
| H1 | Todo FCO y CAPEX con valor en el panel es igual a `Monto1` del reporte de t con el código del panel (C1) | Alguna partida con valor queda en estado distinto de `IDENTICO_*` |
| H2 | `revision_interanual = True` ⇔ el FCO o el CAPEX de t se reexpresa en el reporte de t+1 (C3); se evalúa para t ≤ 2024 | Alguna fila evaluable contradice la equivalencia |
| H3 | Todo CAPEX = 0 del panel corresponde a una cuenta presente en la fuente con `Monto1 = 0` (C4) | Algún CAPEX = 0 aparece con la cuenta ausente o con otro valor |
| H4 | Todo FCO vacío del panel de una empresa de formato D corresponde a un reporte que contiene `3D08ST` y no `3D01ST` | Algún FCO vacío de formato D no cumple esa condición |
| H5 | Todo CAPEX vacío del panel corresponde a la ausencia, en la fuente, de la cuenta CAPEX de la familia del FCO | Algún CAPEX vacío tiene esa cuenta presente |
| H6 | En formato D, el efectivo del flujo es igual al del balance (E2) y el activo total del balance es igual a `ActivoTotal` (E3) | Alguna fila evaluable da `NO_CUMPLE` |

No se fijan proporciones mínimas: se informa el número exacto de casos que contradicen cada hipótesis. Una refutación se informa como tal, sin reformular la hipótesis.

**Sin hipótesis previa (descriptivo):** E4. Se enumeran todas las reexpresiones de escala ×1.000 del activo total en los 21 años, sin predecir su número.

## 4. Reglas de conducta

Las mismas de los avances 02 y 03:
- No se modifican `data/`, `reports/`, `notebooks/`, `src/`, `scripts/` ni `tests/`.
- No se corrigen importes ni se entrenan modelos.
- Lo no preregistrado se presenta aparte, como exploratorio.
- Las decisiones sobre CD0009 y sobre el uso de fuentes fuera del portal de datos abiertos quedan reservadas al investigador.
