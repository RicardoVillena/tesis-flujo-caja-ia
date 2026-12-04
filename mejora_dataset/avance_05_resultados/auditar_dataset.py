"""Auditoría de completitud, trazabilidad e integridad del panel SMV."""

import hashlib

import numpy as np
import pandas as pd

from mejora_dataset.avance_01.verificar_dataset_smv import SECTORES_FINANCIEROS
from mejora_dataset.avance_04_panel_completo import verificar_panel_completo as v4
from mejora_dataset.avance_05_resultados.verificar_confiabilidad import KEY, auditar_confiabilidad
from src.feature_engineering import build_features

RAW = v4.c2.PANEL
CODIGOS = {
    '3B': {'FCO': '3B0401', 'CAPEX_reportado': '3B0503'},
    '3S': {'FCO': '3S0401', 'CAPEX_reportado': '3S0505'},
}


def reconstruir(original, flujos, hashes):
    derivado = original.copy()
    cambios = []
    for i, fila in original.iterrows():
        cuentas = flujos[fila.Ejercicio].get(fila.RPJ, {})
        familia = v4.familia(fila.fillna(''), cuentas)
        if {codigo[:2] for codigo in cuentas} != {familia}:
            continue
        codigos = CODIGOS.get(familia, {})
        if familia == '3D' and '3D01ST' not in cuentas:
            codigos = {'FCO': '3D08ST'}
        for campo, codigo in codigos.items():
            if pd.notna(fila[campo]) or codigo not in cuentas:
                continue
            cuenta = cuentas[codigo]
            if (int(cuenta['Ejercicio']), cuenta['Moneda']) != (fila.Ejercicio, fila.Moneda):
                raise ValueError(f'Ejercicio o moneda de la fuente difiere para {fila.RPJ}, {fila.Ejercicio}')
            importe = v4.c2.dec(cuenta['Monto1'])
            if importe is None:
                continue
            columna_codigo = 'codigo_FCO' if campo == 'FCO' else 'codigo_CAPEX'
            if pd.notna(fila[columna_codigo]) and fila[columna_codigo] != codigo:
                raise ValueError(f'Código histórico incompatible para {fila.RPJ}, {fila.Ejercicio}, {campo}')
            derivado.at[i, campo] = float(importe)
            derivado.at[i, columna_codigo] = codigo
            cambios.append({**fila[KEY].to_dict(), 'TipoSector': fila.TipoSector,
                            'campo': campo, 'codigo_anterior': fila[columna_codigo],
                            'codigo_fuente': codigo, 'descripcion_cuenta': cuenta['DescripcionCuenta'],
                            'valor_anterior': fila[campo], 'valor_recuperado': v4.c2.fmt(importe),
                            'sha256_xml_descomprimido': hashes[fila.Ejercicio], 'indice': i})
    calculado = (derivado.FCO + derivado.CAPEX_reportado).where(derivado.CAPEX_reportado.le(0))
    fcl_recuperado = original.FCL_preliminar.isna() & calculado.notna()
    derivado.loc[fcl_recuperado, 'FCL_preliminar'] = calculado[fcl_recuperado]
    derivado.loc[fcl_recuperado, 'estado_FCL'] = 'PRELIMINAR'
    for campo in ('FCO', 'CAPEX_reportado', 'FCL_preliminar'):
        presentes = original[campo].notna()
        pd.testing.assert_series_equal(original.loc[presentes, campo], derivado.loc[presentes, campo])
    for cambio in cambios:
        i = cambio.pop('indice')
        cambio['fcl_preliminar_recuperado'] = calculado.at[i] if fcl_recuperado.at[i] else np.nan
    return derivado, pd.DataFrame(cambios)


def contar(df, nuevo):
    campos = ['FCO', 'CAPEX_reportado', 'FCL_preliminar', 'utilizable_supervisado']
    filas = []
    for campo in campos:
        antes, despues = df[campo].notna(), nuevo[campo].notna()
        if campo == 'utilizable_supervisado':
            antes, despues = df[campo], nuevo[campo]
        assert not (antes & ~despues).any()
        filas.append({'indicador': campo, 'universo': len(df), 'antes': int(antes.sum()),
                      'despues': int(despues.sum()), 'aumento': int(despues.sum() - antes.sum()),
                      'cobertura_antes_pct': 100 * antes.mean(), 'cobertura_despues_pct': 100 * despues.mean()})
    return pd.DataFrame(filas)


