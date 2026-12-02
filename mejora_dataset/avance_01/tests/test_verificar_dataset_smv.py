"""Pruebas del avance 01. Ejecutar desde la raíz del repositorio:
    python -m unittest discover -s mejora_dataset/avance_01/tests -v
Solo biblioteca estándar. Las pruebas negativas alteran copias en memoria, nunca archivos.
"""
import copy
import csv
import json
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import verificar_dataset_smv as v  # noqa: E402

SALIDAS = v.SALIDAS


def leer(nombre):
    with (SALIDAS / nombre).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def fila_sintetica(rpj, anio, **kw):
    base = dict(RPJ=rpj, NombreEmpresa='X', Ejercicio=str(anio), TipoEmpresa=v.EMISORAS, TipoSector='INDUSTRIALES',
                Moneda='Soles', ActivoTotal='1000', PasivoTotal='500', TotalIngreso='800', FCO='100',
                CAPEX_reportado='-10', FCL_preliminar='90', codigo_FCO='3D01ST', codigo_CAPEX='3D0206',
                revision_interanual='False', estado_FCL='PRELIMINAR')
    base.update(kw)
    return base


class TestSeleccion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, cls.records = v.load_xml_records()
        cls.header, cls.panel = v.load_panel()
        cls.sel, cls.diffs, cls.coincide = v.verify_selection(cls.records, cls.panel)

    def test_inventario_xml_igual_a_referencia(self):
        traz = json.loads(v.TRAZABILIDAD.read_text(encoding='utf-8'))
        self.assertEqual(len(self.files), 22)
        self.assertEqual({f['archivo']: f['sha256'] for f in self.files},
                         {i['archivo']: i['sha256'] for i in traz['inventario']})
        self.assertEqual(sum(f['duplicado_de'] is not None for f in self.files), 1)
        self.assertEqual(len(self.records), traz['registros_extraidos_sin_archivos_duplicados'])

    def test_regla_emisoras_reproduce_el_panel(self):
        self.assertEqual(self.sel['registros_xml_sin_archivos_duplicados'], 5997)
        self.assertEqual(self.sel['registros_seleccionados_por_regla'], 4221)
        self.assertEqual(self.sel['registros_excluidos_por_regla'], 1776)
        self.assertTrue(self.sel['seleccion_igual_a_panel'])
        self.assertEqual(self.sel['total_diferencias'], 0, self.diffs[:5])

    def test_ninguna_emisora_excluida_ninguna_otra_incluida(self):
        self.assertEqual(self.sel['emisoras_fuera_del_panel'], 0)
        self.assertEqual(self.sel['no_emisoras_en_panel'], 0)
        self.assertEqual(self.sel['claves_panel_sin_xml'], 0)
        self.assertEqual(self.sel['rpj_excluidos_presentes_en_panel'], 0)
        self.assertNotIn(v.EMISORAS, self.sel['excluidos_por_tipo_empresa'])

    def test_campos_compartidos_coinciden(self):
        self.assertGreater(self.sel['celdas_compartidas_comparadas'], 0)
        self.assertEqual(self.sel['celdas_compartidas_distintas'], 0)
        self.assertTrue(all(self.coincide.values()))
        self.assertEqual(len(self.coincide), 4221)

    def test_la_regla_queda_registrada_como_inferida(self):
        self.assertTrue(self.sel['estado_regla'].startswith('INFERIDA'))

    def test_detecta_no_emisora_incluida_y_emisora_excluida(self):
        recs = copy.deepcopy(self.records)
        en_panel = next(r for r in recs if r['TipoEmpresa'] == v.EMISORAS)
        fuera = next(r for r in recs if r['TipoEmpresa'] != v.EMISORAS)
        en_panel['TipoEmpresa'] = 'SOCIEDADES AGENTES DE BOLSA'
        fuera['TipoEmpresa'] = v.EMISORAS
        sel, diffs, _ = v.verify_selection(recs, self.panel)
        self.assertFalse(sel['seleccion_igual_a_panel'])
        self.assertEqual(sel['no_emisoras_en_panel'], 1)
        self.assertEqual(sel['emisoras_fuera_del_panel'], 1)
        self.assertEqual({d['tipo'] for d in diffs}, {'no_emisora_en_panel', 'emisora_fuera_del_panel', 'campo_distinto'})

    def test_detecta_campo_distinto_y_clave_faltante(self):
        recs = copy.deepcopy(self.records)
        r = next(r for r in recs if r['TipoEmpresa'] == v.EMISORAS)
        r['ActivoTotal'] = -1
        recs.remove(next(x for x in recs if x['TipoEmpresa'] == v.EMISORAS and x is not r))
        sel, diffs, _ = v.verify_selection(recs, self.panel)
        self.assertEqual(sel['celdas_compartidas_distintas'], 1)
        self.assertEqual(sel['claves_panel_sin_xml'], 1)
        self.assertIn('ActivoTotal', {d['campo'] for d in diffs if d['tipo'] == 'campo_distinto'})

    def test_claves_duplicadas_no_se_concilian(self):
        record = next(r for r in self.records if r['TipoEmpresa'] == v.EMISORAS)
        key = v.record_key(record)
        panel_row = next(r for r in self.panel if v.record_key(r) == key)
        sel, diffs, coincide = v.verify_selection([record, record], [panel_row, panel_row])
        self.assertEqual((sel['registros_seleccionados_por_regla'], sel['registros_excluidos_por_regla']), (2, 0))
        self.assertEqual({d['tipo'] for d in diffs}, {'clave_duplicada_xml', 'clave_duplicada_panel'})
        self.assertFalse(coincide[key])

    def test_rechaza_rpj_numerico_y_campo_compartido_ausente(self):
        record = next(r for r in self.records if r['TipoEmpresa'] == v.EMISORAS)
        panel_row = next(r for r in self.panel if v.record_key(r) == v.record_key(record))
        with self.assertRaisesRegex(ValueError, 'Clave inválida'):
            v.verify_selection([dict(record, RPJ=123)], [panel_row])
        incompleto = dict(record)
        del incompleto['RUC']
        with self.assertRaisesRegex(ValueError, 'compartidos ausentes en XML'):
            v.verify_selection([incompleto], [panel_row])

    def test_xml_rechaza_carga_ambigua_o_json_de_forma_invalida(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'smv.xml'
            for cuerpo in ('<obtener_InfoFinancieraResult>{}</obtener_InfoFinancieraResult>',
                           '<obtener_InfoFinancieraResult>[]</obtener_InfoFinancieraResult>' * 2):
                with self.subTest(cuerpo=cuerpo):
                    path.write_text(f'<respuesta>{cuerpo}</respuesta>', encoding='utf-8')
                    with self.assertRaises(ValueError):
                        v.extract_xml(path)

    def test_reporta_variantes_de_espacios_sin_cambiar_claves_originales(self):
        self.assertEqual(self.sel['claves_xml_distintas'], 5997)
        self.assertEqual(self.sel['claves_xml_con_variantes_de_espacios'],
                         [{'RPJ': 'SG0005', 'Ejercicio': '2017', 'variantes': ['SG0005', 'SG0005    ']}])

    def test_panel_rechaza_encabezado_duplicado_y_fila_irregular(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'panel.csv'
            for contenido in ('RPJ,RPJ\n0001,0001\n',
                              'RPJ,Ejercicio\n0001\n',
                              'RPJ,Ejercicio\n0001,2017,extra\n'):
                with self.subTest(contenido=contenido):
                    path.write_text(contenido, encoding='utf-8')
                    with self.assertRaises(ValueError):
                        v.load_panel(path)

    def test_no_actualiza_salidas_si_la_seleccion_falla(self):
        panel = [dict(r) for r in self.panel]
        panel[0]['ActivoTotal'] = '1'
        with tempfile.TemporaryDirectory() as tmp, patch.object(v, 'load_panel', return_value=(self.header, panel)):
            dest = Path(tmp)
            (dest / 'manifiesto.json').write_text('anterior', encoding='utf-8')
            sel, manifiesto, _ = v.build(dest)
            self.assertGreater(sel['total_diferencias'], 0)
            self.assertFalse(manifiesto['controles']['seleccion_y_campos_conciliados'])
            self.assertEqual((dest / 'manifiesto.json').read_text(encoding='utf-8'), 'anterior')
            self.assertEqual(list(dest.iterdir()), [dest / 'manifiesto.json'])


class TestDerivado(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.header, cls.panel = v.load_panel()
        cls.derivado = leer('panel_smv_anotaciones_calidad.csv')
        with (SALIDAS / 'panel_smv_anotaciones_calidad.csv').open(encoding='utf-8', newline='') as f:
            cls.header_der = next(csv.reader(f))
        cls.inc = leer('matriz_incidencias.csv')

    def test_conserva_exactamente_los_valores_originales(self):
        self.assertEqual(len(self.derivado), len(self.panel))
        self.assertEqual(self.header_der[:len(self.header)], self.header)
        for orig, der in zip(self.panel, self.derivado):
            for c in self.header:
                self.assertEqual(orig[c], der[c], (orig['RPJ'], orig['Ejercicio'], c))

    def test_solo_agrega_columnas_de_diagnostico(self):
        extra = self.header_der[len(self.header):]
        self.assertEqual(extra, v.COLUMNAS_Q)
        self.assertTrue(all(c.startswith('q_') for c in extra))
        self.assertEqual([d[0] for d in v.DICCIONARIO], v.COLUMNAS_Q)

    def test_originales_sin_cambios(self):
        traz = json.loads(v.TRAZABILIDAD.read_text(encoding='utf-8'))
        self.assertEqual(v.sha256(v.PANEL), traz['panel_sha256'])
        ref = {i['archivo']: i['sha256'] for i in traz['inventario']}
        self.assertEqual({p.name: v.sha256(p) for p in v.RAW_SMV.glob('*.xml')}, ref)
        man = json.loads((SALIDAS / 'manifiesto.json').read_text(encoding='utf-8'))
        self.assertTrue(all(man['controles'].values()), man['controles'])
        for ruta, h in man['entradas'].items():
            self.assertEqual(v.sha256(v.ROOT / ruta), h, ruta)

    def test_ninguna_observacion_es_error_confirmado(self):
        self.assertEqual({d['estado_verificacion'] for d in self.inc}, {v.ESTADO})
        self.assertEqual({d['q_estado_calidad'] for d in self.derivado},
                         {'SIN_OBSERVACIONES', 'CON_OBSERVACIONES_NO_VERIFICADAS'})

    def test_incidencias_coinciden_con_el_panel(self):
        n = Counter(d['tipo_incidencia'] for d in self.inc)
        p = self.panel
        self.assertEqual(n['fco_faltante'], sum(r['FCO'] == '' for r in p))
        self.assertEqual(n['capex_faltante'], sum(r['CAPEX_reportado'] == '' for r in p))
        self.assertEqual(n['capex_cero'], sum(r['CAPEX_reportado'] != '' and float(r['CAPEX_reportado']) == 0 for r in p))
        self.assertEqual(n['capex_positivo'], sum(r['estado_FCL'] == 'REVISAR_CAPEX_POSITIVO' for r in p))
        self.assertEqual(n['revision_interanual_marcada'], sum(r['revision_interanual'] == 'True' for r in p))
        self.assertEqual((n['fco_faltante'], n['capex_faltante'], n['revision_interanual_marcada']), (90, 247, 1271))

    def test_columnas_q_coinciden_con_la_matriz(self):
        por_fila = {(d['RPJ'], d['Ejercicio']) for d in self.inc}
        for r in self.derivado:
            con_obs = r['q_estado_calidad'] != 'SIN_OBSERVACIONES'
            self.assertEqual(con_obs, (r['RPJ'], r['Ejercicio']) in por_fila)
        self.assertEqual(sum(r['q_capex_cero'] == 'True' for r in self.derivado),
                         sum(d['tipo_incidencia'] == 'capex_cero' for d in self.inc))

    def test_ids_de_incidencia_unicos(self):
        ids = [d['id_incidencia'] for d in self.inc]
        self.assertEqual(len(ids), len(set(ids)))

    def test_incluye_los_saltos_del_sprint_08(self):
        saltos = {(d['RPJ'], d['Ejercicio'], d['variable']) for d in self.inc if d['tipo_incidencia'] == 'salto_escala_100x'}
        previos = v.load_csv(v.SALTOS_S08)
        self.assertEqual(len(previos), 23)
        for s in previos:
            self.assertIn((s['RPJ'], s['Ejercicio'], s['columna']), saltos)

    def test_saltos_equivalentes_en_el_alcance_del_sprint_08(self):
        integrado = v.load_csv(v.ROOT / 'data/processed/panel_financiero_macro_bursatil.csv')
        historial = {(r['RPJ'], int(r['Ejercicio'])): r for r in integrado}
        comparables = set()
        for r in self.inc:
            year = int(r['Ejercicio'])
            if r['tipo_incidencia'] != 'salto_escala_100x' or year > 2020:
                continue
            seg = historial[r['RPJ'], year]['segmento_temporal']
            siguientes = [historial.get((r['RPJ'], y), {}) for y in range(year, year + 4)]
            if any(s.get('segmento_temporal') == seg and s.get('particion') == 'entrenamiento' for s in siguientes):
                comparables.add((r['Moneda'], r['RPJ'], r['Ejercicio'], r['variable']))
        previos = {(r['moneda'], r['RPJ'], r['Ejercicio'], r['columna']) for r in v.load_csv(v.SALTOS_S08)}
        self.assertEqual(comparables, previos)

    def test_exposicion_publicada_por_anio_y_moneda(self):
        filas = leer('exposicion_evaluacion_externa.csv')
        self.assertEqual(len(filas), 234)
        obs = {(r['moneda'], r['anio_objetivo']): (int(r['pares_evaluados']), int(r['con_observacion_en_t_o_t_mas_1']))
               for r in filas if r['tipo_incidencia'] == 'TOTAL_OBSERVACIONES'}
        self.assertEqual(obs['TOTAL', 'TOTAL'], (666, 406))
        self.assertEqual(obs['D lares', 'TOTAL'], (119, 58))
        self.assertEqual(obs['Soles', 'TOTAL'], (547, 348))
        self.assertEqual([obs['TOTAL', str(y)] for y in range(2017, 2022)],
                         [(141, 96), (138, 90), (132, 71), (130, 70), (125, 79)])

    def test_vincula_los_casos_de_la_auditoria_de_unidades(self):
        der = {(r['RPJ'], r['Ejercicio']): r for r in self.derivado}
        casos = [c for c in v.load_csv(v.CASOS_UNIDADES) if c['tipo'] == 'ratio extremo']
        self.assertEqual(len(casos), 17)
        for c in casos:
            self.assertIn('ratio extremo', der[(c['RPJ'], c['Ejercicio'])]['q_caso_auditoria_unidades_previa'])

    def test_formatos_no_3D_en_sector_no_financiero(self):
        filas = [r for r in self.derivado if r['q_formato_no_3D_sector_no_financiero'] == 'True']
        self.assertEqual(len(filas), 96)
        self.assertTrue(all(r['TipoSector'] not in v.SECTORES_FINANCIEROS for r in filas))

    def test_indicadores_separan_correccion_de_deteccion(self):
        ind = {r['codigo']: r for r in leer('indicadores_antes_despues.csv')}
        self.assertEqual((ind['C1']['resultado_despues'], ind['C2']['resultado_despues']), ('0', '0'))
        self.assertEqual(ind['D1']['resultado_despues'], 'No evaluado')
        self.assertEqual({r['tipo_avance'] for r in ind.values()},
                         {'trazabilidad', 'deteccion_incidencias', 'correccion_datos', 'desempeno_predictivo'})

    def test_salidas_reproducibles_byte_a_byte(self):
        self.assertEqual(v.main(['--check']), 0)


class TestReglas(unittest.TestCase):
    def test_salto_de_escala(self):
        filas = [fila_sintetica('A', 2010), fila_sintetica('A', 2011, ActivoTotal='100000'),
                 fila_sintetica('A', 2012, ActivoTotal='1000'),
                 fila_sintetica('B', 2010), fila_sintetica('B', 2011, ActivoTotal='99000'),
                 fila_sintetica('C', 2010), fila_sintetica('C', 2011, ActivoTotal='100000', Moneda='D lares'),
                 fila_sintetica('D', 2010), fila_sintetica('D', 2012, ActivoTotal='100000')]
        q, inc = v.annotate(filas, {}, [])
        marcadas = {(f['RPJ'], f['Ejercicio']) for f, a in zip(filas, q) if a['q_salto_escala_100x']}
        self.assertEqual(marcadas, {('A', '2011'), ('A', '2012')})  # 100x y su reversión
        self.assertEqual(q[1]['q_pico_escala_reversion'], 'True')
        self.assertEqual(q[2]['q_pico_escala_reversion'], 'False')

    def test_cambio_de_formato_y_ceros(self):
        filas = [fila_sintetica('A', 2010), fila_sintetica('A', 2011, codigo_FCO='3F0501', CAPEX_reportado='0'),
                 fila_sintetica('A', 2012, codigo_FCO='', FCO='')]
        q, inc = v.annotate(filas, {}, [])
        self.assertEqual(q[1]['q_cambio_formato_fco'], '3D->3F')
        self.assertEqual(q[1]['q_formato_no_3D_sector_no_financiero'], 'True')
        self.assertEqual(q[1]['q_formato_fco_capex_distinto'], 'True')
        self.assertEqual(q[1]['q_capex_cero'], 'True')
        self.assertEqual(q[1]['q_capex_faltante'], 'False')
        self.assertEqual(q[2]['q_formato_fco'], v.SIN_CODIGO)
        self.assertEqual(q[2]['q_fco_faltante'], 'True')
        self.assertEqual(q[0]['q_estado_calidad'], 'SIN_OBSERVACIONES')

    def test_sector_financiero_no_se_marca_por_formato(self):
        q, _ = v.annotate([fila_sintetica('A', 2010, TipoSector='BANCOS', codigo_FCO='3F0501', codigo_CAPEX='3F0625')], {}, [])
        self.assertEqual(q[0]['q_formato_no_3D_sector_no_financiero'], 'False')

    def test_reversion_se_atribuye_solo_a_la_variable_que_revierte(self):
        filas = [fila_sintetica('A', 2020, ActivoTotal='0.07', PasivoTotal='0.07'),
                 fila_sintetica('A', 2021, ActivoTotal='7', PasivoTotal='7'),
                 fila_sintetica('A', 2022, ActivoTotal='0.07', PasivoTotal='7')]
        q, inc = v.annotate(filas, {}, [])
        self.assertEqual(q[1]['q_pico_escala_reversion'], 'True')
        self.assertEqual(q[1]['q_salto_escala_100x'], 'ActivoTotal;PasivoTotal')
        reversos = {(d['Ejercicio'], d['variable']) for d in inc if 'revierte en t+1' in d['detalle']}
        self.assertEqual(reversos, {('2021', 'ActivoTotal')})
        self.assertEqual(q[2]['q_salto_escala_100x'], 'ActivoTotal')

    def test_no_equipara_numero_no_finito_a_dato_ausente(self):
        with self.assertRaisesRegex(ValueError, 'Importe no finito'):
            v.annotate([fila_sintetica('A', 2020, CAPEX_reportado='NaN')], {}, [])

    def test_exposicion_rechaza_par_de_otra_moneda_o_horizonte(self):
        panel = [fila_sintetica('000123', 2020), fila_sintetica('000123', 2021)]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'predicciones.csv'
            for objetivo, moneda in [('2022', 'Soles'), ('2021', 'D lares')]:
                with self.subTest(objetivo=objetivo, moneda=moneda):
                    path.write_text('procedimiento,RPJ,Ejercicio,anio_objetivo,moneda\n'
                                    f'persistencia,000123,2020,{objetivo},{moneda}\n', encoding='utf-8')
                    with self.assertRaisesRegex(ValueError, 'sin correspondencia'):
                        v.exposure([], panel, path)


if __name__ == '__main__':
    unittest.main()
