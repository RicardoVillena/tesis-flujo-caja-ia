"""Evalúa TabICLv2 localmente en los pliegues temporales del Sprint 09."""

import argparse
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import ablacion_variables as ab
from src import alineacion_investigacion as ai
from src import experimento_final as ef
from src import variantes_importancia as vi


PANEL = "data/processed/panel_financiero_macro_bursatil.csv"
PUBLICADAS = "reports/sprint_09/experimento_final/predicciones.csv"
PERSISTENCIA = "persistencia"
CLAVE = ["moneda", *vi.IDENT]


def verificar_huella(archivo, huella):
    with archivo.open("rb") as fuente:
        digest = sha256()
        for bloque in iter(lambda: fuente.read(1024 * 1024), b""):
            digest.update(bloque)
    if digest.hexdigest() != huella:
        raise ValueError(f"El archivo no coincide con la huella del protocolo: {archivo}")


def preparar(protocolo):
    cols = vi.variantes()["E1"]
    columnas = list(dict.fromkeys([
        *cols, *vi.IDENT[1:], "Moneda", "TipoSector", "ActivoTotal", "FCL_preliminar",
        "CAPEX_reportado", "objetivo_fcl_t1", "utilizable_supervisado", "particion", "moneda_objetivo",
    ]))
    raw = pd.read_csv(ROOT / PANEL, usecols=columnas, dtype={"RPJ": "string"},
                      float_precision="round_trip")
    base = ab.separar_entrenamiento(raw.loc[raw["anio_objetivo"].le(max(protocolo["anios"]))])
    base = base.loc[~base["TipoSector"].isin(ai.SECTORES_FINANCIEROS)].rename(columns={"Moneda": "moneda"})
    publicada = pd.read_csv(ROOT / PUBLICADAS, dtype={"RPJ": "string"}, float_precision="round_trip")
    referencias = [PERSISTENCIA, protocolo["referencia"]]
    evaluacion = base.loc[base["anio_objetivo"].isin(protocolo["anios"])]
    objetivo = evaluacion.set_index(CLAVE)["objetivo_fcl_t1"].sort_index()
    pares = {}
    for referencia in referencias:
        publicado = publicada.loc[publicada["procedimiento"].eq(referencia)].set_index(CLAVE).sort_index()
        if (not publicado.index.is_unique or not publicado.index.equals(objetivo.index)
                or not np.array_equal(publicado["y_real"].to_numpy(), objetivo.to_numpy())):
            raise ValueError(f"Las claves u objetivos difieren para {referencia}")
        pares[referencia] = publicado["y_predicho"]
    if evaluacion.groupby("moneda").size().to_dict() != protocolo["casos_por_moneda"]:
        raise ValueError("El universo evaluado no coincide con el protocolo")
    return base, pd.DataFrame(pares), cols


def calcular(checkpoint, protocolo):
    import torch
    from tabicl import TabICLRegressor

    if version("tabicl") != protocolo["paquete_tabicl"]:
        raise ValueError(f"El protocolo usa tabicl {protocolo['paquete_tabicl']}")
    verificar_huella(checkpoint, protocolo["checkpoint"]["sha256"])
    base, referencias, columnas = preparar(protocolo)
    e1 = protocolo["referencia"]
    predicciones = []
    torch.set_num_threads(protocolo["ajustes"]["n_jobs"])
    with threadpool_limits(limits=protocolo["ajustes"]["n_jobs"]):
        for moneda, muestra in base.groupby("moneda", sort=True):
            for anio in protocolo["anios"]:
                tr = muestra.loc[muestra["anio_objetivo"].lt(anio)]
                va = muestra.loc[muestra["anio_objetivo"].eq(anio)]
                b = ef.respaldo(tr)
                imputer = SimpleImputer(strategy="median", keep_empty_features=True)
                x_train = imputer.fit_transform(tr[columnas])
                x_eval = imputer.transform(va[columnas])
                filas = va[CLAVE].assign(y_real=va["objetivo_fcl_t1"], n_ajuste=len(tr),
                                        ultimo_anio_ajuste=tr["anio_objetivo"].max())
                filas = filas.join(referencias, on=CLAVE, validate="one_to_one")
                for formulacion, nombre in (("persistencia", "tabicl_residual"), ("relativa", "tabicl_relativo")):
                    reg = TabICLRegressor(model_path=checkpoint, **protocolo["ajustes"])
                    z = reg.fit(x_train, ef.objetivo(formulacion, tr, b).to_numpy()).predict(x_eval)
                    filas[nombre] = ef.reconstruir(formulacion, z, va, b)
                filas["e1_tabicl_75_25"] = filas[e1] * 0.75 + filas["tabicl_relativo"] * 0.25
                predicciones.append(filas)
                print(f"{moneda} {anio} · {len(va)} predicciones", flush=True)
    pred = pd.concat(predicciones, ignore_index=True)
    candidatos = list(protocolo["modelos"])
    larga = pred.melt(id_vars=[*CLAVE, "y_real"], value_vars=[*referencias.columns, *candidatos],
                     var_name="procedimiento", value_name="y_predicho")
    if not np.isfinite(larga[["y_real", "y_predicho"]]).all().all():
        raise ValueError("Predicciones no finitas")
    anual = vi.metricas_anuales(larga)
    detalle, resumen = vi.comparar(anual, larga, [
        (candidato, ref, "frente a referencia")
        for candidato in candidatos for ref in referencias.columns
    ])
    return {"predicciones.csv": pred, "metricas_por_anio.csv": anual,
            "comparaciones_por_anio.csv": detalle, "comparaciones_resumen.csv": resumen}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path, help="Ruta al checkpoint oficial descargado.")
    parser.add_argument("--check", action="store_true", help="Coteja los CSV guardados.")
    args = parser.parse_args()
    protocolo = json.loads((HERE / "protocolo.json").read_text(encoding="utf-8"))
    for nombre, huella in protocolo["fuentes_sha256"].items():
        verificar_huella(ROOT / nombre, huella)
    carpeta = HERE / "salidas"
    if not args.check:
        carpeta.mkdir(exist_ok=True)
    for nombre, tabla in calcular(args.checkpoint.resolve(), protocolo).items():
        archivo = carpeta / nombre
        if args.check:
            guardada = pd.read_csv(archivo, dtype={"RPJ": "string"})
            pd.testing.assert_frame_equal(guardada, tabla, check_dtype=False, rtol=1e-8, atol=1e-8)
        else:
            tabla.to_csv(archivo, index=False, float_format="%.12g", lineterminator="\n")
        print(f"{nombre} · {len(tabla)} filas {'verificadas' if args.check else 'generadas'}")


if __name__ == "__main__":
    main()
