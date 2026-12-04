"""Registra el pronóstico de 2026 y coteja futuros resultados sin reajustar."""

import argparse
import hashlib
import io
import json
import platform
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import sklearn
from threadpoolctl import threadpool_limits

from mejora_dataset.avance_12_verificacion_predictiva.verificar_prediccion import (
    INDEX, MODELOS, comparar, metricas, predecir, preparar_paneles,
)
from src import alineacion_investigacion as ai
from src import variantes_importancia as vi

DESTINO = HERE / 'congelado'
ORIGEN = 2025
OBJETIVO = 2026
CORTE = '2026-04-30'
FECHA_REGISTRO = '2026-12-02'
CORTE_RESULTADOS = '2027-04-30'
PARTIDAS = ['ActivoTotal', 'PasivoTotal', 'TotalIngreso', 'UtilidadNeta']
FLUJO = ['fecha_publicacion_version', 'id_version', 'aviso_publicacion', 'estados_financieros',
         'FCO_documentado', 'CAPEX_reportado_documentado', 'FCL_publicado_al_corte']
RESULTADOS = ['fecha_publicacion', 'aviso_publicacion', 'estados_financieros',
              'divisor_a_miles', 'FCO_fuente', 'CAPEX_fuente']
PLANTILLA = 'plantilla_resultados_2026.csv'


def comprobar_finanzas(origenes, panel):
    evidencia = pd.read_csv(HERE / 'partidas_2025.csv', dtype={'RPJ': 'string'})
    moneda = {'D lares': 'USD', 'Soles': 'PEN'}
    if (not evidencia.fecha_evidencia.between('2026-01-01', CORTE).all()
            or not evidencia.Moneda.map(moneda).eq(evidencia.posicion_miles).all()):
        raise ValueError('Evidencia financiera fuera de corte o moneda incompatible')
    reporte = origenes[['RPJ', 'Moneda']].merge(evidencia, on=['RPJ', 'Moneda'], validate='one_to_one')
    if len(reporte) != len(origenes) or len(reporte) != len(evidencia):
        raise ValueError('Falta el cotejo financiero de una emisora')
    reporte = reporte.melt(id_vars=['RPJ', 'Moneda', 'fecha_evidencia', 'fuente', 'posicion_miles', 'nota'],
                           value_vars=PARTIDAS, var_name='variable', value_name='valor_documentado')
    archivado = panel.loc[panel.Ejercicio.eq(ORIGEN), ['RPJ', 'Moneda', *PARTIDAS]].melt(
        id_vars=['RPJ', 'Moneda'], var_name='variable', value_name='valor_usado')
    reporte = reporte.merge(archivado, on=['RPJ', 'Moneda', 'variable'], validate='one_to_one')
    reporte['coincide'] = reporte.valor_usado.eq(reporte.valor_documentado)
    return reporte


def comprobar_macro(historico):
    evidencia = pd.read_csv(HERE / 'macro_2025.csv').set_index('variable')
    cols = vi.bloques()['macroeconomico']
    valores = historico.xs(ORIGEN, level='Ejercicio')[cols].drop_duplicates()
    if len(valores) != 1 or set(evidencia.index) != set(cols) or not evidencia.index.is_unique:
        raise ValueError('Valores macroeconómicos incompatibles')
    if not evidencia.fecha_evidencia.between('2026-01-01', CORTE).all():
        raise ValueError('Evidencia macroeconómica fuera del corte')
    evidencia['valor_usado'] = valores.iloc[0]
    evidencia['coincide_a_precision_publicada'] = [
        comparable and round(usado, cifras) == publicado
        for publicado, cifras, comparable, usado in evidencia[
            ['valor_publicado', 'decimales', 'definicion_comparable', 'valor_usado']].itertuples(index=False)
    ]
    return evidencia.reset_index()


def preparar():
    historico, nuevo, documental = preparar_paneles(incluir_documentacion=True)
    if documental.Ejercicio.gt(ORIGEN).any() or historico.xs(OBJETIVO, level='anio_objetivo').objetivo_fcl_t1.notna().any():
        raise ValueError('Los datos de registro incluyen el ejercicio objetivo')
    origenes = documental.loc[
        documental.Ejercicio.eq(ORIGEN) & ~documental.TipoSector.isin(ai.SECTORES_FINANCIEROS)
        & documental.usa_version_financiera_fechada & documental.fecha_publicacion_version.le(CORTE),
        ['RPJ', 'Ejercicio', 'Moneda', 'NombreEmpresa', *FLUJO],
    ].assign(anio_objetivo=OBJETIVO, fecha_corte=CORTE).rename(columns={'FCL_publicado_al_corte': 'fcl_t'})
    origenes = origenes.sort_values(['Moneda', 'RPJ'], ignore_index=True)
    with threadpool_limits(limits=1):
        pred, ajustes = predecir(historico, nuevo, origenes)
    llaves = pd.MultiIndex.from_frame(pred[INDEX])
    columnas = ['ActivoTotal', 'FCL_preliminar', *vi.variantes()['E1']]
    insumos = pd.concat([tabla.loc[llaves, columnas].reset_index().assign(panel=nombre)
                        for nombre, tabla in [('original', historico), ('documental', nuevo)]], ignore_index=True)
    rezagos = documental.loc[documental.RPJ.isin(origenes.RPJ) & documental.Ejercicio.between(ORIGEN - 3, ORIGEN),
                             ['RPJ', 'Ejercicio', 'Moneda', *FLUJO]].sort_values(['RPJ', 'Ejercicio'])
    plantilla = pred[INDEX].reindex(columns=INDEX + RESULTADOS + ['motivo_pendiente'])
    return {
        'pronosticos.csv': pred, 'ajustes.csv': ajustes, 'insumos_usados.csv': insumos,
        'evidencia_flujos_y_rezagos.csv': rezagos,
        'cotejo_partidas_2025.csv': comprobar_finanzas(origenes, documental),
        'cotejo_macro_2025.csv': comprobar_macro(historico), PLANTILLA: plantilla,
    }


