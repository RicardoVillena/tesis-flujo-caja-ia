"""Verifica el pronóstico 75/25 en los pares históricos documentados."""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from threadpoolctl import threadpool_limits

from mejora_dataset.avance_10_datos_prediccion.estudio import (
    INDEX, RAW, auditar_dataset, construir_dataset,
)
from src import ablacion_variables as ab
from src import alineacion_investigacion as ai
from src import experimento_final as ef
from src import variantes_importancia as vi
from src.feature_engineering import build_features

AVANCE_11 = HERE.parent / 'avance_11_verificacion_historica'
FIN_AJUSTE = 2021
PESO_REFERENCIA = 0.75
MODELOS = ('persistencia_documentada', 'referencia_E1', 'combinacion_original', 'combinacion_documental')
CONTRASTES = (
    ('combinacion_original', 'referencia_E1'),
    ('combinacion_documental', 'referencia_E1'),
    ('combinacion_documental', 'combinacion_original'),
    ('combinacion_documental', 'persistencia_documentada'),
    ('referencia_E1', 'persistencia_documentada'),
)


def preparar_paneles(incluir_documentacion=False):
    tipos = {'RPJ': 'string', 'RUC': 'string'}
    original = pd.read_csv(RAW, dtype=tipos, float_precision='round_trip')
    integrado = ROOT / 'data/processed/panel_financiero_macro_bursatil.csv'
    historico = pd.read_csv(integrado, dtype=tipos, float_precision='round_trip').set_index(INDEX)
    documental, _, _ = construir_dataset(original, auditar_dataset()['panel_recuperado'],
                                        (AVANCE_11 / 'publicaciones_fcl.csv',))
    trabajo = documental[original.columns].assign(
        FCO=documental.FCO_para_estudio,
        CAPEX_reportado=documental.CAPEX_para_estudio,
        FCL_preliminar=documental.FCL_para_estudio,
    )
    nuevo, _, _ = build_features(trabajo)
    nuevo = nuevo.set_index(INDEX)
    pd.testing.assert_index_equal(historico.index, nuevo.index)
    macro = vi.bloques()['macroeconomico']
    nuevo[macro] = historico[macro]
    nuevo['objetivo_fcl_t1'] = historico.objetivo_fcl_t1
    if incluir_documentacion:
        return historico, nuevo, documental
    return historico, nuevo


def predecir(historico, nuevo, muestra):
    configs = pd.read_csv(ef.OUT / 'configuraciones_seleccionadas.csv')
    configs = configs.loc[configs.anio_externo.eq(FIN_AJUSTE) & configs.modelo.eq('boosting_abs')
                          & configs.variante.eq('E1')].set_index(['moneda', 'formulacion']).configuracion
    entrenamiento = ab.separar_entrenamiento(historico.reset_index())
    entrenamiento = entrenamiento.loc[ai.clasificar_poblacion(entrenamiento).no_financiera].set_index(INDEX)
    columnas = vi.variantes()['E1']
    resultados, ajustes = [], []
    for moneda, casos in muestra.groupby('Moneda'):
        llaves = pd.MultiIndex.from_frame(casos[INDEX])
        tr = entrenamiento.loc[entrenamiento.index.get_level_values('Moneda') == moneda]
        va, va_doc = historico.loc[llaves], nuevo.loc[llaves]
        config_ref = json.loads(configs.at[(moneda, 'persistencia')])
        config_rel = json.loads(configs.at[(moneda, 'relativa')])
        ref, _, _ = ef.ajustar_predecir('persistencia', 'boosting_abs', columnas, config_ref, tr, va)
        rel, _, _ = ef.ajustar_predecir('relativa', 'boosting_abs', columnas, config_rel, tr, va)
        rel_doc, _, _ = ef.ajustar_predecir('relativa', 'boosting_abs', columnas, config_rel,
                                          nuevo.loc[tr.index], va_doc)
        w = PESO_REFERENCIA
        resultados.append(casos.assign(
            persistencia_documentada=casos.fcl_t, referencia_E1=ref,
            relativo_original=rel, relativo_documental=rel_doc,
            combinacion_original=w * ref + (1 - w) * rel,
            combinacion_documental=w * ref + (1 - w) * rel_doc,
        ))
        ajustes.append(dict(Moneda=moneda, n_ajuste=len(tr), anio_maximo_ajuste=max(
            tr.index.get_level_values('anio_objetivo')), configuracion_referencia=json.dumps(config_ref),
            configuracion_relativa=json.dumps(config_rel), peso_referencia=w))
    return pd.concat(resultados, ignore_index=True), pd.DataFrame(ajustes)


def metricas(pred, grupos):
    return pd.DataFrame([
        dict(zip(grupos, llaves, strict=True), modelo=modelo, **ab.metricas(casos.fcl_objetivo, casos[modelo]))
        for llaves, casos in pred.groupby(grupos)
        for modelo in MODELOS
    ])


def comparar(resumen):
    filas = []
    for moneda, grupo in resumen.groupby('Moneda'):
        medidas = grupo.set_index('modelo')
        for candidato, referencia in CONTRASTES:
            for indicador in ('RMSE', 'MAE'):
                antes, despues = medidas.loc[[referencia, candidato], indicador]
                filas.append(dict(Moneda=moneda, n=grupo.n.iloc[0], candidato=candidato, referencia=referencia,
                                  metrica=indicador, antes=antes, despues=despues,
                                  variacion_pct=(100 * (despues - antes) / antes if antes else None)))
    return pd.DataFrame(filas)


def ejecutar():
    muestra = pd.read_csv(AVANCE_11 / 'salidas/muestra_historica.csv', dtype={'RPJ': 'string'})
    muestra = muestra.loc[muestra.anio_objetivo.between(FIN_AJUSTE + 1, 2025)].copy()
    if (muestra.duplicated(INDEX).any() or muestra.fcl_objetivo.isna().any()
            or not muestra.fecha_publicacion_fcl_objetivo.gt(muestra.fecha_corte).all()
            or not muestra.fecha_publicacion_fcl_t.le(muestra.fecha_corte).all()
            or not muestra.fecha_publicacion_inflacion.le(muestra.fecha_corte).all()):
        raise ValueError('La muestra contiene claves, objetivos o fechas incompatibles')
    historico, nuevo = preparar_paneles()
    with threadpool_limits(limits=1):
        pred, ajustes = predecir(historico, nuevo, muestra)
    archivado = historico.loc[pd.MultiIndex.from_frame(pred[INDEX]), 'objetivo_fcl_t1']
    pred.insert(len(muestra.columns), 'fcl_objetivo_archivado', archivado.to_numpy())
    for modelo in MODELOS:
        pred[f'error_absoluto_{modelo}'] = (pred[modelo] - pred.fcl_objetivo).abs()
    resumen = metricas(pred, ['Moneda'])
    return dict(predicciones=pred, ajustes=ajustes, metricas=resumen, comparaciones=comparar(resumen),
                metricas_por_anio=metricas(pred, ['Moneda', 'anio_objetivo']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Regenera y coteja las salidas guardadas')
    args = parser.parse_args()
    tablas = ejecutar()
    destino = HERE / 'salidas'
    if not args.check:
        destino.mkdir(exist_ok=True)
    for nombre, tabla in tablas.items():
        archivo = destino / f'{nombre}.csv'
        contenido = tabla.to_csv(index=False).encode()
        if args.check:
            if contenido != archivo.read_bytes():
                raise SystemExit(f'Salida distinta: {archivo.name}')
        else:
            archivo.write_bytes(contenido)
    print(tablas['metricas'].round(2).to_string(index=False))


if __name__ == '__main__':
    main()
