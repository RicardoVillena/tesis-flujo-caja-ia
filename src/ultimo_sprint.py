"""Último sprint: ablación por grupos de variables y escalabilidad de E1.

Protocolo: reports/ultimo_sprint/PROTOCOLO.md, registrado antes de este código.
Uso, desde la raíz:  python -m src.ultimo_sprint [--check]
"""
import argparse
import platform
import time
from datetime import date

import numpy as np
import pandas as pd
import sklearn
from joblib import Parallel, delayed
from threadpoolctl import threadpool_limits

from src import ablacion_variables as ab
from src import experimento_final as ef
from src import importancia_procedimiento_final as ipf
from src import variantes_importancia as vi
from src.alineacion_investigacion import SECTORES_FINANCIEROS

OUT = ab.ROOT / 'reports/ultimo_sprint'
PANEL = ab.ROOT / 'data/processed/panel_financiero_macro_bursatil.csv'
E1 = 'E1 completo'
GRUPOS = {
    'Estructura y rentabilidad': ['pasivo_activo', 'margen_neto', 'rentabilidad_activo_cierre', 'rotacion_activo_cierre'],
    'Generación de caja e inversión': ['fco_activo', 'fco_ingresos', 'inversion_capex_activo'],
    'Crecimiento y variaciones': ['crecimiento_ActivoTotal', 'crecimiento_TotalIngreso', 'cambio_FCO_activo_previo',
                                  'cambio_FCL_preliminar_activo_previo'],
    'Historia del flujo': [f'{v}_{s}' for v in ('FCO', 'FCL_preliminar') for s in ('lag1', 'lag2', 'lag3', 'std3_previa')],
    'Macroeconómicas': vi.bloques()['macroeconomico'],
}
FRACCIONES, SEMILLAS = (.25, .5, .75), range(20)
REMUESTRAS, SEMILLA_BOOTSTRAP = 2000, 20261210
AZUL, NARANJA, TEXTO, TEXTO2 = '#257de0', '#f47230', '#191919', '#666666'


def cargar():
    datos = ab.separar_entrenamiento(pd.read_csv(PANEL, dtype={'RPJ': str}))
    return datos.loc[~datos.TipoSector.isin(SECTORES_FINANCIEROS)].sort_index()


def ajustar(columnas, cfg, pasado, externo):
    with threadpool_limits(limits=1):
        return ef.ajustar_predecir('persistencia', 'boosting_abs', columnas, cfg, pasado, externo)[0]


def pliegues(datos, cfgs):
    for moneda, bloque in datos.groupby('Moneda'):
        for anio in vi.ANIOS_EXTERNOS:
            pasado, externo = bloque[bloque.anio_objetivo.lt(anio)], bloque[bloque.anio_objetivo.eq(anio)]
            assert len(externo) and pasado.anio_objetivo.max() < anio
            yield moneda, anio, cfgs[moneda, anio], pasado, externo


def salida(externo, moneda, variante, pred, **extra):
    return externo[vi.IDENT].assign(moneda=moneda, variante=variante, y_real=externo.objetivo_fcl_t1, y_predicho=pred, **extra)


def ablacion(datos, cfgs, columnas):
    filas = []
    for moneda, anio, cfg, pasado, externo in pliegues(datos, cfgs):
        filas.append(salida(externo, moneda, 'Persistencia', ef.base_t(externo, ef.respaldo(pasado)).to_numpy()))
        for nombre, quitar in {E1: [], **{f'Sin {g}': v for g, v in GRUPOS.items()}}.items():
            filas.append(salida(externo, moneda, nombre, ajustar([c for c in columnas if c not in quitar], cfg, pasado, externo)))
    return pd.concat(filas, ignore_index=True)


