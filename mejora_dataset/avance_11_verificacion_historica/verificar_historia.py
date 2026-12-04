"""Amplía la muestra histórica con estados individuales fechados."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd

from mejora_dataset.avance_08_muestra_historica.construir_muestra import (
    COHORTE, KEY, cargar_fuentes, construir_muestra,
)
from mejora_dataset.avance_09_ampliacion.ampliar_muestra import conciliar_fcl, ejecutar as ejecutar_avance_09

HISTORIAL = 'pares_previos_disponibles_misma_moneda'
SELECCION = 'PAR_DOCUMENTADO'
SIN_SIGUIENTE = 'SIN_FILA_SIGUIENTE_MISMA_MONEDA'


def ejecutar():
    panel = pd.read_csv(ROOT / 'data/processed/panel_fcl_preliminar.csv', dtype={'RPJ': 'string'})
    previo = ejecutar_avance_09()
    fuentes = cargar_fuentes()
    base = fuentes['FCL_publicado_al_corte']
    nuevas = pd.read_csv(HERE / 'publicaciones_fcl.csv', dtype={'RPJ': 'string'})
    cotejo = conciliar_fcl(nuevas, panel)
    reportes = pd.concat([previo['cotejo_publicaciones'], cotejo], ignore_index=True)
    reportes = reportes.loc[reportes.FCL_publicado_al_corte.notna()].rename(columns={'estados_financieros': 'fuente'})
    versiones = pd.concat([base, reportes[base.columns]], ignore_index=True)
    if versiones.duplicated(KEY).any():
        raise ValueError('Hay más de una versión por empresa, año y moneda')
    actual = construir_muestra(panel, versiones, fuentes['versiones_por_anio'])
    antes = previo['muestra_historica'].set_index(KEY).drop(columns=HISTORIAL)
    despues = actual['muestra_historica'].set_index(KEY).drop(columns=HISTORIAL)
    pd.testing.assert_frame_equal(antes, despues.loc[antes.index])
    cobertura_previa = previo['cobertura_por_cohorte'].set_index(COHORTE)
    cobertura = actual['cobertura_por_cohorte'].set_index(COHORTE)
    campos_universo = ['origenes_panel', SIN_SIGUIENTE]
    pd.testing.assert_frame_equal(cobertura[campos_universo], cobertura_previa[campos_universo])
    resumen = cobertura[['origenes_panel', SIN_SIGUIENTE, SELECCION]].assign(
        pares_previos=cobertura_previa[SELECCION],
        origenes_elegibles=cobertura.origenes_panel - cobertura[SIN_SIGUIENTE],
    )
    resumen = resumen.rename(columns={SELECCION: 'pares_verificados'})
    resumen['pares_nuevos'] = resumen.pares_verificados - resumen.pares_previos
    columnas = ['origenes_elegibles', 'pares_previos', 'pares_verificados', 'pares_nuevos']
    por_moneda = resumen[columnas].groupby('Moneda').sum()
    por_moneda.loc['Total'] = por_moneda.sum()
    for etapa, campo in [('antes', 'pares_previos'), ('ahora', 'pares_verificados')]:
        por_moneda[f'cobertura_pct_{etapa}'] = 100 * por_moneda[campo] / por_moneda.origenes_elegibles

    return {
        'muestra_historica': actual['muestra_historica'],
        'cotejo_publicaciones': cotejo,
        'comparacion_por_cohorte': resumen[columnas].reset_index(),
        'resumen_por_moneda': por_moneda.reset_index(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Regenera y comprueba las salidas')
    args = parser.parse_args()
    tablas = ejecutar()
    destino = HERE / 'salidas'
    if not args.check:
        destino.mkdir(exist_ok=True)
    for nombre, tabla in tablas.items():
        archivo = destino / f'{nombre}.csv'
        contenido = tabla.to_csv(index=False).encode()
        if args.check:
            if archivo.read_bytes() != contenido:
                raise SystemExit(f'Salida distinta: {archivo.name}')
        else:
            archivo.write_bytes(contenido)
    print(tablas['resumen_por_moneda'].round(4).to_string(index=False))


if __name__ == '__main__':
    main()
