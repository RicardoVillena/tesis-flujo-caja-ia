"""Integra versiones fechadas y evalúa una combinación temporal de pronósticos."""

import argparse
import hashlib
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from mejora_dataset.avance_01.verificar_dataset_smv import SECTORES_FINANCIEROS
from mejora_dataset.avance_05_resultados.auditar_dataset import KEY, RAW, auditar_dataset
from mejora_dataset.avance_05_resultados.evaluar_mejora import PROCEDIMIENTO
from mejora_dataset.avance_07_versiones_historicas.construir_versiones import CATALOGO, ESTADOS_SMV, conciliar_serie
from mejora_dataset.avance_09_ampliacion.ampliar_muestra import conciliar_fcl
from src import ablacion_variables as ab
from src import comparacion_modelos as cm
from src import experimento_final as ef
from src import variantes_importancia as vi
from src.feature_engineering import build_features

MACRO = 'inflacion_lima_dic_dic_pct'
INDEX = KEY + ['anio_objetivo']
RELATIVO = 'relativa|boosting_abs:E1'
FLUJOS = ['FCO', 'CAPEX_reportado', 'FCL_preliminar']
COMPARACIONES = (
    ('ensamble_documental', 'sprint_09'),
    ('ensamble_documental', 'persistencia'),
    ('ensamble_original', 'sprint_09'),
    ('ensamble_documental', 'ensamble_original'),
    ('anclado_original', 'sprint_09'),
    ('anclado_documental', 'sprint_09'),
    ('anclado_documental', 'anclado_original'),
)
EXPERTOS = ('persistencia', 'mediana_empresa', 'media', 'correccion', 'relativo', 'directo')


def construir_dataset(original, panel, publicaciones_adicionales=()):
    publicados = pd.concat([
        pd.read_csv(ESTADOS_SMV, dtype={'RPJ': 'string'}),
        pd.read_csv(ESTADOS_SMV.parent.parent / 'avance_08_muestra_historica/publicaciones_adicionales.csv',
                    dtype={'RPJ': 'string'}),
    ], ignore_index=True)
    publicados = (publicados.sort_values('fecha_publicacion_version', kind='stable')
                  .drop_duplicates(KEY).dropna(subset=['FCO', 'CAPEX_reportado']))
    publicados = publicados[KEY + ['fecha_publicacion_version', 'id_version', 'aviso_publicacion',
                                    'estados_smv', 'FCO', 'CAPEX_reportado']].rename(columns={
        'estados_smv': 'estados_financieros', 'FCO': 'FCO_fuente', 'CAPEX_reportado': 'CAPEX_fuente',
    }).assign(divisor_a_miles=1)
    rutas = (HERE.parent / 'avance_09_ampliacion/publicaciones_fcl.csv', *publicaciones_adicionales)
    publicados = pd.concat([publicados, *(pd.read_csv(ruta, dtype={'RPJ': 'string'}) for ruta in rutas)],
                           ignore_index=True)
    cotejo = conciliar_fcl(publicados, original)
    documentados = cotejo.loc[cotejo.FCL_publicado_al_corte.notna()].copy()
    documentados['FCO_documentado'] = documentados.FCO_fuente / documentados.divisor_a_miles
    documentados['CAPEX_reportado_documentado'] = documentados.CAPEX_fuente / documentados.divisor_a_miles
    columnas = KEY + ['FCO_documentado', 'CAPEX_reportado_documentado', 'FCL_publicado_al_corte',
                      'fecha_publicacion_version', 'id_version', 'estados_financieros', 'aviso_publicacion']
    derivado = panel.merge(documentados[columnas], on=KEY, how='left', validate='one_to_one')
    elegido = derivado.FCL_publicado_al_corte.notna()
    derivado['FCO_para_estudio'] = derivado.FCO_documentado.where(elegido, derivado.FCO)
    derivado['CAPEX_para_estudio'] = derivado.CAPEX_reportado_documentado.where(elegido, derivado.CAPEX_reportado)
    derivado['FCL_para_estudio'] = derivado.FCL_publicado_al_corte.where(elegido, derivado.FCL_preliminar)
    derivado['usa_version_financiera_fechada'] = elegido
    derivado['FCL_recuperado_avance_05'] = derivado.FCL_preliminar
    derivado = derivado.merge(original[KEY + FLUJOS].rename(
        columns={c: f'{c}_panel_original' for c in FLUJOS}), on=KEY, validate='one_to_one')

    macro = pd.read_csv(ROOT / 'data/processed/macroeconomia_peru_2005_2025.csv',
                        float_precision='round_trip').rename(columns={'anio': 'Ejercicio'})
    versiones = conciliar_serie(macro, pd.read_csv(CATALOGO, float_precision='round_trip'))
    for var, serie in versiones.groupby('variable'):
        conservar = ['valor_historico_al_corte', 'fecha_publicacion_version', 'fuente']
        nombres = dict(zip(conservar, (f'{var}_publicado', f'{var}_fecha', f'{var}_fuente')))
        serie = serie.loc[serie.valor_historico_al_corte.notna(), ['Ejercicio'] + conservar]
        derivado = derivado.merge(serie.rename(columns=nombres), on='Ejercicio', how='left',
                                  validate='many_to_one')
    pd.testing.assert_frame_equal(derivado[KEY], panel[KEY])
    diferentes = elegido & derivado.FCL_preliminar.ne(derivado.FCL_para_estudio)
    conteos = pd.DataFrame([
        ('Filas', len(original), len(derivado)),
        ('FCO con valor', original.FCO.notna().sum(), derivado.FCO_para_estudio.notna().sum()),
        ('CAPEX con valor', original.CAPEX_reportado.notna().sum(), derivado.CAPEX_para_estudio.notna().sum()),
        ('FCL con valor', original.FCL_preliminar.notna().sum(), derivado.FCL_para_estudio.notna().sum()),
        ('FCL documentados al corte incorporados al derivado', 0, elegido.sum()),
        ('FCL fechados que difieren del recuperado del Avance 05', 0, diferentes.sum()),
        ('Inflación con publicación al corte incorporada al derivado', 0, derivado[f'{MACRO}_publicado'].notna().sum()),
    ], columns=['indicador', 'panel_original', 'panel_documental'])
    return derivado, cotejo, conteos