def punto_curva(moneda, anio, cfg, pasado, externo, columnas, semilla):
    """Subconjuntos anidados de emisoras completas para una semilla."""
    emisoras = np.random.default_rng([semilla, anio]).permutation(np.sort(pasado.RPJ.unique()))
    filas = []
    for f in FRACCIONES:
        tr = pasado[pasado.RPJ.isin(emisoras[:int(np.ceil(f * len(emisoras)))])]
        pred = ajustar(columnas, cfg, tr, externo)
        e = pred - externo.objetivo_fcl_t1.to_numpy()
        filas.append(dict(moneda=moneda, anio_objetivo=anio, fraccion=f, semilla=semilla, emisoras=tr.RPJ.nunique(), filas=len(tr),
                          RMSE=np.sqrt(np.mean(e ** 2)), MAE=np.mean(np.abs(e))))
    return filas


def curva(datos, cfgs, columnas, pred):
    tareas = [(*p, columnas, s) for p in pliegues(datos, cfgs) for s in SEMILLAS]
    filas = [f for r in Parallel(n_jobs=-1)(delayed(punto_curva)(*t) for t in tareas) for f in r]
    anual = metricas(pred[pred.variante.eq(E1)])
    for moneda, anio, _, pasado, _ in pliegues(datos, cfgs):
        a = anual.loc[(moneda, E1, anio)]
        filas.append(dict(moneda=moneda, anio_objetivo=anio, fraccion=1., semilla=0, emisoras=pasado.RPJ.nunique(), filas=len(pasado), RMSE=a.RMSE, MAE=a.MAE))
    return pd.DataFrame(filas).sort_values(['moneda', 'fraccion', 'semilla', 'anio_objetivo'], ignore_index=True)


def metricas(pred):
    e = pred.y_predicho - pred.y_real
    g = pred.assign(e2=e ** 2, ea=e.abs()).groupby(['moneda', 'variante', 'anio_objetivo'])[['e2', 'ea']].mean()
    return pd.DataFrame({'RMSE': np.sqrt(g.e2), 'MAE': g.ea})


def intervalo(pred, moneda, variante):
    p = pred[pred.moneda.eq(moneda)]
    e2 = (p.y_predicho - p.y_real) ** 2
    t = p.assign(e2=e2).pivot_table(index=['RPJ', 'anio_objetivo'], columns='variante', values='e2')[[variante, E1]]
    emisoras, anios = t.index.levels[0], t.index.levels[1]
    t = t.assign(n=1.).reindex(pd.MultiIndex.from_product([emisoras, anios]), fill_value=0).to_numpy().reshape(len(emisoras), len(anios), 3)
    w = np.random.default_rng(SEMILLA_BOOTSTRAP).multinomial(len(emisoras), np.full(len(emisoras), 1 / len(emisoras)), size=REMUESTRAS)
    s = np.einsum('be,eyk->byk', w.astype(float), t)
    r = np.sqrt(s[..., :2] / s[..., 2:]).mean(1)
    return np.percentile(100 * (r[:, 0] / r[:, 1] - 1), [2.5, 97.5])


def clasificar(d_rmse, d_mae, suben, bajan):
    if d_rmse >= 1 and suben >= 4:
        return 'Aporte estable'
    if d_rmse <= -1 and bajan >= 4 and d_mae <= 1e-9:
        return 'Prescindible'
    return 'No concluyente'


def resumen_ablacion(pred):
    anual, filas = metricas(pred), []
    for moneda in sorted(pred.moneda.unique()):
        ref = anual.loc[(moneda, E1)]
        for variante in pred.variante.unique():
            v = anual.loc[(moneda, variante)]
            d = 100 * (v.RMSE / ref.RMSE - 1)
            d_rmse, d_mae = 100 * (v.RMSE.mean() / ref.RMSE.mean() - 1), 100 * (v.MAE.mean() / ref.MAE.mean() - 1)
            suben, bajan = int((d > 1e-7).sum()), int((d < -1e-7).sum())
            lo, hi = (0., 0.) if variante == E1 else intervalo(pred, moneda, variante)
            filas.append(dict(moneda=moneda, variante=variante, RMSE=v.RMSE.mean(), MAE=v.MAE.mean(), delta_RMSE_pct=d_rmse, delta_MAE_pct=d_mae, ic95_inf=lo, ic95_sup=hi,
                              anios_RMSE_mayor=suben, anios_RMSE_menor=bajan, **{f'delta_{a}': x for a, x in d.items()},
                              resultado='Referencia' if variante in (E1, 'Persistencia') else clasificar(d_rmse, d_mae, suben, bajan)))
    return pd.DataFrame(filas)


