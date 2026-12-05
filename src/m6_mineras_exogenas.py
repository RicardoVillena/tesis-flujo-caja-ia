"""M6. Separación de mineras y precios de materias primas (protocolo preregistrado en 6b2669a).

Ver reports/mejoras_metodologicas/m6_mineras_exogenas/PROTOCOLO.md. Variantes G0/G1/S0/S1 y techos con
oráculo, con boosting E1 y Ridge E1, configuraciones fijas del Sprint 09 y la misma regla frente a E1.

Uso, desde la raíz:  python -m src.m6_mineras_exogenas [--check]
"""
import argparse
import hashlib
import json

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from src import ablacion_variables as ab
from src import experimento_final as ef
from src import variantes_importancia as vi
from src.alineacion_investigacion import SECTORES_FINANCIEROS

OUT = ab.ROOT / 'reports/mejoras_metodologicas/m6_mineras_exogenas'
SALIDAS = OUT / 'salidas'
PANEL = ab.ROOT / 'data/processed/panel_financiero_macro_bursatil.csv'
E1 = 'persistencia|boosting_abs:E1'
RIDGE = 'persistencia|ridge:E1'
MODELOS = {'boosting': 'boosting_abs', 'ridge': 'ridge'}
REFERENCIA_ALGORITMO = {'boosting': E1, 'ridge': RIDGE}
EXO_T = ['var_precio_t', 'exposicion_precio_t']
EXO_ORACULO = ['var_precio_t1', 'exposicion_precio_t1']
VARIANTES = {'G0': (False, []), 'G1': (False, EXO_T), 'S0': (True, []), 'S1': (True, EXO_T),
             'G1_oraculo': (False, EXO_T + EXO_ORACULO), 'S1_oraculo': (True, EXO_T + EXO_ORACULO)}


def cargar_protocolo():
    protocolo = json.loads((OUT / 'protocolo.json').read_text(encoding='utf-8'))
    for archivo, valor in protocolo['fuentes_sha256'].items():
        if hashlib.sha256((ab.ROOT / archivo).read_bytes()).hexdigest() != valor:
            raise ValueError(f'Cambió la fuente del protocolo: {archivo}')
    return protocolo


def precios(protocolo):
    hoja = pd.read_excel(OUT / 'fuente/CMO-Historical-Data-Annual.xlsx', sheet_name=protocolo['hoja_precios'], header=None)
    encabezado = hoja.iloc[6].tolist()
    tabla = hoja.iloc[8:].rename(columns=dict(enumerate(encabezado))).rename(columns={encabezado[0]: 'anio'})
    tabla = tabla.loc[pd.to_numeric(tabla.anio, errors='coerce').notna()]
    tabla['anio'] = tabla.anio.astype(int)
    return tabla.set_index('anio')


def anadir_exogenas(datos, protocolo):
    mapa = pd.read_csv(OUT / 'mapeo_materias_primas.csv', dtype={'RPJ': str}).set_index('RPJ').materia_prima.dropna()
    p = precios(protocolo)
    datos = datos.copy()
    datos['materia_prima'] = datos.RPJ.map(mapa)
    datos['minera'] = datos.TipoSector.eq(protocolo['sector_minero'])

    def precio(desfase):
        return np.array([float(p.at[t + desfase, c]) if isinstance(c, str) else np.nan
                         for t, c in zip(datos.Ejercicio, datos.materia_prima)])
    con = datos.materia_prima.notna().to_numpy()
    datos['var_precio_t'] = np.where(con, np.log(precio(0) / precio(-1)), 0.0)
    datos['var_precio_t1'] = np.where(con, np.log(precio(1) / precio(0)), 0.0)
    for v in ('t', 't1'):
        datos[f'exposicion_precio_{v}'] = datos[f'var_precio_{v}'] * datos.TotalIngreso.where(con, 0.0)
    assert np.isfinite(datos.loc[con, ['var_precio_t', 'var_precio_t1']]).all().all()
    return datos


def cargar(protocolo):
    datos = pd.read_csv(PANEL, dtype={'RPJ': str})
    datos = datos.loc[datos.Ejercicio.lt(max(protocolo['anios_objetivo']))]
    datos = ab.separar_entrenamiento(datos)
    datos = datos.loc[~datos.TipoSector.isin(SECTORES_FINANCIEROS)].sort_index()
    configs = pd.read_csv(ef.OUT / 'configuraciones_seleccionadas.csv')
    configs = configs.loc[configs.formulacion.eq('persistencia') & configs.variante.eq('E1')]
    configs = configs.set_index(['moneda', 'anio_externo', 'modelo']).configuracion.map(json.loads)
    publicadas = pd.read_csv(ef.OUT / 'predicciones.csv', dtype={'RPJ': str}, float_precision='round_trip')
    publicadas = publicadas.loc[publicadas.procedimiento.isin(['persistencia', E1, RIDGE])]
    return anadir_exogenas(datos, protocolo), configs, publicadas


def predecir(modelo, columnas, config, pasado, externo):
    return ef.ajustar_predecir('persistencia', modelo, columnas, config, pasado, externo)[0]


