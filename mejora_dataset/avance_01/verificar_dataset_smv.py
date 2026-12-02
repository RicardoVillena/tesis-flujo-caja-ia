"""Avance 01 de la mejora del dataset SMV: verificación de la selección de
registros y anotaciones de calidad por registro.

Qué hace (solo lectura sobre los originales):
  1. Extrae los 22 XML de obtener_InfoFinanciera (descarta la copia idéntica
     por SHA-256) y reproduce la regla TipoEmpresa == "EMPRESAS EMISORAS".
     Contrasta claves y campos compartidos con panel_fcl_preliminar.csv.
  2. Detecta por registro: formatos contables de FCO/CAPEX, cambios de formato,
     faltantes, ceros, CAPEX positivo, revisiones interanuales marcadas y
     señales de escala sospechosa.
  3. Escribe un «dataset con anotaciones de calidad» que copia literalmente las
     23 columnas originales y añade columnas q_*; NO es un dataset corregido.
  4. Escribe la matriz de incidencias, la exposición de la evaluación externa
     2017-2021 y la tabla de indicadores antes/después.

Uso, desde la raíz del repositorio (Python >= 3.10, sin dependencias externas):
  python mejora_dataset/avance_01/verificar_dataset_smv.py          # regenera salidas
  python mejora_dataset/avance_01/verificar_dataset_smv.py --check  # compara byte a byte

No descarga datos, no entrena modelos y no modifica data/ ni reports/.
Toda observación queda como OBSERVACION_NO_VERIFICADA: no es un error confirmado.
"""
import argparse
import csv
import hashlib
import io
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SALIDAS = HERE / 'salidas'

RAW_SMV = ROOT / 'data/raw/smv'
PANEL = ROOT / 'data/processed/panel_fcl_preliminar.csv'
TRAZABILIDAD = ROOT / 'reports/trazabilidad_smv.json'
CASOS_UNIDADES = ROOT / 'reports/sprint_09/experimento_final/auditoria_unidades_casos.csv'
SALTOS_S08 = ROOT / 'reports/sprint_08/saltos_escala_train.csv'
PREDICCIONES = ROOT / 'reports/sprint_09/experimento_final/predicciones.csv'

VERSION = 'avance_01 v1.1'
EMISORAS = 'EMPRESAS EMISORAS'
COMPARTIDOS_SMV = (
    'RPJ', 'TipoEmpresa', 'TipoSector', 'NombreEmpresa', 'RUC', 'CIIU', 'Ejercicio',
    'TipoInformacion', 'Trimestre', 'Moneda', 'MetodoFlujoEfectivo', 'ActivoTotal',
    'PatrimonioTotal', 'TotalIngreso', 'UtilidadNeta', 'PasivoTotal',
)
# Regla de población del experimento final (reports/plan_mejoras_resultados.md, rama plan-de-mejoras).
SECTORES_FINANCIEROS = {'BANCOS', 'SEGUROS', 'FINANCIERAS', 'A.F.P.'}
VARIABLES_ESCALA = ('ActivoTotal', 'PasivoTotal', 'TotalIngreso')  # regla H07 del Sprint 08
FACTOR_SALTO = Decimal(100)
ESTADO = 'OBSERVACION_NO_VERIFICADA'
SIN_CODIGO = 'SIN_CODIGO'

ENTRADAS = {
    'panel': PANEL,
    'trazabilidad_smv': TRAZABILIDAD,
    'casos_auditoria_unidades': CASOS_UNIDADES,
    'saltos_sprint_08': SALTOS_S08,
    'predicciones_experimento_final': PREDICCIONES,
}

# tipo -> (categoría, regla de detección, antecedente documental, acción pendiente)
TIPOS = {
    'fco_faltante': ('dato_ausente', 'FCO vacío en el panel',
                     'reports/revision_entrega_semana5.md (90 FCO faltantes)',
                     'Consultar obtener_FlujoEfectivo: ¿ausente en la fuente o fallo de extracción?'),
    'capex_faltante': ('dato_ausente', 'CAPEX_reportado vacío en el panel',
                       'reports/revision_entrega_semana5.md (247 CAPEX faltantes)',
                       'Consultar obtener_FlujoEfectivo: ¿ausente en la fuente o fallo de extracción?'),
    'capex_cero': ('valor_ambiguo', 'CAPEX_reportado == 0',
                   'reports/revision_entrega_semana5.md, regla 5 (¿cuenta ausente = NaN o cero?)',
                   'Contrastar con el estado de flujos original: inversión nula o cuenta no reportada'),
    'fco_cero': ('valor_ambiguo', 'FCO == 0',
                 'reports/revision_entrega_semana5.md, regla 5',
                 'Contrastar con el estado de flujos original'),
    'capex_positivo': ('signo_atipico', 'CAPEX_reportado > 0, independientemente de estado_FCL',
                       'reports/sprint_08/resumen_auditoria.md (objetivo faltante si CAPEX > 0)',
                       'Verificar signo y cuenta en el estado original'),
    'formato_no_3D_sector_no_financiero': (
        'comparabilidad', 'codigo_FCO o codigo_CAPEX con prefijo distinto de 3D en un sector que el '
        'experimento final conserva (no BANCOS/SEGUROS/FINANCIERAS/A.F.P.)',
        'reports/revision_entrega_semana5.md, regla 2 (no asumir un único mapeo)',
        'Decidir (antes de ver métricas) si el FCO/CAPEX de ese formato es comparable con el formato 3D'),
    'formato_fco_capex_distinto': ('comparabilidad', 'prefijo de codigo_FCO distinto del de codigo_CAPEX en la misma fila',
                                   'reports/revision_entrega_semana5.md, regla 2',
                                   'Verificar que ambas partidas provienen del mismo estado y formato'),
    'cambio_formato_fco': ('comparabilidad', 'prefijo de codigo_FCO distinto del último código disponible de la misma RPJ',
                           'reports/revision_entrega_semana5.md, regla 2',
                           'Evaluar si los rezagos y la persistencia cruzan formatos no comparables'),
    'cambio_formato_capex': ('comparabilidad', 'prefijo de codigo_CAPEX distinto del último código disponible de la misma RPJ',
                             'reports/revision_entrega_semana5.md, regla 2',
                             'Evaluar si los rezagos y la persistencia cruzan formatos no comparables'),
    'revision_interanual_marcada': ('temporalidad', 'revision_interanual == True (bandera original del panel)',
                                    'reports/sprint_08/resumen_auditoria.md H16/H18',
                                    'Recuperar el reporte de t y el de t+1; documentar el algoritmo de la bandera'),
    'salto_escala_100x': ('escala_sospechosa', f'cambio >= {FACTOR_SALTO:g}x o <= 1/{FACTOR_SALTO:g} frente a t-1, '
                          'misma RPJ y moneda, ambos valores positivos',
                          'reports/sprint_08/resumen_auditoria.md H07/H17',
                          'Conciliar con estados financieros originales; no corregir ni excluir sin evidencia'),
    'fco_mayor_que_activo': ('escala_sospechosa', '|FCO / ActivoTotal| > 1 con ActivoTotal > 0',
                             'reports/sprint_09/experimento_final/auditoria_unidades.md',
                             'Conciliar escala de flujos frente a balance'),
}

