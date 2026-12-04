"""Línea C. Búsqueda temporal de hiperparámetros para la corrección de persistencia."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import warnings

import numpy as np
import optuna
import pandas as pd
import scipy
import sklearn
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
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
from src.linea_b_feature_engineering import medir, tabla_pred

OUT = ab.ROOT / 'reports/mejoras_metodologicas/linea_c_hiperparametros'
PANEL = ab.ROOT / 'data/processed/panel_financiero_macro_bursatil.csv'
CLAVE = ['moneda', *vi.IDENT]
E1 = 'persistencia|boosting_abs:E1'
RIDGE = 'persistencia|ridge:E1'


def serializar(dato):
    return json.dumps(dato, sort_keys=True, ensure_ascii=False, allow_nan=False)


def cargar():
    protocolo = json.loads((OUT / 'protocolo.json').read_text(encoding='utf-8'))
    if optuna.__version__ != protocolo['C1']['optuna']:
        raise ValueError('Se requiere la versión de Optuna fijada en el protocolo.')
    for ruta, sha in protocolo['fuentes_sha256'].items():
        if hashlib.sha256((ab.ROOT / ruta).read_bytes()).hexdigest() != sha:
            raise ValueError(f'Cambió la fuente fijada en el protocolo: {ruta}')
    panel = pd.read_csv(PANEL, dtype={'RPJ': str})
    datos = ab.separar_entrenamiento(panel.loc[panel.Ejercicio.lt(max(protocolo['anios_externos']))])
    datos = datos.loc[~datos.TipoSector.isin(SECTORES_FINANCIEROS)].sort_index()
    publicadas = pd.read_csv(ef.OUT / 'predicciones.csv', dtype={'RPJ': str}, float_precision='round_trip')
    publicadas = publicadas.loc[publicadas.procedimiento.isin(protocolo['referencias']),
                                CLAVE + ['procedimiento', 'y_real', 'y_predicho']]
    np.testing.assert_array_equal(publicadas.y_real, datos.loc[publicadas.id_fila, 'objetivo_fcl_t1'])
    assert publicadas.groupby('procedimiento').size().eq(sum(protocolo['poblacion'].values())).all()
    assert not publicadas.duplicated(['procedimiento', *CLAVE]).any()
    return protocolo, datos, publicadas


def configurar_boosting(trial, protocolo):
    espacio = protocolo['C1']['espacio']
    config = {'learning_rate': trial.suggest_float('learning_rate', *espacio['learning_rate'], log=True)}
    for nombre in ('max_iter', 'max_depth', 'max_leaf_nodes', 'min_samples_leaf'):
        config[nombre] = trial.suggest_int(nombre, *espacio[nombre])
    config['max_bins'] = trial.suggest_categorical('max_bins', espacio['max_bins'])
    l2_cero = trial.suggest_categorical('l2_cero', espacio['l2_cero'])
    config['l2_regularization'] = (
        0.0 if l2_cero else trial.suggest_float('l2_regularization', *espacio['l2_regularization'], log=True))
    return config


def crear_modelo(modelo, columnas, config):
    if modelo == 'boosting':
        return HistGradientBoostingRegressor(
            loss='absolute_error', early_stopping=False, random_state=0, **config)
    if modelo == 'elastic_net':
        return cm.crear_elastic_net(columnas, **config)
    return TransformedTargetRegressor(
        regressor=make_pipeline(SimpleImputer(strategy='median', keep_empty_features=True),
                                StandardScaler(), HuberRegressor(max_iter=2000, **config)),
        transformer=StandardScaler())


class Evaluador:
    """Reusa métricas del mismo año interno y configuración en ventanas expansivas coincidentes."""

    def __init__(self, datos, columnas):
        self.datos = datos
        self.columnas = columnas
        self.pliegues = {}
        self.cache = {}

    def corte(self, anio):
        if anio not in self.pliegues:
            tr = self.datos.loc[self.datos.anio_objetivo.lt(anio)]
            va = self.datos.loc[self.datos.anio_objetivo.eq(anio)]
            respaldo = ef.respaldo(tr)
            persistencia = ef.base_t(va, respaldo).to_numpy()
            y = va.objetivo_fcl_t1.to_numpy()
            self.pliegues[anio] = (
                tr[self.columnas], ef.objetivo('persistencia', tr, respaldo),
                va[self.columnas], y, persistencia, ab.metricas(y, persistencia))
        return self.pliegues[anio]

    def predecir(self, modelo, config, anio):
        x, residual, xv, _, persistencia, _ = self.corte(anio)
        est = crear_modelo(modelo, self.columnas, config)
        with warnings.catch_warnings(record=True) as avisos:
            warnings.simplefilter('always', ConvergenceWarning)
            est.fit(x, residual)
        if any(issubclass(aviso.category, ConvergenceWarning) for aviso in avisos):
            return None
        pred = persistencia + est.predict(xv)
        return pred if np.isfinite(pred).all() else None

    def evaluar(self, modelo, config, anios):
        clave = serializar(config)
        metricas = []
        for anio in anios:
            llave = (modelo, clave, anio)
            if llave not in self.cache:
                pred = self.predecir(modelo, config, anio)
                if pred is None:
                    self.cache[llave] = None
                else:
                    _, _, _, y, _, ref = self.corte(anio)
                    m = ab.metricas(y, pred)
                    self.cache[llave] = {'anio': anio, 'rmse': m['RMSE'], 'mae': m['MAE'],
                                         'compuesto': 0.5 * (m['RMSE'] / ref['RMSE'] + m['MAE'] / ref['MAE'])}
            resultado = self.cache[llave]
            if resultado is None:
                return None, metricas
            metricas.append(resultado)
        return {k: float(np.mean([m[k] for m in metricas])) for k in ('rmse', 'mae', 'compuesto')}, metricas

    def anios_internos(self, externo):
        pasado = self.datos.loc[self.datos.anio_objetivo.lt(externo)]
        return [anio for anio, _, _ in cm.cortes_internos(pasado)]


def explorar_boosting(evaluador, protocolo, semilla, externo):
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    n_inicio = protocolo['C1']['inicio_aleatorio_TPE']
    n_intentos = protocolo['C1']['intentos_por_metodo_semilla_pliegue']
    anios = evaluador.anios_internos(externo)
    samplers = {'random': optuna.samplers.RandomSampler(seed=semilla),
                'tpe': optuna.samplers.TPESampler(seed=semilla, n_startup_trials=n_inicio)}
    archivos = {}
    for metodo, sampler in samplers.items():
        filas = []
        estudio = optuna.create_study(sampler=sampler, pruner=optuna.pruners.NopPruner(), direction='minimize')
        for _ in range(n_intentos):
            prueba = estudio.ask()
            config = configurar_boosting(prueba, protocolo)
            medias, internas = evaluador.evaluar('boosting', config, anios)
            if medias is None:
                estudio.tell(prueba, state=optuna.trial.TrialState.FAIL)
            else:
                estudio.tell(prueba, medias['rmse'])
            filas.append(dict(metodo=metodo, modelo='boosting', semilla=semilla, intento=prueba.number,
                              config=config, medias=medias, internas=internas))
        archivos[metodo] = filas
    assert [r['config'] for r in archivos['random'][:n_inicio]] == [
        r['config'] for r in archivos['tpe'][:n_inicio]]
    return archivos['random'] + archivos['tpe']


def rejillas_lineales(protocolo):
    reglas = protocolo['C3']
    elastic = [dict(alpha=a, l1_ratio=r) for a in reversed(reglas['elastic_net_alpha'])
               for r in reversed(reglas['elastic_net_l1_ratio'])]
    huber = [dict(alpha=a, epsilon=e) for a in reversed(reglas['huber_alpha'])
             for e in reversed(reglas['huber_epsilon'])]
    return {'elastic_net': elastic, 'huber': huber}


def explorar_lineales(evaluador, protocolo, externo):
    anios = evaluador.anios_internos(externo)
    filas = []
    for modelo, configs in rejillas_lineales(protocolo).items():
        for intento, config in enumerate(configs):
            medias, internas = evaluador.evaluar(modelo, config, anios)
            filas.append(dict(metodo='rejilla', modelo=modelo, semilla=None, intento=intento,
                              config=config, medias=medias, internas=internas))
    return filas


def seleccionar(evaluador, candidatos, criterio, anio, cache):
    validos = [p for p in candidatos if p['medias'] is not None]
    validos.sort(key=lambda p: p['medias'][criterio])
    for orden, p in enumerate(validos, start=1):
        clave = p['modelo'], serializar(p['config'])
        if clave not in cache:
            cache[clave] = evaluador.predecir(p['modelo'], p['config'], anio)
        pred = cache[clave]
        if pred is not None:
            return p, pred, orden - 1
    raise RuntimeError(f'Ningún ajuste válido en {anio} para {criterio}')


def buscar_tarea(moneda, semilla):
    protocolo, datos, _ = cargar()
    evaluador = Evaluador(datos.loc[datos.Moneda.eq(moneda)], vi.variantes()['E1'])
    for externo in protocolo['anios_externos']:
        filas = (explorar_lineales(evaluador, protocolo, externo) if semilla is None
                 else explorar_boosting(evaluador, protocolo, semilla, externo))
        yield externo, filas


def huella():
    digest = hashlib.sha256()
    for archivo in (
        Path(__file__), OUT / 'protocolo.json', Path(ef.__file__),
        Path(ab.__file__), Path(cm.__file__), Path(vi.__file__),
    ):
        digest.update(archivo.read_bytes())
    digest.update(serializar([sys.version, np.__version__, pd.__version__, scipy.__version__,
                              sklearn.__version__, optuna.__version__]).encode())
    return digest.hexdigest()


def ejecutar_tarea_en_archivo(moneda, semilla_texto, archivo):
    semilla = None if semilla_texto == 'lineales' else int(semilla_texto)
    destino = Path(archivo)
    filas = []
    with threadpool_limits(limits=1):
        for anio, bloque in buscar_tarea(moneda, semilla):
            filas.extend(dict(moneda=moneda, anio_externo=anio, **fila) for fila in bloque)
            print(f'{moneda} · {semilla_texto} · {anio} · {len(bloque)} configuraciones', flush=True)
    temporal = destino.with_suffix('.tmp')
    temporal.write_text(serializar(filas), encoding='utf-8')
    temporal.replace(destino)


def buscar(protocolo, trabajos, cache):
    cache.mkdir(parents=True, exist_ok=True)
    version = huella()
    tareas = [(m, str(s), cache / f'{version}_{i}_{s}.json')
              for i, m in enumerate(protocolo['poblacion']) for s in [*protocolo['C1']['semillas'], 'lineales']]

    def procesar(tarea):
        moneda, semilla, ruta = tarea
        if not ruta.is_file():
            entorno = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
            subprocess.run([sys.executable, '-m', 'src.linea_c_hiperparametros', '--tarea', moneda,
                            semilla, str(ruta)], cwd=ab.ROOT, env=entorno, check=True)
        return json.loads(ruta.read_text(encoding='utf-8'))

    with ThreadPoolExecutor(max_workers=trabajos) as pool:
        return [fila for bloque in pool.map(procesar, tareas) for fila in bloque]


def escenarios(filas, protocolo):
    for metodo in protocolo['C1']['metodos']:
        candidatas = [p for p in filas if p['metodo'] == metodo]
        for criterio in protocolo['C2']['criterios']:
            yield f'{metodo}_{criterio}_5semillas', criterio, candidatas
            for semilla in protocolo['C1']['semillas']:
                yield f'{metodo}_{criterio}_s{semilla}', criterio, [p for p in candidatas if p['semilla'] == semilla]
    elasticas = [p for p in filas if p['modelo'] == 'elastic_net']
    yield 'elastic_net_original', 'rmse', [p for p in elasticas if p['config']['alpha'] <= 1]
    yield 'elastic_net_ampliado', 'rmse', elasticas
    yield 'huber', 'rmse', [p for p in filas if p['modelo'] == 'huber']


def evaluar_externo(filas, protocolo, datos, publicadas):
    elegidas = []
    preds = [publicadas]
    busquedas = pd.DataFrame(filas)
    for moneda, bloque in datos.groupby('Moneda'):
        evaluador = Evaluador(bloque, vi.variantes()['E1'])
        for anio in protocolo['anios_externos']:
            externo = bloque.loc[bloque.anio_objetivo.eq(anio)]
            cache = {}
            previas = busquedas.loc[busquedas.moneda.eq(moneda) & busquedas.anio_externo.eq(anio)]
            for procedimiento, criterio, candidatas in escenarios(previas.to_dict('records'), protocolo):
                p, pred, saltadas = seleccionar(evaluador, candidatas, criterio, anio, cache)
                elegidas.append(dict(moneda=moneda, anio_externo=anio, procedimiento=procedimiento,
                                     criterio=criterio, semilla=p['semilla'], intento=p['intento'],
                                     config=serializar(p['config']), ajustes_externos_fallidos=saltadas,
                                     **p['medias']))
                preds.append(tabla_pred(externo, moneda, procedimiento, pred))
    return pd.concat(preds, ignore_index=True), pd.DataFrame(elegidas)


def verificar_cohorte(pred, protocolo):
    base = pred.loc[pred.procedimiento.eq('persistencia')].set_index(CLAVE).sort_index()
    assert base.groupby(level='moneda').size().to_dict() == protocolo['poblacion']
    for _, bloque in pred.groupby('procedimiento'):
        muestra = bloque.set_index(CLAVE).sort_index()
        pd.testing.assert_index_equal(base.index, muestra.index)
        np.testing.assert_array_equal(base.y_real, muestra.y_real)
        assert np.isfinite(muestra.y_predicho).all()


def comparar(pred, protocolo):
    procedimientos = sorted(set(pred.procedimiento) - set(protocolo['referencias']))
    bases = [(E1, 'persistencia', 'referencia')]
    pares = bases + [(p, r, 'sustitucion') for p in procedimientos for r in ['persistencia', E1]]
    pares += [(p, RIDGE, 'referencia_lineal') for p in ['elastic_net_original', 'elastic_net_ampliado', 'huber']]
    pares += [('elastic_net_ampliado', 'elastic_net_original', 'C3_ampliacion')]
    for criterio in protocolo['C2']['criterios']:
        for sufijo in ['5semillas', *(f's{s}' for s in protocolo['C1']['semillas'])]:
            pares.append((f'tpe_{criterio}_{sufijo}', f'random_{criterio}_{sufijo}', 'C1_TPE_vs_random'))
            if criterio != 'rmse':
                pares.extend((f'{m}_{criterio}_{sufijo}', f'{m}_rmse_{sufijo}', 'C2_criterio')
                             for m in protocolo['C1']['metodos'])
    anual = medir(pred.rename(columns={'anio_objetivo': 'anio_externo'}),
                  ['procedimiento', 'moneda', 'anio_externo'])
    anios, resumen = vi.comparar(anual, pred, pares)
    base = pred.loc[pred.procedimiento.eq('persistencia')]
    sse = (base.y_predicho - base.y_real).pow(2).groupby([base.moneda, base.RPJ]).sum()
    excluidos = sse.groupby(level='moneda').idxmax()
    excluir = pd.DataFrame(excluidos.tolist(), columns=['moneda', 'RPJ']).assign(excluido=True)
    sensibilidad = pred.merge(excluir, on=['moneda', 'RPJ'], how='left')
    sensibilidad = sensibilidad.loc[sensibilidad.excluido.isna()]
    _, sensible = vi.comparar(vi.metricas_anuales(sensibilidad), sensibilidad, pares)
    agregadas = medir(pred, ['procedimiento', 'moneda'])
    return {'metricas_anuales': anual, 'comparaciones_anuales': anios, 'comparaciones_resumen': resumen,
            'metricas_concatenadas': agregadas, 'sensibilidad': sensible, 'emisores_excluidos': excluir}


def run(cache, trabajos):
    protocolo, datos, publicadas = cargar()
    filas = buscar(protocolo, trabajos, cache)
    esperado = len(protocolo['poblacion']) * len(protocolo['anios_externos'])
    por_pliegue = (len(protocolo['C1']['metodos']) * len(protocolo['C1']['semillas'])
                   * protocolo['C1']['intentos_por_metodo_semilla_pliegue']
                   + sum(map(len, rejillas_lineales(protocolo).values())))
    assert len(filas) == esperado * por_pliegue
    with threadpool_limits(limits=1):
        pred, elegidas = evaluar_externo(filas, protocolo, datos, publicadas)
    verificar_cohorte(pred, protocolo)
    tablas = {'predicciones': pred, 'selecciones': elegidas, **comparar(pred, protocolo)}
    for nombre, tabla in tablas.items():
        tabla.to_csv(OUT / f'{nombre}.csv', index=False, float_format='%.12g')
    with (OUT / 'intentos.jsonl').open('w', encoding='utf-8') as f:
        for fila in filas:
            f.write(serializar(fila) + '\n')
    return tablas


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trabajos', type=int, default=1, help='Estudios independientes en paralelo')
    parser.add_argument('--cache', type=Path, default=Path(tempfile.gettempdir()) / 'tesis_linea_c_estudios')
    parser.add_argument('--tarea', nargs=3, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.tarea:
        ejecutar_tarea_en_archivo(*args.tarea)
    else:
        print(f'Línea C: {len(run(args.cache, args.trabajos))} tablas calculadas.')