def pronosticos(tr, va, columnas):
    base = ef.base_t(va, ef.respaldo(tr))
    historia = va[['FCL_preliminar_lag1', 'FCL_preliminar_lag2']].assign(actual=ab.fcl_t(va))
    mediana = historia.median(axis=1).fillna(base)
    cfg = ef.rejillas()['boosting_abs'][0]
    activos = tr.ActivoTotal.loc[tr.ActivoTotal.gt(0)]
    piso = activos.quantile(0.1)
    tr_rel = tr.assign(ActivoTotal=tr.ActivoTotal.clip(lower=piso))
    va_rel = va.assign(ActivoTotal=va.ActivoTotal.clip(lower=piso))
    correccion, _, _ = ef.ajustar_predecir('persistencia', 'boosting_abs', columnas, cfg, tr, va)
    relativo, _, _ = ef.ajustar_predecir('relativa', 'boosting_abs', columnas, cfg, tr_rel, va_rel)
    directo, _, _ = ef.ajustar_predecir('directa', 'boosting_abs', columnas, cfg, tr, va)
    return pd.DataFrame(dict(zip(EXPERTOS, [base, mediana, ef.respaldo(tr), correccion, relativo, directo])),
                        index=va.index)


def elegir_combinacion(pasado, columnas):
    predicciones = [(pronosticos(tr, va, columnas), va.objetivo_fcl_t1)
                    for _, tr, va in cm.cortes_internos(pasado)]
    candidatos = [(x, x, 1.0) for x in EXPERTOS] + [
        (a, b, w) for a, b in itertools.combinations(EXPERTOS, 2) for w in (0.25, 0.50, 0.75)
    ]
    errores = [
        np.mean([ab.metricas(y, w * pred[a] + (1 - w) * pred[b])['RMSE']
                 for pred, y in predicciones])
        for a, b, w in candidatos
    ]
    minimo = min(errores)
    i = next(i for i, valor in enumerate(errores) if valor <= minimo * (1 + cm.EMPATE_REL))
    return *candidatos[i], errores[i]


