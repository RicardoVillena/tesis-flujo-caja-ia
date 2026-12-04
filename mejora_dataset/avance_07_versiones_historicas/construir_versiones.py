"""Reconstruye series publicadas antes del corte, conservando la base histórica."""

import argparse
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from mejora_dataset.avance_06_cierre_dataset.cerrar_dataset import EVIDENCIA, FCL, KEY, auditar_cierre, fecha_corte
from src.feature_engineering import build_features

VARIABLES = ('inflacion_lima_dic_dic_pct', 'crecimiento_pbi_real_pct')
CLAVE_ANUAL = ['Ejercicio', 'variable']
CATALOGO = HERE / 'publicaciones_bcrp.csv'
ESTADOS_SMV = HERE / 'publicaciones_smv.csv'


def conciliar_serie(macro, publicaciones):
    """Compara cifras en su precisión publicada y conserva el valor documentado."""
    if publicaciones.isna().any().any():
        raise ValueError('Hay publicaciones con campos incompletos')
    if not publicaciones.fuente.map(
        lambda url: (p := urlsplit(url)).scheme == 'https' and p.hostname == 'www.bcrp.gob.pe'
    ).all():
        raise ValueError('Cada publicación requiere una fuente HTTPS del BCRP')
    for campo in ('valor_publicado', 'decimales'):
        if not np.isfinite(publicaciones[campo].to_numpy(dtype=float)).all():
            raise ValueError(f'Valor no finito en {campo}')
    if not publicaciones.decimales.isin(range(7)).all():
        raise ValueError('Precisión no válida')
    publicaciones = publicaciones.copy()
    publicaciones['fecha_publicacion_version'] = pd.to_datetime(
        publicaciones.fecha_publicacion_version, format='%Y-%m-%d', errors='raise')
    referencia = macro.melt(id_vars=['Ejercicio'], value_vars=list(VARIABLES),
                            var_name='variable', value_name='valor_archivado')
    serie = referencia.merge(publicaciones, on=CLAVE_ANUAL, how='outer',
                             validate='one_to_one', indicator=True)
    if serie['_merge'].eq('right_only').any():
        raise ValueError('La publicación tiene un año o variable fuera del inventario')
    tiene = serie['_merge'].eq('both')
    serie['fecha_corte'] = pd.to_datetime(serie.Ejercicio.map(fecha_corte))
    fin_ejercicio = pd.to_datetime(serie.Ejercicio.astype(str) + '-12-31')
    if serie.loc[tiene, 'fecha_publicacion_version'].le(fin_ejercicio[tiene]).any():
        raise ValueError('El cierre anual requiere una publicación posterior al ejercicio')
    a_tiempo = tiene & serie.fecha_publicacion_version.le(serie.fecha_corte)
    serie['valor_historico_al_corte'] = serie.valor_publicado.where(a_tiempo)
    for n, bloque in serie.loc[tiene].groupby('decimales'):
        if not bloque.valor_publicado.eq(bloque.valor_publicado.round(int(n))).all():
            raise ValueError('Un valor publicado excede la precisión declarada')
        serie.loc[bloque.index, 'archivado_redondeado'] = bloque.valor_archivado.round(int(n))
    serie['estado'] = np.select(
        [~tiene, ~a_tiempo, serie.archivado_redondeado.eq(serie.valor_publicado)],
        ['SIN_PUBLICACION_EN_INVENTARIO', 'PUBLICADA_DESPUES_DEL_CORTE', 'COINCIDE_A_PRECISION_PUBLICADA'],
        default='DIFIERE_A_PRECISION_PUBLICADA')
    return serie.drop(columns='_merge').sort_values(CLAVE_ANUAL, ignore_index=True)


def reconstruir_evidencia_smv(publicaciones, variables):
    obligatorios = KEY + ['fecha_publicacion_version', 'id_version', 'aviso_publicacion', 'estados_smv',
                           'ActivoTotal', 'PasivoTotal', 'PatrimonioTotal', 'FCO']
    if publicaciones[obligatorios].isna().any().any() or publicaciones.duplicated(KEY).any():
        raise ValueError('Publicación financiera incompleta o duplicada')
    for columna, dominios in [('aviso_publicacion', {'www.smv.gob.pe', 'documents.bvl.com.pe'}),
                              ('estados_smv', {'www.smv.gob.pe', 'documents.bvl.com.pe'})]:
        if not publicaciones[columna].map(
            lambda url: (p := urlsplit(url)).scheme == 'https' and p.hostname in dominios
        ).all():
            raise ValueError('Se requiere un aviso de difusión y el estado financiero de la SMV')
    if not publicaciones.ActivoTotal.eq(publicaciones.PasivoTotal + publicaciones.PatrimonioTotal).all():
        raise ValueError('El balance transcrito no reconcilia')
    publicaciones = publicaciones.sort_values(KEY).copy()
    fechas = pd.to_datetime(publicaciones.fecha_publicacion_version, format='%Y-%m-%d', errors='raise')
    if fechas.groupby([publicaciones.RPJ, publicaciones.Moneda]).diff().lt(pd.Timedelta(0)).any():
        raise ValueError('Las publicaciones deben estar ordenadas cronológicamente por ejercicio')
    publicaciones['FCL_preliminar'] = (
        publicaciones.FCO + publicaciones.CAPEX_reportado).where(publicaciones.CAPEX_reportado.le(0))
    publicaciones['fuente'] = publicaciones.estados_smv
    atributos, _, _ = build_features(publicaciones)
    atributos[FCL] = atributos.FCL_preliminar
    # Se usa la fecha del reporte del ejercicio como cota superior también para los rezagos.
    ids = KEY + ['fecha_publicacion_version', 'id_version', 'fuente']
    return (atributos.melt(id_vars=ids, value_vars=variables + [FCL],
                           var_name='variable', value_name='valor_acreditado')
            .dropna(subset=['valor_acreditado'])[EVIDENCIA])


