"""Reconstruye la cohorte de entrada con evidencia disponible al corte."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.feature_engineering import RATIOS, build_features
from src.variantes_importancia import variantes


HERE = Path(__file__).resolve().parent
CLAVE = ["RPJ", "Moneda", "Ejercicio"]
PARTIDAS = ["ActivoTotal", "PasivoTotal", "TotalIngreso", "UtilidadNeta"]
FLUJOS = {
    "FCO_documentado": "FCO",
    "CAPEX_reportado_documentado": "CAPEX_reportado",
    "FCL_publicado_al_corte": "FCL_preliminar",
}
TC = "tipo_cambio_promedio_soles_usd"


def evidencia_contable(tablas, rezagos):
    datos_2025 = tablas["cotejo_partidas_2025.csv"].rename(columns={
        "fecha_evidencia": "fecha", "valor_documentado": "valor",
    }).assign(Ejercicio=2025)
    datos_2024 = pd.read_csv(HERE / "partidas_2024.csv", dtype={"RPJ": "string"})
    if len(datos_2024) != 7 or not datos_2024["Ejercicio"].eq(2024).all():
        raise ValueError("El respaldo de 2024 debe cubrir las siete emisoras")
    base_2024 = [
        datos_2024[[*CLAVE, "fecha_publicacion", variable, campo_fuente]].rename(
            columns={"fecha_publicacion": "fecha", variable: "valor", campo_fuente: "fuente"}
        ).assign(variable=variable)
        for variable, campo_fuente in [("ActivoTotal", "fuente_activo"), ("TotalIngreso", "fuente_ingreso")]
    ]
    columnas = [*CLAVE, "variable", "valor", "fecha", "fuente"]
    partidas = pd.concat([datos_2025[columnas], *base_2024], ignore_index=True)
    partidas["tipo_evidencia"] = "ESTADO_O_REGISTRO_OFICIAL"
    flujo_2025 = tablas["evidencia_flujos_y_rezagos.csv"].query("Ejercicio == 2025").assign(
        tipo_evidencia="INVENTARIO_AVANCE_13"
    )
    registros = pd.concat([rezagos, flujo_2025], ignore_index=True)
    flujos = registros.rename(columns={
        "fecha_publicacion_version": "fecha", "estados_financieros": "fuente", **FLUJOS,
    }).melt(id_vars=[*CLAVE, "fecha", "fuente", "tipo_evidencia"], value_vars=list(FLUJOS.values()),
            var_name="variable", value_name="valor")
    return pd.concat([partidas, flujos], ignore_index=True)


def dependencias_financieras(columnas):
    deps = {"ActivoTotal": [(0, "ActivoTotal")], "FCL_preliminar": [(0, "FCL_preliminar")]}
    deps.update({nombre: [(0, numerador), (0, denominador)]
                 for nombre, (numerador, denominador, _) in RATIOS.items()})
    for partida in ("ActivoTotal", "TotalIngreso"):
        deps[f"crecimiento_{partida}"] = [(0, partida), (1, partida)]
    for flujo in ("FCO", "FCL_preliminar"):
        deps[f"cambio_{flujo}_activo_previo"] = [(0, flujo), (1, flujo), (1, "ActivoTotal")]
        deps[f"{flujo}_std3_previa"] = [(lag, flujo) for lag in (1, 2, 3)]
        for lag in (1, 2, 3):
            deps[f"{flujo}_lag{lag}"] = [(lag, flujo)]
    if set(columnas) - deps.keys():
        raise ValueError(f"Predictores sin dependencias: {sorted(set(columnas) - deps.keys())}")
    return {nombre: deps[nombre] for nombre in columnas}


def clasificar_evidencia(fuentes):
    tipos = set(fuentes["tipo_evidencia"])
    if "SIN_DOCUMENTO" in tipos:
        return "SIN_DOCUMENTO"
    if "FUENTE_COMPLEMENTARIA" in tipos:
        return "FUENTE_COMPLEMENTARIA"
    return "OFICIAL"


def cotejar_predictores(tablas, rezagos, mensual_tc, resumen_tc, corte):
    evidencia = evidencia_contable(tablas, rezagos)
    fechas = pd.to_datetime(evidencia["fecha"], format="%Y-%m-%d")
    if (evidencia.duplicated([*CLAVE, "variable"]).any()
            or not fechas.le(corte).all() or not evidencia["fuente"].str.startswith("https://", na=False).all()
            or not np.isfinite(evidencia["valor"]).all()):
        raise ValueError("Las partidas de la cohorte requieren valor, fuente fechada y clave única")

    panel = evidencia.pivot(index=CLAVE, columns="variable", values="valor").reset_index()
    panel["PatrimonioTotal"] = panel["ActivoTotal"] - panel["PasivoTotal"]
    predictores, _, _ = build_features(panel)
    reconstruido = predictores.loc[predictores["Ejercicio"].eq(2025)].set_index(CLAVE)
    por_fuente = evidencia.set_index([*CLAVE, "variable"])

    macro = tablas["cotejo_macro_2025.csv"].set_index("variable").copy()
    macro.loc[TC, ["valor_publicado", "decimales", "fecha_evidencia", "fuente"]] = [
        resumen_tc.at[0, "media_publicacion"], 3, mensual_tc["fecha_publicacion"].max(),
        mensual_tc["fuente"].iat[0],
    ]
    macro.at[TC, "definicion_comparable"] = True
    if not (macro["definicion_comparable"].all()
            and pd.to_datetime(macro["fecha_evidencia"], format="%Y-%m-%d").le(corte).all()):
        raise ValueError("La evidencia macroeconómica debe ser comparable y anterior al corte")

    columnas = ["ActivoTotal", "FCL_preliminar", *variantes()["E1"]]
    dependencias = dependencias_financieras([c for c in columnas if c not in macro.index])
    insumos = tablas["insumos_usados.csv"].set_index([*CLAVE, "panel"])
    if len(insumos) != len(reconstruido) * 2 or not insumos.index.is_unique:
        raise ValueError("La reconstrucción debe cubrir ambos paneles congelados")
    filas = []
    for (rpj, moneda, ejercicio, nombre_panel), valores in insumos.iterrows():
        llave = (rpj, moneda, ejercicio)
        for variable in columnas:
            valor_usado = valores[variable]
            if variable in macro.index:
                fuente_macro = macro.loc[variable]
                fecha = fuente_macro["fecha_evidencia"]
                valor_documental = fuente_macro["valor_publicado"]
                tipo = "PRECISION_PUBLICADA"
                fuentes = fuente_macro["fuente"]
                decimales = int(fuente_macro["decimales"])
                coincide = round(valor_usado, decimales) == round(valor_documental, decimales)
            else:
                valor_documental = reconstruido.at[llave, variable]
                respaldo = por_fuente.loc[
                    [(rpj, moneda, ejercicio - lag, partida) for lag, partida in dependencias[variable]]
                ]
                fecha = respaldo["fecha"].max()
                tipo = clasificar_evidencia(respaldo)
                fuentes = " | ".join(dict.fromkeys(respaldo["fuente"]))
                coincide = np.isclose(valor_usado, valor_documental, rtol=1e-12, atol=1e-8)
            if not np.isfinite([valor_usado, valor_documental]).all():
                raise ValueError(f"Valor faltante para {rpj}, {nombre_panel}, {variable}")
            filas.append({
                "RPJ": rpj, "Moneda": moneda, "Ejercicio": ejercicio, "panel": nombre_panel,
                "variable": variable, "valor_usado": valor_usado, "valor_reconstruido": valor_documental,
                "diferencia": valor_documental - valor_usado, "coincide": bool(coincide),
                "tipo_evidencia": tipo, "fecha_limite_disponibilidad": fecha, "fuentes": fuentes,
            })
    cotejo = pd.DataFrame(filas).astype({"RPJ": "string"}).sort_values(
        ["panel", "RPJ", "variable"], ignore_index=True
    )
    resumen = cotejo.groupby(["panel", "tipo_evidencia"]).agg(
        valores=("coincide", "size"), coinciden=("coincide", "sum"),
    ).reset_index()
    resumen["difieren"] = resumen["valores"] - resumen["coinciden"]
    return evidencia.sort_values([*CLAVE, "variable"], ignore_index=True), cotejo, resumen
