# M6. Separación de mineras y precios de materias primas

**Ninguna variante utilizable superó a E1.** Ni los precios de materias primas ni la separación entre mineras y no mineras redujeron el error de forma consistente. Incluso conociendo de antemano el precio del año pronosticado (oráculo), la reducción no cumple la regla.

[Protocolo preregistrado](PROTOCOLO.md) (commit `6b2669a`, anterior al código y a los resultados) · [Código](../../../src/m6_mineras_exogenas.py) · [Asignación de materias primas](mapeo_materias_primas.csv)

## Diseño

Se evaluaron las mismas 666 observaciones no financieras de 2017–2021 (119 en dólares y 547 en soles), con ventanas expansivas por moneda y las configuraciones de hiperparámetros del Sprint 09, sin búsqueda nueva. Los precios son promedios anuales del Pink Sheet del Banco Mundial (cobre, oro, plata, zinc, estaño, mineral de hierro, roca fosfórica y crudo), asignados a 30 emisoras según su producto principal. Las variables exógenas son la variación logarítmica del precio en t y esa variación multiplicada por los ingresos de t. Las variantes con oráculo usan además la variación de t a t+1, que no se conoce al pronosticar: solo miden el techo.

G0 reprodujo exactamente las predicciones publicadas de E1 y de Ridge E1. Ningún subgrupo tuvo menos de 30 filas de entrenamiento: en dólares, las mineras tuvieron entre 107 y 145 filas de entrenamiento por pliegue, y en soles entre 90 y 115.

## Resultados frente a E1 (boosting)

| Moneda | Variante | Δ RMSE % | Δ MAE % | Años con menor RMSE | Cumple |
|---|---|---:|---:|---:|---|
| Dólares | G1: general + precios | +1,02 | +1,24 | 0 | No |
| Dólares | S0: mineras y no mineras por separado | +0,62 | +2,70 | 3 | No |
| Dólares | S1: separado + precios | +0,50 | +2,30 | 2 | No |
| Dólares | G1 con oráculo | −1,23 | −0,39 | 3 | No |
| Dólares | S1 con oráculo | −1,68 | −0,84 | 3 | No |
| Soles | G1: general + precios | −0,08 | +0,33 | 3 | No |
| Soles | S0: separado | +0,63 | +0,51 | 1 | No |
| Soles | S1: separado + precios | +0,66 | +0,86 | 1 | No |
| Soles | G1 con oráculo | −0,24 | −0,58 | 2 | No |
| Soles | S1 con oráculo | −0,05 | −0,05 | 3 | No |

**Modelo alternativo (Ridge).** Ridge quedó muy por encima del error de E1 en todas las variantes: entre +4,5 % y +10,3 % de RMSE en dólares y entre +89 % y +121 % en soles. Frente a su propia versión general, separar mineras redujo el RMSE de Ridge en dólares un 1,97 % (3 de 5 años) y lo aumentó en soles un 17,1 %.

**Solo en filas mineras** (descriptivo), el oráculo redujo el RMSE de E1 en 3,1 % a 3,3 % en dólares y en 2,3 % a 3,0 % en soles. Las variantes utilizables quedaron entre −1,3 % y +1,0 %.

**Sensibilidad sin la emisora dominante** (Cerro Verde en dólares, Shougang en soles, con las predicciones ya fijadas). Solo S1 con oráculo en dólares cumplió la regla (−3,06 % de RMSE, 4 de 5 años). Ninguna variante utilizable la cumplió.

## Interpretación

1. **El precio anual de la materia prima explica poco del error.** Incluso con el precio real del año pronosticado, el RMSE en dólares baja menos del 2 %, y algo más del 3 % en las propias mineras. El resto del error de las mineras proviene de factores que el precio no captura, como los ciclos de inversión (CAPEX), el capital de trabajo, los impuestos y la producción de cada mina.
2. **Separar mineras y no mineras no ayuda a E1** y aumenta el MAE en ambas monedas. Con alrededor de 100 filas mineras de entrenamiento, el modelo separado pierde la información común que aporta el resto del panel. Esto coincide con el Sprint 06 y con M3.
3. **Los precios conocidos al corte no aportan.** Con ellas el error sube ligeramente en dólares, lo que es compatible con ruido añadido.

## Limitaciones

- Exploratorio: grupos y variables definidos tras conocer la concentración del error.
- Asignación de una sola materia prima por emisora, con certeza baja o media en algunas polimetálicas.
- Promedios anuales nominales: no se evaluaron precios trimestrales, márgenes de refinación, producción por mina ni proyecciones publicadas (BCRP, Banco Mundial). Dado el techo observado con oráculo, se espera que su aporte sea menor que el de esa cota.
- El Pink Sheet consultado es la versión de septiembre de 2026; las revisiones históricas de los promedios anuales son menores.

## Reproducción

```bash
python -m src.m6_mineras_exogenas --check
```

[Comparaciones](salidas/comparaciones_resumen.csv) · [Por año](salidas/comparaciones_anuales.csv) · [Sin emisora dominante](salidas/comparaciones_sin_emisora_dominante.csv) · [Solo mineras](salidas/metricas_solo_mineras.csv) · [Variables exógenas](salidas/variables_exogenas.csv) · [Pliegues](salidas/pliegues.csv)
