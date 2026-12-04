import unittest

import pandas as pd

from mejora_dataset.avance_07_versiones_historicas.construir_versiones import VARIABLES, conciliar_serie


class PublicacionesTest(unittest.TestCase):
    def test_coteja_precision_y_descarta_publicacion_posterior(self):
        ipc, pbi = VARIABLES
        macro = pd.DataFrame({'Ejercicio': [2023, 2024], ipc: [3.23738, 1.96630], pbi: [-0.3507, 3.5153]})
        url = 'https://www.bcrp.gob.pe/informe.pdf'
        publicaciones = pd.DataFrame([
            (2023, ipc, '2024-04-30', 'A', url, 3.24, 2),
            (2023, pbi, '2024-02-22', 'B', url, -0.6, 1),
            (2024, ipc, '2025-05-01', 'C', url, 1.97, 2),
        ], columns=['Ejercicio', 'variable', 'fecha_publicacion_version', 'id_version',
                    'fuente', 'valor_publicado', 'decimales'])
        cotejo = conciliar_serie(macro, publicaciones).set_index(['Ejercicio', 'variable'])
        self.assertEqual(cotejo.loc[(2023, ipc), 'estado'], 'COINCIDE_A_PRECISION_PUBLICADA')
        self.assertEqual(cotejo.loc[(2023, pbi), 'estado'], 'DIFIERE_A_PRECISION_PUBLICADA')
        self.assertEqual(cotejo.loc[(2023, pbi), 'valor_historico_al_corte'], -0.6)
        self.assertEqual(cotejo.loc[(2024, ipc), 'estado'], 'PUBLICADA_DESPUES_DEL_CORTE')
        self.assertTrue(pd.isna(cotejo.loc[(2024, ipc), 'valor_historico_al_corte']))
        self.assertEqual(cotejo.loc[(2024, pbi), 'estado'], 'SIN_PUBLICACION_EN_INVENTARIO')
