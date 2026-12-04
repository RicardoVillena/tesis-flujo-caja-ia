import unittest

import pandas as pd

from mejora_dataset.avance_05_resultados.verificar_confiabilidad import conciliar_partida


class ConciliacionTest(unittest.TestCase):
    def test_distingue_cero_discrepancia_y_moneda(self):
        fila = pd.Series(dict(Ejercicio=2010, Moneda='Soles', TipoInformacion='Anual Individual',
                              Trimestre='Anual', CAPEX_reportado=0, codigo_CAPEX='CAPEX'))
        cuenta = dict(Ejercicio='2010', Moneda='Soles', TipoInformacion='Anual Individual',
                      Trimestre='Anual', Monto1=0, Monto2=31)
        datos = ({'CAPEX': cuenta}, 'CAPEX_reportado', 'codigo_CAPEX')
        self.assertEqual(conciliar_partida(fila, *datos), ('COINCIDE_SMV', 0))
        cuenta['Monto1'] = -10
        self.assertEqual(conciliar_partida(fila, *datos), ('IMPORTE_DIFIERE', -10))
        cuenta['Moneda'] = 'D lares'
        self.assertEqual(conciliar_partida(fila, *datos), ('METADATOS_DIFIEREN', -10))
