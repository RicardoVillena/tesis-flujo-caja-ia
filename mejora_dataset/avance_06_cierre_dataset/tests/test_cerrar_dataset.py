import unittest

import pandas as pd

from mejora_dataset.avance_06_cierre_dataset.cerrar_dataset import (
    ATRIBUTO, EVIDENCIA, FCL, clasificar_disponibilidad, fecha_corte,
)


class DisponibilidadTest(unittest.TestCase):
    def test_distingue_fecha_valor_y_filas_sin_evidencia(self):
        valores = pd.DataFrame([
            (rpj, 2020, 'Soles', FCL, pd.Timestamp(fecha_corte(2020)), valor)
            for rpj, valor in [('A', 42.0), ('B', 42.0), ('C', 42.0), ('D', 42.0), ('E', None)]
        ], columns=ATRIBUTO + ['fecha_corte', 'valor_panel'])
        evidencia = pd.DataFrame([
            ('A', 2020, 'Soles', FCL, '2021-04-30', '1', 'documento A', 42),
            ('B', 2020, 'Soles', FCL, '2021-05-01', '1', 'documento B', 42),
            ('C', 2020, 'Soles', FCL, '2021-04-05', '1', 'documento C', 50),
        ], columns=EVIDENCIA)
        estados = clasificar_disponibilidad(valores, evidencia).set_index('RPJ').estado_temporal
        self.assertEqual(estados.to_dict(), {
            'A': 'ACREDITADO_AL_CORTE', 'B': 'VERSION_POSTERIOR_AL_CORTE',
            'C': 'VERSION_CON_VALOR_DISTINTO', 'D': 'SIN_EVIDENCIA_FECHADA', 'E': 'SIN_DATO_PANEL',
        })
        evidencia.loc[0, 'fecha_publicacion_version'] = '2020-12-30'
        with self.assertRaisesRegex(ValueError, 'cierre del ejercicio'):
            clasificar_disponibilidad(valores, evidencia)
