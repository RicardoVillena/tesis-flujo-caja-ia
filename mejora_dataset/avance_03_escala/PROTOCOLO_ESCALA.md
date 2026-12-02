# Protocolo preregistrado — Avance 03: escala relativa flujo–balance y reexpresiones de escala

**Estado:** versionado **antes** de consultar `obtener_BalanceGeneral` y antes de calcular cualquiera de las comparaciones E1–E4.
**Fecha:** 2 de diciembre de 2026 · **Rama:** `feature/mejora-dataset-smv-avance-01`.
**Antecedentes:**
- [Dictamen de Codex](../avance_01/AUDITORIA_CODEX_AVANCE_01.md): pide registrar la unidad, la fecha de presentación y la versión.
- [Informe del piloto](../avance_02_piloto_flujo/INFORME_PILOTO.md): §7, pendientes de unidad y fecha.
- [Auditoría de unidades](../../reports/sprint_09/experimento_final/auditoria_unidades.md), L9: *"La compatibilidad de escala entre el activo y el flujo de una misma fila no está acreditada"*.

## 1. Lo que la fuente oficial permite y no permite

El diccionario de datos oficial de la ficha `FluEfe.aspx`, consultado el 2 de diciembre de 2026 (registrado en `diccionario_oficial_smv.csv`), declara 15 campos de salida. **No incluye campo de unidad o escala ni fecha de presentación.** La operación `obtener_EFData`, única con otra firma en el WSDL, devolvió `total=0` a una consulta mínima.

En consecuencia:
- La **unidad absoluta** (soles o miles de soles) y la **fecha de presentación** no pueden obtenerse del portal de datos abiertos. Quedan pendientes y su búsqueda en otra fuente requiere decisión del investigador.
- Este avance aborda lo verificable: la **escala relativa** entre los estados de una misma presentación y los **cambios de escala reexpresados por el propio emisor**.

## 2. Consulta acotada

`obtener_BalanceGeneral`, `Periodo=A`, `Tipo=I`, ejercicios **2009, 2010, 2015, 2016 y 2017**. Son los mismos del piloto, para reutilizar sus reportes de flujo. Son 5 consultas, guardadas como en el Avance 02: gzip sin pérdida y SHA-256 de los bytes originales. Muestra: `../avance_02_piloto_flujo/muestra_congelada.csv` (SHA-256 `5ef64da2…1363`), con 1.073 filas.

## 3. Selección de cuentas (reglas fijadas antes de ver importes)

Solo para el **formato D** (empresas en general, 2.º carácter del código según el diccionario oficial). Los formatos F, E y A se informan como no evaluados.

| Concepto | Estado | Regla |
|---|---|---|
| Efectivo al final | Flujo | Cuenta `3D04ST` (descripción oficial: *Efectivo y Equivalente al Efectivo al Finalizar el Ejercicio*) |
| Efectivo al inicio / variación neta | Flujo | `3D0402` / `3D0405` |
| Efectivo | Balance | Cuenta de prefijo `1D` cuya descripción normalizada (minúsculas, sin tildes ni espacios dobles) es `efectivo y equivalentes al efectivo` o `efectivo y equivalentes de efectivo` |
| Activo total | Balance | Cuenta de prefijo `1D` cuya descripción normalizada empieza por `total de activos` o es `total activo` |

Si una regla no identifica exactamente una cuenta para una RPJ y un ejercicio, el estado es `CUENTA_NO_IDENTIFICABLE`. No se elige manualmente.

## 4. Comparaciones preregistradas

Igualdad exacta en aritmética decimal, sobre `Monto1` (importe del período actual) salvo indicación.

| Id | Comparación | Qué acredita |
|---|---|---|
| E1 | `3D04ST = 3D0402 + 3D0405` en el flujo | Coherencia aritmética interna del estado de flujos |
| E2 | Efectivo final del flujo (`3D04ST`) = efectivo del balance | Flujo y balance de la misma presentación en la **misma escala** |
| E3 | Activo total del balance = `ActivoTotal` del panel | Que `ActivoTotal` del panel proviene de ese balance |
| E4 | Activo total: `Monto1` del balance de t frente a `Monto2` del balance de t+1 (pares 2009→2010, 2015→2016, 2016→2017) | Clasificación del cociente: `IGUAL` (= 1); `REEXPRESION_ESCALA_1000` (entre 10^2,5 y 10^3,5, o su inverso); `OTRA_DIFERENCIA`; `NO_EVALUABLE` |

**Regla de interpretación, fijada de antemano.** Si E2 y E3 se cumplen en una fila, el cociente FCO/ActivoTotal de esa fila se considera **escalarmente consistente** (misma unidad de presentación), aunque la unidad absoluta siga sin conocerse. `REEXPRESION_ESCALA_1000` en E4 constituye **evidencia documental del propio emisor** de un cambio de escala entre presentaciones. Aun así, en este avance no se corrige ningún importe.

**Subgrupos que se informan siempre:** CD0009 2016, FOSSAL 2016 y las filas de esos ejercicios marcadas en el Avance 01 como `salto_escala_100x` o `fco_mayor_que_activo`.

## 5. Reglas de conducta

Las mismas del [protocolo del piloto](../avance_02_piloto_flujo/PROTOCOLO_PILOTO.md) §6:
- No se sobrescribe ninguna respuesta descargada.
- No se modifican `data/`, `reports/`, `notebooks/`, `src/`, `scripts/` ni `tests/`.
- No se corrigen importes ni se entrenan modelos.
- Se informan todos los resultados preregistrados, también los desfavorables.
- Lo no preregistrado se presenta aparte, como exploratorio.

## 6. Licencia

`obtener_BalanceGeneral` corresponde al dataset «Estado de Situación Financiera» de la SMV, publicado bajo ODbL 1.0 (ver [data/README.md](../../data/README.md)).