def ejecutar(publicaciones_financieras=None):
    macro = pd.read_csv(ROOT / 'data/processed/macroeconomia_peru_2005_2025.csv',
                        float_precision='round_trip').rename(columns={'anio': 'Ejercicio'})
    publicaciones = pd.read_csv(CATALOGO, float_precision='round_trip')
    serie = conciliar_serie(macro, publicaciones)
    panel = pd.read_csv(ROOT / 'data/processed/panel_financiero_macro_bursatil.csv',
                        usecols=KEY + list(VARIABLES), dtype={'RPJ': 'string'}, float_precision='round_trip')
    publicado = serie.pivot(index='Ejercicio', columns='variable', values='valor_historico_al_corte')
    nombre_historico = {v: f'{v}_publicado_al_corte' for v in VARIABLES}
    panel = panel.merge(publicado.rename(columns=nombre_historico), on='Ejercicio',
                        how='left', validate='many_to_one')
    resumen = pd.DataFrame([
        {'variable': variable, 'ejercicios_con_publicacion_al_corte': g.valor_historico_al_corte.notna().sum(),
         'ejercicios_totales': len(g), 'coincide_a_precision_publicada': g.estado.eq('COINCIDE_A_PRECISION_PUBLICADA').sum(),
         'difiere_a_precision_publicada': g.estado.eq('DIFIERE_A_PRECISION_PUBLICADA').sum(),
         'filas_empresa_anio_con_valor_al_corte': panel[nombre_historico[variable]].notna().sum(),
         'filas_panel': len(panel)}
        for variable, g in serie.groupby('variable')
    ])
    catalogo = pd.read_csv(ROOT / 'reports/sprint_08/auditoria_temporal.csv', usecols=['variable', 'grupo'])
    variables = catalogo.loc[catalogo.grupo.eq('financiero'), 'variable'].tolist()
    publicaciones_smv = publicaciones_financieras
    if publicaciones_smv is None:
        publicaciones_smv = pd.read_csv(ESTADOS_SMV, dtype={'RPJ': 'string'})
    evidencia_smv = reconstruir_evidencia_smv(publicaciones_smv, variables)
    with tempfile.TemporaryDirectory() as carpeta:
        evidencia = Path(carpeta) / 'evidencia.csv'
        evidencia_smv.to_csv(evidencia, index=False)
        auditoria = auditar_cierre(evidencia)
    evaluada = auditoria['evidencia_evaluada']
    corte = evaluada.fecha_publicacion_version.le(evaluada.fecha_corte)
    fcl_publicado = evaluada.loc[evaluada.variable.eq(FCL) & corte, [
        *KEY, 'fecha_corte', 'fecha_publicacion_version', 'id_version', 'fuente',
        'valor_acreditado', 'valor_panel', 'estado_temporal',
    ]].rename(columns={'valor_acreditado': 'FCL_publicado_al_corte', 'valor_panel': 'FCL_archivado'})
    return {'versiones_por_anio': serie, 'resumen_versiones': resumen,
            'panel_macro_al_corte': panel, 'evidencia_smv_evaluada': evaluada,
            'FCL_publicado_al_corte': fcl_publicado,
            'resumen_auditoria_financiera': auditoria['resumen_cierre']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    destino = HERE / 'salidas'
    if not args.check:
        destino.mkdir(exist_ok=True)
    for nombre, tabla in ejecutar().items():
        archivo = destino / f'{nombre}.csv'
        contenido = tabla.to_csv(index=False).encode()
        if args.check:
            if contenido != archivo.read_bytes():
                raise SystemExit(f'Salida distinta: {archivo.name}')
        else:
            archivo.write_bytes(contenido)
    print('CHECK OK' if args.check else f'Resultados en {destino.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
