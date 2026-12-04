"""Calcula R² sobre predicciones publicadas de la validación temporal."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import r2_score


CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
PROTOCOLO = CARPETA / "protocolo.json"
AGRUPACION = ["experimento", "moneda", "procedimiento"]


def cargar_predicciones(experimento, protocolo):
    archivo = RAIZ / experimento["archivo"]
    if sha256(archivo.read_bytes()).hexdigest() != experimento["sha256"]:
        raise ValueError(f"El archivo de predicciones cambió: {archivo}")

    clave = protocolo["clave"]
    columnas = [*clave, "procedimiento", "y_real", "y_predicho"]
    datos = pd.read_csv(archivo, usecols=columnas, dtype={"RPJ": "string"},
                        float_precision="round_trip")
    if datos[columnas].isna().any().any() or datos.duplicated([*clave, "procedimiento"]).any():
        raise ValueError(f"Hay valores faltantes o predicciones duplicadas en {archivo}")
    if not np.isfinite(datos[["y_real", "y_predicho"]].to_numpy()).all():
        raise ValueError(f"Hay valores monetarios no finitos en {archivo}")

    referencia = protocolo["referencia"]
    esperadas = experimento["filas_por_moneda"]
    if set(datos["moneda"]) != set(esperadas):
        raise ValueError(f"Las monedas difieren del protocolo en {archivo}")
    for moneda, por_moneda in datos.groupby("moneda"):
        esperado = por_moneda.loc[por_moneda["procedimiento"].eq(referencia)]
        if (len(esperado) != esperadas[moneda]
                or sorted(esperado["anio_objetivo"].unique()) != protocolo["anios_objetivo"]
                or por_moneda["procedimiento"].nunique() != experimento["procedimientos_por_moneda"]):
            raise ValueError(f"Cohorte o procedimientos distintos del protocolo: {archivo}, {moneda}")
        objetivos_referencia = esperado.set_index(clave)["y_real"].sort_index()
        for procedimiento, filas in por_moneda.groupby("procedimiento"):
            objetivos = filas.set_index(clave)["y_real"].sort_index()
            if not objetivos.equals(objetivos_referencia):
                raise ValueError(f"Filas u objetivos distintos: {archivo}, {moneda}, {procedimiento}")
    return datos.assign(experimento=experimento["nombre"])


def coeficiente(filas):
    if filas["y_real"].nunique() < 2:
        return np.nan
    return float(r2_score(filas["y_real"], filas["y_predicho"], force_finite=False))


def agregar_referencia(tabla, referencia, claves, metricas):
    columnas = {metrica: f"{metrica}_persistencia" for metrica in metricas}
    base = tabla.loc[tabla["procedimiento"].eq(referencia), [*claves, *metricas]]
    resultado = tabla.merge(base.rename(columns=columnas), on=claves, validate="many_to_one")
    for metrica, columna_persistencia in columnas.items():
        resultado[f"delta_{metrica}"] = resultado[metrica] - resultado[columna_persistencia]
    return resultado


def calcular():
    protocolo = json.loads(PROTOCOLO.read_text(encoding="utf-8"))
    datos = pd.concat(
        [cargar_predicciones(experimento, protocolo) for experimento in protocolo["experimentos"]],
        ignore_index=True,
    )
    anual = []
    resumen = []
    for grupo, filas in datos.groupby(AGRUPACION, sort=True):
        identificacion = dict(zip(AGRUPACION, grupo))
        por_anio = [
            {**identificacion, "anio_objetivo": int(anio), "n": len(cohorte), "R2": coeficiente(cohorte)}
            for anio, cohorte in filas.groupby("anio_objetivo", sort=True)
        ]
        anual.extend(por_anio)
        r2_anuales = [resultado["R2"] for resultado in por_anio]
        resumen.append({
            **identificacion, "n": len(filas), "anios": len(por_anio),
            "R2_anual_medio": float(np.mean(r2_anuales)), "R2_concatenado": coeficiente(filas),
        })

    referencia = protocolo["referencia"]
    return {
        "r2_por_anio.csv": agregar_referencia(
            pd.DataFrame(anual), referencia, ["experimento", "moneda", "anio_objetivo"], ["R2"],
        ),
        "r2_resumen.csv": agregar_referencia(
            pd.DataFrame(resumen), referencia, ["experimento", "moneda"],
            ["R2_anual_medio", "R2_concatenado"],
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Coteja los CSV existentes.")
    args = parser.parse_args()
    for nombre, tabla in calcular().items():
        destino = CARPETA / nombre
        contenido = tabla.to_csv(index=False, float_format="%.12g", lineterminator="\n").encode("utf-8")
        if args.check:
            if contenido != destino.read_bytes():
                raise SystemExit(f"Salida distinta: {nombre}")
        else:
            destino.write_bytes(contenido)
        print(f"{nombre}: {len(tabla)} filas {'verificadas' if args.check else 'generadas'}")


if __name__ == "__main__":
    main()
