import unittest

import pandas as pd

from mejora_dataset.avance_09_ampliacion.ampliar_muestra import conciliar_fcl


class CotejoTest(unittest.TestCase):
    def test_conserva_precision_y_excluye_version_posterior(self):
        panel = pd.DataFrame({'RPJ': ['A', 'B'], 'Ejercicio': [2024, 2024], 'Moneda': 'Soles',
                              'FCL_preliminar': [-3611, 279888]})
        publicaciones = panel.drop(columns='FCL_preliminar').assign(
            fecha_publicacion_version=['2025-04-30', '2025-05-01'], id_version=['a', 'b'],
            aviso_publicacion='https://www.smv.gob.pe/aviso.pdf',
            estados_financieros='https://www.smv.gob.pe/estados.pdf', divisor_a_miles=[1000, 1],
            FCO_fuente=[394558, 279974], CAPEX_fuente=[-4004830, -86],
        )
        resultados = conciliar_fcl(publicaciones, panel).set_index('RPJ')
        self.assertAlmostEqual(resultados.at['A', 'FCL_publicado_al_corte'], -3610.272)
        self.assertEqual(resultados.at['A', 'estado_temporal'], 'VERSION_CON_VALOR_DISTINTO')
        self.assertEqual(resultados.at['B', 'estado_temporal'], 'VERSION_POSTERIOR_AL_CORTE')
        self.assertTrue(pd.isna(resultados.at['B', 'FCL_publicado_al_corte']))
