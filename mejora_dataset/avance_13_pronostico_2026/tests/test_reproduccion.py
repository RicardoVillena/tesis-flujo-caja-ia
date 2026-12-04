"""Pruebas de regresión del avance_13_pronostico_2026. Desde la raíz del repositorio:
    python -m unittest discover -s mejora_dataset/avance_13_pronostico_2026/tests -v
Ejecutan los scripts con --check (no reescriben salidas) y comprueban que el
panel original no cambia. Sin red.
"""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import unittest

RAIZ = Path(__file__).resolve().parents[3]
PANEL = RAIZ / 'data' / 'processed' / 'panel_fcl_preliminar.csv'
PANEL_SHA256 = '5e27fa02d209b571c4e4e5da26137d6f12a3d7b8c2c1125f6de2d982a6ac8008'
SCRIPTS = ['congelar.py', ]


def ejecutar(*args):
    return subprocess.run([sys.executable, *args], cwd=RAIZ, capture_output=True, text=True, timeout=900)


class TestReproduccion(unittest.TestCase):
    def test_check_reproduce_salidas_y_panel_intacto(self):
        for script in SCRIPTS:
            with self.subTest(script=script):
                r = ejecutar(f'mejora_dataset/avance_13_pronostico_2026/{script}', '--check')
                self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        self.assertEqual(sha256(PANEL.read_bytes()).hexdigest(), PANEL_SHA256)

    def test_sin_resultados_2026_no_calcula_metricas(self):
        plantilla = 'mejora_dataset/avance_13_pronostico_2026/congelado/plantilla_resultados_2026.csv'
        r = ejecutar('mejora_dataset/avance_13_pronostico_2026/congelar.py', '--evaluar', plantilla)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        self.assertIn('RMSE y MAE pendientes', r.stdout)
        # Nada después del aviso: ni tabla de métricas ni contrastes.
        self.assertEqual(r.stdout.rstrip().splitlines()[-1], 'RMSE y MAE pendientes hasta completar todos los casos congelados.')


if __name__ == '__main__':
    unittest.main()
