"""Reconstrucción documentada y evaluación retrospectiva del Avance 05."""

import argparse
import json
import platform
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import sklearn
from threadpoolctl import threadpool_limits

from mejora_dataset.avance_04_panel_completo import verificar_panel_completo as v4
from mejora_dataset.avance_05_resultados.auditar_dataset import KEY, RAW, contar, reconstruir
from src import ablacion_variables as ab
from src import alineacion_investigacion as ai
from src import auditoria_calidad as ac
from src import experimento_final as ef
from src import variantes_importancia as vi
from src.feature_engineering import build_features

INDEX = KEY + ['anio_objetivo']
PROCEDIMIENTO = 'persistencia|boosting_abs:E1'
COMPARACIONES = (
    ('modelo_recuperado', 'modelo_original'),
    ('modelo_ampliado', 'modelo_recuperado'),
    ('modelo_ampliado', 'modelo_original'),
    ('persistencia_recuperada', 'persistencia_original'),
    ('modelo_original', 'persistencia_original'),
    ('modelo_recuperado', 'persistencia_original'),
    ('modelo_ampliado', 'persistencia_original'),
    ('modelo_ampliado', 'persistencia_recuperada'),
    ('modelo_reoptimizado', 'modelo_ampliado'),
    ('modelo_reoptimizado', 'modelo_original'),
    ('modelo_reoptimizado', 'persistencia_original'),
)


def base(datos):
    return datos.set_index(INDEX).sort_index()


def pronosticar(original, nuevo, columnas, publicado, configuraciones):
    muestra = publicado.loc[publicado.procedimiento.eq(PROCEDIMIENTO)].set_index(INDEX).sort_index()
    original = original.loc[~original.TipoSector.isin(ai.SECTORES_FINANCIEROS)
                            & original.utilizable_supervisado]
    nuevo_elegible = nuevo.loc[~nuevo.TipoSector.isin(ai.SECTORES_FINANCIEROS)
                                & nuevo.utilizable_supervisado]
    exterior = original.loc[original.index.get_level_values('anio_objetivo').isin(vi.ANIOS_EXTERNOS)]
    pd.testing.assert_index_equal(exterior.index, muestra.index)
    pd.testing.assert_series_equal(exterior.objetivo_fcl_t1, muestra.y_real, check_names=False, check_dtype=False)
    pd.testing.assert_series_equal(original.objetivo_fcl_t1, nuevo.loc[original.index, 'objetivo_fcl_t1'])
    resultados, busquedas = [], []
    for (moneda, anio), eval_original in exterior.groupby(level=['Moneda', 'anio_objetivo']):
        config = json.loads(configuraciones.loc[(moneda, anio), 'configuracion'])
        mascara = ((original.index.get_level_values('Moneda') == moneda)
                   & (original.index.get_level_values('anio_objetivo') < anio))
        pasado = original.loc[mascara]
        grupo = nuevo_elegible.xs(moneda, level='Moneda', drop_level=False)
        grupo = grupo.loc[grupo.index.get_level_values('anio_objetivo') < anio]
        assert pasado.index.isin(grupo.index).all()
        eval_recuperado = nuevo.loc[eval_original.index]
        evaluaciones = {
            'modelo_original': (pasado, eval_original),
            'modelo_recuperado': (nuevo.loc[pasado.index], eval_recuperado),
            'modelo_ampliado': (grupo, eval_recuperado),
        }
        informe = eval_original[['objetivo_fcl_t1']].rename(columns={'objetivo_fcl_t1': 'y_real'})
        columnas_control = columnas + ['FCL_preliminar']
        a, b = eval_original[columnas_control], eval_recuperado[columnas_control]
        informe['atributos_o_fcl_t_cambiaron'] = (~(a.eq(b) | (a.isna() & b.isna()))).any(axis=1)
        informe['n_entrenamiento_original'] = len(pasado)
        informe['n_entrenamiento_ampliado'] = len(grupo)
        respaldo = ef.respaldo(pasado)
        informe['persistencia_original'] = ef.base_t(eval_original, respaldo)
        informe['persistencia_recuperada'] = ef.base_t(eval_recuperado, respaldo)
        informe['modelo_original_publicado'] = muestra.loc[informe.index, 'y_predicho']
        for nombre, (train, val) in evaluaciones.items():
            informe[nombre], _, _ = ef.ajustar_predecir(
                'persistencia', 'boosting_abs', columnas, config, train, val)
        config_nueva, busqueda = ef.buscar(
            'persistencia', 'boosting_abs', grupo.reset_index(), columnas, dict(moneda=moneda, anio_objetivo=anio))
        busquedas.extend(busqueda)
        informe['modelo_reoptimizado'], _, _ = ef.ajustar_predecir(
            'persistencia', 'boosting_abs', columnas, config_nueva, grupo, eval_recuperado)
        resultados.append(informe)
    return pd.concat(resultados).sort_index(), pd.DataFrame(busquedas)