COLUMNAS_Q = [
    'q_regla_seleccion_emisora', 'q_registro_xml_coincide', 'q_sector_no_financiero',
    'q_formato_fco', 'q_formato_capex', 'q_formato_no_3D_sector_no_financiero',
    'q_formato_fco_capex_distinto', 'q_cambio_formato_fco', 'q_cambio_formato_capex',
    'q_fco_faltante', 'q_capex_faltante', 'q_fcl_faltante', 'q_fco_cero', 'q_capex_cero',
    'q_capex_positivo', 'q_salto_escala_100x', 'q_pico_escala_reversion', 'q_fco_mayor_que_activo',
    'q_caso_auditoria_unidades_previa', 'q_n_observaciones', 'q_estado_calidad',
]

DICCIONARIO = [
    ('q_regla_seleccion_emisora', 'booleano', 'TipoEmpresa == "EMPRESAS EMISORAS" (regla de selección inferida)'),
    ('q_registro_xml_coincide', 'booleano', 'La clave RPJ/Ejercicio existe en los XML y coinciden todos los campos compartidos'),
    ('q_sector_no_financiero', 'booleano', 'TipoSector fuera de BANCOS, SEGUROS, FINANCIERAS y A.F.P. (población del experimento final)'),
    ('q_formato_fco', 'texto', 'Prefijo de dos caracteres de codigo_FCO (3D, 3F, 3E, 3A) o SIN_CODIGO; el significado del prefijo no está acreditado'),
    ('q_formato_capex', 'texto', 'Prefijo de dos caracteres de codigo_CAPEX o SIN_CODIGO'),
    ('q_formato_no_3D_sector_no_financiero', 'booleano', 'Sector no financiero con FCO o CAPEX de prefijo distinto de 3D'),
    ('q_formato_fco_capex_distinto', 'booleano', 'Prefijos de FCO y CAPEX distintos en la misma fila (ambos con código)'),
    ('q_cambio_formato_fco', 'texto', 'Prefijo anterior->actual respecto del último código disponible de la RPJ; admite huecos'),
    ('q_cambio_formato_capex', 'texto', 'Igual que el anterior para CAPEX'),
    ('q_fco_faltante', 'booleano', 'FCO vacío'),
    ('q_capex_faltante', 'booleano', 'CAPEX_reportado vacío'),
    ('q_fcl_faltante', 'booleano', 'FCL_preliminar vacío'),
    ('q_fco_cero', 'booleano', 'FCO == 0 (valor ambiguo, no faltante)'),
    ('q_capex_cero', 'booleano', 'CAPEX_reportado == 0 (valor ambiguo, no faltante)'),
    ('q_capex_positivo', 'booleano', 'CAPEX_reportado > 0'),
    ('q_salto_escala_100x', 'texto', 'Variables (;) con cambio >= 100x o <= 1/100 frente a t-1, misma RPJ y moneda'),
    ('q_pico_escala_reversion', 'booleano', 'Diagnóstico retrospectivo: algún salto en t revierte en t+1 en la misma variable'),
    ('q_fco_mayor_que_activo', 'booleano', '|FCO / ActivoTotal| > 1 con ActivoTotal > 0'),
    ('q_caso_auditoria_unidades_previa', 'texto', 'Tipos (;) con que la fila figura en reports/sprint_09/experimento_final/auditoria_unidades_casos.csv'),
    ('q_n_observaciones', 'entero', 'Número de tipos de observación presentes en la fila (incluye revision_interanual original)'),
    ('q_estado_calidad', 'texto', 'SIN_OBSERVACIONES o CON_OBSERVACIONES_NO_VERIFICADAS; nunca indica error confirmado'),
]


