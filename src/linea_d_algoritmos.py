"""Línea D. Boosting robusto y combinaciones convexas con evaluación cronológica."""

import argparse
import hashlib
from itertools import product
import json
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.compose import TransformedTargetRegressor
from sklearn.exceptions import ConvergenceWarning
from sklearn.impute import SimpleImputer
from sklearn.linear_model import HuberRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from src import ablacion_variables as ab
from src import comparacion_modelos as cm
from src import experimento_final as ef
from src import variantes_importancia as vi
from src.alineacion_investigacion import SECTORES_FINANCIEROS
from src.linea_b_feature_engineering import RELATIVAS, medir, tabla_pred

OUT = ab.ROOT / 'reports/mejoras_metodologicas/linea_d_algoritmos'
PANEL = ab.ROOT / 'data/processed/panel_financiero_macro_bursatil.csv'
C3 = ab.ROOT / 'reports/mejoras_metodologicas/linea_c_hiperparametros/selecciones.csv'
M3 = ab.ROOT / 'reports/mejoras_metodologicas/m3_sector_moneda/salidas/predicciones.csv'
E1 = 'persistencia|boosting_abs:E1'
RIDGE = 'persistencia|ridge:E1'
CANDIDATO = 'E1_calibrado_por_moneda'
IDENT = ['moneda', *vi.IDENT]


def cargar():
    protocolo = json.loads((OUT / 'protocolo.json').read_text(encoding='utf-8'))
    for archivo, valor in protocolo['fuentes_sha256'].items():
        if hashlib.sha256((ab.ROOT / archivo).read_bytes()).hexdigest() != valor:
            raise ValueError(f'Cambió la fuente del protocolo: {archivo}')
    if (lgb.__version__, xgb.__version__) != (protocolo['D1']['version'], protocolo['D2']['version']):
        raise ValueError('Se requieren las versiones de LightGBM y XGBoost fijadas en el protocolo.')
    datos = pd.read_csv(PANEL, dtype={'RPJ': str})
    datos = ab.separar_entrenamiento(datos.loc[datos.Ejercicio.lt(max(protocolo['anios']))])
    datos = datos.loc[~datos.TipoSector.isin(SECTORES_FINANCIEROS)].sort_index()
    publicadas = pd.read_csv(ef.OUT / 'predicciones.csv', dtype={'RPJ': str}, float_precision='round_trip')
    publicadas = publicadas.loc[publicadas.procedimiento.isin(protocolo['referencias']),
                                [*IDENT, 'procedimiento', 'y_real', 'y_predicho']]
    np.testing.assert_array_equal(publicadas.y_real, datos.loc[publicadas.id_fila, 'objetivo_fcl_t1'])
    originales = pd.read_csv(ef.OUT / 'configuraciones_seleccionadas.csv')
    originales = originales.query("formulacion == 'persistencia' and variante == 'E1' and modelo == 'boosting_abs'")
    huber = pd.read_csv(C3).query("procedimiento == 'huber'")
    elegidas = {
        'E1': originales.set_index(['moneda', 'anio_externo']).configuracion.map(json.loads),
        'Huber': huber.set_index(['moneda', 'anio_externo']).config.map(json.loads),
    }
    return protocolo, datos, publicadas, elegidas


def rejilla(protocolo, familia):
    comunes = protocolo['ajuste_comun']
    for perdida, perfil, valores in product(protocolo[familia]['perdidas'], protocolo[familia]['perfiles'],
                                             product(*comunes.values())):
        yield dict(objective=perdida, **perfil, **dict(zip(comunes, valores, strict=True)))


