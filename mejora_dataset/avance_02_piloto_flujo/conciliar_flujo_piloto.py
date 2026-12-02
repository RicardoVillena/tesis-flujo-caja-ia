"""Conciliación preregistrada del piloto obtener_FlujoEfectivo (Avance 02).

Aplica las comparaciones C1-C5 y la hipótesis H-REV de PROTOCOLO_PILOTO.md
sobre la muestra congelada (muestra_congelada.csv, verificada por SHA-256) y
las respuestas oficiales guardadas en fuente/ (.xml.gz; se verifica el SHA-256
de los bytes originales registrado en fuente/descargas.jsonl).

Uso, desde la raíz del repositorio (Python >= 3.10, solo biblioteca estándar):
  python mejora_dataset/avance_02_piloto_flujo/conciliar_flujo_piloto.py
  python mejora_dataset/avance_02_piloto_flujo/conciliar_flujo_piloto.py --check

No consulta la red, no modifica data/ ni reports/ y no corrige importes.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FUENTE = HERE / 'fuente'
SALIDAS = HERE / 'salidas'
MUESTRA = HERE / 'muestra_congelada.csv'
MUESTRA_SHA = HERE / 'muestra_congelada.sha256'
PANEL = ROOT / 'data/processed/panel_fcl_preliminar.csv'
PANEL_SHA256 = '5e27fa02d209b571c4e4e5da26137d6f12a3d7b8c2c1125f6de2d982a6ac8008'

EJERCICIOS = (2009, 2010, 2015, 2016, 2017)
SIGUIENTE = {2009: 2010, 2015: 2016, 2016: 2017}  # reportes t+1 disponibles para C2/C3
CAPEX_POR_FAMILIA = {'3D': '3D0206', '3F': '3F0625', '3E': '3E0405', '3A': '3A0206'}
CODIGOS_PANEL = {'3D01ST', '3F0501', '3E0301', '3A01ST', '3D0206', '3F0625', '3E0405', '3A0206'}
PARTIDAS = (('FCO', 'FCO', 'codigo_FCO'), ('CAPEX', 'CAPEX_reportado', 'codigo_CAPEX'))
VERSION = 'avance_02 v1.0'


# ---------------------------------------------------------------- utilidades
def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def dec(v):
    if v is None or v == '':
        return None
    d = Decimal(str(v))
    if not d.is_finite():
        raise ValueError(f'Importe no finito: {v!r}')
    return d


def fmt(d):
    return '' if d is None else format(d.normalize(), 'f')


def csv_text(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


# ---------------------------------------------------------------- lectura
def registro_descargas():
    eventos = {}
    for line in (FUENTE / 'descargas.jsonl').read_text(encoding='utf-8').splitlines():
        e = json.loads(line)
        if e.get('estado') == 'ok':
            eventos[int(e['ejercicio'])] = e
    return eventos


def leer_reporte(ejercicio, eventos):
    """Devuelve (filas, sha256 de los bytes originales) verificando el registro de descarga."""
    path = FUENTE / f'smv_flujoefectivo_{ejercicio}_A_I.xml.gz'
    datos = gzip.decompress(path.read_bytes())
    h = sha256_bytes(datos)
    if h != eventos[ejercicio]['sha256']:
        raise ValueError(f'SHA-256 del reporte {ejercicio} distinto del registrado en descargas.jsonl')
    root = ET.fromstring(datos)
    nodos = [n for n in root.iter() if n.tag.split('}')[-1] == 'obtener_FlujoEfectivoResult']
    if len(nodos) != 1 or not nodos[0].text:
        raise ValueError(f'Respuesta no válida: {ejercicio}')
    filas = json.loads(nodos[0].text)
    if not isinstance(filas, list):
        raise ValueError(f'Se esperaba una lista JSON: {ejercicio}')
    return filas, h


def indexar(filas):
    """{RPJ: {Cuenta: fila}}; falla si una cuenta se repite para la misma RPJ."""
    idx = defaultdict(dict)
    for r in filas:
        rpj, cta = str(r['RPJ']), r['Cuenta']
        if cta in idx[rpj]:
            raise ValueError(f'Cuenta duplicada {rpj} {cta}')
        idx[rpj][cta] = r
    return idx


def leer_muestra():
    esperado = MUESTRA_SHA.read_text(encoding='utf-8').split()[0]
    if sha256_bytes(MUESTRA.read_bytes()) != esperado:
        raise ValueError('muestra_congelada.csv no coincide con su SHA-256 preregistrado')
    with MUESTRA.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f)), esperado


def buscar_rpj(idx, rpj):
    """Clave literal; si falta, variante con espacios finales (caso SG0005 del Avance 01)."""
    if rpj in idx:
        return idx[rpj], 'literal'
    for k in idx:
        if k.strip() == rpj:
            return idx[k], 'espacios'
    return None, ''


# ---------------------------------------------------------------- conciliación
def conciliar(muestra, reportes):
    filas_out = []
    for r in muestra:
        t = int(r['Ejercicio'])
        cuentas_t, modo = buscar_rpj(reportes[t], r['RPJ'])
        cuentas_t1 = None
        if t in SIGUIENTE:
            cuentas_t1, _ = buscar_rpj(reportes[SIGUIENTE[t]], r['RPJ'])
        fam = r['codigo_FCO'][:2] if r['codigo_FCO'] else ''
        for partida, col_valor, col_cod in PARTIDAS:
            panel = dec(r[col_valor])
            codigo = r[col_cod]
            regla_codigo = 'codigo_del_panel'
            if not codigo and partida == 'CAPEX':
                # Regla de implementación (no detallada en el protocolo): código CAPEX de la familia del FCO.
                codigo, regla_codigo = CAPEX_POR_FAMILIA.get(fam, ''), 'familia_del_codigo_FCO'
            m1 = m2_t1 = m2_t = None
            presente = False
            desc = ''
            if cuentas_t is not None and codigo and codigo in cuentas_t:
                presente = True
                m1, m2_t = dec(cuentas_t[codigo]['Monto1']), dec(cuentas_t[codigo]['Monto2'])
                desc = cuentas_t[codigo]['DescripcionCuenta']
            c2_disp = t in SIGUIENTE
            if c2_disp and cuentas_t1 is not None and codigo in (cuentas_t1 or {}):
                m2_t1 = dec(cuentas_t1[codigo]['Monto2'])
            c1 = presente and panel is not None and m1 == panel
            c2 = m2_t1 is not None and panel is not None and m2_t1 == panel
            c3 = '' if (m1 is None or m2_t1 is None) else ('IGUAL' if m1 == m2_t1 else 'DIFIERE')
            if cuentas_t is None:
                estado = 'EMPRESA_AUSENTE_EN_FUENTE'
            elif not codigo or not presente:
                estado = 'CODIGO_AUSENTE_EN_FUENTE' if panel is not None else 'PANEL_VACIO'
            elif panel is None:
                estado = 'PANEL_VACIO'
            elif c1 and c2:
                estado = 'IDENTICO_AMBOS'
            elif c1:
                estado = 'IDENTICO_CORRIENTE'
            elif c2:
                estado = 'IDENTICO_COMPARATIVO'
            else:
                estado = 'DIFIERE'
            # C4: situación en la fuente de los CAPEX vacíos o iguales a cero del panel
            c4 = ''
            if partida == 'CAPEX' and (panel is None or panel == 0):
                if cuentas_t is None:
                    c4 = 'empresa_ausente'
                elif not presente:
                    c4 = 'cuenta_ausente'
                else:
                    c4 = 'cuenta_presente_con_0' if m1 == 0 else 'cuenta_presente_con_valor'
            diferencia = '' if (panel is None or m1 is None) else fmt(panel - m1)
            filas_out.append(dict(
                RPJ=r['RPJ'], Ejercicio=r['Ejercicio'], Moneda=r['Moneda'], TipoSector=r['TipoSector'],
                partida=partida, codigo=codigo, regla_codigo=regla_codigo, descripcion_oficial=desc,
                clave_rpj_fuente=modo, valor_panel=fmt(panel), monto1_reporte_t=fmt(m1),
                monto2_reporte_t1=fmt(m2_t1), c2_disponible=str(c2_disp), c1_coincide=str(c1),
                c2_coincide=str(c2), c3_reexpresion=c3, c4_capex_vacio_o_cero=c4,
                c5_codigo_en_fuente=str(presente), diferencia_panel_menos_monto1=diferencia,
                exploratorio_coincide_monto2_reporte_t=str(panel is not None and m2_t is not None and m2_t == panel and not c1),
                revision_interanual=r['revision_interanual'], observaciones_avance_01=r['observaciones_avance_01'],
                estado=estado))
    return filas_out


def contingencia_hrev(conc):
    """H-REV: bandera revision_interanual × reexpresión (C3) en FCO o CAPEX, ejercicios con t+1."""
    por_fila = defaultdict(lambda: dict(flag='', c3=set()))
    for d in conc:
        if int(d['Ejercicio']) in SIGUIENTE:
            k = (d['RPJ'], d['Ejercicio'])
            por_fila[k]['flag'] = d['revision_interanual']
            if d['c3_reexpresion']:
                por_fila[k]['c3'].add(d['c3_reexpresion'])
    tabla = Counter()
    for k, v in por_fila.items():
        c3 = 'DIFIERE' if 'DIFIERE' in v['c3'] else ('IGUAL' if v['c3'] else 'NO_EVALUABLE')
        tabla[(k[1], v['flag'], c3)] += 1
    filas = []
    for ej in [str(e) for e in SIGUIENTE] + ['TOTAL']:
        for flag in ('True', 'False'):
            for c3 in ('DIFIERE', 'IGUAL', 'NO_EVALUABLE'):
                n = sum(v for (e, f, c), v in tabla.items() if f == flag and c == c3 and (ej == 'TOTAL' or e == ej))
                filas.append([ej, flag, c3, n])
    return filas


def descripciones(reportes):
    d = defaultdict(set)
    for ej, idx in reportes.items():
        for cuentas in idx.values():
            for cta, r in cuentas.items():
                if cta in CODIGOS_PANEL:
                    d[(cta, r['DescripcionCuenta'])].add(ej)
    return [[c, desc, ';'.join(str(e) for e in sorted(ejs))] for (c, desc), ejs in sorted(d.items())]


# ---------------------------------------------------------------- salida
def build(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    panel_ok = sha256_bytes(PANEL.read_bytes()) == PANEL_SHA256
    muestra, muestra_sha = leer_muestra()
    eventos = registro_descargas()
    reportes, hashes = {}, {}
    for ej in EJERCICIOS:
        filas, h = leer_reporte(ej, eventos)
        reportes[ej], hashes[ej] = indexar(filas), h
    conc = conciliar(muestra, reportes)

    cols = list(conc[0].keys())
    res = Counter((d['Ejercicio'], d['partida'], d['estado']) for d in conc)
    res_tot = Counter((d['partida'], d['estado']) for d in conc)
    estados = ['IDENTICO_AMBOS', 'IDENTICO_CORRIENTE', 'IDENTICO_COMPARATIVO', 'DIFIERE',
               'CODIGO_AUSENTE_EN_FUENTE', 'EMPRESA_AUSENTE_EN_FUENTE', 'PANEL_VACIO']
    resumen = []
    for ej in [str(e) for e in EJERCICIOS] + ['TOTAL']:
        for partida, _, _ in PARTIDAS:
            for e in estados:
                n = res_tot[(partida, e)] if ej == 'TOTAL' else res[(ej, partida, e)]
                resumen.append([ej, partida, e, n])
    c4 = Counter((d['Ejercicio'], 'cero' if d['valor_panel'] == '0' else 'vacio', d['c4_capex_vacio_o_cero'])
                 for d in conc if d['c4_capex_vacio_o_cero'])
    outputs = {
        'conciliacion_partidas.csv': csv_text(cols, [[d[c] for c in cols] for d in conc]),
        'resumen_estados.csv': csv_text(['ejercicio', 'partida', 'estado', 'n'], resumen),
        'contingencia_hrev.csv': csv_text(['ejercicio', 'revision_interanual', 'c3_reexpresion_fco_o_capex', 'filas'],
                                          contingencia_hrev(conc)),
        'c4_capex_vacio_o_cero.csv': csv_text(['ejercicio', 'valor_panel', 'situacion_en_fuente', 'filas'],
                                              [[e, v, s, n] for (e, v, s), n in sorted(c4.items())]),
        'descripciones_oficiales_cuentas.csv': csv_text(['cuenta', 'descripcion_oficial', 'ejercicios'], descripciones(reportes)),
    }
    for name, text in outputs.items():
        (out_dir / name).write_text(text, encoding='utf-8', newline='')
    man = dict(version=VERSION, comando='python mejora_dataset/avance_02_piloto_flujo/conciliar_flujo_piloto.py',
               muestra_congelada_sha256=muestra_sha,
               reportes_sha256_bytes_originales={str(e): h for e, h in hashes.items()},
               controles=dict(panel_igual_a_referencia=panel_ok, muestra_igual_a_preregistro=True,
                              reportes_iguales_a_registro_de_descarga=True),
               salidas={n: sha256_bytes(t.encode('utf-8')) for n, t in sorted(outputs.items())})
    (out_dir / 'manifiesto.json').write_text(json.dumps(man, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return conc, man


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true', help='Regenera en temporal y compara byte a byte con salidas/')
    args = ap.parse_args(argv)
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            _, man = build(tmp)
            distintas = [p.name for p in sorted(Path(tmp).iterdir())
                         if not (SALIDAS / p.name).exists() or (SALIDAS / p.name).read_bytes() != p.read_bytes()]
        ok = not distintas and all(man['controles'].values())
        print('CHECK', 'OK' if ok else 'FALLA', '| salidas distintas:', distintas or 'ninguna', '| controles:', man['controles'])
        return 0 if ok else 1
    conc, man = build(SALIDAS)
    print(Counter((d['partida'], d['estado']) for d in conc))
    print('Controles:', man['controles'])
    return 0 if all(man['controles'].values()) else 1


if __name__ == '__main__':
    sys.exit(main())