def auditar_dataset():
    """Reconstruye el panel y devuelve tablas que describen su calidad."""
    hash_original = hashlib.sha256(RAW.read_bytes()).hexdigest()
    if hash_original != v4.c2.PANEL_SHA256:
        raise ValueError('El panel original difiere del hash histórico')
    original = pd.read_csv(RAW, dtype={'RPJ': 'string', 'RUC': 'string'}, float_precision='round_trip')
    flujos, hashes = {}, {}
    for anio in v4.ANIOS:
        flujos[anio], hashes[anio] = v4.v3.leer(*v4.fuente('flujo', anio), anio)
    panel, cambios = reconstruir(original, flujos, hashes)
    pd.testing.assert_frame_equal(original[KEY], panel[KEY])
    duplicados = panel.duplicated(['RPJ', 'Ejercicio']).sum()
    if duplicados or panel[KEY].isna().any().any():
        raise ValueError('Claves incompletas o duplicadas')

    partidas = ['FCO', 'CAPEX_reportado']
    disponible = original[partidas].notna() & panel[partidas].notna()
    if (original[partidas].ne(panel[partidas]) & disponible).any().any():
        raise ValueError('Una partida ya disponible cambió')
    altas = original[partidas].isna() & panel[partidas].notna()
    altas_por_clave = pd.concat([panel[KEY], altas], axis=1).melt(
        id_vars=KEY, var_name='campo', value_name='recuperado')
    claves = KEY + ['campo']
    esperadas = altas_por_clave.loc[altas_por_clave.recuperado, claves].sort_values(claves)
    observadas = cambios[claves].sort_values(claves)
    pd.testing.assert_frame_equal(esperadas.reset_index(drop=True), observadas.reset_index(drop=True),
                                  check_dtype=False)
    if (cambios[['codigo_fuente', 'sha256_xml_descomprimido']].isna().any().any()
            or not cambios['sha256_xml_descomprimido'].eq(cambios.Ejercicio.map(hashes)).all()):
        raise ValueError('Hay partidas recuperadas sin fuente verificable')

    formula = (panel.FCO + panel.CAPEX_reportado).where(panel.CAPEX_reportado.le(0))
    pd.testing.assert_series_equal(panel.FCL_preliminar, formula, check_names=False)
    previo, _, _ = build_features(original)
    posterior, _, _ = build_features(panel)
    no_financiera = ~previo.TipoSector.isin(SECTORES_FINANCIEROS)
    cobertura = pd.concat([
        contar(previo, posterior).assign(poblacion='panel_completo'),
        contar(previo.loc[no_financiera], posterior.loc[no_financiera]).assign(poblacion='no_financiera'),
    ], ignore_index=True)
    cobertura['cambio_pp'] = cobertura.cobertura_despues_pct - cobertura.cobertura_antes_pct
    cobertura['faltantes_antes'] = cobertura.universo - cobertura.antes
    cobertura['faltantes_despues'] = cobertura.universo - cobertura.despues
    cobertura['reduccion_faltantes_pct'] = (
        100 * cobertura.aumento / cobertura.faltantes_antes.where(cobertura.faltantes_antes.gt(0))
    ).where(cobertura.indicador.ne('utilizable_supervisado'))

    pares = posterior.loc[no_financiera, ['Moneda', 'anio_objetivo']].assign(
        pares_antes=previo.loc[no_financiera, 'utilizable_supervisado'],
        pares_despues=posterior.loc[no_financiera, 'utilizable_supervisado'],
    ).groupby(['Moneda', 'anio_objetivo'], as_index=False).sum()
    pares['pares_nuevos'] = pares.pares_despues - pares.pares_antes
    capex_positivo = panel.CAPEX_reportado.gt(0)
    faltantes = panel.loc[panel[partidas + ['FCL_preliminar']].isna().any(axis=1),
                          KEY + ['NombreEmpresa', 'TipoSector', *partidas, 'FCL_preliminar', 'estado_FCL']]
    if hashlib.sha256(RAW.read_bytes()).hexdigest() != hash_original:
        raise ValueError('El panel original cambió durante la auditoría')
    return {
        **auditar_confiabilidad(original, panel, flujos, hashes),
        'panel_recuperado': panel,
        'cobertura': cobertura,
        'trazabilidad': cambios,
        'pares_por_cohorte': pares,
        'pendientes': faltantes,
        'integridad': pd.DataFrame([
            ('Filas del panel conservadas', len(panel)),
            ('Claves empresa-año duplicadas', int(duplicados)),
            ('Importes preexistentes de FCO, CAPEX y FCL modificados', 0),
            ('Partidas incorporadas con código y hash del XML', len(cambios)),
            ('Filas con partidas incorporadas', int(altas.any(axis=1).sum())),
            ('Filas con CAPEX positivo pendientes de revisión', int(capex_positivo.sum())),
            ('Archivos de flujo con SHA-256 verificado', len(hashes)),
        ], columns=['control', 'valor']),
    }