class Corte:
    def __init__(self, pasado, evaluacion, columnas):
        self.columnas = columnas
        self.ultimo_anio_entrenamiento = int(pasado.anio_objetivo.max())
        self.anio = int(evaluacion.anio_objetivo.iloc[0])
        assert self.ultimo_anio_entrenamiento < self.anio
        self.pasado = pasado[columnas]
        self.evaluacion = evaluacion[columnas]
        respaldo = ef.respaldo(pasado)
        self.residual = ef.objetivo('persistencia', pasado, respaldo).to_numpy()
        self.nivel = ef.base_t(evaluacion, respaldo).to_numpy()
        self.y = evaluacion.objetivo_fcl_t1.to_numpy()
        self.escala = float(np.quantile(np.abs(self.residual), 0.75)) or 1.0
        self.referencia = ab.metricas(self.y, self.nivel)
        self.cache = {}

    def estimar(self, familia, config, protocolo):
        clave = (familia, json.dumps(config, sort_keys=True))
        if clave not in self.cache:
            self.cache[clave] = self.ajustar(familia, config, protocolo)
        return self.cache[clave]

    def ajustar(self, familia, config, protocolo):
        if familia in ('D1', 'D2'):
            parametros = {**protocolo[familia]['fijos'], **config, 'n_jobs': 1, 'random_state': 0}
            if familia == 'D1':
                estimador = lgb.LGBMRegressor(verbosity=-1, **parametros)
                estimador.fit(self.pasado, self.residual / self.escala)
                correccion = estimador.predict(self.evaluacion) * self.escala
            else:
                if config['objective'] == 'reg:pseudohubererror':
                    parametros['huber_slope'] = protocolo['D2']['huber_slope']
                estimador = xgb.XGBRegressor(**parametros)
                estimador.fit(self.pasado, self.residual / self.escala)
                correccion = estimador.predict(self.evaluacion).astype(float) * self.escala
        elif familia == 'E1':
            estimador = ef.crear('boosting_abs', self.columnas, config)
            estimador.fit(self.pasado, self.residual)
            correccion = estimador.predict(self.evaluacion)
        else:
            x, va = self.pasado, self.evaluacion
            extension = protocolo['D3']['extension_exploratoria']
            if familia == 'Huber_acotado':
                x, va = x.copy(), va.copy()
                ratios = [c for c in RELATIVAS if c in self.columnas]
                inferior, superior = x[ratios].quantile(extension['winsor_ratios']).to_numpy()
                x[ratios] = x[ratios].clip(inferior, superior, axis=1)
                va[ratios] = va[ratios].clip(inferior, superior, axis=1)
            estimador = TransformedTargetRegressor(
                regressor=make_pipeline(SimpleImputer(strategy='median', keep_empty_features=True),
                                        StandardScaler(), HuberRegressor(max_iter=2000, **config)),
                transformer=StandardScaler())
            with warnings.catch_warnings():
                warnings.simplefilter('error', ConvergenceWarning)
                estimador.fit(x, self.residual)
            correccion = estimador.predict(va)
            if familia == 'Huber_acotado':
                limite = np.quantile(np.abs(self.residual), extension['cap_residual_cuantil'])
                correccion = np.clip(correccion, -limite, limite)
        pred = self.nivel + correccion
        if not np.isfinite(pred).all():
            raise ValueError(f'Predicción no finita, {familia}, {self.anio}, {config}')
        return pred


def puntuar(cortes, preds):
    errores = np.array([[m['RMSE'], m['MAE']] for m in
                        (ab.metricas(c.y, p) for c, p in zip(cortes, preds, strict=True))])
    referencias = np.array([[c.referencia['RMSE'], c.referencia['MAE']] for c in cortes])
    return dict(rmse=float(errores[:, 0].mean()), mae=float(errores[:, 1].mean()),
                compuesto=float((errores / referencias).mean()))


def evaluar_arbol(familia, cortes, protocolo):
    resultados = []
    for config in rejilla(protocolo, familia):
        preds = [c.estimar(familia, config, protocolo) for c in cortes]
        resultados.append((config, puntuar(cortes, preds)))
    return resultados


def pesos_posibles(pasos):
    return np.array([(persistencia, pasos - persistencia - huber, huber)
                     for persistencia in range(pasos, -1, -1)
                     for huber in range(pasos - persistencia + 1)]) / pasos


