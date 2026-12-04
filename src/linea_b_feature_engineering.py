"""Línea B del plan de mejoras sobre la cohorte histórica pareada del Sprint 09."""

import argparse
import hashlib
import json

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from src import ablacion_variables as ab
from src import comparacion_modelos as cm
from src import experimento_final as ef
from src import variantes_importancia as vi
from src.alineacion_investigacion import SECTORES_FINANCIEROS
from src.feature_engineering import RATIOS, divide

OUT = ab.ROOT / 'reports/mejoras_metodologicas/linea_b_feature_engineering'
PANEL = ab.ROOT / 'data/processed/panel_financiero_macro_bursatil.csv'
IDENT = ['moneda', *vi.IDENT]
BOOSTING = 'boosting_abs'
RIDGE = 'ridge'
LAGS = [f'{flujo}_lag{lag}' for flujo in ('FCO', 'FCL_preliminar') for lag in (1, 2, 3)]
NIVELES = LAGS + ['FCO_std3_previa', 'FCL_preliminar_std3_previa']
RELATIVAS = [*RATIOS, 'crecimiento_ActivoTotal', 'crecimiento_TotalIngreso',
             'cambio_FCO_activo_previo', 'cambio_FCL_preliminar_activo_previo']
COMPACTO = ['FCO_lag1', 'FCO_lag2', 'CAPEX_lag1', 'brecha_FCO_media3']
PCS = [f'PC_rezagos_{i}' for i in range(1, 5)]


def referencia(modelo):
    return ef.procedimiento('persistencia', modelo, 'E1')


def cargar_protocolo():
    return json.loads((OUT / 'protocolo.json').read_text(encoding='utf-8'))


def preparar_atributos(panel):
    datos = panel.sort_values(['RPJ', 'Ejercicio']).copy()
    datos['CAPEX_valido'] = datos.CAPEX_reportado.where(datos.CAPEX_reportado.le(0))
    grupos = datos.groupby(['RPJ', 'segmento_temporal'], sort=False)
    datos['devengos_activo'] = divide(datos.UtilidadNeta - datos.FCO, datos.ActivoTotal)
    for lag in (1, 2):
        datos[f'CAPEX_lag{lag}'] = grupos.CAPEX_valido.shift(lag)
    datos['cambio_CAPEX_activo_previo'] = divide(
        datos.CAPEX_valido - datos.CAPEX_lag1, grupos.ActivoTotal.shift(1))
    datos['brecha_FCO_media3'] = datos.FCO - datos.FCO_mean3_previa
    datos['brecha_FCL_media3'] = ab.fcl_t(datos) - datos.FCL_preliminar_mean3_previa
    for lag in (1, 2, 3):
        datos[f'falta_estructural_lag{lag}'] = datos.historial_previo_contiguo.lt(lag).astype(int)
    return datos


def anadir_etiquetas_componentes(datos):
    clave = ['RPJ', 'Ejercicio', 'Moneda']
    destinos = datos[clave + ['FCO', 'CAPEX_valido']].rename(
        columns={'FCO': 'FCO_t1', 'CAPEX_valido': 'CAPEX_t1'})
    destinos['Ejercicio'] -= 1
    return datos.join(destinos.set_index(clave), on=clave, validate='one_to_one')


def cargar_datos(protocolo):
    for nombre, hash_esperado in protocolo['fuentes_sha256'].items():
        ruta = ab.ROOT / nombre
        if hashlib.sha256(ruta.read_bytes()).hexdigest() != hash_esperado:
            raise ValueError(f'Cambió la fuente fijada en el protocolo: {ruta}')
    datos = pd.read_csv(PANEL, dtype={'RPJ': str})
    datos = datos.loc[datos.Ejercicio.le(max(protocolo['evaluacion']))]
    datos = ab.separar_entrenamiento(anadir_etiquetas_componentes(preparar_atributos(datos)))
    datos = datos.loc[~datos.TipoSector.isin(SECTORES_FINANCIEROS)]
    np.testing.assert_array_equal(datos.FCO_t1 + datos.CAPEX_t1, datos.objetivo_fcl_t1)
    publicadas = pd.read_csv(ef.OUT / 'predicciones.csv', dtype={'RPJ': str}, float_precision='round_trip')
    publicadas = publicadas.loc[publicadas.procedimiento.isin(protocolo['referencias'])]
    configs = pd.read_csv(ef.OUT / 'configuraciones_seleccionadas.csv')
    configs = configs.loc[configs.formulacion.eq('persistencia') & configs.variante.eq('E1')]
    configs = configs.set_index(['moneda', 'anio_externo', 'modelo']).configuracion.map(json.loads)
    return datos, publicadas, configs


