"""Añade evidencia fechada de FCO y CAPEX al piloto de disponibilidad histórica."""

import argparse
import sys
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from mejora_dataset.avance_06_cierre_dataset.cerrar_dataset import KEY, fecha_corte
from mejora_dataset.avance_08_muestra_historica.construir_muestra import (
    COHORTE, cargar_fuentes, construir_muestra,
)


def conciliar_fcl(inventario, panel):
    """Normaliza únicamente la escala que declara el estado financiero."""
    if inventario.isna().any().any() or inventario.duplicated(KEY).any():
        raise ValueError('Publicaciones incompletas o duplicadas')
    avisos = {'www.smv.gob.pe', 'documents.bvl.com.pe', 'grupounacem.com',
              'fcsaprdferreycorp01.blob.core.windows.net'}
    documentos = avisos | {'financialfilings.com', 'es.marketscreener.com'}
    for campo, dominios in [('aviso_publicacion', avisos), ('estados_financieros', documentos)]:
        if not inventario[campo].map(
            lambda url: (p := urlsplit(url)).scheme == 'https' and p.hostname in dominios
        ).all():
            raise ValueError(f'Fuente incompatible en {campo}')
    importes = inventario[['FCO_fuente', 'CAPEX_fuente']]
    if not np.isfinite(importes.to_numpy(dtype=float)).all() or inventario.CAPEX_fuente.gt(0).any():
        raise ValueError('Importes no finitos o CAPEX con signo incompatible')
    if not inventario.divisor_a_miles.isin([1, 1000]).all():
        raise ValueError('Escala desconocida en los estados financieros')

    cotejo = inventario.merge(panel[KEY + ['FCL_preliminar']], on=KEY, how='left',
                              validate='one_to_one', indicator=True)
    if not cotejo['_merge'].eq('both').all():
        raise ValueError('Una publicación carece de empresa, ejercicio y moneda coincidentes en el panel')
    cotejo = cotejo.drop(columns='_merge').rename(columns={'FCL_preliminar': 'FCL_archivado'})
    cotejo['fecha_corte'] = pd.to_datetime(cotejo.Ejercicio.map(fecha_corte))
    fecha = pd.to_datetime(cotejo.fecha_publicacion_version, format='%Y-%m-%d', errors='raise')
    cierre = pd.to_datetime(cotejo.Ejercicio.astype(str) + '-12-31')
    if not fecha.gt(cierre).all():
        raise ValueError('El cierre anual requiere una publicación posterior al ejercicio')
    a_tiempo = fecha.le(cotejo.fecha_corte)
    cotejo['FCL_documentado_miles'] = (cotejo.FCO_fuente + cotejo.CAPEX_fuente) / cotejo.divisor_a_miles
    cotejo['diferencia_con_archivado'] = cotejo.FCL_documentado_miles - cotejo.FCL_archivado
    cotejo['FCL_publicado_al_corte'] = cotejo.FCL_documentado_miles.where(a_tiempo)
    cotejo['estado_temporal'] = np.select(
        [~a_tiempo, cotejo.FCL_archivado.isna(), cotejo.FCL_documentado_miles.eq(cotejo.FCL_archivado)],
        ['VERSION_POSTERIOR_AL_CORTE', 'SIN_FCL_ARCHIVADO_PARA_COTEJO', 'ACREDITADO_AL_CORTE'],
        default='VERSION_CON_VALOR_DISTINTO')
    return cotejo.sort_values(KEY, ignore_index=True)


def ejecutar():
    panel = pd.read_csv(ROOT / 'data/processed/panel_fcl_preliminar.csv',
                        usecols=KEY + ['TipoSector', 'FCL_preliminar'], dtype={'RPJ': 'string'})
    fuentes = cargar_fuentes()
    fcl_previo = fuentes['FCL_publicado_al_corte']
    inflacion = fuentes['versiones_por_anio']
    previo = construir_muestra(panel, fcl_previo, inflacion)
    inventario = pd.read_csv(HERE / 'publicaciones_fcl.csv', dtype={'RPJ': 'string'})
    cotejo = conciliar_fcl(inventario, panel)
    adicionales = cotejo.loc[cotejo.FCL_publicado_al_corte.notna()].rename(columns={'estados_financieros': 'fuente'})
    completo = pd.concat([fcl_previo, adicionales[fcl_previo.columns]], ignore_index=True)
    actual = construir_muestra(panel, completo, inflacion)

    historia = 'pares_previos_disponibles_misma_moneda'
    antes = previo['muestra_historica'].set_index(KEY).drop(columns=historia)
    despues = actual['muestra_historica'].set_index(KEY).drop(columns=historia)
    pd.testing.assert_frame_equal(antes, despues.loc[antes.index])
    comparar = (previo['cobertura_por_cohorte'].set_index(COHORTE)[['PAR_DOCUMENTADO']]
                .rename(columns={'PAR_DOCUMENTADO': 'pares_previos'}))
    comparar['pares_ampliados'] = actual['cobertura_por_cohorte'].set_index(COHORTE).PAR_DOCUMENTADO
    comparar['pares_adicionales'] = comparar.pares_ampliados - comparar.pares_previos
    return {**actual, 'cotejo_publicaciones': cotejo, 'comparacion_por_cohorte': comparar.reset_index()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    tablas = ejecutar()
    destino = HERE / 'salidas'
    if not args.check:
        destino.mkdir(exist_ok=True)
    for nombre, tabla in tablas.items():
        archivo = destino / f'{nombre}.csv'
        contenido = tabla.to_csv(index=False).encode()
        if args.check:
            if contenido != archivo.read_bytes():
                raise SystemExit(f'Salida distinta: {archivo.name}')
        else:
            archivo.write_bytes(contenido)
    print(f"{'CHECK OK. ' if args.check else ''}{len(tablas['muestra_historica'])} pares documentados.")


if __name__ == '__main__':
    main()