def aprender_pesos(cortes, boosting, auxiliar, regla, protegido=False, acotado=False):
    pesos = pesos_posibles(regla['pasos_por_unidad'])
    if acotado:
        extension = regla['extension_exploratoria']
        pesos = pesos[(pesos[:, 1] >= extension['peso_e1_minimo'])
                      & (pesos[:, 2] <= extension['peso_huber_maximo'])]
    rmse, mae, normalizado = [], [], []
    for c, b, h in zip(cortes, boosting, auxiliar, strict=True):
        componentes = np.column_stack([c.nivel, b, h])
        error = componentes @ pesos.T - c.y[:, None]
        r = np.sqrt(np.mean(np.square(error), axis=0))
        m = np.mean(np.abs(error), axis=0)
        rmse.append(r)
        mae.append(m)
        normalizado.append(0.5 * (r / c.referencia['RMSE'] + m / c.referencia['MAE']))
    r, m = np.mean(rmse, axis=0), np.mean(mae, axis=0)
    compuesto = np.mean(normalizado, axis=0)
    objetivo = compuesto + regla['penalizacion'] * (1 - pesos[:, 0])
    respaldo = False
    if protegido:
        b = puntuar(cortes, boosting)
        p = puntuar(cortes, [c.nivel for c in cortes])
        valido = (r <= min(b['rmse'], p['rmse']) + 1e-8) & (m <= min(b['mae'], p['mae']) + 1e-8)
        objetivo = np.where(valido, objetivo, np.inf)
        respaldo = not valido.any()
    elegido = int(np.flatnonzero((pesos[:, 0] == 0) & (pesos[:, 2] == 0))[0]) if respaldo else int(objetivo.argmin())
    return pesos[elegido], dict(rmse=r[elegido], mae=m[elegido], compuesto=compuesto[elegido],
                                respaldo_e1=respaldo)


