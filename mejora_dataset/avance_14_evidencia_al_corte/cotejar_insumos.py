"""Coteja los rezagos y el tipo de cambio del pronóstico congelado de 2026."""

import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mejora_dataset.avance_14_evidencia_al_corte.cotejar_predictores import cotejar_predictores

CONGELADO = HERE.parent / "avance_13_pronostico_2026" / "congelado"
CLAVE = ["RPJ", "Moneda", "Ejercicio"]
FLUJOS = {"FCO": "FCO_documentado", "FCL_preliminar": "FCL_publicado_al_corte"}
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def leer_registro():
    manifiesto = json.loads((CONGELADO / "manifiesto.json").read_text(encoding="utf-8"))
    tablas = {}
    for nombre, huella in manifiesto["archivos_sha256"].items():
        bytes_archivo = (CONGELADO / nombre).read_bytes()
        if sha256(bytes_archivo).hexdigest() != huella:
            raise ValueError(f"El archivo congelado cambió: {nombre}")
        if nombre in {"insumos_usados.csv", "evidencia_flujos_y_rezagos.csv", "pronosticos.csv",
                      "cotejo_partidas_2025.csv", "cotejo_macro_2025.csv"}:
            tablas[nombre] = pd.read_csv(io.BytesIO(bytes_archivo), dtype={"RPJ": "string"},
                                         float_precision="round_trip")
    return manifiesto["fecha_corte_insumos"], tablas


def ampliar_evidencia(evidencia, corte):
    previa = evidencia.loc[evidencia["Ejercicio"].lt(2025)].copy()
    previa["tipo_evidencia"] = previa["fecha_publicacion_version"].notna().map(
        {True: "INVENTARIO_AVANCE_13", False: "SIN_DOCUMENTO"}
    )
    adicional = pd.read_csv(HERE / "rezagos_adicionales.csv", dtype={"RPJ": "string"})
    if (adicional.duplicated(CLAVE).any()
            or not adicional["tipo_evidencia"].isin(["ESTADO_AUDITADO", "FUENTE_COMPLEMENTARIA"]).all()
            or not pd.MultiIndex.from_frame(adicional[CLAVE]).isin(
                pd.MultiIndex.from_frame(previa.loc[previa["tipo_evidencia"].eq("SIN_DOCUMENTO"), CLAVE])
            ).all()):
        raise ValueError("La evidencia nueva debe completar huecos del inventario congelado")
    adicional["FCL_publicado_al_corte"] = (
        adicional["FCO_documentado"] + adicional["CAPEX_reportado_documentado"]
    )
    evidencia = pd.concat([previa.set_index(CLAVE).drop(adicional.set_index(CLAVE).index).reset_index(),
                           adicional], ignore_index=True)
    fechada = evidencia["tipo_evidencia"].ne("SIN_DOCUMENTO")
    fechas = pd.to_datetime(evidencia.loc[fechada, "fecha_publicacion_version"],
                            format="%Y-%m-%d", errors="raise")
    if (fechas.isna().any() or fechas.gt(corte).any()
            or evidencia.loc[fechada, list(FLUJOS.values())].isna().any().any()
            or not evidencia.loc[fechada, ["aviso_publicacion", "estados_financieros"]].apply(
                lambda enlace: enlace.str.startswith("https://", na=False)
            ).all().all()):
        raise ValueError("Hay evidencia fuera de corte o incompleta")
    return evidencia


def cotejar_rezagos(insumos, pronosticos, evidencia):
    cohorte = pd.MultiIndex.from_frame(pronosticos[CLAVE])
    for panel in ("original", "documental"):
        filas = pd.MultiIndex.from_frame(insumos.loc[insumos["panel"].eq(panel), CLAVE])
        if not filas.is_unique or not cohorte.is_unique or not filas.sort_values().equals(cohorte.sort_values()):
            raise ValueError(f"La cohorte congelada difiere del panel {panel}")
    if set(insumos["panel"]) != {"original", "documental"}:
        raise ValueError("Paneles congelados inesperados")

    llaves = ["panel", "RPJ", "Moneda", "Ejercicio"]
    comparaciones = []
    for lag in (1, 2, 3):
        columnas = {f"{flujo}_lag{lag}": f"{flujo}_usado" for flujo in FLUJOS}
        filas = insumos[[*llaves, *columnas]].rename(columns=columnas)
        comparaciones.append(filas.assign(Ejercicio=filas["Ejercicio"] - lag, rezago=lag))
    rezagos = pd.concat(comparaciones, ignore_index=True).merge(
        evidencia, how="left", on=CLAVE, validate="many_to_one", indicator=True,
    )
    if not rezagos["_merge"].eq("both").all() or len(evidencia) != len(cohorte) * 3:
        raise ValueError("El inventario no coincide con los tres rezagos de la cohorte")
    rezagos = rezagos.drop(columns="_merge")
    for flujo, documento in FLUJOS.items():
        rezagos[f"{flujo}_diferencia"] = rezagos[documento] - rezagos[f"{flujo}_usado"]
        rezagos[f"{flujo}_coincide"] = rezagos[f"{flujo}_diferencia"].abs().le(1e-8).where(
            rezagos[documento].notna()
        ).astype("boolean")
    return rezagos.sort_values(["panel", "RPJ", "Ejercicio"], ignore_index=True)


