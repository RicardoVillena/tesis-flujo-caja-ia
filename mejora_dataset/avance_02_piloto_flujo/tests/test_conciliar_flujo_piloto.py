"""Pruebas del piloto obtener_FlujoEfectivo (Avance 02). Desde la raíz:
    python -m unittest discover -s mejora_dataset/avance_02_piloto_flujo/tests -v
Solo biblioteca estándar; no consulta la red. Las pruebas sintéticas no tocan archivos.
"""
import csv
import json
import sys
import unittest
from collections import Counter
from decimal import Decimal
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import conciliar_flujo_piloto as c  # noqa: E402
import descargar_flujo_piloto as d  # noqa: E402


def leer(nombre):
    with (c.SALIDAS / nombre).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def fila_muestra(rpj='A', ej='2015', fco='100', capex='-10', cf='3D01ST', cc='3D0206', rev='False'):
    return dict(RPJ=rpj, Ejercicio=ej, Moneda='Soles', TipoSector='INDUSTRIALES', codigo_FCO=cf, codigo_CAPEX=cc,
                FCO=fco, CAPEX_reportado=capex, revision_interanual=rev, observaciones_avance_01='')


def cuenta(m1, m2=0, desc='x'):
    return dict(Monto1=m1, Monto2=m2, DescripcionCuenta=desc)


class TestEntradas(unittest.TestCase):
    def test_ejercicios_iguales_en_protocolo_descarga_y_conciliacion(self):
        self.assertEqual(d.EJERCICIOS, c.EJERCICIOS)
        self.assertEqual((d.PERIODO, d.TIPO), ('A', 'I'))
        protocolo = (HERE / 'PROTOCOLO_PILOTO.md').read_text(encoding='utf-8')
        for ej in d.EJERCICIOS:
            self.assertIn(f'| {ej} |', protocolo)

    def test_muestra_igual_a_preregistro(self):
        filas, h = c.leer_muestra()
        self.assertEqual(len(filas), 1073)
        self.assertEqual({f['Ejercicio'] for f in filas}, {str(e) for e in c.EJERCICIOS})

    def test_muestra_alterada_se_rechaza(self):
        with mock.patch.object(c, 'MUESTRA_SHA', HERE / 'PROTOCOLO_PILOTO.md'):
            with self.assertRaises(Exception):
                c.leer_muestra()

    def test_reportes_iguales_al_registro_de_descarga(self):
        ev = c.registro_descargas()
        self.assertEqual(sorted(ev), list(c.EJERCICIOS))
        for ej in c.EJERCICIOS:
            filas, h = c.leer_reporte(ej, ev)
            self.assertEqual(h, ev[ej]['sha256'])
            self.assertEqual({f['Ejercicio'] for f in filas}, {str(ej)})

    def test_reporte_con_hash_distinto_se_rechaza(self):
        ev = c.registro_descargas()
        ev[2016] = dict(ev[2016], sha256='0' * 64)
        with self.assertRaises(ValueError):
            c.leer_reporte(2016, ev)

    def test_panel_original_sin_cambios(self):
        self.assertEqual(c.sha256_bytes(c.PANEL.read_bytes()), c.PANEL_SHA256)

    def test_salidas_reproducibles_byte_a_byte(self):
        self.assertEqual(c.main(['--check']), 0)


