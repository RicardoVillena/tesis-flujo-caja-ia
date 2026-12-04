"""Reproduce la evaluación retrospectiva del ensamble y sus intervalos."""

import argparse
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize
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
PREDICCIONES = "reports/sprint_09/experimento_final/predicciones.csv"
CLAVE = ["moneda", "anio_objetivo", "id_fila", "RPJ", "Ejercicio"]
PERSISTENCIA = "persistencia"
RELATIVO = "relativa|boosting_abs:E1"
MEZCLA_FIJA = "mezcla_fija_75_25"


def leer_protocolo():
    protocolo = json.loads((HERE / "protocolo.json").read_text(encoding="utf-8"))
    for ruta, huella in protocolo["fuentes_sha256"].items():
        if sha256((ROOT / ruta).read_bytes()).hexdigest() != huella:
            raise ValueError(f"Cambió una fuente del protocolo: {ruta}")
    return protocolo


def base_publicada(protocolo):
    publicado = pd.read_csv(ROOT / PREDICCIONES, dtype={"RPJ": "string"},
                            float_precision="round_trip")
    base = protocolo["modelos_base"]
    control = publicado.loc[publicado["procedimiento"].eq(protocolo["referencia"])].set_index(CLAVE)
    referencia = control[["y_real", "activo_t"]].sort_index()
    if sorted(referencia.index.get_level_values("anio_objetivo").unique()) != protocolo["anios_evaluacion"]:
        raise ValueError("La evaluación publicada tiene años distintos al protocolo")
    for modelo in base:
        filas = publicado.loc[publicado["procedimiento"].eq(modelo)].set_index(CLAVE).sort_index()
        if not filas.index.is_unique or not filas["y_real"].equals(referencia["y_real"]):
            raise ValueError(f"La población o las etiquetas no coinciden para {modelo}")
        referencia[modelo] = filas["y_predicho"]
    if referencia.groupby(level="moneda").size().to_dict() != protocolo["casos_por_moneda"]:
        raise ValueError("La población publicada difiere del protocolo")
    return referencia.reset_index()


def calentamiento(protocolo):
    cols = vi.variantes()["E1"]
    # La preparación del calentamiento necesita solo las observaciones previas a 2017.
    columnas = list(dict.fromkeys([
        *cols, *vi.IDENT[1:], "Moneda", "TipoSector", "ActivoTotal", "FCL_preliminar",
        "CAPEX_reportado", "objetivo_fcl_t1", "utilizable_supervisado", "particion", "moneda_objetivo",
    ]))
    raw = pd.read_csv(ROOT / PANEL, usecols=columnas, dtype={"RPJ": "string"},
                      float_precision="round_trip")
    ultima = max(protocolo["calentamiento"])
    pasado = ab.separar_entrenamiento(raw.loc[raw["anio_objetivo"].le(ultima)])
    pasado = pasado.loc[~pasado["TipoSector"].isin(ai.SECTORES_FINANCIEROS)]
    filas = []
    for moneda, datos in pasado.groupby("Moneda", sort=True):
        for anio in protocolo["calentamiento"]:
            tr = datos.loc[datos["anio_objetivo"].lt(anio)]
            va = datos.loc[datos["anio_objetivo"].eq(anio)]
            if tr["anio_objetivo"].nunique() < ab.MIN_ANIOS_HISTORIA_INTERNA or va.empty:
                raise ValueError(f"Historia insuficiente para {moneda} en {anio}")
            pred = va[vi.IDENT].assign(moneda=moneda, y_real=va["objetivo_fcl_t1"],
                                       activo_t=va["ActivoTotal"])
            pred[PERSISTENCIA] = ef.base_t(va, ef.respaldo(tr))
            for nombre in protocolo["modelos_base"]:
                if nombre == PERSISTENCIA:
                    continue
                formulacion, modelo_variante = nombre.split("|")
                modelo, _ = modelo_variante.split(":")
                cfg = ef.rejillas()[modelo][0]
                pred[nombre], _, _ = ef.ajustar_predecir(formulacion, modelo, cols, cfg, tr, va)
            filas.append(pred)
    return pd.concat(filas, ignore_index=True)


def optimizar_pesos(historia, modelos, referencia, minimo):
    centro = np.eye(len(modelos))[modelos.index(referencia)]
    escala = np.mean([
        np.sqrt(np.mean((filas[referencia] - filas["y_real"]) ** 2))
        for _, filas in historia.groupby("anio_objetivo")
    ])
    if escala == 0:
        return centro
    errores = [(filas[modelos].to_numpy() - filas[["y_real"]].to_numpy()) / escala
               for _, filas in historia.groupby("anio_objetivo")]

    def objetivo(pesos):
        rmse = np.mean([np.sqrt(np.mean((error @ pesos) ** 2)) for error in errores])
        return rmse + 1e-6 * np.sum((pesos - centro) ** 2)

    cotas = [(minimo if modelo == referencia else 0, 1) for modelo in modelos]
    ajuste = minimize(objetivo, centro, method="SLSQP", bounds=cotas,
                      constraints={"type": "eq", "fun": lambda pesos: pesos.sum() - 1},
                      options={"ftol": 1e-12, "maxiter": 500})
    pesos = ajuste.x
    if (not ajuste.success or not np.isclose(pesos.sum(), 1, rtol=0, atol=1e-10)
            or (pesos < np.array([cota[0] for cota in cotas]) - 1e-10).any()
            or objetivo(pesos) > objetivo(centro) + 1e-10):
        raise ValueError(f"No se pudieron calcular los pesos: {ajuste.message}")
    return pesos