def cotejar_dispersion(insumos, rezagos):
    claves = ["panel", "RPJ", "Moneda"]
    por_emisora = insumos.set_index(claves)
    salida = []
    for grupo, filas in rezagos.groupby(claves, sort=True):
        congelado = por_emisora.loc[grupo]
        formal = not filas["tipo_evidencia"].isin(["FUENTE_COMPLEMENTARIA", "SIN_DOCUMENTO"]).any()
        for flujo, documento in FLUJOS.items():
            variable = f"{flujo}_std3_previa"
            recalculado = filas[f"{flujo}_usado"].std(ddof=1, skipna=False)
            if not np.isclose(recalculado, congelado[variable], rtol=1e-10, atol=1e-8):
                raise ValueError(f"No se reproduce la dispersión congelada de {grupo}, {variable}")
            documentado = filas[documento].std(ddof=1, skipna=False)
            salida.append(dict(zip(claves, grupo), variable=variable, valor_usado=congelado[variable],
                               valor_con_evidencia=documentado, diferencia=documentado - congelado[variable],
                               tres_fuentes_formales=formal))
    return pd.DataFrame(salida)


def cotejar_tc(insumos, corte):
    mensual = pd.read_csv(HERE / "tc_publicado.csv").sort_values("Mes")
    if (mensual["Mes"].tolist() != list(range(1, 13))
            or not mensual["serie"].eq("PN01206PM").all()
            or not mensual["decimales"].eq(3).all()
            or not pd.to_datetime(mensual["fecha_publicacion"], format="%Y-%m-%d").le(corte).all()):
        raise ValueError("Publicación del tipo de cambio incompleta o fuera de corte")
    api = ROOT / "data" / "raw" / "bcrp" / "PN01206PM_2005-1_2025-12.json"
    periodos = json.loads(api.read_text(encoding="utf-8"))["periods"]
    valores = {periodo["name"]: float(periodo["values"][0]) for periodo in periodos
               if periodo["name"].endswith(".2025")}
    mensual["venta_api_archivada"] = [valores[f"{mes}.2025"] for mes in MESES]
    mensual["coincide_a_3_decimales"] = mensual["venta_api_archivada"].round(3).eq(mensual["venta_publicada"])
    usados = insumos["tipo_cambio_promedio_soles_usd"].unique()
    if len(usados) != 1 or not np.isclose(usados[0], mensual["venta_api_archivada"].mean(), rtol=0, atol=1e-12):
        raise ValueError("No se reproduce el tipo de cambio congelado con la API archivada")
    media_publicacion = mensual["venta_publicada"].mean()
    resumen = pd.DataFrame([{
        "meses_cotejados": len(mensual),
        "meses_coinciden_a_3_decimales": int(mensual["coincide_a_3_decimales"].sum()),
        "valor_usado": usados[0],
        "media_publicacion": media_publicacion,
        "diferencia_publicacion_menos_usado": media_publicacion - usados[0],
        "coincide_a_3_decimales": round(media_publicacion, 3) == round(usados[0], 3),
    }])
    return mensual, resumen


def calcular():
    corte, tablas = leer_registro()
    insumos = tablas["insumos_usados.csv"]
    fuentes_rezagos = ampliar_evidencia(tablas["evidencia_flujos_y_rezagos.csv"], corte)
    rezagos = cotejar_rezagos(insumos, tablas["pronosticos.csv"], fuentes_rezagos)
    mensual, macro = cotejar_tc(insumos, corte)
    evidencia, predictores, resumen = cotejar_predictores(tablas, fuentes_rezagos, mensual, macro, corte)
    return {
        "cotejo_rezagos.csv": rezagos,
        "cotejo_dispersion.csv": cotejar_dispersion(insumos, rezagos),
        "cotejo_tc_mensual.csv": mensual,
        "resumen_tc.csv": macro,
        "partidas_con_evidencia.csv": evidencia,
        "cotejo_predictores.csv": predictores,
        "resumen_predictores.csv": resumen,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Comprueba las tablas guardadas.")
    args = parser.parse_args()
    carpeta = HERE / "salidas"
    if not args.check:
        carpeta.mkdir(exist_ok=True)
    for nombre, tabla in calcular().items():
        archivo = carpeta / nombre
        contenido = tabla.to_csv(index=False, float_format="%.14g", lineterminator="\n").encode("utf-8")
        if args.check:
            if archivo.read_bytes() != contenido:
                raise SystemExit(f"Salida distinta: {nombre}")
        else:
            archivo.write_bytes(contenido)
        print(f"{nombre} · {len(tabla)} filas {'verificadas' if args.check else 'generadas'}")


if __name__ == "__main__":
    main()