class TestResultadosPreregistrados(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conc = leer('conciliacion_partidas.csv')

    def test_una_fila_por_fila_y_partida(self):
        self.assertEqual(len(self.conc), 2 * 1073)
        self.assertEqual(len({(x['RPJ'], x['Ejercicio'], x['partida']) for x in self.conc}), 2 * 1073)

    def test_c1_todas_las_partidas_con_valor_coinciden_con_monto1(self):
        con_valor = [x for x in self.conc if x['valor_panel'] != '']
        self.assertEqual(len(con_valor), 1049 + 1009)
        self.assertTrue(all(x['c1_coincide'] == 'True' for x in con_valor))
        self.assertEqual(Counter(x['estado'] for x in self.conc)['DIFIERE'], 0)
        self.assertEqual(Counter(x['estado'] for x in self.conc)['IDENTICO_COMPARATIVO'], 0)

    def test_hrev_bandera_equivale_a_reexpresion(self):
        tabla = {(r['ejercicio'], r['revision_interanual'], r['c3_reexpresion_fco_o_capex']): int(r['filas'])
                 for r in leer('contingencia_hrev.csv')}
        self.assertEqual(tabla[('TOTAL', 'True', 'DIFIERE')], 212)
        self.assertEqual(tabla[('TOTAL', 'True', 'IGUAL')], 0)
        self.assertEqual(tabla[('TOTAL', 'True', 'NO_EVALUABLE')], 0)
        self.assertEqual(tabla[('TOTAL', 'False', 'DIFIERE')], 0)

    def test_c4_capex_cero_es_cero_reportado(self):
        c4 = leer('c4_capex_vacio_o_cero.csv')
        ceros = {r['situacion_en_fuente'] for r in c4 if r['valor_panel'] == 'cero'}
        self.assertEqual(ceros, {'cuenta_presente_con_0'})
        self.assertEqual(sum(int(r['filas']) for r in c4 if r['valor_panel'] == 'cero'), 149)

    def test_descripciones_oficiales_de_los_ocho_codigos(self):
        codigos = {r['cuenta'] for r in leer('descripciones_oficiales_cuentas.csv')}
        self.assertEqual(codigos, c.CODIGOS_PANEL)


class TestReglas(unittest.TestCase):
    """Reportes sintéticos en memoria: {ejercicio: {RPJ: {Cuenta: fila}}}."""

    def reportes(self, t, t1=None):
        base = {e: {} for e in c.EJERCICIOS}
        base[2015], base[2016] = t, (t1 or {})
        return base

    def estado(self, muestra, rep, partida='FCO'):
        return next(x for x in c.conciliar(muestra, rep) if x['partida'] == partida)

    def test_identico_ambos_y_reexpresion(self):
        rep = self.reportes({'A': {'3D01ST': cuenta(100), '3D0206': cuenta(-10)}},
                            {'A': {'3D01ST': cuenta(0, 100), '3D0206': cuenta(0, -12)}})
        self.assertEqual(self.estado([fila_muestra()], rep)['estado'], 'IDENTICO_AMBOS')
        capex = self.estado([fila_muestra()], rep, 'CAPEX')
        self.assertEqual((capex['estado'], capex['c3_reexpresion']), ('IDENTICO_CORRIENTE', 'DIFIERE'))

    def test_identico_comparativo_y_difiere(self):
        rep = self.reportes({'A': {'3D01ST': cuenta(90), '3D0206': cuenta(-11)}},
                            {'A': {'3D01ST': cuenta(0, 100), '3D0206': cuenta(0, -9)}})
        self.assertEqual(self.estado([fila_muestra()], rep)['estado'], 'IDENTICO_COMPARATIVO')
        x = self.estado([fila_muestra()], rep, 'CAPEX')
        self.assertEqual((x['estado'], x['diferencia_panel_menos_monto1']), ('DIFIERE', '1'))

    def test_ausencias(self):
        self.assertEqual(self.estado([fila_muestra()], self.reportes({}))['estado'], 'EMPRESA_AUSENTE_EN_FUENTE')
        rep = self.reportes({'A': {'3D08ST': cuenta(100)}})
        self.assertEqual(self.estado([fila_muestra()], rep)['estado'], 'CODIGO_AUSENTE_EN_FUENTE')
        x = self.estado([fila_muestra(capex='', cc='')], rep, 'CAPEX')
        self.assertEqual((x['estado'], x['codigo'], x['c4_capex_vacio_o_cero']), ('PANEL_VACIO', '3D0206', 'cuenta_ausente'))

    def test_c4_cero_presente(self):
        rep = self.reportes({'A': {'3D01ST': cuenta(100), '3D0206': cuenta(0)}})
        x = self.estado([fila_muestra(capex='0')], rep, 'CAPEX')
        self.assertEqual(x['c4_capex_vacio_o_cero'], 'cuenta_presente_con_0')

    def test_variante_rpj_con_espacios(self):
        rep = self.reportes({'A   ': {'3D01ST': cuenta(100), '3D0206': cuenta(-10)}})
        x = self.estado([fila_muestra()], rep)
        self.assertEqual((x['clave_rpj_fuente'], x['estado']), ('espacios', 'IDENTICO_CORRIENTE'))

    def test_decimales_exactos_e_importes_no_finitos(self):
        self.assertEqual(c.dec('0.07') * 100, Decimal('7.00'))
        self.assertEqual(c.dec(7.0), c.dec('7'))
        with self.assertRaises(ValueError):
            c.dec('NaN')

    def test_cuenta_duplicada_se_rechaza(self):
        with self.assertRaises(ValueError):
            c.indexar([dict(RPJ='A', Cuenta='3D01ST'), dict(RPJ='A', Cuenta='3D01ST')])


if __name__ == '__main__':
    unittest.main()