def metricas(pred):
    modelos = list(dict.fromkeys(modelo for par in COMPARACIONES for modelo in par))
    anual = pd.DataFrame([
        {'moneda': moneda, 'anio_objetivo': anio, 'modelo': modelo,
         **ab.metricas(datos.y_real, datos[modelo])}
        for (moneda, anio), datos in pred.groupby(level=['Moneda', 'anio_objetivo'])
        for modelo in modelos
    ])
    filas = []
    for moneda, datos in anual.groupby('moneda'):
        tabla = datos.pivot(index='anio_objetivo', columns='modelo', values=['RMSE', 'MAE'])
        for candidato, referencia in COMPARACIONES:
            for indicador in ('RMSE', 'MAE'):
                antes, despues = tabla[indicador][referencia], tabla[indicador][candidato]
                reduccion = antes.mean() - despues.mean()
                filas.append(dict(moneda=moneda, candidato=candidato, referencia=referencia, indicador=indicador,
                                  antes=antes.mean(), despues=despues.mean(), reduccion_absoluta=reduccion,
                                  reduccion_pct=100 * reduccion / antes.mean() if antes.mean() else np.nan,
                                  anios_con_menor_error=int((despues < antes).sum()), anios=len(antes)))
    return anual, pd.DataFrame(filas)


