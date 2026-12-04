"""Calcula dos aproximaciones contables de FCFF y contrasta las alertas por signo."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CLAVE = ["RPJ", "Ejercicio", "Moneda"]
PANEL = "data/processed/panel_fcl_preliminar.csv"
INTERVALOS = "reports/mejoras_metodologicas/m2_m4_validacion/salidas/intervalos.csv"
ALERTAS = ["alerta_de_fcl_negativo", "signo_incierto", "rango_positivo"]


def cargar_protocolo():
    protocolo = json.loads((HERE / "protocolo.json").read_text(encoding="utf-8"))
    for ruta, huella in protocolo["fuentes_sha256"].items():
        if sha256((ROOT / ruta).read_bytes()).hexdigest() != huella:
            raise ValueError(f"Cambió un insumo del protocolo: {ruta}")
    return protocolo


def flujos(protocolo):
    pruebas = pd.read_csv(HERE / "partidas_2021.csv", dtype={"RPJ": "string"})
    partidas = pruebas.pivot(index=CLAVE, columns="partida", values="valor_miles")
    if (partidas.index.get_level_values("RPJ").tolist() != sorted(protocolo["emisoras"])
            or not (partidas.index.get_level_values("Ejercicio") == protocolo["ejercicio"]).all()
            or not pruebas["fuente"].str.startswith("https://", na=False).all()
            or not np.isfinite(pruebas["valor_miles"]).all()):
        raise ValueError("La evidencia contable está incompleta o fuera de alcance")
    raw = pd.read_csv(ROOT / PANEL, usecols=[*CLAVE, "TipoInformacion", "FCO", "CAPEX_reportado", "FCL_preliminar"],
                      dtype={"RPJ": "string"}, float_precision="round_trip").set_index(CLAVE)
    referencia = raw.loc[partidas.index]
    if not referencia["TipoInformacion"].eq("Anual Individual").all():
        raise ValueError("La comparación requiere estados individuales o separados")
    result = partidas.reset_index()[CLAVE].copy()
    tasa = protocolo["tasa_nominal"]
    dep = partidas[["depreciacion_ppe", "depreciacion_derecho_uso", "amortizacion_intangibles"]].sum(axis=1, skipna=False)
    ct_0 = partidas["cxc_2020"] + partidas["inventarios_2020"] - partidas["cxp_2020"]
    ct_1 = partidas["cxc_2021"] + partidas["inventarios_2021"] - partidas["cxp_2021"]
    capex = partidas["capex_ppe"] + partidas["capex_intangible"]
    fcl_documental = partidas["fco"] - partidas["capex_ppe"]
    fcff_por_ebit = partidas["ebit"] * (1 - tasa) + dep - capex - (ct_1 - ct_0)
    fcff_por_caja = partidas["fco"] + partidas["intereses_en_fco"] * (1 - tasa) - capex
    salida = {
        "FCO_panel": referencia["FCO"], "FCO_estado": partidas["fco"],
        "CAPEX_PPE_panel_con_signo": referencia["CAPEX_reportado"],
        "CAPEX_PPE_estado_con_signo": -partidas["capex_ppe"],
        "FCL_panel": referencia["FCL_preliminar"], "FCL_estado": fcl_documental,
        "CAPEX_intangibles": partidas["capex_intangible"],
        "EBIT": partidas["ebit"], "depreciacion_y_amortizacion": dep,
        "capital_trabajo_comercial_2020": ct_0, "capital_trabajo_comercial_2021": ct_1,
        "delta_capital_trabajo_comercial": ct_1 - ct_0,
        "intereses_pagados": partidas["intereses_pagados"], "intereses_en_FCO": partidas["intereses_en_fco"],
        "FCFF_por_EBIT_piloto": fcff_por_ebit, "FCFF_por_caja_piloto": fcff_por_caja,
        "brecha_EBIT_menos_caja": fcff_por_ebit - fcff_por_caja,
        "FCFF_por_EBIT_sin_ingreso_Contugas": (
            fcff_por_ebit - partidas["ingreso_extraordinario_identificado"] * (1 - tasa)
        ),
    }
    if (not np.isfinite(partidas.drop(columns="ingreso_extraordinario_identificado")).all().all()
            or partidas["intereses_en_fco"].lt(0).any()
            or partidas["intereses_en_fco"].gt(partidas["intereses_pagados"]).any()
            or not np.array_equal(referencia["FCO"], partidas["fco"])
            or not np.array_equal(referencia["CAPEX_reportado"], -partidas["capex_ppe"])
            or not np.array_equal(referencia["FCL_preliminar"], fcl_documental)):
        raise ValueError("Las partidas del panel no reproducen el FCL de los estados")
    for nombre, valores in salida.items():
        result[nombre] = valores.to_numpy()
    return result


def alertas(protocolo):
    config = protocolo["alerta_fcl"]
    bandas = pd.read_csv(ROOT / INTERVALOS, dtype={"RPJ": "string"}, float_precision="round_trip")
    elegidas = bandas.loc[
        bandas["metodo"].eq(config["metodo"]) & bandas["modelo_central"].eq(config["centro"])
        & bandas["nivel"].isin(config["niveles"]) & bandas["anio_objetivo"].isin(config["anios"]),
        ["moneda", "anio_objetivo", "id_fila", "RPJ", "nivel", "inferior", "superior", "y_real"],
    ].copy()
    claves = ["moneda", "nivel"]
    if (elegidas.duplicated([*claves, "id_fila"]).any()
            or elegidas["inferior"].gt(elegidas["superior"]).any()
            or not np.isfinite(elegidas[["inferior", "superior", "y_real"]]).all().all()):
        raise ValueError("Intervalos inválidos")
    esperado = {(moneda, nivel): n for moneda, n in config["casos_por_moneda"].items()
                for nivel in config["niveles"]}
    if elegidas.groupby(claves).size().to_dict() != esperado:
        raise ValueError("La cobertura de la cohorte difiere de la evaluación original")
    elegidas["alerta"] = np.select([elegidas["superior"].lt(0), elegidas["inferior"].le(0)],
                                  ALERTAS[:2], default=ALERTAS[2])
    elegidas["fcl_observado_negativo"] = elegidas["y_real"].lt(0)
    elegidas["priorizar_revision"] = elegidas["alerta"].ne(ALERTAS[2])
    elegidas["negativo_en_revision"] = elegidas["priorizar_revision"] & elegidas["fcl_observado_negativo"]
    por_alerta = elegidas.groupby([*claves, "alerta"], as_index=False).agg(
        n=("id_fila", "size"), negativos_observados=("fcl_observado_negativo", "sum"),
    )
    revision = elegidas.groupby(claves, as_index=False).agg(
        n=("id_fila", "size"), en_revision=("priorizar_revision", "sum"),
        negativos_observados=("fcl_observado_negativo", "sum"),
        negativos_en_revision=("negativo_en_revision", "sum"),
    )
    revision["proporcion_en_revision"] = revision["en_revision"] / revision["n"]
    revision["proporcion_negativos_en_revision"] = (
        revision["negativos_en_revision"] / revision["negativos_observados"].where(
            revision["negativos_observados"].gt(0)
        )
    )
    return elegidas, por_alerta, revision


def calcular():
    protocolo = cargar_protocolo()
    detalle, por_alerta, revision = alertas(protocolo)
    return {"cotejo_fcff_2021.csv": flujos(protocolo), "alertas_por_fila.csv": detalle,
            "alertas_resumen.csv": por_alerta, "revision_resumen.csv": revision}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Regenera y coteja los CSV.")
    args = parser.parse_args()
    carpeta = HERE / "salidas"
    if not args.check:
        carpeta.mkdir(exist_ok=True)
    for nombre, df in calcular().items():
        archivo = carpeta / nombre
        contenido = df.to_csv(index=False, lineterminator="\n", float_format="%.12g").encode("utf-8")
        if args.check:
            if archivo.read_bytes() != contenido:
                raise SystemExit(f"Salida distinta: {nombre}")
        else:
            archivo.write_bytes(contenido)
        print(f"{nombre} · {len(df)} filas {'verificadas' if args.check else 'generadas'}")


if __name__ == "__main__":
    main()
