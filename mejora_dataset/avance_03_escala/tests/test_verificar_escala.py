"""Pruebas del Avance 03. Desde la raíz:
    python -m unittest discover -s mejora_dataset/avance_03_escala/tests -v
Solo biblioteca estándar; sin red. Las pruebas sintéticas no tocan archivos.
"""
import csv
import sys
import unittest
from collections import Counter
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import verificar_escala as v  # noqa: E402
import descargar_balance as d  # noqa: E402


def leer(nombre):
    with (v.SALIDAS / nombre).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


class TestEntradas(unittest.TestCase):
    def test_ejercicios_y_operacion_del_protocolo(self):
        self.assertEqual(d.EJERCICIOS, v.EJERCICIOS)
        self.assertEqual(d.OPERACION, 'obtener_BalanceGeneral')
        protocolo = (HERE / 'PROTOCOLO_ESCALA.md').read_text(encoding='utf-8')
        self.assertIn('2009, 2010, 2015, 2016 y 2017', protocolo)

    def test_diccionario_oficial_sin_unidad_ni_fecha(self):
        with (HERE / 'diccionario_oficial_smv.csv').open(encoding='utf-8', newline='') as f:
            campos = [r['campo'].lower() for r in csv.DictReader(f) if r['seccion'] == 'salida']
        self.assertEqual(len(campos), 15)
        self.assertFalse(any('unidad' in c or 'escala' in c or 'fecha' in c for c in campos))

    def test_reportes_iguales_al_registro_de_descarga(self):
        for e in v.EJERCICIOS:
            v.leer(v.FUENTE_BAL, 'smv_balancegeneral', e)
            v.leer(v.FUENTE_FLU, 'smv_flujoefectivo', e)

    def test_panel_original_sin_cambios(self):
        self.assertEqual(v.sha(v.PANEL.read_bytes()), v.PANEL_SHA256)

    def test_salidas_reproducibles_byte_a_byte(self):
        self.assertEqual(v.main(['--check']), 0)


class TestResultadosPreregistrados(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.filas = leer('escala_por_fila.csv')

    def test_una_fila_por_registro_de_la_muestra(self):
        self.assertEqual(len(self.filas), 1073)

    def test_e2_e3_se_cumplen_en_todo_el_formato_d(self):
        d_ = [f for f in self.filas if f['formato_D'] == 'True']
        self.assertEqual(len(d_), 783)
        self.assertEqual({f['e2'] for f in d_}, {'CUMPLE'})
        self.assertEqual({f['e3'] for f in d_}, {'CUMPLE'})
        self.assertEqual(Counter(f['e1'] for f in d_)['NO_CUMPLE'], 0)

    def test_cd0009_reexpresion_de_escala_por_el_emisor(self):
        cd = {f['Ejercicio']: f for f in self.filas if f['RPJ'] == 'CD0009'}
        self.assertEqual(cd['2016']['e4'], 'REEXPRESION_ESCALA_1000')
        self.assertEqual((cd['2016']['activo_total_panel'], cd['2016']['activo_total_comparativo_t1']), ('67619923', '67620'))
        self.assertEqual(cd['2015']['e4'], 'REEXPRESION_ESCALA_1000')
        self.assertEqual(sum(f['e4'] == 'REEXPRESION_ESCALA_1000' for f in self.filas), 2)

    def test_fossal_2016_sin_reexpresion(self):
        fo = next(f for f in self.filas if 'FOSSAL' in f['NombreEmpresa'] and f['Ejercicio'] == '2016')
        self.assertEqual((fo['e4'], fo['activo_total_panel']), ('IGUAL', '1'))


class TestReglas(unittest.TestCase):
    def test_clasificacion_e4(self):
        D = Decimal
        self.assertEqual(v.clasificar_e4(D(5), D(5)), 'IGUAL')
        self.assertEqual(v.clasificar_e4(D(67619923), D(67620)), 'REEXPRESION_ESCALA_1000')
        self.assertEqual(v.clasificar_e4(D(60862), D(60752732)), 'REEXPRESION_ESCALA_1000')
        self.assertEqual(v.clasificar_e4(D(100), D(110)), 'OTRA_DIFERENCIA')
        self.assertEqual(v.clasificar_e4(D(100000), D(100)), 'REEXPRESION_ESCALA_1000')
        self.assertEqual(v.clasificar_e4(D(10000), D(100)), 'OTRA_DIFERENCIA')  # ×100, fuera del intervalo
        self.assertEqual(v.clasificar_e4(D(-5), D(5000)), 'OTRA_DIFERENCIA')
        self.assertEqual(v.clasificar_e4(None, D(1)), 'NO_EVALUABLE')

    def test_seleccion_unica_por_descripcion(self):
        cuentas = {'1D0109': dict(DescripcionCuenta='Efectivo y Equivalentes  al Efectivo'),
                   '1D020T': dict(DescripcionCuenta='TOTAL DE ACTIVOS'),
                   '3D04ST': dict(DescripcionCuenta='Efectivo y equivalentes al efectivo')}
        self.assertIs(v.unica(cuentas, lambda n: n in v.DESC_EFECTIVO), cuentas['1D0109'])
        self.assertIs(v.unica(cuentas, v.es_total), cuentas['1D020T'])
        cuentas['1D0199'] = dict(DescripcionCuenta='Efectivo y equivalentes de efectivo')
        self.assertIsNone(v.unica(cuentas, lambda n: n in v.DESC_EFECTIVO))  # ambigua -> no identificable

    def test_normalizacion(self):
        self.assertEqual(v.norm('  Total  Activo '), 'total activo')
        self.assertEqual(v.norm('Situación'), 'situacion')

    def test_importe_no_finito(self):
        with self.assertRaises(ValueError):
            v.dec('Infinity')


if __name__ == '__main__':
    unittest.main()