def evaluar(original, documental):
    cols = vi.variantes()['E0'] + [f'{MACRO}_publicado']
    historico, _, _ = build_features(original)
    trabajo = documental[original.columns].copy()
    trabajo['FCO'] = documental.FCO_para_estudio
    trabajo['CAPEX_reportado'] = documental.CAPEX_para_estudio
    trabajo['FCL_preliminar'] = documental.FCL_para_estudio
    nuevo, _, _ = build_features(trabajo)
    inflacion = documental.set_index(KEY)[f'{MACRO}_publicado']
    for datos in (historico, nuevo):
        datos[f'{MACRO}_publicado'] = inflacion.reindex(pd.MultiIndex.from_frame(datos[KEY])).to_numpy()
    cols_e1 = vi.variantes()['E1']
    cols_macro = vi.bloques()['macroeconomico']
    integrado = pd.read_csv(ROOT / 'data/processed/panel_financiero_macro_bursatil.csv',
                            usecols=KEY + cols_macro, dtype={'RPJ': 'string'},
                            float_precision='round_trip').set_index(KEY)
    nuevo[cols_macro] = integrado.reindex(pd.MultiIndex.from_frame(nuevo[KEY])).to_numpy()
    comparables = historico.utilizable_supervisado & (
        ~historico.TipoSector.isin(SECTORES_FINANCIEROS)) & historico.anio_objetivo.le(max(vi.ANIOS_EXTERNOS))
    pd.testing.assert_frame_equal(historico[INDEX], nuevo[INDEX])
    # Conservar el universo y todas las etiquetas históricas, incluso en selección interna.
    nuevo['objetivo_fcl_t1'] = historico.objetivo_fcl_t1
    historico, nuevo = historico.loc[comparables], nuevo.loc[comparables]
    publicados = pd.read_csv(ef.OUT / 'predicciones.csv', dtype={'RPJ': 'string'}).rename(columns={'moneda': 'Moneda'})
    referencias = (publicados.loc[publicados.procedimiento.isin([PROCEDIMIENTO, 'persistencia', RELATIVO])]
                   .pivot(index=INDEX, columns='procedimiento', values='y_predicho')
                   .rename(columns={PROCEDIMIENTO: 'sprint_09', RELATIVO: 'relativo_publicado'}))
    cfg_rel = pd.read_csv(ef.OUT / 'configuraciones_seleccionadas.csv')
    cfg_rel = cfg_rel.query("formulacion == 'relativa' and modelo == 'boosting_abs' and variante == 'E1'")
    cfg_rel = cfg_rel.set_index(['moneda', 'anio_externo']).configuracion
    anterior = publicados.loc[publicados.procedimiento.eq(PROCEDIMIENTO)].set_index(INDEX)
    exterior = historico.loc[historico.anio_objetivo.isin(vi.ANIOS_EXTERNOS)]
    pd.testing.assert_index_equal(exterior.set_index(INDEX).index.sort_values(), anterior.index.sort_values())
    pred, seleccion = [], []
    for (moneda, anio), va in exterior.groupby(['Moneda', 'anio_objetivo']):
        pasado = historico.Moneda.eq(moneda) & historico.anio_objetivo.lt(anio)
        llaves = pd.MultiIndex.from_frame(va[INDEX])
        pd.testing.assert_series_equal(
            va.objetivo_fcl_t1.reset_index(drop=True), anterior.loc[llaves, 'y_real'].reset_index(drop=True),
            check_names=False, check_dtype=False)
        resultado = va[INDEX + ['objetivo_fcl_t1']].copy()
        resultado[['sprint_09', 'persistencia']] = referencias.loc[llaves, ['sprint_09', 'persistencia']].to_numpy()
        for nombre, datos in [('ensamble_original', historico), ('ensamble_documental', nuevo)]:
            tr = datos.loc[pasado]
            a, b, w, rmse = elegir_combinacion(tr, cols)
            p = pronosticos(tr, datos.loc[va.index], cols)
            resultado[nombre] = w * p[a] + (1 - w) * p[b]
            seleccion.append(dict(Moneda=moneda, anio_objetivo=anio, candidato=nombre, n_entrenamiento=len(tr),
                                  primer_pronostico=a, segundo_pronostico=b, peso_primero=w, rmse_interno=rmse))
        configuracion = json.loads(cfg_rel.at[(moneda, anio)])
        relativo, _, _ = ef.ajustar_predecir('relativa', 'boosting_abs', cols_e1, configuracion,
                                             nuevo.loc[pasado], nuevo.loc[va.index])
        resultado['anclado_original'] = (
            0.75 * resultado.sprint_09 + 0.25 * referencias.loc[llaves, 'relativo_publicado'].to_numpy())
        resultado['anclado_documental'] = 0.75 * resultado.sprint_09 + 0.25 * relativo
        pred.append(resultado)
    return pd.concat(pred, ignore_index=True), pd.DataFrame(seleccion)


