"""M8. Simulación Monte Carlo de la distribución del FCL (protocolo preregistrado en 7ab5f1a).

Ver reports/mejoras_metodologicas/m8_montecarlo/PROTOCOLO.md. Escenarios por bootstrap de residuos escalados por
el activo (y normal escalada como contraste), calibrados con los tres años objetivo previos.

Uso, desde la raíz:  python -m src.m8_montecarlo [--check]
"""
import argparse
import hashlib
import json

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from src import ablacion_variables as ab

OUT = ab.ROOT / 'reports/mejoras_metodologicas/m8_montecarlo'
SALIDAS = OUT / 'salidas'
FUENTE = ab.ROOT / 'reports/mejoras_metodologicas/m2_m4_validacion/salidas/predicciones.csv'


def cargar_protocolo():
    protocolo = json.loads((OUT / 'protocolo.json').read_text(encoding='utf-8'))
    for archivo, valor in protocolo['fuentes_sha256'].items():
        if hashlib.sha256((ab.ROOT / archivo).read_bytes()).hexdigest() != valor:
            raise ValueError(f'Cambió la fuente del protocolo: {archivo}')
    return protocolo


def crps_muestral(x, y):
    """CRPS = E|X − y| − ½ E|X − X'|, con el estimador de escenarios ordenados."""
    x = np.sort(x)
    n = len(x)
    pesos = 2 * np.arange(1, n + 1) - n - 1
    return float(np.mean(np.abs(x - y)) - np.sum(pesos * x) / n ** 2)


def simular(protocolo):
    datos = pd.read_csv(FUENTE, dtype={'RPJ': str}, float_precision='round_trip').sort_values(['moneda', 'anio_objetivo', 'id_fila'])
    assert (datos.activo_t > 0).all()
    rng = np.random.default_rng(protocolo['semilla'])
    niveles, n = protocolo['niveles'], protocolo['escenarios']
    filas = []
    for (moneda, anio), externo in datos.loc[datos.anio_objetivo.isin(protocolo['anios_objetivo'])].groupby(['moneda', 'anio_objetivo']):
        calib = datos.loc[datos.moneda.eq(moneda) & datos.anio_objetivo.between(anio - protocolo['anios_calibracion'], anio - 1)]
        assert len(calib) and calib.anio_objetivo.max() < anio
        frecuencia = float((calib.y_real < 0).mean())
        for centro in protocolo['centros']:
            u = ((calib.y_real - calib[centro]) / np.sqrt(calib.activo_t)).to_numpy()
            sigma = float(np.std(u, ddof=1))
            centros = externo[centro].to_numpy(float)
            for metodo in protocolo['metodos']:
                for k, r in enumerate(externo[['id_fila', 'RPJ', 'Ejercicio', 'y_real', 'activo_t']].itertuples(index=False)):
                    escala = np.sqrt(r.activo_t)
                    centro_i = float(centros[k])
                    if metodo == 'bootstrap_escalado':
                        x = centro_i + u[rng.integers(0, len(u), n)] * escala
                    else:
                        x = centro_i + sigma * escala * rng.standard_normal(n)
                    fila = dict(moneda=moneda, anio_objetivo=int(anio), id_fila=r.id_fila, RPJ=r.RPJ, Ejercicio=r.Ejercicio,
                                y_real=r.y_real, centro=centro, metodo=metodo, prediccion_puntual=centro_i,
                                n_calibracion=len(u), crps=crps_muestral(x, r.y_real), p_negativo=float((x < 0).mean()),
                                frecuencia_historica_negativos=frecuencia)
                    for nivel in niveles:
                        lo, hi = np.quantile(x, [(1 - nivel) / 2, (1 + nivel) / 2])
                        fila[f'inferior_{nivel}'], fila[f'superior_{nivel}'] = lo, hi
                        fila[f'cubierto_{nivel}'] = bool(lo <= r.y_real <= hi)
                    filas.append(fila)
    return pd.DataFrame(filas)


def resumir(escenarios, protocolo):
    e = escenarios.assign(procedimiento=escenarios.metodo + '|' + escenarios.centro,
                          negativo=escenarios.y_real.lt(0).astype(int))
    e['brier'] = (e.p_negativo - e.negativo) ** 2
    e['brier_frecuencia'] = (e.frecuencia_historica_negativos - e.negativo) ** 2
    medidas = {'crps': ('crps', 'mean'), 'brier': ('brier', 'mean'), 'brier_frecuencia': ('brier_frecuencia', 'mean'), 'n': ('crps', 'size')}
    for nivel in protocolo['niveles']:
        e[f'amplitud_{nivel}'] = e[f'superior_{nivel}'] - e[f'inferior_{nivel}']
        medidas[f'cobertura_{nivel}'] = (f'cubierto_{nivel}', 'mean')
        medidas[f'amplitud_media_{nivel}'] = (f'amplitud_{nivel}', 'mean')
    anual = e.groupby(['procedimiento', 'moneda', 'anio_objetivo']).agg(**medidas).reset_index()
    total = e.groupby(['procedimiento', 'moneda']).agg(**medidas).reset_index()
    total['auc_p_negativo'] = [roc_auc_score(g.negativo, g.p_negativo) for _, g in e.groupby(['procedimiento', 'moneda'])]
    filas = []
    for cand, ref, medida in protocolo['comparaciones']:
        for moneda in sorted(e.moneda.unique()):
            a = anual.loc[anual.procedimiento.eq(cand) & anual.moneda.eq(moneda)].set_index('anio_objetivo')
            if ref == 'frecuencia_historica':
                vc, vr = a.brier, a.brier_frecuencia
            else:
                b = anual.loc[anual.procedimiento.eq(ref) & anual.moneda.eq(moneda)].set_index('anio_objetivo')
                assert a.index.equals(b.index)
                vc, vr = a[medida.lower()], b[medida.lower()]
            filas.append(dict(moneda=moneda, candidato=cand, referencia=ref, medida=medida, media_anual_candidato=vc.mean(),
                              media_anual_referencia=vr.mean(), delta_pct=100 * (vc.mean() / vr.mean() - 1),
                              anios_mejora=int((vc < vr).sum()),
                              cumple=bool(vc.mean() < vr.mean() and (vc < vr).sum() >= protocolo['criterio']['anios_mejora_min'])))
    return e.drop(columns=['procedimiento', 'negativo', 'brier', 'brier_frecuencia']), anual, total, pd.DataFrame(filas)


def run(check=False):
    protocolo = cargar_protocolo()
    escenarios = simular(protocolo)
    por_fila, anual, total, comparaciones = resumir(escenarios, protocolo)
    tablas = {'resultados_por_fila': por_fila, 'resumen_anual': anual, 'resumen': total, 'comparaciones': comparaciones}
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
    parser.add_argument('--check', action='store_true', help='Repite la simulación y verifica las tablas sin reescribirlas')
    args = parser.parse_args()
    print(f'M8: {len(run(args.check))} tablas {"verificadas" if args.check else "escritas"}.')
