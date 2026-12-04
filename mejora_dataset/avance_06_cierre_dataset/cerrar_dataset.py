"""Audita la disponibilidad histórica y registra decisiones sobre el panel derivado."""

import argparse
import sys
import tempfile
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from mejora_dataset.avance_05_resultados.auditar_dataset import KEY, auditar_dataset
from src.feature_engineering import build_features

FCL = 'FCL_conciliado_SMV'
CORTE = (4, 30)
ATRIBUTO = KEY + ['variable']
EVIDENCIA = ATRIBUTO + ['fecha_publicacion_version', 'id_version', 'fuente', 'valor_acreditado']


def fecha_corte(ejercicio):
    return date(int(ejercicio) + 1, *CORTE)


def clasificar_disponibilidad(valores, evidencia):
    """Verifica el valor elegido y la fecha de su versión documentada."""
    if list(evidencia.columns) != EVIDENCIA or evidencia.isna().any().any():
        raise ValueError('Evidencia incompleta o columnas incompatibles')
    if any(evidencia[campo].str.strip().eq('').any() for campo in ('id_version', 'fuente')):
        raise ValueError('Cada evidencia requiere una versión y su fuente')
    if not evidencia.fecha_publicacion_version.astype('string').str.fullmatch(r'\d{4}-\d{2}-\d{2}').all():
        raise ValueError('Usa fechas ISO en la evidencia')
    evidencia = evidencia.copy()
    evidencia['fecha_publicacion_version'] = pd.to_datetime(
        evidencia.fecha_publicacion_version, format='%Y-%m-%d', errors='raise')
    cierre_ejercicio = pd.to_datetime(evidencia.Ejercicio.astype('string') + '-12-31')
    if (evidencia.variable.eq(FCL) & evidencia.fecha_publicacion_version.lt(cierre_ejercicio)).any():
        raise ValueError('Un FCL anual requiere una versión disponible a partir del cierre del ejercicio')
    evidencia['valor_acreditado'] = pd.to_numeric(evidencia.valor_acreditado, errors='raise')
    if not np.isfinite(evidencia.valor_acreditado.to_numpy(dtype=float)).all():
        raise ValueError('El valor acreditado debe ser finito')
    detalle = valores.merge(evidencia, on=ATRIBUTO, how='outer', validate='one_to_one', indicator=True)
    if detalle['_merge'].eq('right_only').any():
        raise ValueError('La evidencia contiene claves o variables fuera del panel')
    tiene_fuente = detalle['_merge'].eq('both')
    despues = detalle.fecha_publicacion_version.gt(detalle.fecha_corte)
    condiciones = [
        detalle.valor_panel.isna(),
        ~tiene_fuente,
        detalle.valor_panel.ne(detalle.valor_acreditado),
        despues,
    ]
    detalle['estado_temporal'] = np.select(
        condiciones, ['SIN_DATO_PANEL', 'SIN_EVIDENCIA_FECHADA', 'VERSION_CON_VALOR_DISTINTO',
                      'VERSION_POSTERIOR_AL_CORTE'], default='ACREDITADO_AL_CORTE')
    return detalle.drop(columns='_merge')


def decisiones_financieras(panel):
    """Usa evidencia retrospectiva para la auditoría documental."""
    capex_positivo = panel.CAPEX_reportado.gt(0)
    escala = panel.alerta_retrospectiva_escala_activo
    diferencia_fco = panel.FCO_estado_smv.eq('IMPORTE_DIFIERE')
    casos = panel.loc[capex_positivo | escala | diferencia_fco, [
        *KEY, 'NombreEmpresa', 'FCO', 'FCO_monto1_smv', 'CAPEX_reportado',
        'ActivoTotal', 'activo_valor_comparativo_ano_siguiente',
    ]].copy()
    casos['capex_positivo'] = capex_positivo
    casos['alerta_escala_activo'] = escala
    casos['discrepancia_fco'] = diferencia_fco
    casos['decision_fcl'] = np.where(
        capex_positivo.loc[casos.index], 'SIN_FCL_VALIDO_POR_SIGNO',
        np.where(diferencia_fco.loc[casos.index], 'CONSERVAR_HISTORICO_CON_DISCREPANCIA',
                 'CONSERVAR_CON_ALERTA_DE_ESCALA'))
    return casos