def predecir(modelo, columnas, config, pasado, externo):
    return ef.ajustar_predecir('persistencia', modelo, columnas, config, pasado, externo)[0]


def predecir_componentes(columnas, config, pasado, externo, respaldo):
    coherentes = pasado.dropna(subset=['FCO', 'CAPEX_valido', 'FCO_t1', 'CAPEX_t1'])
    valida = externo[['FCO', 'CAPEX_valido']].notna().all(axis=1)
    detalle = externo[['FCO', 'CAPEX_valido', 'FCO_t1', 'CAPEX_t1']].copy()
    detalle['aplica_dos_submodelos'] = valida
    detalle['n_entrenamiento_con_ambos_componentes'] = len(coherentes)
    resultado = respaldo.copy()
    niveles = []
    for origen, destino in [('FCO', 'FCO_t1'), ('CAPEX_valido', 'CAPEX_t1')]:
        estimador = ef.crear(BOOSTING, columnas, config)
        estimador.fit(coherentes[columnas], coherentes[destino] - coherentes[origen])
        pred = pd.Series(np.nan, index=externo.index)
        if valida.any():
            pred.loc[valida] = externo.loc[valida, origen] + estimador.predict(externo.loc[valida, columnas])
        niveles.append(pred)
    fco, capex = niveles
    detalle['CAPEX_predicho_antes_de_limitar'] = capex
    detalle['CAPEX_predicho'] = capex.clip(upper=0)
    detalle['FCO_predicho'] = fco
    resultado[valida.to_numpy()] = (fco + detalle.CAPEX_predicho).loc[valida]
    return resultado, detalle


def transformar_extremos(pasado, externo, base, cuantiles, asinh):
    tr, va = pasado.copy(), externo.copy()
    ajustes = []
    if cuantiles is not None:
        ratios = [col for col in RELATIVAS if col in base]
        limites = pasado[ratios].quantile([cuantiles, 1 - cuantiles])
        inferior, superior = limites.iloc[0], limites.iloc[1]
        for col in ratios:
            if pd.notna(inferior[col]):
                tr[col] = pasado[col].clip(inferior[col], superior[col])
                va[col] = externo[col].clip(inferior[col], superior[col])
            ajustes.append({'atributo': col, 'inferior': inferior[col], 'superior': superior[col]})
    if asinh:
        escalas = pasado[NIVELES].abs().median()
        escalas = escalas.where(escalas.gt(0), 1)
        tr[NIVELES] = np.arcsinh(pasado[NIVELES].div(escalas))
        va[NIVELES] = np.arcsinh(externo[NIVELES].div(escalas))
        ajustes.extend({'atributo': col, 'escala_asinh': escala} for col, escala in escalas.items())
    return tr, va, ajustes


def proyectar_rezagos(pasado, externo):
    proyector = make_pipeline(
        SimpleImputer(strategy='median', keep_empty_features=True),
        StandardScaler(), PCA(n_components=len(PCS), svd_solver='full'))
    tr = pd.DataFrame(proyector.fit_transform(pasado[LAGS]), columns=PCS, index=pasado.index)
    va = pd.DataFrame(proyector.transform(externo[LAGS]), columns=PCS, index=externo.index)
    return pasado.join(tr), externo.join(va)


def tabla_pred(externo, moneda, procedimiento, pred):
    return externo[vi.IDENT].assign(
        moneda=moneda, procedimiento=procedimiento,
        y_real=externo.objetivo_fcl_t1, y_predicho=pred)