def medir(pred):
    modelos = list(dict.fromkeys(c for par in COMPARACIONES for c in par))
    anual = pd.DataFrame([dict(Moneda=moneda, anio_objetivo=anio, modelo=m,
                               **ab.metricas(g.objetivo_fcl_t1, g[m]))
                          for (moneda, anio), g in pred.groupby(['Moneda', 'anio_objetivo']) for m in modelos])
    filas = []
    for moneda, grupo in anual.groupby('Moneda'):
        tabla = grupo.pivot(index='anio_objetivo', columns='modelo', values=['RMSE', 'MAE'])
        for candidato, referencia in COMPARACIONES:
            for metrica in ('RMSE', 'MAE'):
                antes, despues = tabla[metrica][referencia], tabla[metrica][candidato]
                reduccion = antes.mean() - despues.mean()
                filas.append(dict(Moneda=moneda, candidato=candidato, referencia=referencia, metrica=metrica,
                                  antes=antes.mean(), despues=despues.mean(), reduccion=reduccion,
                                  reduccion_pct=100 * reduccion / antes.mean() if antes.mean() else np.nan,
                                  anios_mejorados=int(despues.lt(antes).sum()), anios=len(antes)))
    return anual, pd.DataFrame(filas)


def ejecutar(destino, comprobar=False):
    huella = hashlib.sha256(RAW.read_bytes()).hexdigest()
    original = pd.read_csv(RAW, dtype={'RPJ': 'string', 'RUC': 'string'}, float_precision='round_trip')
    documental, cotejo, conteos = construir_dataset(original, auditar_dataset()['panel_recuperado'])
    with threadpool_limits(limits=1):
        pred, seleccion = evaluar(original, documental)
    anual, resumen = medir(pred)
    if hashlib.sha256(RAW.read_bytes()).hexdigest() != huella:
        raise ValueError('El panel original cambió')
    archivos = {'panel_documental.csv': documental, 'cotejo_versiones.csv': cotejo, 'cobertura.csv': conteos,
                'predicciones_pareadas.csv': pred, 'seleccion_interna.csv': seleccion,
                'metricas_anuales.csv': anual, 'comparacion_errores.csv': resumen}
    if not comprobar:
        destino.mkdir(parents=True, exist_ok=True)
    for nombre, tabla in archivos.items():
        archivo = destino / nombre
        contenido = tabla.to_csv(index=False).encode()
        if comprobar:
            if archivo.read_bytes() != contenido:
                raise ValueError(f'Salida distinta: {archivo.name}')
        else:
            archivo.write_bytes(contenido)
    return resumen


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    resumen = ejecutar(HERE / 'salidas', args.check)
    print(resumen.round(4).to_string(index=False))
    if args.check:
        print('CHECK OK')


if __name__ == '__main__':
    main()
