import unittest

import pandas as pd

from mejora_dataset.avance_08_muestra_historica.construir_muestra import VARIABLE, construir_muestra


class MuestraTest(unittest.TestCase):
    def test_solo_incluye_anio_siguiente_misma_moneda_y_corte(self):
        panel = pd.DataFrame([
            ('A', 2020, 'Soles', 'MINERAS'), ('A', 2021, 'Soles', 'MINERAS'),
            ('A', 2022, 'Soles', 'MINERAS'), ('B', 2020, 'Soles', 'DIVERSOS'),
            ('B', 2021, 'D lares', 'DIVERSOS'), ('C', 2020, 'Soles', 'DIVERSOS'),
            ('C', 2021, 'Soles', 'DIVERSOS'),
        ], columns=['RPJ', 'Ejercicio', 'Moneda', 'TipoSector'])
        fcl = panel.drop(columns='TipoSector').assign(
            fecha_publicacion_version=['2021-04-30', '2022-04-30', '2023-04-30',
                                       '2021-03-30', '2022-03-30', '2021-05-01', '2022-03-30'],
            id_version='v1', fuente='fuente', FCL_publicado_al_corte=42, estado_temporal='COINCIDE',
        )
        publicaciones = pd.DataFrame({
            'Ejercicio': [2020, 2021], 'variable': VARIABLE,
            'fecha_publicacion_version': ['2021-02-01', '2022-02-01'],
            'id_version': 'serie', 'fuente': 'fuente', 'valor_historico_al_corte': 1.2,
        })
        resultado = construir_muestra(panel, fcl, publicaciones)
        muestra = resultado['muestra_historica']
        self.assertEqual(list(zip(muestra.RPJ, muestra.anio_objetivo)), [('A', 2021), ('A', 2022)])
        self.assertEqual(muestra.pares_previos_disponibles_misma_moneda.tolist(), [0, 1])
        origenes = resultado['origenes_con_fcl_publicado'].set_index(['RPJ', 'Ejercicio'])
        self.assertEqual(origenes.at[('B', 2020), 'resultado'], 'SIN_FILA_SIGUIENTE_MISMA_MONEDA')
        self.assertEqual(origenes.at[('C', 2020), 'resultado'], 'SIN_FCL_T_ACREDITADO_AL_CORTE')