def ejecutar_pliegues(datos, configs, protocolo):
    base = vi.variantes()['E1']
    ampliado = base + protocolo['B2']['atributos']
    sin_rezagos = [col for col in base if col not in LAGS]
    predicciones, componentes, ajustes, internos, pliegues = [], [], [], [], []
    for moneda, bloque in datos.groupby('Moneda'):
        anios_internos = set()
        for anio in protocolo['evaluacion']:
            pasado = bloque.loc[bloque.anio_objetivo.lt(anio)]
            externo = bloque.loc[bloque.anio_objetivo.eq(anio)]
            assert pasado.anio_objetivo.max() < anio and not externo.empty
            turno = {'moneda': moneda, 'anio_externo': anio}
            pliegues.append({**turno, 'n_entrenamiento': len(pasado), 'n_evaluacion': len(externo),
                             'ultimo_anio_entrenamiento': pasado.anio_objetivo.max()})
            cfg_abs = configs.loc[moneda, anio, BOOSTING]
            cfg_ridge = configs.loc[moneda, anio, RIDGE]
            e1_abs = predecir(BOOSTING, base, cfg_abs, pasado, externo)
            pred = {
                'persistencia': ef.base_t(externo, ef.respaldo(pasado)),
                referencia(BOOSTING): e1_abs,
                referencia(RIDGE): predecir(RIDGE, base, cfg_ridge, pasado, externo),
                'B2_contables': predecir(BOOSTING, ampliado, cfg_abs, pasado, externo),
                'B4_E2': predecir(BOOSTING, vi.variantes()['E2'], cfg_abs, pasado, externo),
            }
            pred['B1_componentes'], detalle = predecir_componentes(base, cfg_abs, pasado, externo, e1_abs)
            componentes.append(externo[vi.IDENT].assign(moneda=moneda).join(detalle))
            for etiqueta, (cuantiles, asinh) in protocolo['B3']['contrastes'].items():
                tr, va, limites = transformar_extremos(pasado, externo, base, cuantiles, asinh)
                ajustes.extend({**turno, 'variante': etiqueta, **fila} for fila in limites)
                for modelo, cfg in [(BOOSTING, cfg_abs), (RIDGE, cfg_ridge)]:
                    pred[f'B3_{modelo}_{etiqueta}'] = predecir(modelo, base, cfg, tr, va)
            for modelo, cfg in [(BOOSTING, cfg_abs), (RIDGE, cfg_ridge)]:
                pred[f'B4_{modelo}_compacto'] = predecir(modelo, sin_rezagos + COMPACTO, cfg, pasado, externo)
            tr, va = proyectar_rezagos(pasado, externo)
            pred['B4_ridge_PCA'] = predecir(RIDGE, sin_rezagos + PCS, cfg_ridge, tr, va)
            predicciones.extend(tabla_pred(externo, moneda, nombre, valores) for nombre, valores in pred.items())
            for interno, tr, va in cm.cortes_internos(pasado):
                if interno in anios_internos:
                    continue
                anios_internos.add(interno)
                config = ef.rejillas()[BOOSTING][0]
                for nombre, columnas in [(referencia(BOOSTING), base), ('B2_contables', ampliado)]:
                    pred_int = predecir(BOOSTING, columnas, config, tr, va)
                    internos.append(tabla_pred(va, moneda, nombre, pred_int))
    return (pd.concat(predicciones, ignore_index=True), pd.concat(componentes, ignore_index=True),
            pd.DataFrame(ajustes), pd.concat(internos, ignore_index=True), pd.DataFrame(pliegues))


def verificar_referencias(predicciones, publicadas, protocolo):
    replica = predicciones.loc[predicciones.procedimiento.isin(protocolo['referencias'])]
    claves = ['procedimiento', *IDENT]
    original = publicadas.set_index(claves).sort_index()
    replica = replica.set_index(claves).sort_index()
    pd.testing.assert_index_equal(original.index, replica.index)
    np.testing.assert_array_equal(original.y_real, replica.y_real)
    np.testing.assert_allclose(original.y_predicho, replica.y_predicho, rtol=1e-11, atol=1e-7)
    replica = replica.assign(diferencia_abs=(original.y_predicho - replica.y_predicho).abs())
    return replica.groupby(level=['procedimiento', 'moneda']).diferencia_abs.agg(['size', 'max']).reset_index()


def comparaciones(predicciones, protocolo):
    base_principal = referencia(BOOSTING)
    pares = [(base_principal, 'persistencia', 'referencia_principal'),
             (referencia(RIDGE), 'persistencia', 'referencia_ridge')]
    for candidato in sorted(set(predicciones.procedimiento) - set(protocolo['referencias'])):
        if candidato == 'B4_E2':
            pares.append((base_principal, candidato, 'B4_omitir_bursatil'))
            pares.append((candidato, 'persistencia', 'frente_a_persistencia'))
            continue
        modelo = RIDGE if '_ridge_' in candidato else BOOSTING
        pares.append((candidato, referencia(modelo), candidato.split('_')[0]))
        pares.append((candidato, 'persistencia', 'frente_a_persistencia'))
        if modelo == RIDGE:
            pares.append((candidato, base_principal, 'frente_al_modelo_principal'))
    return pares


