"""Evalúa correcciones de E1 con contracción jerárquica por moneda y sector."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import variantes_importancia as vi


PREDICCIONES = "reports/mejoras_metodologicas/m2_m4_validacion/salidas/predicciones.csv"
PANEL = "data/processed/panel_financiero_macro_bursatil.csv"
CLAVE = ["RPJ", "Ejercicio", "anio_objetivo", "moneda"]
IDENT = ["id_fila", *CLAVE, "y_real"]


def cargar():
    protocolo = json.loads((HERE / "protocolo.json").read_text(encoding="utf-8"))
    for nombre, huella in protocolo["fuentes_sha256"].items():
        if sha256((ROOT / nombre).read_bytes()).hexdigest() != huella:
            raise ValueError(f"Cambió el insumo del protocolo: {nombre}")
    pred = pd.read_csv(ROOT / PREDICCIONES, dtype={"RPJ": "string"}, float_precision="round_trip")
    sectores = pd.read_csv(ROOT / PANEL, usecols=["RPJ", "Ejercicio", "anio_objetivo", "Moneda", "TipoSector"],
                           dtype={"RPJ": "string"}).rename(columns={"Moneda": "moneda"})
    sectores = sectores.loc[sectores["anio_objetivo"].le(max(protocolo["evaluacion"]))]
    base = pred.merge(sectores, how="left", on=CLAVE, validate="one_to_one")
    evaluacion = base.loc[base["anio_objetivo"].isin(protocolo["evaluacion"])]
    if (base["TipoSector"].isna().any() or not base["activo_t"].gt(0).all()
            or sorted(base["anio_objetivo"].unique()) != sorted(protocolo["historia_inicial"] + protocolo["evaluacion"])
            or evaluacion.groupby("moneda").size().to_dict() != protocolo["casos_por_moneda"]):
        raise ValueError("Las filas, los activos o los sectores difieren del protocolo")
    return base, protocolo


def estimar(historia, protocolo, robusto):
    e1 = protocolo["referencia"]
    residuos = (historia["y_real"] - historia[e1]) / np.sqrt(historia["activo_t"])
    if robusto:
        inferior, superior = residuos.quantile(protocolo["cuantiles_robustos"])
        residuos = residuos.clip(inferior, superior)
    media_moneda = residuos.sum() / (len(residuos) + protocolo["n_previo_moneda"])
    por_sector = residuos.groupby(historia["TipoSector"]).agg(["sum", "size"])
    n_previo = protocolo["n_previo_sector"]
    por_sector["efecto_sector_moneda"] = (por_sector["sum"] + n_previo * media_moneda) / (
        por_sector["size"] + n_previo
    )
    return media_moneda, por_sector


def pronosticar(base, protocolo):
    filas, ajustes = [], []
    for moneda, muestra in base.groupby("moneda", sort=True):
        for anio in protocolo["evaluacion"]:
            eval_anual = muestra.loc[muestra["anio_objetivo"].eq(anio)].copy()
            historia = muestra.loc[muestra["anio_objetivo"].lt(anio)]
            ultimo_anio = int(historia["anio_objetivo"].max())
            escala = np.sqrt(eval_anual["activo_t"])
            ancla = eval_anual[protocolo["referencia"]]
            for robusto, modelo in ((False, "pool_sector_moneda"), (True, "pool_sector_robusto")):
                media, sectores = estimar(historia, protocolo, robusto)
                efecto = eval_anual["TipoSector"].map(sectores["efecto_sector_moneda"]).fillna(media)
                eval_anual[modelo] = ancla + escala * efecto
                if not robusto:
                    eval_anual["pool_moneda"] = ancla + escala * media
                usados = sectores.reindex(sorted(eval_anual["TipoSector"].unique())).rename_axis("sector")
                ajustes.append(usados.drop(columns="sum").fillna({
                    "size": 0, "efecto_sector_moneda": media,
                }).rename(columns={"size": "n_sector"}).reset_index().assign(
                    moneda=moneda, anio_objetivo=anio, modelo=modelo, n_moneda=len(historia),
                    ultimo_anio_ajuste=ultimo_anio, efecto_moneda=media,
                ))
            filas.append(eval_anual)
    return pd.concat(filas, ignore_index=True), pd.concat(ajustes, ignore_index=True)


def calcular():
    base, protocolo = cargar()
    pred, ajustes = pronosticar(base, protocolo)
    candidatos = list(protocolo["modelos"])
    referencias = protocolo["referencias"]
    larga = pred.melt(id_vars=[*IDENT, "TipoSector"], value_vars=[*referencias, *candidatos],
                     var_name="procedimiento", value_name="y_predicho")
    if not np.isfinite(larga[["y_real", "y_predicho"]]).all().all():
        raise ValueError("Predicciones no finitas")
    anual = vi.metricas_anuales(larga)
    comparaciones, resumen = vi.comparar(
        anual, larga, [(c, r, "corrección jerárquica") for c in candidatos for r in referencias],
    )
    error = larga["y_real"] - larga["y_predicho"]
    sector = larga.assign(absoluto=error.abs(), cuadrado=error ** 2).groupby(
        ["moneda", "TipoSector", "procedimiento"], as_index=False
    ).agg(n=("absoluto", "size"), MAE=("absoluto", "mean"), mse=("cuadrado", "mean"))
    sector["RMSE"] = np.sqrt(sector.pop("mse"))
    return {
        "predicciones.csv": pred[[*IDENT, "TipoSector", *referencias, *candidatos]],
        "efectos.csv": ajustes,
        "comparaciones_por_anio.csv": comparaciones,
        "comparaciones_resumen.csv": resumen,
        "metricas_por_sector.csv": sector,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verifica las tablas guardadas.")
    args = parser.parse_args()
    destino = HERE / "salidas"
    if not args.check:
        destino.mkdir(exist_ok=True)
    for nombre, tabla in calcular().items():
        archivo = destino / nombre
        contenido = tabla.to_csv(index=False, float_format="%.12g", lineterminator="\n").encode("utf-8")
        if args.check:
            if archivo.read_bytes() != contenido:
                raise SystemExit(f"Salida distinta: {nombre}")
        else:
            archivo.write_bytes(contenido)
        print(f"{nombre} · {len(tabla)} filas {'verificadas' if args.check else 'generadas'}")


if __name__ == "__main__":
    main()
