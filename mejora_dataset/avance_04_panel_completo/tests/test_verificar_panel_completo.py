"""Pruebas del Avance 04. Desde la raíz:
    python -m unittest discover -s mejora_dataset/avance_04_panel_completo/tests -v
Solo biblioteca estándar; sin red.
"""
import csv
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import verificar_panel_completo as m  # noqa: E402
import descargar_anios_prueba as d  # noqa: E402


def leer(nombre):
    with (m.SALIDAS / nombre).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


class TestDiseno(unittest.TestCase):
    def test_particion_generadores_prueba(self):
        self.assertEqual(d.ANIOS_PRUEBA, m.PRUEBA)
        self.assertEqual(len(m.PRUEBA), 16)
        self.assertEqual(set(m.PRUEBA) | set(m.GENERADORES), set(range(2005, 2026)))
        self.assertFalse(set(m.PRUEBA) & set(m.GENERADORES))

    def test_registro_de_las_32_consultas(self):
        for carpeta in ('flujo', 'balance'):
            ev = [json.loads(x) for x in (HERE / 'fuente' / carpeta / 'descargas.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual(sorted(e['ejercicio'] for e in ev if e['estado'] == 'ok'), list(m.PRUEBA))

    def test_reutiliza_las_funciones_de_los_avances_02_y_03(self):
        self.assertTrue(m.c2.__file__.endswith('avance_02_piloto_flujo/conciliar_flujo_piloto.py'))
        self.assertTrue(m.v3.__file__.endswith('avance_03_escala/verificar_escala.py'))

    def test_muestra_preregistrada_y_panel_sin_cambios(self):
        self.assertEqual(m.sha(m.MUESTRA.read_bytes()), m.MUESTRA_SHA.read_text(encoding='utf-8').split()[0])
        self.assertEqual(m.sha(m.v3.PANEL.read_bytes()), m.v3.PANEL_SHA256)

    def test_salidas_reproducibles_byte_a_byte(self):
        self.assertEqual(m.main(['--check']), 0)


class TestResultados(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = {r['hipotesis']: r for r in leer('hipotesis_confirmatorias.csv')}

    def test_hipotesis_no_refutadas(self):
        for hid, n in (('H2', 2815), ('H3', 434), ('H4', 30), ('H5', 148), ('H6', 2123)):
            self.assertEqual((self.h[hid]['resultado'], int(self.h[hid]['casos_evaluables_anios_prueba'])), ('NO_REFUTADA', n), hid)

    def test_h1_refutada_por_un_unico_caso(self):
        self.assertEqual((self.h['H1']['resultado'], self.h['H1']['contradicciones']), ('REFUTADA', '1'))
        c = [r for r in leer('contradicciones.csv') if r['hipotesis'] == 'H1']
        self.assertEqual([(r['RPJ'], r['Ejercicio'], r['partida']) for r in c], [('J40989', '2025', 'FCO')])

    def test_h6_no_evaluables_declarados(self):
        self.assertIn('159', self.h['H6']['nota'])
        self.assertIn('2005: 159', self.h['H6']['nota'])

    def test_unica_reexpresion_de_escala_es_cd0009(self):
        r = leer('reexpresiones_escala_1000.csv')
        self.assertEqual({(x['RPJ'], x['Ejercicio']) for x in r}, {('CD0009', '2015'), ('CD0009', '2016')})

    def test_conciliacion_cubre_todo_el_panel(self):
        self.assertEqual(len(leer('conciliacion_partidas.csv')), 2 * 4221)
        self.assertEqual(len(leer('escala_por_fila.csv')), 4221)


if __name__ == '__main__':
    unittest.main()