def medir(predicciones, grupos):
    filas = []
    for claves, grupo in predicciones.groupby(grupos):
        y, p = grupo.y_real, grupo.y_predicho
        filas.append(dict(zip(grupos, claves, strict=True), **ab.metricas(y, p),
                          R2=r2_score(y, p, force_finite=False), empresas=grupo.RPJ.nunique()))
    return pd.DataFrame(filas)


def decidir_b2(anual, resumen, internos):
    base = referencia(BOOSTING)
    medias = internos.groupby(['procedimiento', 'moneda'])[['RMSE', 'MAE']].mean()
    grupo = anual.loc[anual.candidato.eq('B2_contables') & anual.comparador.eq(base)]
    globales = resumen.loc[resumen.candidato.eq('B2_contables') & resumen.comparador.eq(base)].set_index('moneda')
    filas = []
    for moneda, bloque in grupo.groupby('moneda'):
        mejora_interna = 100 * (medias.loc['B2_contables', moneda] / medias.loc[base, moneda] - 1)
        mejora_anual = int((bloque.direccion_RMSE.eq('mejora') & bloque.direccion_MAE.eq('mejora')).sum())
        otra = globales.drop(index=moneda)
        preserva_otra = bool((otra[['delta_RMSE_anual_medio_pct', 'delta_MAE_anual_medio_pct']] <= 0).all().all())
        filas.append({'moneda': moneda, 'delta_RMSE_interno_pct': mejora_interna.RMSE,
                      'delta_MAE_interno_pct': mejora_interna.MAE, 'anios_bajan_ambos': mejora_anual,
                      'preserva_otra_moneda': preserva_otra,
                      'cumple_regla_B2': (mejora_interna < 0).all() and mejora_anual >= 4 and preserva_otra})
    return pd.DataFrame(filas)


def run(check=False, guardar=True):
    protocolo = cargar_protocolo()
    datos, publicadas, configs = cargar_datos(protocolo)
    with threadpool_limits(limits=1):
        pred, componentes, ajustes, internos, pliegues = ejecutar_pliegues(datos, configs, protocolo)
    replica = verificar_referencias(pred, publicadas, protocolo)
    evidencia = pred.loc[pred.procedimiento.eq('persistencia')].groupby('moneda').size().to_dict()
    assert evidencia == protocolo['casos_por_moneda']
    assert pred.groupby('procedimiento').size().eq(sum(evidencia.values())).all()
    assert not pred.duplicated(['procedimiento', *IDENT]).any() and np.isfinite(pred.y_predicho).all()
    externo = pred.rename(columns={'anio_objetivo': 'anio_externo'})
    anual = medir(externo, ['procedimiento', 'moneda', 'anio_externo'])
    globales = medir(pred, ['procedimiento', 'moneda'])
    anual_int = medir(internos, ['procedimiento', 'moneda', 'anio_objetivo'])
    pares, resumen = vi.comparar(anual, pred, comparaciones(pred, protocolo))
    tablas = {'predicciones': pred, 'metricas_anuales': anual, 'metricas_concatenadas': globales,
              'comparaciones_anuales': pares, 'comparaciones_resumen': resumen,
              'componentes_b1': componentes, 'metricas_internas_b2': anual_int,
              'decision_b2': decidir_b2(pares, resumen, anual_int), 'ajustes_b3': ajustes,
              'pliegues': pliegues, 'replica_referencias': replica}
    for nombre, tabla in tablas.items():
        ruta = OUT / f'{nombre}.csv'
        contenido = tabla.to_csv(index=False, float_format='%.12g').encode('utf-8')
        if check:
            if ruta.read_bytes() != contenido:
                raise ValueError(f'No se pudo reproducir {ruta.name}')
        elif guardar:
            ruta.write_bytes(contenido)
    return tablas


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verificar las tablas sin modificarlas')
    argumentos = parser.parse_args()
    print(f'Línea B: {len(run(argumentos.check))} tablas procesadas.')
