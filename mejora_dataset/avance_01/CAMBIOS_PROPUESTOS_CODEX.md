# Cambios locales del Avance 01

Base de comparación `feb6ccc`, en `feature/mejora-dataset-smv-avance-01`.

| Hallazgo reproducido | Corrección y alcance | Archivo |
|---|---|---|
| El verificador anterior devolvía selección idéntica con cero diferencias al duplicar una fila del panel en memoria. Además, un campo compartido ausente podía quedar fuera del denominador. | Se detectan claves duplicadas en ambas fuentes y se exige el esquema de 16 campos compartidos. El conteo de emisoras se hace por filas. El comparador preserva identificadores textuales y registra las variantes por espacios de los XML. Se rechazan encabezados duplicados y filas CSV con cardinalidad irregular. | [Script de verificación](verificar_dataset_smv.py) · [selección](salidas/verificacion_seleccion.json) |
| El estado de ejecución dependía de los hashes. Una discrepancia de selección podía escribir salidas y devolver éxito. | Se incorpora un control de selección y campos conciliados. La generación conserva la salida anterior si falla un control. El XML idéntico se analiza una vez y ambos archivos se conservan en el inventario. | [Script de verificación](verificar_dataset_smv.py) · [manifiesto](salidas/manifiesto.json) |
| Con dos variables en salto, el código anterior añadía la nota de reversión a ambas aunque solo una revirtiera. El cociente binario de 7 entre 0,07 se evaluaba como 99,99999999999999. | La reversión queda asociada a la variable que revierte. Los importes se leen como decimales finitos y se aplica el umbral inclusivo. La etiqueta agregada de reversión de fila se conserva como diagnóstico retrospectivo. En el panel observado se mantienen las mismas cuatro reversiones por variable. | [Script de verificación](verificar_dataset_smv.py) · [matriz](salidas/matriz_incidencias.csv) · [diccionario](salidas/diccionario_anotaciones.csv) |
| El cruce histórico omitía la moneda al enlazar incidencias y no desagregaba por año objetivo. El archivo actual resultó consistente al validar ambas condiciones. | Se coteja la moneda con ambos ejercicios del panel, se comprueba t+1 y se exige la misma cohorte entre procedimientos archivados. El CSV expone los conteos por año, moneda y tipo y sus totales sin doble conteo. | [Script de verificación](verificar_dataset_smv.py) · [exposición](salidas/exposicion_evaluacion_externa.csv) |
| Los indicadores mezclaban conciliación histórica con automatización, y mostraban una resta entre dos universos de saltos. El recuento previo de pruebas buscaba líneas de texto. | Se documenta la conciliación previa, se comprueba la intersección por moneda, RPJ, ejercicio y variable y se prueban universos equivalentes. Se publican transiciones por partida y filas con banderas distintas a revisión interanual. Se usa el descubrimiento de `unittest` para el indicador y se verifica aparte la ejecución. | [Indicadores](salidas/indicadores_antes_despues.csv) · [pruebas](tests/test_verificar_dataset_smv.py) |
| El informe daba por acreditada la interpretación de los prefijos y enumeraba solo seis de las ocho empresas con cambios. | Se completa el resumen de transiciones y se precisa el alcance de los prefijos y de los controles temporales. Se añade el dictamen independiente y se actualizan las instrucciones de reproducción. | [Informe técnico](INFORME_AVANCE_01.md) · [README](README.md) · [dictamen](AUDITORIA_CODEX_AVANCE_01.md) |

Los 11 casos añadidos cubren duplicidad de claves, esquema e identificadores, respuesta XML inválida, variantes de espacios, CSV irregular, preservación de salidas al fallar un control, saltos en alcance equivalente, exposición por año y moneda, reversión por variable en el umbral exacto, importes no finitos y pares externos inconsistentes. Las 33 pruebas pasan.

El diff de los archivos versionados se puede reproducir desde la raíz. Los dos documentos nuevos figuran como archivos sin seguimiento.

```bash
git status -sb
git diff --stat
git diff feb6ccc -- mejora_dataset/avance_01/
```

Los archivos `salidas/panel_smv_anotaciones_calidad.csv`, `salidas/diferencias_seleccion.csv` y `salidas/resumen_incidencias.csv` reproducen los mismos bytes que en `feb6ccc`. Se verificó la integridad de los datos originales y la ausencia de cambios en las rutas históricas.