def ejecutar(protocolo, datos, bases):
    columnas = vi.variantes()['E1']
    predicciones, pruebas, seleccion, pesos, pliegues = [], [], [], [], []
    for moneda, bloque in datos.groupby('Moneda'):
        cortes_cache = {}
        for anio in protocolo['anios']:
            pasado = bloque.loc[bloque.anio_objetivo.lt(anio)]
            externo = bloque.loc[bloque.anio_objetivo.eq(anio)]
            internos = []
            clave = dict(moneda=moneda, anio_externo=anio)
            for interior, tr, va in cm.cortes_internos(pasado):
                if interior not in cortes_cache:
                    cortes_cache[interior] = Corte(tr, va, columnas)
                internos.append(cortes_cache[interior])
                pliegues.append({**clave, 'anio_interno': interior, 'ultimo_objetivo_entrenamiento': tr.anio_objetivo.max(),
                                 'n_interno': len(va), 'n_externo': len(externo)})
            if anio not in cortes_cache:
                cortes_cache[anio] = Corte(pasado, externo, columnas)
            corte = cortes_cache[anio]
            pred = {'persistencia': corte.nivel}
            componentes = {}
            for familia, config in ((m, bases[m].loc[moneda, anio]) for m in ('E1', 'Huber')):
                componentes[familia] = ([i.estimar(familia, config, protocolo) for i in internos],
                                        corte.estimar(familia, config, protocolo))
            pred[E1] = componentes['E1'][1]
            pred['Huber_C3'] = componentes['Huber'][1]
            cfg_huber = bases['Huber'].loc[moneda, anio]
            componentes['Huber_acotado'] = ([i.estimar('Huber_acotado', cfg_huber, protocolo) for i in internos],
                                             corte.estimar('Huber_acotado', cfg_huber, protocolo))
            pred['Huber_acotado'] = componentes['Huber_acotado'][1]
            alternativas = []
            for familia in ('D1', 'D2'):
                pruebas_familia = evaluar_arbol(familia, internos, protocolo)
                pruebas.extend(dict(**clave, familia=familia, config=json.dumps(cfg, sort_keys=True), **m)
                               for cfg, m in pruebas_familia)
                for criterio in protocolo['criterios_arbol']:
                    config, metricas = min(pruebas_familia, key=lambda fila: fila[1][criterio])
                    nombre = f'{familia}_{criterio}'
                    resultado = corte.estimar(familia, config, protocolo)
                    pred[nombre] = resultado
                    seleccion.append(dict(**clave, procedimiento=nombre, config=json.dumps(config, sort_keys=True),
                                          criterio=criterio, **metricas))
                    if criterio == 'compuesto':
                        alternativas.append((metricas['compuesto'], nombre, familia, config, resultado))
            _, nombre, familia, config, alternativa = min(alternativas, key=lambda fila: fila[0])
            componentes[nombre] = ([i.estimar(familia, config, protocolo) for i in internos], alternativa)
            for procedimiento, arbol, auxiliar, protegido, acotado in [
                ('D3_E1_huber', 'E1', 'Huber', False, False),
                ('D3_alternativo_huber', nombre, 'Huber', False, False),
                ('D3_E1_huber_protegido', 'E1', 'Huber', True, False),
                ('D3_E1_huber_acotado', 'E1', 'Huber_acotado', True, True),
                ('D3_E1_otro_arbol', 'E1', nombre, True, True),
            ]:
                bi, be = componentes[arbol]
                hi, he = componentes[auxiliar]
                w, metricas = aprender_pesos(internos, bi, hi, protocolo['D3'], protegido, acotado)
                pred[procedimiento] = np.column_stack([corte.nivel, be, he]) @ w
                pesos.append(dict(**clave, procedimiento=procedimiento, arbol=arbol, auxiliar=auxiliar,
                                  persistencia=w[0], boosting=w[1], peso_auxiliar=w[2], **metricas))
            predicciones.extend(tabla_pred(externo, moneda, p, valor) for p, valor in pred.items())
    return pd.concat(predicciones, ignore_index=True), pd.DataFrame(pruebas), pd.DataFrame(seleccion), pd.DataFrame(pesos), pd.DataFrame(pliegues)


def verificar(pred, publicadas, protocolo):
    claves = ['procedimiento', *IDENT]
    fuente = publicadas.loc[publicadas.procedimiento.ne(RIDGE)].set_index(claves).sort_index()
    replica = pred.loc[pred.procedimiento.isin([E1, 'persistencia'])].set_index(claves).sort_index()
    pd.testing.assert_index_equal(fuente.index, replica.index)
    np.testing.assert_array_equal(fuente.y_real, replica.y_real)
    np.testing.assert_allclose(fuente.y_predicho, replica.y_predicho, rtol=1e-11, atol=1e-7)
    base = replica.loc['persistencia']
    assert base.groupby(level='moneda').size().to_dict() == protocolo['casos_por_moneda']
    for _, bloque in pred.groupby('procedimiento'):
        candidato = bloque.set_index(IDENT).sort_index()
        pd.testing.assert_index_equal(candidato.index, base.index)
        np.testing.assert_array_equal(candidato.y_real, base.y_real)
        assert np.isfinite(candidato.y_predicho).all()