def ejecutar(destino):
    esperado = v4.c2.PANEL_SHA256
    if v4.sha(RAW.read_bytes()) != esperado:
        raise ValueError('El panel original difiere del hash histórico')
    raw = pd.read_csv(RAW, float_precision='round_trip', dtype={'RPJ': 'string', 'RUC': 'string'})
    original, _, _ = ac.load_inputs()
    flujos, hashes = {}, {}
    for anio in v4.ANIOS:
        flujos[anio], hashes[anio] = v4.v3.leer(*v4.fuente('flujo', anio), anio)
    panel, cambios = reconstruir(raw, flujos, hashes)
    nuevo, _, _ = build_features(panel)
    pd.testing.assert_frame_equal(original[INDEX], nuevo[INDEX])
    columnas = vi.variantes()['E1']
    macro = vi.bloques()['macroeconomico']
    nuevo[macro] = original[macro]
    original, nuevo = base(original), base(nuevo)
    sin_finanzas = ~original.TipoSector.isin(ai.SECTORES_FINANCIEROS)

    ruta_publicado = ef.OUT / 'predicciones.csv'
    ruta_config = ef.OUT / 'configuraciones_seleccionadas.csv'
    publicado = pd.read_csv(ruta_publicado, dtype={'RPJ': 'string'}).rename(columns={'moneda': 'Moneda'})
    configs = pd.read_csv(ruta_config).rename(columns={'moneda': 'Moneda'})
    configs = configs.query("formulacion == 'persistencia' and modelo == 'boosting_abs' and variante == 'E1'")
    with threadpool_limits(limits=1):
        pred, busquedas = pronosticar(original, nuevo, columnas, publicado, configs.set_index(['Moneda', 'anio_externo']))
    referencia = publicado.loc[publicado.procedimiento.eq('persistencia')].set_index(INDEX).sort_index()
    np.testing.assert_allclose(pred.persistencia_original, referencia.y_predicho, atol=1e-8, rtol=1e-12)
    np.testing.assert_allclose(pred.modelo_original, pred.modelo_original_publicado, atol=1e-8, rtol=1e-12)
    diferencia_replica = float((pred.modelo_original - pred.modelo_original_publicado).abs().max())
    anual, resumen = metricas(pred)
    cobertura = pd.concat([
        contar(original, nuevo).assign(poblacion='panel_completo'),
        contar(original.loc[sin_finanzas], nuevo.loc[sin_finanzas]).assign(poblacion='no_financiera'),
    ], ignore_index=True)
    cohortes = (original.loc[sin_finanzas, ['utilizable_supervisado']]
                .rename(columns={'utilizable_supervisado': 'pares_antes'}))
    cohortes['pares_despues'] = nuevo.loc[sin_finanzas, 'utilizable_supervisado']
    cohortes = cohortes.groupby(level=['Moneda', 'anio_objetivo']).sum()
    cohortes['pares_nuevos'] = cohortes.pares_despues - cohortes.pares_antes
    cohortes = cohortes.reset_index()
    if v4.sha(RAW.read_bytes()) != esperado:
        raise ValueError('El panel original cambió durante la ejecución')

    destino.mkdir(parents=True, exist_ok=True)
    salidas = {'panel_recuperado.csv': panel, 'trazabilidad_recuperaciones.csv': cambios,
               'cobertura_antes_despues.csv': cobertura, 'cobertura_por_cohorte.csv': cohortes,
               'predicciones_pareadas.csv': pred.reset_index(), 'metricas_por_anio.csv': anual,
               'comparacion_errores.csv': resumen, 'busqueda_interna.csv': busquedas}
    for archivo, tabla in salidas.items():
        tabla.to_csv(destino / archivo, index=False)
    manifiesto = dict(python=platform.python_version(), numpy=np.__version__,
                      pandas=pd.__version__, scikit_learn=sklearn.__version__, panel_original_sha256=esperado,
                      protocolo_sha256=v4.sha((HERE / 'PROTOCOLO.md').read_bytes()),
                      panel_integrado_sha256=v4.sha((ROOT / 'data/processed/panel_financiero_macro_bursatil.csv').read_bytes()),
                      predicciones_sprint09_sha256=v4.sha(ruta_publicado.read_bytes()),
                      hiperparametros_sprint09_sha256=v4.sha(ruta_config.read_bytes()), xml_flujo_sha256=hashes,
                      n_pares_evaluados=len(pred), n_atributos_o_fcl_t_cambiaron=int(pred.atributos_o_fcl_t_cambiaron.sum()),
                      replica_maxima_diferencia_absoluta_vs_sprint09=diferencia_replica,
                      salidas_sha256={archivo: v4.sha((destino / archivo).read_bytes()) for archivo in salidas})
    (destino / 'manifiesto.json').write_text(json.dumps(manifiesto, ensure_ascii=False, indent=2) + '\n',
                                            encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Regenerar y verificar las salidas publicadas')
    args = parser.parse_args()
    salidas = HERE / 'salidas'
    if args.check:
        with tempfile.TemporaryDirectory() as carpeta:
            destino = Path(carpeta)
            ejecutar(destino)
            diferencias = [a.name for a in destino.iterdir()
                           if not (salidas / a.name).is_file() or a.read_bytes() != (salidas / a.name).read_bytes()]
            if diferencias:
                raise SystemExit(f'Salidas distintas: {", ".join(sorted(diferencias))}')
        print('CHECK OK')
    else:
        ejecutar(salidas)
        print(f'Resultados generados en {salidas.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