# ---------------------------------------------------------------- utilidades
def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rel(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def num(value):
    if value is None or value == '':
        return None
    result = Decimal(value)
    if not result.is_finite():
        raise ValueError(f'Importe no finito: {value!r}')
    return result


def prefijo(codigo):
    return codigo[:2] if codigo else SIN_CODIGO


def b(value):
    return 'True' if value else 'False'


def csv_text(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def equal(a, b_):
    """Mismo criterio que scripts/trace_smv.py."""
    if a is None or a == '':
        return b_ in (None, '')
    return str(a) == str(b_)


# ---------------------------------------------------------------- lectura
def extract_xml(path):
    root = ET.fromstring(path.read_bytes())
    nodes = [n for n in root.iter() if n.tag.split('}')[-1] == 'obtener_InfoFinancieraResult']
    if len(nodes) != 1 or not nodes[0].text:
        raise ValueError(f'Respuesta no válida: {path.name}')
    rows = json.loads(nodes[0].text)
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError(f'Se esperaba una lista JSON de objetos: {path.name}')
    return rows


def load_xml_records(raw_dir=RAW_SMV):
    files, records, seen = [], [], {}
    for path in sorted(raw_dir.glob('*.xml')):
        digest = sha256(path)
        if digest not in seen:
            rows = extract_xml(path)
            records.extend(rows)
            seen[digest] = (path.name, len(rows))
        original, count = seen[digest]
        files.append(dict(archivo=path.name, sha256=digest, registros=count,
                          duplicado_de=original if original != path.name else None))
    return files, records


def load_panel(path=PANEL):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames
        if not header or len(header) != len(set(header)) or set(header) & set(COLUMNAS_Q):
            raise ValueError(f'Encabezado inválido del panel: {path}')
        rows = list(reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError(f'Fila con número incorrecto de columnas: {path}')
    return header, rows


def load_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def record_key(row):
    rpj, year = row.get('RPJ'), row.get('Ejercicio')
    if (not isinstance(rpj, str) or not rpj.strip()
            or not isinstance(year, str) or len(year) != 4 or not year.isascii() or not year.isdecimal()):
        raise ValueError(f'Clave inválida RPJ/Ejercicio: {rpj!r}, {year!r}')
    return rpj, year


# ---------------------------------------------------------------- 1. selección
def verify_selection(records, panel_rows):
    campos = set(COMPARTIDOS_SMV)
    for nombre, filas in (('XML', records), ('panel', panel_rows)):
        for r in filas:
            faltan = campos.difference(r)
            if faltan:
                raise ValueError(f'Campos compartidos ausentes en {nombre}: {sorted(faltan)}')
    panel_index = {record_key(r): r for r in panel_rows}
    panel_keys = Counter(map(record_key, panel_rows))
    xml_keys = Counter(map(record_key, records))
    variantes_rpj = defaultdict(set)
    for rpj, year in xml_keys:
        variantes_rpj[rpj.strip(), year].add(rpj)
    rpj_con_espacios = [
        dict(RPJ=rpj, Ejercicio=year, variantes=sorted(variantes))
        for (rpj, year), variantes in sorted(variantes_rpj.items()) if len(variantes) > 1
    ]
    diffs = []
    for key in sorted(xml_keys.keys() | panel_keys.keys()):
        for lado, claves in (('xml', xml_keys), ('panel', panel_keys)):
            if claves[key] > 1:
                diffs.append(dict(tipo=f'clave_duplicada_{lado}', RPJ=key[0], Ejercicio=key[1], campo='',
                                  valor_xml=str(xml_keys[key]), valor_panel=str(panel_keys[key])))
    seleccionados, excluidos_por_tipo, campos_cmp, coincide = set(), Counter(), 0, {}
    n_emisoras = 0
    for r in records:
        key = record_key(r)
        es_emisora = r.get('TipoEmpresa') == EMISORAS
        en_panel = key in panel_index
        if es_emisora:
            seleccionados.add(key)
            n_emisoras += 1
        else:
            excluidos_por_tipo[r.get('TipoEmpresa') or '(vacío)'] += 1
        if es_emisora and not en_panel:
            diffs.append(dict(tipo='emisora_fuera_del_panel', RPJ=key[0], Ejercicio=key[1], campo='TipoEmpresa', valor_xml=r.get('TipoEmpresa'), valor_panel=''))
        if not es_emisora and en_panel:
            diffs.append(dict(tipo='no_emisora_en_panel', RPJ=key[0], Ejercicio=key[1], campo='TipoEmpresa', valor_xml=r.get('TipoEmpresa'), valor_panel=panel_index[key].get('TipoEmpresa', '')))
        if en_panel:
            ok = xml_keys[key] == panel_keys[key] == 1
            target = panel_index[key]
            for k in COMPARTIDOS_SMV:
                campos_cmp += 1
                if not equal(r[k], target[k]):
                    ok = False
                    diffs.append(dict(tipo='campo_distinto', RPJ=key[0], Ejercicio=key[1], campo=k, valor_xml=str(r[k]), valor_panel=target[k]))
            coincide[key] = ok
    for key in sorted(panel_index):
        if key not in xml_keys:
            diffs.append(dict(tipo='clave_panel_sin_xml', RPJ=key[0], Ejercicio=key[1], campo='', valor_xml='', valor_panel=''))
    rpj_panel = {k[0] for k in panel_index}
    rpj_excluidos = {str(r['RPJ']) for r in records if r.get('TipoEmpresa') != EMISORAS}
    resumen = dict(
        regla='TipoEmpresa == "EMPRESAS EMISORAS"',
        estado_regla=('INFERIDA: reproduce exactamente la selección observada; no existe script ni documento '
                      'histórico que acredite que fue el criterio original (reports/procedimiento_smv.md).'),
        registros_xml_sin_archivos_duplicados=len(records),
        claves_xml_distintas=len(xml_keys),
        claves_xml_con_variantes_de_espacios=rpj_con_espacios,
        registros_seleccionados_por_regla=n_emisoras,
        registros_excluidos_por_regla=len(records) - n_emisoras,
        filas_panel=len(panel_rows),
        seleccion_igual_a_panel=(seleccionados == set(panel_index)),
        emisoras_fuera_del_panel=sum(d['tipo'] == 'emisora_fuera_del_panel' for d in diffs),
        no_emisoras_en_panel=sum(d['tipo'] == 'no_emisora_en_panel' for d in diffs),
        claves_panel_sin_xml=sum(d['tipo'] == 'clave_panel_sin_xml' for d in diffs),
        claves_duplicadas_xml=sum(d['tipo'] == 'clave_duplicada_xml' for d in diffs),
        claves_duplicadas_panel=sum(d['tipo'] == 'clave_duplicada_panel' for d in diffs),
        celdas_compartidas_comparadas=campos_cmp,
        celdas_compartidas_distintas=sum(d['tipo'] == 'campo_distinto' for d in diffs),
        rpj_excluidos=len(rpj_excluidos),
        rpj_excluidos_presentes_en_panel=len(rpj_excluidos & rpj_panel),
        excluidos_por_tipo_empresa=dict(sorted(excluidos_por_tipo.items())),
        total_diferencias=len(diffs),
    )
    return resumen, diffs, coincide


# ---------------------------------------------------------------- 2. anotaciones
def annotate(panel_rows, coincide, casos_previos):
    previos = defaultdict(set)
    for c in casos_previos:
        previos[(c['RPJ'], c['Ejercicio'])].add(c['tipo'])
    by_key = {(r['RPJ'], int(r['Ejercicio'])): r for r in panel_rows}
    por_rpj = defaultdict(list)
    for r in panel_rows:
        por_rpj[r['RPJ']].append(r)
    for lst in por_rpj.values():
        lst.sort(key=lambda r: int(r['Ejercicio']))

    def factor(r, var, delta):
        """v(t+delta)/v(t+delta-1) para la misma RPJ y moneda en años consecutivos."""
        t = int(r['Ejercicio']) + delta
        cur, prev = by_key.get((r['RPJ'], t)), by_key.get((r['RPJ'], t - 1))
        if not cur or not prev or not cur['Moneda'] or cur['Moneda'] != prev['Moneda']:
            return None
        a, p = num(cur[var]), num(prev[var])
        if a is None or p is None or a <= 0 or p <= 0:
            return None
        return a / p

    def es_salto(f):
        return f is not None and (f >= FACTOR_SALTO or f <= 1 / FACTOR_SALTO)

    cambios_previos = {}
    for rpj, lst in por_rpj.items():
        for campo in ('codigo_FCO', 'codigo_CAPEX'):
            ultimo = None
            for r in lst:
                cod = r[campo]
                if cod:
                    pre = prefijo(cod)
                    if ultimo is not None and pre != ultimo:
                        cambios_previos[(rpj, r['Ejercicio'], campo)] = f'{ultimo}->{pre}'
                    ultimo = pre

    anotadas, incidencias = [], []
    for r in panel_rows:
        key = (r['RPJ'], r['Ejercicio'])
        fco, capex, fcl, activo = num(r['FCO']), num(r['CAPEX_reportado']), num(r['FCL_preliminar']), num(r['ActivoTotal'])
        f_fco, f_capex = prefijo(r['codigo_FCO']), prefijo(r['codigo_CAPEX'])
        no_fin = r['TipoSector'] not in SECTORES_FINANCIEROS
        formatos_no3d = [f for f in (f_fco, f_capex) if f not in ('3D', SIN_CODIGO)]
        saltos = [v for v in VARIABLES_ESCALA if es_salto(factor(r, v, 0))]
        reversiones = []
        for variable in saltos:
            siguiente = factor(r, variable, 1)
            if es_salto(siguiente) and (factor(r, variable, 0) > 1) != (siguiente > 1):
                reversiones.append(variable)
        q = dict(
            q_regla_seleccion_emisora=b(r['TipoEmpresa'] == EMISORAS),
            q_registro_xml_coincide=b(coincide.get(key, False)),
            q_sector_no_financiero=b(no_fin),
            q_formato_fco=f_fco,
            q_formato_capex=f_capex,
            q_formato_no_3D_sector_no_financiero=b(no_fin and bool(formatos_no3d)),
            q_formato_fco_capex_distinto=b(SIN_CODIGO not in (f_fco, f_capex) and f_fco != f_capex),
            q_cambio_formato_fco=cambios_previos.get((r['RPJ'], r['Ejercicio'], 'codigo_FCO'), ''),
            q_cambio_formato_capex=cambios_previos.get((r['RPJ'], r['Ejercicio'], 'codigo_CAPEX'), ''),
            q_fco_faltante=b(fco is None),
            q_capex_faltante=b(capex is None),
            q_fcl_faltante=b(fcl is None),
            q_fco_cero=b(fco == 0),
            q_capex_cero=b(capex == 0),
            q_capex_positivo=b(capex is not None and capex > 0),
            q_salto_escala_100x=';'.join(saltos),
            q_pico_escala_reversion=b(bool(reversiones)),
            q_fco_mayor_que_activo=b(fco is not None and activo is not None and activo > 0 and abs(fco / activo) > 1),
            q_caso_auditoria_unidades_previa=';'.join(sorted(previos.get(key, ()))),
        )
        detect = []  # (tipo, variable, valor, detalle)
        if fco is None:
            detect.append(('fco_faltante', 'FCO', '', f'estado_FCL={r["estado_FCL"]}'))
        if capex is None:
            detect.append(('capex_faltante', 'CAPEX_reportado', '', f'estado_FCL={r["estado_FCL"]}'))
        if fco == 0:
            detect.append(('fco_cero', 'FCO', r['FCO'], f'codigo_FCO={r["codigo_FCO"]}'))
        if capex == 0:
            detect.append(('capex_cero', 'CAPEX_reportado', r['CAPEX_reportado'], f'codigo_CAPEX={r["codigo_CAPEX"]}'))
        if q['q_capex_positivo'] == 'True':
            detect.append(('capex_positivo', 'CAPEX_reportado', r['CAPEX_reportado'], f'estado_FCL={r["estado_FCL"]}'))
        if q['q_formato_no_3D_sector_no_financiero'] == 'True':
            detect.append(('formato_no_3D_sector_no_financiero', 'codigo_FCO;codigo_CAPEX',
                           f'{r["codigo_FCO"]};{r["codigo_CAPEX"]}', f'TipoSector={r["TipoSector"]}'))
        if q['q_formato_fco_capex_distinto'] == 'True':
            detect.append(('formato_fco_capex_distinto', 'codigo_FCO;codigo_CAPEX',
                           f'{r["codigo_FCO"]};{r["codigo_CAPEX"]}', ''))
        if q['q_cambio_formato_fco']:
            detect.append(('cambio_formato_fco', 'codigo_FCO', r['codigo_FCO'], q['q_cambio_formato_fco']))
        if q['q_cambio_formato_capex']:
            detect.append(('cambio_formato_capex', 'codigo_CAPEX', r['codigo_CAPEX'], q['q_cambio_formato_capex']))
        if r['revision_interanual'] == 'True':
            detect.append(('revision_interanual_marcada', 'revision_interanual', 'True', 'algoritmo de la bandera no documentado'))
        for v in saltos:
            f0 = factor(r, v, 0)
            prev = by_key[(r['RPJ'], int(r['Ejercicio']) - 1)][v]
            detect.append(('salto_escala_100x', v, r[v], f'factor={float(f0):.6g}; valor_t-1={prev}'
                           + ('; revierte en t+1' if v in reversiones else '')))
        if q['q_fco_mayor_que_activo'] == 'True':
            detect.append(('fco_mayor_que_activo', 'FCO/ActivoTotal', f'{float(fco / activo):.6g}', f'FCO={r["FCO"]}; ActivoTotal={r["ActivoTotal"]}'))
        tipos_fila = {d[0] for d in detect}
        q['q_n_observaciones'] = str(len(tipos_fila))
        q['q_estado_calidad'] = 'CON_OBSERVACIONES_NO_VERIFICADAS' if tipos_fila else 'SIN_OBSERVACIONES'
        anotadas.append(q)
        for tipo, variable, valor, detalle in detect:
            cat, regla, antecedente, accion = TIPOS[tipo]
            incidencias.append(dict(RPJ=r['RPJ'], NombreEmpresa=r['NombreEmpresa'], Ejercicio=r['Ejercicio'],
                                    Moneda=r['Moneda'], TipoSector=r['TipoSector'], sector_no_financiero=b(no_fin),
                                    categoria=cat, tipo_incidencia=tipo, variable=variable, valor_observado=valor,
                                    detalle=detalle, regla_deteccion=regla, antecedente=antecedente,
                                    caso_auditoria_previa=q['q_caso_auditoria_unidades_previa'],
                                    estado_verificacion=ESTADO, accion_pendiente=accion))
    orden = list(TIPOS)
    incidencias.sort(key=lambda d: (orden.index(d['tipo_incidencia']), d['RPJ'], int(d['Ejercicio']), d['variable']))
    for i, d in enumerate(incidencias, 1):
        d['id_incidencia'] = f'INC-{i:05d}'
    return anotadas, incidencias


# ---------------------------------------------------------------- exposición de la evaluación externa
def exposure(incidencias, panel_rows, predicciones_path=PREDICCIONES):
    moneda_por_clave = {record_key(r): r['Moneda'] for r in panel_rows}
    por_procedimiento = defaultdict(set)
    for r in load_csv(predicciones_path):
        rpj, ejercicio = record_key(r)
        moneda, objetivo = r['moneda'], int(r['anio_objetivo'])
        par = (moneda, rpj, objetivo)
        cohorte = por_procedimiento[r['procedimiento']]
        if (not moneda or objetivo != int(ejercicio) + 1
                or moneda_por_clave.get((rpj, ejercicio)) != moneda
                or moneda_por_clave.get((rpj, str(objetivo))) != moneda):
            raise ValueError(f'Par externo sin correspondencia empresa-año-moneda: {par}')
        if par in cohorte:
            raise ValueError(f'Par externo duplicado en {r["procedimiento"]}: {par}')
        cohorte.add(par)
    pares = next(iter(por_procedimiento.values()), set())
    if not pares or any(grupo != pares for grupo in por_procedimiento.values()):
        raise ValueError('Las predicciones archivadas deben compartir una cohorte externa no vacía')

    por_tipo = defaultdict(set)
    for d in incidencias:
        por_tipo[d['tipo_incidencia']].add((d['Moneda'], d['RPJ'], int(d['Ejercicio'])))
    por_tipo['TOTAL_OBSERVACIONES'] = set().union(*por_tipo.values())
    grupos = defaultdict(set)
    for par in pares:
        moneda, _, objetivo = par
        for grupo in ((moneda, objetivo), (moneda, 'TOTAL'), ('TOTAL', objetivo), ('TOTAL', 'TOTAL')):
            grupos[grupo].add(par)

    anios = sorted({p[2] for p in pares})
    filas = []
    for tipo in (*TIPOS, 'TOTAL_OBSERVACIONES'):
        s = por_tipo.get(tipo, set())
        en_t = {p for p in pares if (p[0], p[1], p[2] - 1) in s}
        en_t1 = pares & s
        for moneda in sorted({p[0] for p in pares}) + ['TOTAL']:
            for objetivo in [*anios, 'TOTAL']:
                grupo = grupos[moneda, objetivo]
                filas.append([tipo, moneda, objetivo, len(grupo), len(en_t & grupo), len(en_t1 & grupo),
                              len((en_t | en_t1) & grupo)])
    meta = dict(pares_evaluados=len(pares), anios_objetivo=[min(anios), max(anios)],
                pares_con_alguna_observacion_t_o_t1=filas[-1][-1])
    return filas, meta


# ---------------------------------------------------------------- 4. indicadores
def indicators(sel, incidencias, anotadas, panel_rows, exp_meta, n_pruebas):
    cnt = Counter(d['tipo_incidencia'] for d in incidencias)
    rpj = lambda t: len({d['RPJ'] for d in incidencias if d['tipo_incidencia'] == t})
    nofin = Counter(d['tipo_incidencia'] for d in incidencias if d['sector_no_financiero'] == 'True')
    con_fmt_fco = sum(a['q_formato_fco'] != SIN_CODIGO for a in anotadas)
    con_fmt_capex = sum(a['q_formato_capex'] != SIN_CODIGO for a in anotadas)
    filas_obs = sum(a['q_estado_calidad'] != 'SIN_OBSERVACIONES' for a in anotadas)
    filas_sin_solo_revision = len({record_key(d) for d in incidencias
                                  if d['tipo_incidencia'] != 'revision_interanual_marcada'})
    cambios = cnt['cambio_formato_fco'] + cnt['cambio_formato_capex']
    rpj_cambio = len({d['RPJ'] for d in incidencias if d['tipo_incidencia'] in ('cambio_formato_fco', 'cambio_formato_capex')})
    saltos = {(d['Moneda'], *record_key(d), d['variable']) for d in incidencias
              if d['tipo_incidencia'] == 'salto_escala_100x'}
    saltos_s08 = {(d['moneda'], *record_key(d), d['columna']) for d in load_csv(SALTOS_S08)}
    saltos_rows = len({(rpj, year) for _, rpj, year, _ in saltos})
    n = len(panel_rows)
    T, D, C, P = 'trazabilidad', 'deteccion_incidencias', 'correccion_datos', 'desempeno_predictivo'
    sel_ok = sel['seleccion_igual_a_panel'] and sel['total_diferencias'] == 0
    return [
        ['A1', 'Registros fuente cuya inclusión o exclusión se reproduce por código', T,
         'Conciliación de 4.221 claves ya documentada; sin regla de selección registrada',
         f"{sel['registros_xml_sin_archivos_duplicados']} de {sel['registros_xml_sin_archivos_duplicados']} "
         f"({sel['registros_seleccionados_por_regla']} incluidos, {sel['registros_excluidos_por_regla']} excluidos)",
         'Automatización de la selección inferida',
         'reports/procedimiento_smv.md L28-29', 'salidas/verificacion_seleccion.json',
         'Regla INFERIDA: coincide exactamente, pero no hay documento histórico que acredite que fue el criterio original'],
        ['A2', 'Diferencias entre la selección por regla y el panel (claves y campos compartidos)', T,
         'No medido como selección (sí coincidencia de claves: 4.221)',
         f"{sel['total_diferencias']} diferencias en {sel['celdas_compartidas_comparadas']} celdas comparadas",
         'Medición nueva' if sel_ok else 'REVISAR', 'reports/trazabilidad_smv.json',
         'salidas/diferencias_seleccion.csv', 'Los XML no contienen FCO ni CAPEX: su linaje sigue sin acreditar'],
        ['A3', 'Pruebas automatizadas específicas del Avance 01', T, '0',
         str(n_pruebas), f'+{n_pruebas}', 'tests/ (sin pruebas de selección)',
         'tests/test_verificar_dataset_smv.py', 'Las pruebas verifican coherencia interna, no veracidad contable'],
        ['A4', 'Filas con familia de formato contable FCO / CAPEX anotada por registro', T,
         'Códigos listados sin cuantificar ni anotar por fila',
         f'FCO {con_fmt_fco} de {n}; CAPEX {con_fmt_capex} de {n}',
         f'+{con_fmt_fco} / +{con_fmt_capex} filas', 'reports/revision_entrega_semana5.md L69-71',
         'salidas/panel_smv_anotaciones_calidad.csv', 'El significado de los prefijos 3D/3F/3E/3A no está acreditado por la SMV en el repositorio'],
        ['B1', 'Filas de sectores no financieros con formato contable distinto de 3D', D, 'No cuantificado',
         f"{cnt['formato_no_3D_sector_no_financiero']} filas de {rpj('formato_no_3D_sector_no_financiero')} RPJ",
         'Detección nueva', 'reports/plan_mejoras_resultados.md (78 emisores dudosos de DIVERSOS, sin criterio contable)',
         'salidas/matriz_incidencias.csv', 'Comparabilidad no evaluada; requiere decisión metodológica previa a ver métricas'],
        ['B2', 'Cambios de formato contable dentro de una misma RPJ', D, 'No cuantificado',
         f'{cambios} transiciones por partida en {rpj_cambio} RPJ', 'Detección nueva', '—', 'salidas/matriz_incidencias.csv',
         'No se sabe si las series antes y después del cambio son comparables'],
        ['B3', 'CAPEX igual a cero localizado por registro', D,
         'Pregunta abierta (¿cero o ausencia?), sin cuantificar',
         f"{cnt['capex_cero']} filas ({nofin['capex_cero']} en sectores no financieros); FCO = 0: {cnt['fco_cero']}",
         'Detección nueva', 'reports/revision_entrega_semana5.md L76', 'salidas/matriz_incidencias.csv',
         'No se puede distinguir inversión nula de cuenta no reportada sin el estado de flujos original'],
        ['B4', 'Faltantes de FCO / CAPEX localizados por registro', D,
         '90 FCO y 247 CAPEX (conteo agregado)',
         f"{cnt['fco_faltante']} FCO y {cnt['capex_faltante']} CAPEX, cada uno con id de incidencia",
         '0 en conteo; ahora por registro', 'reports/revision_entrega_semana5.md L79',
         'salidas/matriz_incidencias.csv', 'Causa (fuente vs extracción) no determinada'],
        ['B5', 'CAPEX positivo (signo atípico)', D, '22 (estado_FCL = REVISAR_CAPEX_POSITIVO)',
         str(cnt['capex_positivo']), '0 en conteo; ahora por registro', 'reports/revision_entrega_semana5.md L78',
         'salidas/matriz_incidencias.csv', 'Signo no verificado contra el estado original'],
        ['B6', 'Revisiones interanuales marcadas', D, '1.271 filas con la bandera (columna original)',
         str(cnt['revision_interanual_marcada']), '0 en conteo; integradas en la matriz',
         'reports/revision_entrega_semana5.md L74', 'salidas/matriz_incidencias.csv',
         'El algoritmo de la bandera y el valor original de t siguen sin recuperar'],
        ['B7', 'Saltos de escala >= 100x entre años consecutivos', D,
         f'{len(saltos_s08)} cambios con alcance de entrenamiento (Sprint 08)',
         f"{cnt['salto_escala_100x']} cambios en {saltos_rows} filas, panel completo 2005-2025",
         f'{len(saltos & saltos_s08)}/{len(saltos_s08)} casos históricos reproducidos; '
         f'{len(saltos - saltos_s08)} adicionales en el panel completo',
         'reports/sprint_08/saltos_escala_train.csv', 'salidas/matriz_incidencias.csv',
         'Compatible con cambio de unidades o con eventos reales; no resuelto'],
        ['B8', '|FCO / ActivoTotal| > 1', D, '5 filas (entrenamiento no financiero elegible)',
         f"{cnt['fco_mayor_que_activo']} filas, panel completo", 'Universo ampliado',
         'reports/sprint_09/experimento_final/auditoria_unidades.md L11', 'salidas/matriz_incidencias.csv',
         'Escala flujo/balance no acreditada'],
        ['B9', 'Filas del panel con al menos una observación de calidad', D, 'No calculado',
         f'{filas_obs} de {n}; {filas_sin_solo_revision} con alguna observación distinta de revisión interanual',
         'Medición nueva', '—', 'salidas/panel_smv_anotaciones_calidad.csv',
         'Una observación no equivale a un error'],
        ['B10', 'Pares de la evaluación externa final con alguna observación en t o t+1', D, 'No calculado',
         f"{exp_meta['pares_con_alguna_observacion_t_o_t1']} de {exp_meta['pares_evaluados']}", 'Medición nueva',
         'reports/sprint_09/experimento_final/predicciones.csv', 'salidas/exposicion_evaluacion_externa.csv',
         'Mide exposición, no efecto sobre el error'],
        ['C1', 'Errores contables confirmados documentalmente', C, '0', '0', '0',
         'reports/sprint_09/experimento_final/auditoria_unidades.md', 'salidas/matriz_incidencias.csv',
         'Sin estados financieros originales no es posible confirmar ni descartar errores'],
        ['C2', 'Importes financieros corregidos o modificados', C, '0', '0', '0', '—',
         'tests/test_verificar_dataset_smv.py (igualdad celda a celda)', 'Avance de anotación, no de corrección'],
        ['D1', 'RMSE / MAE del pronóstico de FCL', P, 'E1: USD 188.714,03; PEN 233.620,76', 'No evaluado',
         'No aplica', 'docs/ESTADO_MODELOS.md', '—', 'No se entrenó ningún modelo en este avance'],
    ]


# ---------------------------------------------------------------- salida
def build(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    hashes_antes = {k: sha256(p) for k, p in ENTRADAS.items()}
    xml_hashes_antes = {p.name: sha256(p) for p in sorted(RAW_SMV.glob('*.xml'))}

    files, records = load_xml_records()
    header, panel_rows = load_panel()
    sel, diffs, coincide = verify_selection(records, panel_rows)
    anotadas, incidencias = annotate(panel_rows, coincide, load_csv(CASOS_UNIDADES))
    exp_rows, exp_meta = exposure(incidencias, panel_rows)
    n_pruebas = count_tests()
    ind = indicators(sel, incidencias, anotadas, panel_rows, exp_meta, n_pruebas)

    outputs = {}
    sel_out = dict(version=VERSION, **sel, archivos_xml=files)
    outputs['verificacion_seleccion.json'] = json.dumps(sel_out, ensure_ascii=False, indent=2, sort_keys=False) + '\n'
    dcols = ['tipo', 'RPJ', 'Ejercicio', 'campo', 'valor_xml', 'valor_panel']
    outputs['diferencias_seleccion.csv'] = csv_text(dcols, [[d[c] for c in dcols] for d in diffs])
    outputs['panel_smv_anotaciones_calidad.csv'] = csv_text(
        header + COLUMNAS_Q, [[r[c] for c in header] + [q[c] for c in COLUMNAS_Q] for r, q in zip(panel_rows, anotadas)])
    icols = ['id_incidencia', 'RPJ', 'NombreEmpresa', 'Ejercicio', 'Moneda', 'TipoSector', 'sector_no_financiero',
             'categoria', 'tipo_incidencia', 'variable', 'valor_observado', 'detalle', 'regla_deteccion',
             'antecedente', 'caso_auditoria_previa', 'estado_verificacion', 'accion_pendiente']
    outputs['matriz_incidencias.csv'] = csv_text(icols, [[d[c] for c in icols] for d in incidencias])
    cnt = Counter((d['categoria'], d['tipo_incidencia']) for d in incidencias)
    cnt_nf = Counter(d['tipo_incidencia'] for d in incidencias if d['sector_no_financiero'] == 'True')
    cnt_rpj = defaultdict(set)
    for d in incidencias:
        cnt_rpj[d['tipo_incidencia']].add(d['RPJ'])
    outputs['resumen_incidencias.csv'] = csv_text(
        ['categoria', 'tipo_incidencia', 'incidencias', 'en_sectores_no_financieros', 'rpj_distintas', 'estado_verificacion'],
        [[TIPOS[t][0], t, cnt[(TIPOS[t][0], t)], cnt_nf[t], len(cnt_rpj[t]), ESTADO] for t in TIPOS])
    outputs['exposicion_evaluacion_externa.csv'] = csv_text(
        ['tipo_incidencia', 'moneda', 'anio_objetivo', 'pares_evaluados', 'con_observacion_en_t', 'con_observacion_en_t_mas_1',
         'con_observacion_en_t_o_t_mas_1'], exp_rows)
    outputs['indicadores_antes_despues.csv'] = csv_text(
        ['codigo', 'indicador', 'tipo_avance', 'situacion_original', 'resultado_despues', 'variacion',
         'evidencia_original', 'evidencia_despues', 'limitacion_pendiente'], ind)
    outputs['diccionario_anotaciones.csv'] = csv_text(['columna', 'tipo', 'definicion'], DICCIONARIO)

    hashes_despues = {k: sha256(p) for k, p in ENTRADAS.items()}
    xml_hashes_despues = {p.name: sha256(p) for p in sorted(RAW_SMV.glob('*.xml'))}
    traz = json.loads(TRAZABILIDAD.read_text(encoding='utf-8'))
    ref_xml = {i['archivo']: i['sha256'] for i in traz['inventario']}
    manifiesto = dict(
        version=VERSION,
        comando='python mejora_dataset/avance_01/verificar_dataset_smv.py',
        python_minimo='3.10 (solo biblioteca estándar)',
        entradas={rel(p): hashes_antes[k] for k, p in ENTRADAS.items()},
        xml_smv={f'data/raw/smv/{n}': h for n, h in xml_hashes_antes.items()},
        controles=dict(
            seleccion_y_campos_conciliados=(bool(panel_rows) and sel['seleccion_igual_a_panel']
                                             and sel['total_diferencias'] == 0),
            entradas_sin_cambios_durante_ejecucion=(hashes_antes == hashes_despues and xml_hashes_antes == xml_hashes_despues),
            panel_igual_a_referencia_trazabilidad_smv=(hashes_antes['panel'] == traz['panel_sha256']),
            xml_iguales_a_referencia_trazabilidad_smv=(xml_hashes_antes == ref_xml),
        ),
        salidas={name: hashlib.sha256(text.encode('utf-8')).hexdigest() for name, text in sorted(outputs.items())},
    )
    if all(manifiesto['controles'].values()):
        for name, text in outputs.items():
            (out_dir / name).write_text(text, encoding='utf-8', newline='')
        (out_dir / 'manifiesto.json').write_text(json.dumps(manifiesto, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return sel, manifiesto, incidencias


def count_tests():
    """Número de pruebas descubiertas, independientemente de su ejecución."""
    return unittest.TestLoader().discover(str(HERE / 'tests')).countTestCases()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true', help='Regenera en un directorio temporal y compara byte a byte con salidas/')
    args = ap.parse_args(argv)
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            sel, man, _ = build(tmp)
            diferentes = [p.name for p in sorted(Path(tmp).iterdir())
                          if not (SALIDAS / p.name).exists() or (SALIDAS / p.name).read_bytes() != p.read_bytes()]
        ok = not diferentes and all(man['controles'].values())
        print('CHECK', 'OK' if ok else 'FALLA', '| salidas distintas:', diferentes or 'ninguna', '| controles:', man['controles'])
        return 0 if ok else 1
    sel, man, inc = build(SALIDAS)
    print(f"Selección: {sel['registros_seleccionados_por_regla']} de {sel['registros_xml_sin_archivos_duplicados']} "
          f"registros; igual al panel: {sel['seleccion_igual_a_panel']}; diferencias: {sel['total_diferencias']}")
    print(f'Incidencias registradas: {len(inc)} (todas {ESTADO})')
    print('Controles:', man['controles'])
    if all(man['controles'].values()):
        print('Salidas en', rel(SALIDAS))
    else:
        print('Salidas sin actualizar: falló un control')
    return 0 if all(man['controles'].values()) else 1


if __name__ == '__main__':
    sys.exit(main())