def auditar_cierre(ruta_evidencia):
    panel = auditar_dataset()['panel_con_confiabilidad']
    integrado = pd.read_csv(ROOT / 'data/processed/panel_financiero_macro_bursatil.csv',
                            dtype={'RPJ': 'string'}, float_precision='round_trip')
    catalogo = pd.read_csv(ROOT / 'reports/sprint_08/auditoria_temporal.csv', usecols=['variable', 'grupo'])
    variables = catalogo.variable.tolist()
    externos = catalogo.loc[catalogo.grupo.ne('financiero'), 'variable'].tolist()
    reconstruido, _, _ = build_features(panel)
    atributos = reconstruido[KEY + [v for v in variables if v not in externos] + [FCL]].merge(
        integrado[KEY + externos], on=KEY, how='outer', validate='one_to_one', indicator=True)
    if not atributos['_merge'].eq('both').all():
        raise ValueError('Los paneles integrado y derivado tienen claves distintas')
    atributos['fecha_corte'] = pd.to_datetime(atributos.Ejercicio.map(fecha_corte))
    datos = atributos.melt(id_vars=KEY + ['fecha_corte'], value_vars=variables + [FCL],
                           var_name='variable', value_name='valor_panel')
    evidencia = pd.read_csv(ruta_evidencia, dtype={'RPJ': 'string', 'Ejercicio': int,
                            'id_version': 'string', 'fuente': 'string'}, float_precision='round_trip')
    detalle = clasificar_disponibilidad(datos, evidencia)
    detalle['acreditado'] = detalle.estado_temporal.eq('ACREDITADO_AL_CORTE')
    estados = (detalle.groupby(['variable', 'estado_temporal']).size()
               .unstack(fill_value=0).reindex(variables + [FCL]))
    columnas_estados = ['SIN_DATO_PANEL', 'SIN_EVIDENCIA_FECHADA', 'VERSION_CON_VALOR_DISTINTO',
                  'VERSION_POSTERIOR_AL_CORTE', 'ACREDITADO_AL_CORTE']
    estados = estados.reindex(columns=columnas_estados, fill_value=0).reset_index()
    estados['con_dato'] = len(panel) - estados.SIN_DATO_PANEL
    estados['pct_con_dato_acreditado'] = (
        100 * estados.ACREDITADO_AL_CORTE / estados.con_dato.where(estados.con_dato.gt(0)))
    estados = estados.merge(catalogo, on='variable', how='left', validate='one_to_one')
    estados.loc[estados.variable.eq(FCL), 'grupo'] = 'referencia_fcl'

    filas = detalle.loc[detalle.variable.eq(FCL),
                       KEY + ['fecha_corte', 'estado_temporal']].rename(columns={'estado_temporal': 'estado_fcl_t'})
    acreditados = detalle.loc[detalle.variable.ne(FCL)].groupby(KEY).acreditado.sum().rename('atributos_acreditados')
    filas = filas.join(acreditados, on=KEY)
    filas['fila_con_todos_los_atributos_y_fcl_t_acreditados'] = (
        filas.atributos_acreditados.eq(len(variables)) & filas.estado_fcl_t.eq('ACREDITADO_AL_CORTE')
    )
    resumen = pd.DataFrame([
        ('filas_auditadas', len(filas)),
        ('atributos_auditados', len(variables)),
        ('atributos_con_algun_valor_acreditado', int(estados.loc[estados.variable.ne(FCL), 'ACREDITADO_AL_CORTE'].gt(0).sum())),
        ('filas_con_fcl_t_acreditado', int(filas.estado_fcl_t.eq('ACREDITADO_AL_CORTE').sum())),
        ('filas_con_todos_los_atributos_y_fcl_t_acreditados', int(filas.fila_con_todos_los_atributos_y_fcl_t_acreditados.sum())),
        ('registros_de_evidencia_importados', len(evidencia)),
    ], columns=['control', 'valor'])
    return {
        'resumen_cierre': resumen,
        'disponibilidad_por_atributo': estados,
        'disponibilidad_por_fila': filas,
        'decisiones_financieras': decisiones_financieras(panel),
        'evidencia_evaluada': detalle.loc[detalle.id_version.notna(), EVIDENCIA +
                                        ['fecha_corte', 'valor_panel', 'estado_temporal']],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidencia', type=Path, default=HERE / 'evidencia_temporal.csv')
    parser.add_argument('--salida', type=Path, default=HERE / 'salidas')
    parser.add_argument('--check', action='store_true', help='Contrasta las salidas registradas sin modificarlas')
    args = parser.parse_args()
    tablas = auditar_cierre(args.evidencia)
    destino = args.salida
    if args.check:
        with tempfile.TemporaryDirectory() as carpeta:
            for nombre, tabla in tablas.items():
                archivo = Path(carpeta) / f'{nombre}.csv'
                tabla.to_csv(archivo, index=False)
                if archivo.read_bytes() != (destino / archivo.name).read_bytes():
                    raise SystemExit(f'Salida distinta: {archivo.name}')
        print('CHECK OK')
    else:
        destino.mkdir(parents=True, exist_ok=True)
        for nombre, tabla in tablas.items():
            tabla.to_csv(destino / f'{nombre}.csv', index=False)
        print(tablas['resumen_cierre'].to_string(index=False))


if __name__ == '__main__':
    main()