def ejecutar(datos, configs, protocolo):
    base = vi.variantes()['E1']
    minimo = protocolo['minimo_filas_subgrupo']
    filas, respaldos, pliegues = [], [], []
    for moneda, bloque in datos.groupby('Moneda'):
        for anio in protocolo['anios_objetivo']:
            pasado = bloque.loc[bloque.anio_objetivo.lt(anio)]
            externo = bloque.loc[bloque.anio_objetivo.eq(anio)]
            assert pasado.anio_objetivo.max() < anio and len(externo)
            pliegues.append(dict(moneda=moneda, anio_externo=anio, n_entrenamiento=len(pasado),
                                 n_entrenamiento_mineras=int(pasado.minera.sum()), n_evaluacion=len(externo),
                                 n_evaluacion_mineras=int(externo.minera.sum())))
            persistencia = ef.base_t(externo, ef.respaldo(pasado)).to_numpy()
            filas.append(externo[vi.IDENT].assign(moneda=moneda, procedimiento='persistencia', y_real=externo.objetivo_fcl_t1,
                                                  y_predicho=persistencia, minera=externo.minera.to_numpy()))
            for algoritmo, modelo in MODELOS.items():
                cfg = configs.loc[moneda, anio, modelo]
                for codigo, (separado, extra) in VARIANTES.items():
                    columnas = base + extra
                    pred = predecir(modelo, columnas, cfg, pasado, externo)
                    if separado:
                        for es_minera in (True, False):
                            tr, va = pasado.loc[pasado.minera.eq(es_minera)], externo.minera.eq(es_minera).to_numpy()
                            if not va.any():
                                continue
                            if len(tr) >= minimo:
                                pred[va] = predecir(modelo, columnas, cfg, tr, externo.loc[va])
                            else:
                                respaldos.append(dict(moneda=moneda, anio_externo=anio, algoritmo=algoritmo, variante=codigo,
                                                      subgrupo='mineras' if es_minera else 'no_mineras', n_entrenamiento=len(tr),
                                                      filas_con_modelo_general=int(va.sum())))
                    filas.append(externo[vi.IDENT].assign(moneda=moneda, procedimiento=f'{algoritmo}_{codigo}',
                                                          y_real=externo.objetivo_fcl_t1, y_predicho=pred,
                                                          minera=externo.minera.to_numpy()))
    return pd.concat(filas, ignore_index=True), pd.DataFrame(respaldos), pd.DataFrame(pliegues)


def verificar_reproduccion(pred, publicadas):
    for nuevo, viejo in (('persistencia', 'persistencia'), ('boosting_G0', E1), ('ridge_G0', RIDGE)):
        a = pred.loc[pred.procedimiento.eq(nuevo)].set_index(['moneda', 'id_fila']).sort_index()
        b = publicadas.loc[publicadas.procedimiento.eq(viejo)].set_index(['moneda', 'id_fila']).sort_index()
        assert a.index.equals(b.index), nuevo
        np.testing.assert_allclose(a.y_predicho, b.y_predicho, rtol=1e-9, atol=1e-6, err_msg=nuevo)


def pares():
    salida = []
    for algoritmo, referencia in (('boosting', 'boosting_G0'), ('ridge', 'ridge_G0')):
        for codigo in VARIANTES:
            candidato = f'{algoritmo}_{codigo}'
            if candidato != 'boosting_G0':
                salida.append((candidato, 'boosting_G0', 'frente_a_E1'))
            if candidato != referencia:
                salida.append((candidato, referencia, f'frente_a_{algoritmo}_G0'))
            salida.append((candidato, 'persistencia', 'frente_a_persistencia'))
    return salida


def comparar(pred):
    anual = vi.metricas_anuales(pred)
    por_anio, resumen = vi.comparar(anual, pred, pares())
    return anual, por_anio, resumen


def run(check=False):
    protocolo = cargar_protocolo()
    datos, configs, publicadas = cargar(protocolo)
    with threadpool_limits(limits=1):
        pred, respaldos, pliegues = ejecutar(datos, configs, protocolo)
    verificar_reproduccion(pred, publicadas)
    assert pred.groupby('procedimiento').size().nunique() == 1 and np.isfinite(pred.y_predicho).all()
    anual, por_anio, resumen = comparar(pred)
    excluida = {}
    persist = pred.loc[pred.procedimiento.eq('persistencia')]
    sse = ((persist.y_predicho - persist.y_real) ** 2).groupby([persist.moneda, persist.RPJ]).sum()
    for moneda in sse.index.get_level_values(0).unique():
        excluida[moneda] = sse.loc[moneda].idxmax()
    sin_dominante = pred.loc[[r != excluida[m] for m, r in zip(pred.moneda, pred.RPJ)]]
    _, _, resumen_sin = comparar(sin_dominante)
    resumen_sin.insert(0, 'emisora_excluida', resumen_sin.moneda.map(excluida))
    mineras = pred.loc[pred.minera].groupby(['procedimiento', 'moneda']).apply(
        lambda g: pd.Series(ab.metricas(g.y_real, g.y_predicho)), include_groups=False).reset_index()
    exogenas = datos.loc[datos.materia_prima.notna(), [*vi.IDENT, 'Moneda', 'NombreEmpresa', 'materia_prima',
                                                        *EXO_T, *EXO_ORACULO]]
    tablas = {'predicciones': pred.drop(columns='minera'), 'metricas_anuales': anual, 'comparaciones_anuales': por_anio,
              'comparaciones_resumen': resumen, 'comparaciones_sin_emisora_dominante': resumen_sin,
              'metricas_solo_mineras': mineras, 'pliegues': pliegues, 'respaldos_subgrupo': respaldos,
              'variables_exogenas': exogenas}
    SALIDAS.mkdir(parents=True, exist_ok=True)
    for nombre, tabla in tablas.items():
        ruta = SALIDAS / f'{nombre}.csv'
        escrito = tabla.to_csv(index=False, float_format='%.15g').encode()
        if check:
            if ruta.read_bytes() != escrito:
                raise ValueError(f'No se reprodujo {ruta.name}')
        else:
            ruta.write_bytes(escrito)
    return tablas


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Reentrena y verifica las tablas sin reescribirlas')
    args = parser.parse_args()
    print(f'M6: {len(run(args.check))} tablas {"verificadas" if args.check else "escritas"}.')
