import unittest

import numpy as np
import pandas as pd

from mejora_dataset.avance_05_resultados.auditar_dataset import reconstruir


class ReconstruccionTest(unittest.TestCase):
    def test_respeta_cero_reportado_ausencia_y_capex_positivo(self):
        original = pd.DataFrame({
            'RPJ': ['A', 'B', 'C'], 'Ejercicio': [2010] * 3, 'Moneda': ['Soles'] * 3,
            'TipoSector': ['DIVERSOS'] * 3, 'FCO': [np.nan, np.nan, 12.0],
            'CAPEX_reportado': [0.0, np.nan, 4.0], 'FCL_preliminar': [np.nan] * 3,
            'codigo_FCO': [None, None, '3D01ST'], 'codigo_CAPEX': ['3D0206', None, '3D0206'],
            'estado_FCL': ['INCOMPLETO', 'INCOMPLETO', 'REVISAR_CAPEX_POSITIVO'],
        })
        cuenta = {'Ejercicio': '2010', 'Moneda': 'Soles', 'Monto1': 42, 'Monto2': 999,
                  'DescripcionCuenta': 'Flujo de actividades de operación'}
        flujos = {2010: {rpj: {'3D08ST': cuenta} for rpj in ('A', 'B')}}
        nuevo, cambios = reconstruir(original, flujos, {2010: 'hash'})
        self.assertEqual(list(cambios.codigo_fuente), ['3D08ST', '3D08ST'])
        self.assertEqual(list(nuevo.FCO), [42.0, 42.0, 12.0])
        self.assertEqual(nuevo.at[0, 'FCL_preliminar'], 42.0)
        self.assertTrue(nuevo.loc[1:, 'FCL_preliminar'].isna().all())
        self.assertEqual(nuevo.at[2, 'estado_FCL'], 'REVISAR_CAPEX_POSITIVO')
        self.assertTrue(original.FCL_preliminar.isna().all())
