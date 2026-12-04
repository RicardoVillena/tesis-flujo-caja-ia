"""Contrasta las partidas con la SMV y publica controles de confiabilidad por fila."""

import json
from io import BytesIO

import pandas as pd

from mejora_dataset.avance_04_panel_completo import verificar_panel_completo as v4

KEY = ['RPJ', 'Ejercicio', 'Moneda']
PARTIDAS = (('FCO', 'codigo_FCO'), ('CAPEX_reportado', 'codigo_CAPEX'))


def conciliar_partida(fila, cuentas, campo, columna_codigo):
    importe = fila[campo]
    if pd.isna(importe):
        return 'SIN_DATO_PANEL', None
    cuenta = cuentas.get(fila[columna_codigo])
    if cuenta is None:
        return 'CUENTA_NO_ENCONTRADA', None
    fuente = v4.c2.dec(cuenta['Monto1'])
    if (int(cuenta['Ejercicio']), cuenta['Moneda'], cuenta['TipoInformacion'], cuenta['Trimestre']) != (
            fila.Ejercicio, fila.Moneda, fila.TipoInformacion, fila.Trimestre):
        return 'METADATOS_DIFIEREN', fuente
    if fuente is None:
        return 'SIN_MONTO_EN_FUENTE', None
    return ('COINCIDE_SMV' if v4.c2.dec(importe) == fuente else 'IMPORTE_DIFIERE'), fuente


def controles_panel(panel, flujos):
    filas = []
    for _, fila in panel.iterrows():
        registro = fila[KEY].to_dict()
        cuentas = flujos[fila.Ejercicio].get(fila.RPJ, {})
        for campo, columna_codigo in PARTIDAS:
            estado, fuente = conciliar_partida(fila, cuentas, campo, columna_codigo)
            registro[f'{campo}_estado_smv'] = estado
            registro[f'{campo}_monto1_smv'] = fuente
        filas.append(registro)
    return pd.DataFrame(filas)


def incorporar_balance(controles, hashes):
    manifiesto = json.loads((v4.SALIDAS / 'manifiesto.json').read_text(encoding='utf-8'))
    for anio, huella in hashes.items():
        if huella != manifiesto['reportes_sha256_bytes_originales'][f'flujo_{anio}']:
            raise ValueError(f'El flujo {anio} difiere de la fuente del cotejo con balance')
    archivo = 'escala_por_fila.csv'
    datos = (v4.SALIDAS / archivo).read_bytes()
    if v4.sha(datos) != manifiesto['salidas'][archivo]:
        raise ValueError('El cotejo con balance difiere del hash del Avance 04')
    columnas = {
        'e1': 'identidad_efectivo_flujo',
        'e2': 'efectivo_flujo_vs_balance',
        'e3': 'activo_panel_vs_balance',
        'e4': 'activo_vs_comparativo_ano_siguiente',
        'activo_total_comparativo_t1': 'activo_valor_comparativo_ano_siguiente',
    }
    escala = pd.read_csv(BytesIO(datos), dtype={'RPJ': 'string'}, usecols=KEY + list(columnas))
    controles = controles.merge(escala.rename(columns=columnas), on=KEY, how='outer',
                                validate='one_to_one', indicator=True)
    if not controles['_merge'].eq('both').all():
        raise ValueError('Las claves del cotejo con balance difieren de las del panel')
    return controles.drop(columns='_merge')


def auditar_confiabilidad(original, panel, flujos, hashes):
    antes = controles_panel(original, flujos)
    despues = controles_panel(panel, flujos)
    antes = original.merge(antes, on=KEY, validate='one_to_one')
    anotado = panel.merge(incorporar_balance(despues, hashes), on=KEY, validate='one_to_one')
    resultados = []
    for nombre, tabla in [('original', antes), ('derivado', anotado)]:
        fco_ok = tabla['FCO_estado_smv'].eq('COINCIDE_SMV')
        capex_ok = tabla['CAPEX_reportado_estado_smv'].eq('COINCIDE_SMV')
        fcl_calculado = (tabla.FCO + tabla.CAPEX_reportado).where(tabla.CAPEX_reportado.le(0))
        fcl_ok = fco_ok & capex_ok & tabla.FCL_preliminar.eq(fcl_calculado)
        if nombre == 'derivado':
            anotado['FCL_conciliado_SMV'] = tabla.FCL_preliminar.where(fcl_ok)
        for indicador, universo, cumple in [
            ('FCO conciliado con SMV', tabla.FCO.notna(), fco_ok),
            ('CAPEX conciliado con SMV', tabla.CAPEX_reportado.notna(), capex_ok),
            ('CAPEX cero corroborado en SMV', tabla.CAPEX_reportado.eq(0), capex_ok),
            ('FCL con ambas partidas conciliadas y fórmula consistente',
             tabla.FCL_preliminar.notna(), fcl_ok),
        ]:
            n = int(universo.sum())
            conciliados = int((universo & cumple).sum())
            resultados.append({
                'panel': nombre, 'indicador': indicador, 'filas_panel': len(tabla), 'con_dato': n,
                'conciliados': conciliados, 'pendientes_con_dato': n - conciliados,
                'pct_sobre_panel': 100 * conciliados / len(tabla),
                'pct_sobre_datos_presentes': 100 * conciliados / n if n else None,
            })

    anotado['control_flujo_balance_cumple'] = (
        anotado.efectivo_flujo_vs_balance.eq('CUMPLE') & anotado.activo_panel_vs_balance.eq('CUMPLE')
    )
    anotado['alerta_retrospectiva_escala_activo'] = (
        anotado.activo_vs_comparativo_ano_siguiente.eq('REEXPRESION_ESCALA_1000')
    )
    difiere = (
        ~anotado.FCO_estado_smv.isin(['COINCIDE_SMV', 'SIN_DATO_PANEL'])
        | ~anotado.CAPEX_reportado_estado_smv.isin(['COINCIDE_SMV', 'SIN_DATO_PANEL'])
    )
    casos = anotado.loc[difiere | anotado.alerta_retrospectiva_escala_activo, [
        *KEY, 'NombreEmpresa', 'FCO', 'FCO_monto1_smv', 'FCO_estado_smv',
        'CAPEX_reportado', 'CAPEX_reportado_monto1_smv', 'CAPEX_reportado_estado_smv',
        'ActivoTotal', 'activo_valor_comparativo_ano_siguiente', 'alerta_retrospectiva_escala_activo',
    ]]
    return {
        'panel_con_confiabilidad': anotado,
        'confiabilidad_antes_despues': pd.DataFrame(resultados),
        'discrepancias_confiabilidad': casos,
    }