def sha256(datos):
    return hashlib.sha256(datos).hexdigest()


def paquete():
    archivos = {nombre: tabla.to_csv(index=False).encode() for nombre, tabla in preparar().items()}
    archivos['PROTOCOLO.md'] = (HERE / 'PROTOCOLO.md').read_bytes()
    return archivos


def congelar():
    if DESTINO.exists():
        raise SystemExit('El pronóstico ya está congelado. Usa --check para verificarlo.')
    archivos = paquete()
    registro = {
        'fecha_registro_local': FECHA_REGISTRO, 'fecha_corte_insumos': CORTE,
        'anio_objetivo': OBJETIVO, 'fecha_limite_resultados': CORTE_RESULTADOS,
        'entorno': {'python': platform.python_version(), 'pandas': pd.__version__,
                    'numpy': np.__version__, 'scikit-learn': sklearn.__version__},
        'archivos_sha256': {nombre: sha256(datos) for nombre, datos in archivos.items()},
    }
    with TemporaryDirectory(dir=HERE) as temporal:
        carpeta = Path(temporal) / DESTINO.name
        carpeta.mkdir()
        for nombre, datos in archivos.items():
            (carpeta / nombre).write_bytes(datos)
        (carpeta / 'manifiesto.json').write_text(json.dumps(registro, ensure_ascii=False, indent=2) + '\n')
        carpeta.rename(DESTINO)
    print(f'Pronóstico registrado en {DESTINO.relative_to(ROOT)}')


def leer_congelado():
    registro = json.loads((DESTINO / 'manifiesto.json').read_text())
    archivos = {nombre: (DESTINO / nombre).read_bytes() for nombre in registro['archivos_sha256']}
    for nombre, huella in registro['archivos_sha256'].items():
        if sha256(archivos[nombre]) != huella:
            raise ValueError(f'El archivo congelado cambió: {nombre}')
    return archivos


def evaluar(pronosticos, observados):
    universo = pd.MultiIndex.from_frame(pronosticos[INDEX])
    llaves = pd.MultiIndex.from_frame(observados[INDEX])
    if not llaves.is_unique or not llaves.isin(universo).all():
        raise ValueError('Hay casos duplicados o ajenos a la cohorte congelada')
    completos = observados[RESULTADOS].notna().all(axis=1)
    datos = observados.loc[completos].copy()
    fecha = pd.to_datetime(datos.fecha_publicacion, format='%Y-%m-%d', errors='raise')
    enlaces_validos = all(datos[c].astype('string').str.startswith('https://', na=False).all()
                          for c in ('aviso_publicacion', 'estados_financieros'))
    if (not enlaces_validos or not fecha.between('2027-01-01', CORTE_RESULTADOS).all()
            or not datos.divisor_a_miles.isin([1, 1000]).all()
            or not np.isfinite(datos[['FCO_fuente', 'CAPEX_fuente']].to_numpy(dtype=float)).all()
            or datos.CAPEX_fuente.gt(0).any()):
        raise ValueError('Corrige la evidencia, fecha, escala o signo de los resultados ingresados')
    datos['fcl_objetivo'] = (datos.FCO_fuente + datos.CAPEX_fuente) / datos.divisor_a_miles
    pareados = pronosticos.merge(datos[INDEX + ['fcl_objetivo']], on=INDEX, validate='one_to_one')
    finitos = np.isfinite(pareados[['fcl_objetivo', *MODELOS]].to_numpy(dtype=float)).all(axis=1)
    pareados = pareados.loc[finitos]
    cobertura = pronosticos.groupby('Moneda').size().rename('congelados').to_frame()
    cobertura['evaluables'] = pareados.groupby('Moneda').size().reindex(cobertura.index, fill_value=0)
    if len(pareados) != len(universo):
        return cobertura, pd.DataFrame(), pd.DataFrame()
    resumen = metricas(pareados, ['Moneda'])
    return cobertura, resumen, comparar(resumen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    accion = parser.add_mutually_exclusive_group(required=True)
    accion.add_argument('--congelar', action='store_true', help='Registra el pronóstico por única vez')
    accion.add_argument('--check', action='store_true', help='Verifica el manifiesto y reproduce el pronóstico')
    accion.add_argument('--evaluar', type=Path, help='Compara con un CSV de resultados auditados')
    args = parser.parse_args()
    if args.congelar:
        congelar()
        return
    archivos = leer_congelado()
    if args.check:
        if archivos != paquete():
            raise ValueError('La reproducción difiere del pronóstico congelado')
        print('Pronóstico íntegro y reproducido.')
        return
    tipos = {'RPJ': 'string', 'fecha_publicacion': 'string', 'aviso_publicacion': 'string',
             'estados_financieros': 'string'}
    pronosticos = pd.read_csv(io.BytesIO(archivos['pronosticos.csv']), dtype={'RPJ': 'string'},
                            float_precision='round_trip')
    observados = pd.read_csv(args.evaluar, dtype=tipos, float_precision='round_trip')
    cobertura, resumen, contrastes = evaluar(pronosticos, observados)
    print(cobertura.to_string())
    if cobertura.evaluables.lt(cobertura.congelados).any():
        print('RMSE y MAE pendientes hasta completar todos los casos congelados.')
    if len(resumen):
        print(resumen.round(2).to_string(index=False))
        print(contrastes.round(2).to_string(index=False))


if __name__ == '__main__':
    main()