def evaluar(pred):
    nombres = sorted(set(pred.procedimiento) - {E1, 'persistencia', RIDGE})
    pares = [(E1, 'persistencia', 'referencia')]
    pares.extend((p, r, 'comparacion') for p in nombres for r in [E1, 'persistencia'])
    pares.append(('Huber_C3', RIDGE, 'referencia_lineal'))
    anual = medir(pred.rename(columns={'anio_objetivo': 'anio_externo'}),
                  ['procedimiento', 'moneda', 'anio_externo'])
    anios, resumen = vi.comparar(anual, pred, pares)
    base = pred.loc[pred.procedimiento.eq('persistencia')]
    sse = (base.y_real - base.y_predicho).pow(2).groupby([base.moneda, base.RPJ]).sum()
    excluidos = pd.DataFrame(sse.groupby(level='moneda').idxmax().tolist(), columns=['moneda', 'RPJ'])
    filtrado = pred.merge(excluidos.assign(excluir=True), how='left', on=['moneda', 'RPJ'])
    filtrado = filtrado.loc[filtrado.excluir.isna()]
    _, sensibilidad = vi.comparar(vi.metricas_anuales(filtrado), filtrado, pares)
    decisiones = resumen.loc[resumen.pregunta.eq('comparacion')].groupby(['candidato', 'moneda']).cumple_regla.all()
    return {'metricas_anuales': anual, 'metricas_concatenadas': medir(pred, ['procedimiento', 'moneda']),
            'comparaciones_anuales': anios, 'comparaciones_resumen': resumen, 'sensibilidad': sensibilidad,
            'emisores_excluidos': excluidos, 'decisiones': decisiones.rename('cumple_ambas_referencias').reset_index()}


def candidato_por_moneda(publicadas):
    """Reúne las predicciones históricas verificadas de E1 y de la corrección M3."""
    e1 = publicadas.loc[publicadas.procedimiento.eq(E1), [*IDENT, 'y_real', 'y_predicho']]
    previo = pd.read_csv(M3, dtype={'RPJ': str}, float_precision='round_trip')
    comparacion = e1.merge(previo[[*IDENT, 'y_real', E1, 'pool_moneda']],
                           on=[*IDENT, 'y_real'], validate='one_to_one', how='left')
    np.testing.assert_allclose(comparacion.y_predicho, comparacion[E1], rtol=1e-11, atol=1e-7)
    dolares = comparacion.moneda.eq('D lares')
    comparacion['pronostico_candidato'] = comparacion.pool_moneda.where(dolares, comparacion.y_predicho)
    comparacion['metodo'] = np.where(dolares, 'M3_pool_moneda', 'Boosting_E1')
    return comparacion[[*IDENT, 'y_real', 'y_predicho', 'pronostico_candidato', 'metodo']].rename(
        columns={'y_predicho': 'pronostico_E1'})


def run(check=False):
    protocolo, datos, publicadas, bases = cargar()
    with threadpool_limits(limits=1):
        pred, pruebas, seleccion, pesos, pliegues = ejecutar(protocolo, datos, bases)
    verificar(pred, publicadas, protocolo)
    columnas_pesos = ['persistencia', 'boosting', 'peso_auxiliar']
    np.testing.assert_allclose(pesos[columnas_pesos].sum(axis=1), 1.0)
    assert pesos[columnas_pesos].ge(0).all().all()
    candidato = candidato_por_moneda(publicadas)
    pred_candidato = candidato[[*IDENT, 'y_real', 'pronostico_candidato']].rename(
        columns={'pronostico_candidato': 'y_predicho'}).assign(procedimiento=CANDIDATO)
    pred = pd.concat([pred.loc[~pred.procedimiento.isin(protocolo['referencias'])], publicadas,
                      pred_candidato], ignore_index=True)
    tablas = {**evaluar(pred), 'predicciones': pred, 'busqueda_interna': pruebas, 'selecciones': seleccion,
              'pesos_ensambles': pesos, 'pliegues': pliegues, 'candidato_por_moneda': candidato}
    for nombre, tabla in tablas.items():
        ruta = OUT / f'{nombre}.csv'
        escrito = tabla.to_csv(index=False, float_format='%.15g').encode()
        if check:
            if ruta.read_bytes() != escrito:
                raise ValueError(f'No se reprodujo {ruta.name}')
        else:
            ruta.write_bytes(escrito)
    return tablas


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verifica las tablas sin reescribirlas')
    args = parser.parse_args()
    print(f'Línea D: {len(run(args.check))} tablas calculadas.')
