"""Evalúa 2022–2025 sin reajustar el protocolo ni imputar datos de prueba.

Exige entradas E1 finitas en ambos paneles, activo positivo y FCL base y
objetivo del panel original conciliados con el XML de la SMV. El cotejo XML
acredita el importe. La fecha histórica de publicación se mide por separado.
"""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from mejora_dataset.avance_12_verificacion_predictiva.verificar_prediccion import (
    AVANCE_11, FIN_AJUSTE, INDEX, comparar, metricas, predecir, preparar_paneles,
)
from src import ablacion_variables as ab
from src import alineacion_investigacion as ai
from src import variantes_importancia as vi

CORTEJO_XML = HERE.parent / 'avance_05_resultados/salidas/panel_con_confiabilidad.csv'


def ejecutar():
    historico, documental = preparar_paneles()
    anio = historico.index.get_level_values('anio_objetivo')
    candidatos = historico.loc[(anio > FIN_AJUSTE) & (anio <= 2025)
                               & ~historico.TipoSector.isin(ai.SECTORES_FINANCIEROS)].copy()
    nuevo = documental.loc[candidatos.index]
    variables = vi.variantes()['E1'] + ['ActivoTotal']
    fcl_t = ab.fcl_t(candidatos)
    cobertura = candidatos.index.to_frame(index=False)
    cobertura['RPJ'] = cobertura.RPJ.astype('string')
    cobertura['objetivo_y_moneda'] = (candidatos.utilizable_supervisado
                                     & np.isfinite(candidatos.objetivo_fcl_t1)).to_numpy()
    cobertura['entradas_completas'] = (
        np.isfinite(candidatos[variables].to_numpy(dtype=float, na_value=np.nan)).all(axis=1)
        & np.isfinite(nuevo[variables].to_numpy(dtype=float, na_value=np.nan)).all(axis=1)
        & candidatos.ActivoTotal.gt(0) & nuevo.ActivoTotal.gt(0)
        & np.isfinite(fcl_t) & np.isfinite(ab.fcl_t(nuevo))
    ).to_numpy()

    clave = INDEX[:-1]
    xml = pd.read_csv(CORTEJO_XML, usecols=clave + ['FCL_conciliado_SMV'],
                      dtype={'RPJ': 'string'}, float_precision='round_trip').set_index(clave).FCL_conciliado_SMV
    llaves = pd.MultiIndex.from_frame(cobertura[clave])
    siguientes = pd.MultiIndex.from_frame(cobertura[clave].assign(Ejercicio=cobertura.anio_objetivo))
    cobertura['fcl_xml_coincide'] = (
        np.isclose(fcl_t.to_numpy(dtype=float), xml.reindex(llaves).to_numpy(dtype=float), rtol=0, atol=1e-7)
        & np.isclose(candidatos.objetivo_fcl_t1.to_numpy(dtype=float),
                     xml.reindex(siguientes).to_numpy(dtype=float), rtol=0, atol=1e-7)
    )
    cobertura['incluido'] = cobertura[['objetivo_y_moneda', 'entradas_completas', 'fcl_xml_coincide']].all(axis=1)
    fechas = pd.read_csv(AVANCE_11 / 'salidas/muestra_historica.csv', dtype={'RPJ': 'string'}, usecols=INDEX)
    cobertura['en_muestra_documental'] = pd.MultiIndex.from_frame(cobertura[INDEX]).isin(
        pd.MultiIndex.from_frame(fechas[INDEX]))

    toma = cobertura.incluido.to_numpy()
    muestra = cobertura.loc[toma, INDEX + ['en_muestra_documental']].assign(
        fcl_t=fcl_t.to_numpy()[toma], fcl_objetivo=candidatos.objetivo_fcl_t1.to_numpy()[toma],
    )
    with threadpool_limits(limits=1):
        pred, _ = predecir(historico, documental, muestra)
    resumen = metricas(pred, ['Moneda'])
    comparaciones = comparar(resumen).replace('persistencia_documentada', 'persistencia_xml')
    return dict(cobertura=cobertura, predicciones=pred.rename(columns={'persistencia_documentada': 'persistencia_xml'}),
                metricas=resumen.replace('persistencia_documentada', 'persistencia_xml'),
                comparaciones=comparaciones)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    tablas = ejecutar()
    destino = HERE / 'salidas_ampliadas'
    if not args.check:
        destino.mkdir(exist_ok=True)
    for nombre, tabla in tablas.items():
        archivo = destino / f'{nombre}.csv'
        contenido = tabla.to_csv(index=False).encode()
        if args.check:
            if archivo.read_bytes() != contenido:
                raise SystemExit(f'Salida distinta: {archivo.name}')
        else:
            archivo.write_bytes(contenido)
    print(tablas['metricas'].round(2).to_string(index=False))


if __name__ == '__main__':
    main()