def pronosticar(base, protocolo):
    modelos = protocolo["modelos_base"]
    referencia = protocolo["referencia"]
    candidatos = protocolo["m4"]["min_peso_E1"]
    centro = np.eye(len(modelos))[modelos.index(referencia)]
    resultados, registro = [], []
    for moneda, muestra in base.groupby("moneda", sort=True):
        for anio, cohorte in muestra.groupby("anio_objetivo", sort=True):
            historia = muestra.loc[muestra["anio_objetivo"].lt(anio)]
            previo = sorted(historia["anio_objetivo"].unique().tolist())
            cohorte = cohorte.assign(**{MEZCLA_FIJA: 0.75 * cohorte[referencia] + 0.25 * cohorte[RELATIVO]})
            for metodo, minimo in candidatos.items():
                pesos = (optimizar_pesos(historia, modelos, referencia, minimo)
                         if len(previo) >= protocolo["m4"]["min_anios_previos"] else centro)
                cohorte[metodo] = cohorte[modelos].to_numpy() @ pesos
                for modelo, peso in zip(modelos, pesos):
                    registro.append(dict(moneda=moneda, anio_objetivo=anio, ensamble=metodo,
                                         modelo_base=modelo, peso=peso, n_ajuste=len(historia),
                                         anios_ajuste=",".join(map(str, previo))))
            resultados.append(cohorte)
    return pd.concat(resultados, ignore_index=True), pd.DataFrame(registro)


def intervalos(pronosticos, protocolo):
    config = protocolo["m2"]
    resultados = []
    for _, moneda in pronosticos.groupby("moneda", sort=True):
        for anio in protocolo["anios_evaluacion"]:
            anios_previos = sorted(moneda.loc[moneda["anio_objetivo"].lt(anio), "anio_objetivo"].unique())[-3:]
            calibracion = moneda.loc[moneda["anio_objetivo"].isin(anios_previos)]
            actual = moneda.loc[moneda["anio_objetivo"].eq(anio)]
            for modelo in config["modelos_centrales"]:
                residual = (calibracion["y_real"] - calibracion[modelo]).abs()
                for metodo in config["metodos"]:
                    escalado = metodo == "residuo_escalado_activo"
                    escala_calibracion = np.sqrt(calibracion["activo_t"]) if escalado else 1
                    escala_actual = np.sqrt(actual["activo_t"]) if escalado else 1
                    ordenados = np.sort(residual / escala_calibracion)
                    for nivel in config["niveles"]:
                        rango = ceil((len(ordenados) + 1) * nivel)
                        if rango > len(ordenados):
                            raise ValueError(f"Calibración insuficiente en {anio} para nivel {nivel}")
                        semiancho = ordenados[rango - 1] * escala_actual
                        inferior = actual[modelo] - semiancho
                        superior = actual[modelo] + semiancho
                        fuera = (inferior - actual["y_real"]).clip(lower=0) + (actual["y_real"] - superior).clip(lower=0)
                        resultados.append(actual[[*CLAVE, "y_real"]].assign(
                            modelo_central=modelo, metodo=metodo, nivel=nivel,
                            n_calibracion=len(calibracion), anios_calibracion=",".join(map(str, anios_previos)),
                            inferior=inferior, superior=superior, cubierto=fuera.eq(0),
                            amplitud=2 * semiancho, puntuacion=2 * semiancho + 2 * fuera / (1 - nivel),
                        ))
    return pd.concat(resultados, ignore_index=True)


def calcular():
    protocolo = leer_protocolo()
    with threadpool_limits(limits=1):
        base = pd.concat([calentamiento(protocolo), base_publicada(protocolo)], ignore_index=True)
        if (base.duplicated(CLAVE).any()
                or not np.isfinite(base[["y_real", "activo_t", *protocolo["modelos_base"]]]).all().all()
                or not base["activo_t"].gt(0).all()):
            raise ValueError("La base contiene claves duplicadas, valores no finitos o activos no positivos")
        pred, pesos = pronosticar(base, protocolo)
        bandas = intervalos(pred, protocolo)
    evaluacion = pred.loc[pred["anio_objetivo"].isin(protocolo["anios_evaluacion"])]
    candidatos = [*protocolo["m4"]["min_peso_E1"], MEZCLA_FIJA]
    comparadores = [PERSISTENCIA, protocolo["referencia"]]
    larga = evaluacion.melt(id_vars=[*CLAVE, "y_real"], value_vars=[*comparadores, *candidatos],
                             var_name="procedimiento", value_name="y_predicho")
    anual = vi.metricas_anuales(larga)
    por_anio, resumen = vi.comparar(
        anual, larga, [(c, r, "frente a referencia") for c in candidatos for r in comparadores],
    )
    nivel = ["moneda", "modelo_central", "metodo", "nivel"]
    metricas_bandas = dict(n=("cubierto", "size"), cobertura=("cubierto", "mean"),
                           amplitud_media=("amplitud", "mean"), puntuacion_media=("puntuacion", "mean"))
    return {
        "predicciones.csv": pred,
        "pesos.csv": pesos,
        "comparacion_por_anio.csv": por_anio,
        "comparacion_resumen.csv": resumen,
        "intervalos.csv": bandas,
        "intervalos_por_anio.csv": bandas.groupby([*nivel, "anio_objetivo"], as_index=False).agg(**metricas_bandas),
        "intervalos_resumen.csv": bandas.groupby(nivel, as_index=False).agg(**metricas_bandas),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Vuelve a calcular y coteja las salidas.")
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
        print(f"{nombre} · {len(tabla):,} filas {'verificadas' if args.check else 'generadas'}")


if __name__ == "__main__":
    main()