def resumen_curva(c, ab_res):
    por_semilla = c.groupby(['moneda', 'fraccion', 'semilla'])[['RMSE', 'MAE', 'emisoras', 'filas']].mean().reset_index()
    filas = []
    for (moneda, f), g in por_semilla.groupby(['moneda', 'fraccion']):
        ref = ab_res[ab_res.moneda.eq(moneda)].set_index('variante')
        filas.append(dict(moneda=moneda, fraccion=f, emisoras=g.emisoras.mean(), filas=g.filas.mean(), semillas=len(g), RMSE=g.RMSE.mean(), RMSE_de=g.RMSE.std(), MAE=g.MAE.mean(),
                          MAE_de=g.MAE.std(), delta_RMSE_pct=100 * (g.RMSE.mean() / ref.RMSE[E1] - 1), delta_MAE_pct=100 * (g.MAE.mean() / ref.MAE[E1] - 1),
                          semillas_mejor_que_persistencia=int((g.RMSE < ref.RMSE['Persistencia']).sum())))
    r = pd.DataFrame(filas)
    previo = r.groupby('moneda').RMSE.shift()
    return r.assign(cambio_RMSE_vs_tamano_previo_pct=100 * (r.RMSE / previo - 1))


def verificar(pred, res, columnas):
    assert sorted(sum(GRUPOS.values(), [])) == sorted(columnas) and len(columnas) == 23
    pub = pd.read_csv(ef.OUT / 'predicciones.csv', dtype={'RPJ': str}, float_precision='round_trip')
    dif = {}
    for nuevo, viejo in ((E1, ipf.PROCEDIMIENTO), ('Persistencia', 'persistencia')):
        a = pred[pred.variante.eq(nuevo)].set_index(['moneda', 'id_fila']).y_predicho.sort_index()
        b = pub[pub.procedimiento.eq(viejo)].set_index(['moneda', 'id_fila']).y_predicho.sort_index()
        assert a.index.equals(b.index) and len(a) == 666
        np.testing.assert_allclose(a, b, rtol=1e-9, atol=1e-6)
        dif[nuevo] = float((a - b).abs().max())
    # El Sprint 09 publica la media de los Δ anuales al retirar el bloque macroeconómico.
    viejo = pd.read_csv(ipf.OUT / 'importancia_resumen.csv').query("retirado == 'macroeconomico'").set_index('moneda').delta_RMSE_pct_medio
    nuevo = res[res.variante.eq('Sin Macroeconómicas')].set_index('moneda').filter(regex=r'^delta_20').mean(axis=1)
    np.testing.assert_allclose(nuevo, viejo.loc[nuevo.index], rtol=1e-6)
    return dif


