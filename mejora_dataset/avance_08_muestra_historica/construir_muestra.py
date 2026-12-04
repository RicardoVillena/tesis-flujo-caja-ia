"""Construye un piloto histórico con FCL e inflación publicados al corte."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from mejora_dataset.avance_01.verificar_dataset_smv import SECTORES_FINANCIEROS
from mejora_dataset.avance_06_cierre_dataset.cerrar_dataset import KEY, fecha_corte
from mejora_dataset.avance_07_versiones_historicas.construir_versiones import (
    ESTADOS_SMV, ejecutar as versiones_historicas,
)

VARIABLE = 'inflacion_lima_dic_dic_pct'
COHORTE = ['anio_objetivo', 'Moneda']


def construir_muestra(panel, fcl, versiones):
    claves = panel[KEY]
    candidatos = panel.loc[~panel.TipoSector.isin(SECTORES_FINANCIEROS), KEY].assign(
        fecha_corte=lambda t: pd.to_datetime(t.Ejercicio.map(fecha_corte)),
        anio_objetivo=lambda t: t.Ejercicio + 1,
    )
    # Conservar todos los orígenes documentados aunque aún no tengan fila objetivo.
    siguiente = claves.assign(Ejercicio=claves.Ejercicio - 1, fila_siguiente_misma_moneda=True)
    candidatos = candidatos.merge(siguiente, on=KEY, how='left', validate='one_to_one')
    candidatos['fila_siguiente_misma_moneda'] = candidatos.fila_siguiente_misma_moneda.eq(True)
    campos_fcl = ['fecha_publicacion_version', 'id_version', 'fuente', 'FCL_publicado_al_corte', 'estado_temporal']
    entradas = fcl[KEY + campos_fcl].rename(columns={
        'fecha_publicacion_version': 'fecha_publicacion_fcl_t', 'id_version': 'version_fcl_t',
        'fuente': 'fuente_fcl_t', 'FCL_publicado_al_corte': 'fcl_t', 'estado_temporal': 'cotejo_fcl_t',
    })
    objetivo = fcl[KEY + campos_fcl].assign(Ejercicio=lambda t: t.Ejercicio - 1).rename(columns={
        'fecha_publicacion_version': 'fecha_publicacion_fcl_objetivo', 'id_version': 'version_fcl_objetivo',
        'fuente': 'fuente_fcl_objetivo', 'FCL_publicado_al_corte': 'fcl_objetivo',
        'estado_temporal': 'cotejo_fcl_objetivo',
    })
    inflacion = versiones.loc[versiones.variable.eq(VARIABLE), [
        'Ejercicio', 'fecha_publicacion_version', 'id_version', 'fuente', 'valor_historico_al_corte',
    ]].rename(columns={
        'fecha_publicacion_version': 'fecha_publicacion_inflacion',
        'id_version': 'version_inflacion', 'fuente': 'fuente_inflacion',
        'valor_historico_al_corte': 'inflacion_publicada_t',
    })
    candidatos = (candidatos.merge(entradas, on=KEY, how='left', validate='one_to_one')
                  .merge(objetivo, on=KEY, how='left', validate='one_to_one')
                  .merge(inflacion, on='Ejercicio', how='left', validate='many_to_one'))
    fechas = ['fecha_publicacion_fcl_t', 'fecha_publicacion_inflacion', 'fecha_publicacion_fcl_objetivo']
    for columna in fechas:
        candidatos[columna] = pd.to_datetime(candidatos[columna], errors='raise')
    fcl_disponible = candidatos.fcl_t.notna() & candidatos.fecha_publicacion_fcl_t.le(candidatos.fecha_corte)
    ipc_disponible = (candidatos.inflacion_publicada_t.notna()
                      & candidatos.fecha_publicacion_inflacion.le(candidatos.fecha_corte))
    objetivo_valido = (candidatos.fcl_objetivo.notna()
                       & candidatos.fecha_publicacion_fcl_objetivo.gt(candidatos.fecha_corte))
    candidatos['resultado'] = np.select(
        [~candidatos.fila_siguiente_misma_moneda, ~fcl_disponible, ~ipc_disponible, ~objetivo_valido],
        ['SIN_FILA_SIGUIENTE_MISMA_MONEDA', 'SIN_FCL_T_ACREDITADO_AL_CORTE',
         'SIN_INFLACION_ACREDITADA_AL_CORTE', 'SIN_FCL_OBJETIVO_DOCUMENTADO'],
        default='PAR_DOCUMENTADO',
    )
    muestra = candidatos.loc[candidatos.resultado.eq('PAR_DOCUMENTADO')].copy().sort_values(COHORTE + ['RPJ'])
    muestra['pares_previos_disponibles_misma_moneda'] = [
        int((muestra.Moneda.eq(r.Moneda) & muestra.anio_objetivo.lt(r.anio_objetivo)
             & muestra.fecha_publicacion_fcl_objetivo.le(r.fecha_corte)).sum())
        for r in muestra.itertuples()
    ]
    resumen = (candidatos.groupby(COHORTE + ['resultado']).size().unstack(fill_value=0)
               .reindex(columns=['PAR_DOCUMENTADO', 'SIN_FCL_OBJETIVO_DOCUMENTADO',
                                 'SIN_INFLACION_ACREDITADA_AL_CORTE', 'SIN_FCL_T_ACREDITADO_AL_CORTE',
                                 'SIN_FILA_SIGUIENTE_MISMA_MONEDA'], fill_value=0).reset_index())
    resumen.columns.name = None
    resumen['origenes_panel'] = resumen.iloc[:, len(COHORTE):].sum(axis=1)
    origenes = candidatos.loc[candidatos.fcl_t.notna()].sort_values(COHORTE + ['RPJ'])
    return {'muestra_historica': muestra, 'cobertura_por_cohorte': resumen, 'origenes_con_fcl_publicado': origenes}


def cargar_fuentes():
    previas = pd.read_csv(ESTADOS_SMV, dtype={'RPJ': 'string'})
    adicionales = pd.read_csv(HERE / 'publicaciones_adicionales.csv', dtype={'RPJ': 'string'})
    if not previas.columns.equals(adicionales.columns) or adicionales.duplicated(KEY).any():
        raise ValueError('Las publicaciones adicionales tienen claves o columnas incompatibles')
    versiones = (pd.concat([previas, adicionales], ignore_index=True)
                 .sort_values('fecha_publicacion_version', kind='stable').drop_duplicates(KEY))
    return versiones_historicas(publicaciones_financieras=versiones)


def ejecutar():
    panel = pd.read_csv(ROOT / 'data/processed/panel_fcl_preliminar.csv',
                        usecols=KEY + ['TipoSector'], dtype={'RPJ': 'string'})
    fuentes = cargar_fuentes()
    return construir_muestra(panel, fuentes['FCL_publicado_al_corte'], fuentes['versiones_por_anio'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Regenera y comprueba las salidas')
    args = parser.parse_args()
    salidas = ejecutar()
    destino = HERE / 'salidas'
    if not args.check:
        destino.mkdir(exist_ok=True)
    for nombre, tabla in salidas.items():
        archivo = destino / f'{nombre}.csv'
        datos = tabla.to_csv(index=False).encode()
        if args.check:
            if archivo.read_bytes() != datos:
                raise SystemExit(f'Salida distinta: {archivo.name}')
        else:
            archivo.write_bytes(datos)
    print(f"{'CHECK OK. ' if args.check else ''}{len(salidas['muestra_historica'])} pares documentados.")


if __name__ == '__main__':
    main()