def figuras(res, cur):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': TEXTO2, 'xtick.color': TEXTO2, 'ytick.color': TEXTO})
    fig, ejes = plt.subplots(1, 2, figsize=(11, 3.8), sharey=True)
    for eje, (moneda, d) in zip(ejes, res[~res.variante.eq(E1)].groupby('moneda')):
        d = d.iloc[::-1].reset_index(drop=True)
        col = [TEXTO2 if v == 'Persistencia' else NARANJA if r == 'Aporte estable' else AZUL for v, r in zip(d.variante, d.resultado)]
        eje.axvline(0, color=TEXTO2, lw=1)
        eje.hlines(d.index, d.ic95_inf, d.ic95_sup, color=col, lw=2, alpha=.5)
        eje.scatter(d.delta_RMSE_pct, d.index, color=col, s=50, zorder=3)
        eje.set_yticks(d.index, d.variante.replace('Persistencia', 'Persistencia (sin modelo)'))
        eje.set_title(ab._nombre(moneda).capitalize(), loc='left', color=TEXTO)
        eje.set_xlabel('Δ RMSE frente a E1 (%), con intervalo del 95 %')
        eje.grid(axis='x', color='#eeeeee')
        eje.set_axisbelow(True)
    fig.suptitle('Efecto de retirar cada grupo de variables (derecha del cero: el error aumenta)', x=.01, ha='left', color=TEXTO)
    fig.tight_layout()
    fig.savefig(OUT / 'graficos/ablacion_grupos.png', dpi=150)
    fig, ejes = plt.subplots(1, 2, figsize=(11, 3.8))
    for eje, (moneda, d) in zip(ejes, cur.groupby('moneda')):
        x, per = 100 * d.fraccion, res[res.moneda.eq(moneda) & res.variante.eq('Persistencia')].RMSE.iloc[0] / 1000
        eje.errorbar(x, d.RMSE / 1000, yerr=d.RMSE_de.fillna(0) / 1000, color=AZUL, marker='o', lw=2, capsize=4, label='E1 (media y desviación de 20 muestras)')
        eje.axhline(per, color=NARANJA, ls='--', lw=1.5, label='Persistencia')
        eje.set_xticks(x, [f'{p:.0f} %\n{e:.0f} emisoras' for p, e in zip(x, d.emisoras)])
        eje.set_title(ab._nombre(moneda).capitalize(), loc='left', color=TEXTO)
        eje.set_ylabel('RMSE anual medio (millones)')
        eje.grid(axis='y', color='#eeeeee')
    h, l = ejes[0].get_legend_handles_labels()
    fig.legend(h, l, loc='lower center', ncol=2, frameon=False)
    fig.suptitle('Error según la proporción de emisoras usadas en el entrenamiento (los ejes no parten de cero)', x=.01, ha='left', color=TEXTO)
    fig.tight_layout(rect=(0, .07, 1, 1))
    fig.savefig(OUT / 'graficos/curva_tamano.png', dpi=150)


def run(check=False):
    inicio = time.perf_counter()
    datos, cfgs, columnas = cargar(), ipf.configuraciones(), vi.variantes()['E1']
    pred = ablacion(datos, cfgs, columnas)
    res = resumen_ablacion(pred)
    dif = verificar(pred, res, columnas)
    t1 = time.perf_counter()
    cur = curva(datos, cfgs, columnas, pred)
    rc = resumen_curva(cur, res)
    t2 = time.perf_counter()
    tablas = {'ablacion_predicciones': pred, 'ablacion_resumen': res, 'curva_detalle': cur, 'curva_resumen': rc}
    (OUT / 'salidas').mkdir(parents=True, exist_ok=True)
    (OUT / 'graficos').mkdir(exist_ok=True)
    for nombre, t in tablas.items():
        ruta, escrito = OUT / f'salidas/{nombre}.csv', t.to_csv(index=False, float_format='%.12g').encode()
        if check:
            if ruta.read_bytes() != escrito:
                raise ValueError(f'No se reprodujo {ruta.name}')
        else:
            ruta.write_bytes(escrito)
    linea = [f'Fecha: {date.today()}', f'Comando: python -m src.ultimo_sprint{" --check" if check else ""}',
             f'Entorno: Python {platform.python_version()}, scikit-learn {sklearn.__version__}, pandas {pd.__version__}, numpy {np.__version__}',
             f'Control: diferencia máxima con las predicciones publicadas de E1 = {dif[E1]:.3g}; persistencia = {dif["Persistencia"]:.3g} (666 casos)',
             'Control: la variante sin macroeconómicas reproduce el resultado del Sprint 09',
             f'Ablación: 60 ajustes en {t1 - inicio:.1f} s. Curva: 600 ajustes en {t2 - t1:.1f} s',
             f'Resultado: {len(tablas)} tablas {"verificadas sin diferencias" if check else "escritas"}']
    print('\n'.join(linea))
    if not check:
        figuras(res, rc)
    with open(OUT / 'registro_ejecucion.txt', 'a' if check else 'w', encoding='utf-8') as f:
        f.write('\n'.join(linea) + '\n\n')
    return res, rc


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true', help='Reentrena y compara con las tablas guardadas')
    run(p.parse_args().check)
