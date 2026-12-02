"""Avance 03: escala relativa flujo-balance y reexpresiones de escala (E1-E4).

Aplica PROTOCOLO_ESCALA.md sobre la muestra congelada del Avance 02, los
reportes de flujo del Avance 02 y los balances descargados en fuente/.
Verifica el SHA-256 de la muestra y de los bytes originales de cada reporte.

Uso, desde la raíz (Python >= 3.10, solo biblioteca estándar, sin red):
  python mejora_dataset/avance_03_escala/verificar_escala.py
  python mejora_dataset/avance_03_escala/verificar_escala.py --check
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import sys
import tempfile
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SALIDAS = HERE / 'salidas'
FUENTE_BAL = HERE / 'fuente'
AV02 = ROOT / 'mejora_dataset/avance_02_piloto_flujo'
FUENTE_FLU = AV02 / 'fuente'
MUESTRA = AV02 / 'muestra_congelada.csv'
MUESTRA_SHA256 = '5ef64da20d1b73275eabe9fff84711974ff635ba069cfea20de6fa695e971363'
PANEL = ROOT / 'data/processed/panel_fcl_preliminar.csv'
PANEL_SHA256 = '5e27fa02d209b571c4e4e5da26137d6f12a3d7b8c2c1125f6de2d982a6ac8008'
EJERCICIOS = (2009, 2010, 2015, 2016, 2017)
SIGUIENTE = {2009: 2010, 2015: 2016, 2016: 2017}
DESC_EFECTIVO = {'efectivo y equivalentes al efectivo', 'efectivo y equivalentes de efectivo'}
SUBGRUPO_FIJO = {('CD0009', '2016'): 'CD0009 2016'}  # FOSSAL se localiza por nombre (sección 4 del protocolo)
VERSION = 'avance_03 v1.0'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    return re.sub(r'\s+', ' ', s).strip()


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


def leer(fuente, prefijo, ejercicio):
    eventos = {int(e['ejercicio']): e for e in map(json.loads, (fuente / 'descargas.jsonl').read_text(encoding='utf-8').splitlines())
               if e.get('estado') == 'ok'}
    datos = gzip.decompress((fuente / f'{prefijo}_{ejercicio}_A_I.xml.gz').read_bytes())
    h = sha(datos)
    if h != eventos[ejercicio]['sha256']:
        raise ValueError(f'SHA-256 distinto del registro de descarga: {prefijo} {ejercicio}')
    root = ET.fromstring(datos)
    nodos = [n for n in root.iter() if n.tag.split('}')[-1].endswith('Result')]
    if len(nodos) != 1 or not nodos[0].text:
        raise ValueError(f'Respuesta no válida: {prefijo} {ejercicio}')
    idx = defaultdict(dict)
    for r in json.loads(nodos[0].text):
        if r['Cuenta'] in idx[str(r['RPJ'])]:
            raise ValueError(f'Cuenta duplicada {r["RPJ"]} {r["Cuenta"]} {ejercicio}')
        idx[str(r['RPJ'])][r['Cuenta']] = r
    return idx, h


def unica(cuentas, pred):
    """Devuelve la única cuenta 1D que cumple el predicado sobre la descripción normalizada, o None."""
    c = [r for k, r in cuentas.items() if k.startswith('1D') and pred(norm(r['DescripcionCuenta']))]
    return c[0] if len(c) == 1 else None


def es_total(n):
    return n.startswith('total de activos') or n == 'total activo'


def clasificar_e4(a, b):
    if a is None or b is None:
        return 'NO_EVALUABLE'
    if a == b:
        return 'IGUAL'
    if a == 0 or b == 0 or (a > 0) != (b > 0):
        return 'OTRA_DIFERENCIA'
    r = abs(a / b)
    lo, hi = Decimal(10) ** Decimal('2.5'), Decimal(10) ** Decimal('3.5')
    return 'REEXPRESION_ESCALA_1000' if (lo <= r <= hi or lo <= 1 / r <= hi) else 'OTRA_DIFERENCIA'


def evaluar(muestra, panel, flujos, balances):
    out = []
    for r in muestra:
        t = int(r['Ejercicio'])
        key = (r['RPJ'], r['Ejercicio'])
        flu, bal = flujos[t].get(r['RPJ'], {}), balances[t].get(r['RPJ'], {})
        formato_d = '3D04ST' in flu and any(k.startswith('1D') for k in bal)
        d = dict(RPJ=r['RPJ'], NombreEmpresa=panel[key]['NombreEmpresa'], Ejercicio=r['Ejercicio'], Moneda=r['Moneda'],
                 TipoSector=r['TipoSector'], formato_D=str(formato_d), observaciones_avance_01=r['observaciones_avance_01'])
        if not formato_d:
            d.update(e1='NO_EVALUADO_FORMATO', e2='NO_EVALUADO_FORMATO', e3='NO_EVALUADO_FORMATO', e4='NO_EVALUADO_FORMATO',
                     efectivo_final_flujo='', efectivo_balance='', activo_total_balance='', activo_total_panel=r.get('ActivoTotal', ''),
                     activo_total_comparativo_t1='', escala_flujo_activo_consistente='NO_EVALUADO')
            out.append(d)
            continue
        fin, ini, var = (dec(flu[c]['Monto1']) if c in flu else None for c in ('3D04ST', '3D0402', '3D0405'))
        caja, tot = unica(bal, lambda n: n in DESC_EFECTIVO), unica(bal, es_total)
        caja_v = dec(caja['Monto1']) if caja else None
        tot_v = dec(tot['Monto1']) if tot else None
        act_panel = dec(panel[key]['ActivoTotal'])
        e1 = 'NO_EVALUABLE' if None in (fin, ini, var) else ('CUMPLE' if fin == ini + var else 'NO_CUMPLE')
        e2 = 'CUENTA_NO_IDENTIFICABLE' if caja is None else ('CUMPLE' if caja_v == fin else 'NO_CUMPLE')
        e3 = 'CUENTA_NO_IDENTIFICABLE' if tot is None else ('CUMPLE' if tot_v == act_panel else 'NO_CUMPLE')
        comp = None
        if t in SIGUIENTE:
            bal1 = balances[SIGUIENTE[t]].get(r['RPJ'], {})
            tot1 = unica(bal1, es_total) if bal1 else None
            comp = dec(tot1['Monto2']) if tot1 else None
            e4 = clasificar_e4(tot_v, comp)
        else:
            e4 = 'NO_EVALUABLE_SIN_T1'
        d.update(e1=e1, e2=e2, e3=e3, e4=e4, efectivo_final_flujo=fmt(fin), efectivo_balance=fmt(caja_v),
                 activo_total_balance=fmt(tot_v), activo_total_panel=fmt(act_panel), activo_total_comparativo_t1=fmt(comp),
                 escala_flujo_activo_consistente=str(e2 == 'CUMPLE' and e3 == 'CUMPLE'))
        out.append(d)
    return out


def subgrupos(filas):
    res = []
    for d in filas:
        etiquetas = []
        if (d['RPJ'], d['Ejercicio']) in SUBGRUPO_FIJO:
            etiquetas.append(SUBGRUPO_FIJO[(d['RPJ'], d['Ejercicio'])])
        if 'FOSSAL' in d['NombreEmpresa'].upper() and d['Ejercicio'] == '2016':
            etiquetas.append('FOSSAL 2016')
        for t in ('salto_escala_100x', 'fco_mayor_que_activo'):
            if t in d['observaciones_avance_01'].split(';'):
                etiquetas.append(t)
        if etiquetas:
            res.append([';'.join(etiquetas), d['RPJ'], d['NombreEmpresa'], d['Ejercicio'], d['e2'], d['e3'], d['e4'],
                        d['activo_total_panel'], d['activo_total_comparativo_t1'], d['escala_flujo_activo_consistente']])
    return res


def build(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if sha(MUESTRA.read_bytes()) != MUESTRA_SHA256:
        raise ValueError('Muestra distinta de la preregistrada')
    panel_bytes = PANEL.read_bytes()
    with MUESTRA.open(encoding='utf-8', newline='') as f:
        muestra = list(csv.DictReader(f))
    with PANEL.open(encoding='utf-8-sig', newline='') as f:
        panel = {(r['RPJ'], r['Ejercicio']): r for r in csv.DictReader(f)}
    flujos, balances, hashes = {}, {}, {}
    for e in EJERCICIOS:
        flujos[e], hashes[f'flujo_{e}'] = leer(FUENTE_FLU, 'smv_flujoefectivo', e)
        balances[e], hashes[f'balance_{e}'] = leer(FUENTE_BAL, 'smv_balancegeneral', e)
    filas = evaluar(muestra, panel, flujos, balances)
    cols = list(filas[0].keys())
    resumen = []
    for comp in ('e1', 'e2', 'e3', 'e4', 'escala_flujo_activo_consistente'):
        c = Counter((d['Ejercicio'], d[comp]) for d in filas)
        tot = Counter(d[comp] for d in filas)
        for estado in sorted(tot):
            resumen.append([comp, estado] + [c[(str(e), estado)] for e in EJERCICIOS] + [tot[estado]])
    outputs = {
        'escala_por_fila.csv': csv_text(cols, [[d[c] for c in cols] for d in filas]),
        'resumen_comparaciones.csv': csv_text(['comparacion', 'estado'] + [str(e) for e in EJERCICIOS] + ['total'], resumen),
        'subgrupos_preregistrados.csv': csv_text(['subgrupo', 'RPJ', 'NombreEmpresa', 'Ejercicio', 'e2', 'e3', 'e4',
                                                  'activo_total_panel', 'activo_total_comparativo_t1',
                                                  'escala_flujo_activo_consistente'], subgrupos(filas)),
    }
    controles = dict(panel_igual_a_referencia=sha(panel_bytes) == PANEL_SHA256, muestra_igual_a_preregistro=True,
                     reportes_iguales_a_registro_de_descarga=True)
    man = dict(version=VERSION, comando='python mejora_dataset/avance_03_escala/verificar_escala.py',
               reportes_sha256_bytes_originales=hashes, controles=controles,
               salidas={n: sha(t.encode('utf-8')) for n, t in sorted(outputs.items())})
    if all(controles.values()):
        for n, t in outputs.items():
            (out_dir / n).write_text(t, encoding='utf-8', newline='')
        (out_dir / 'manifiesto.json').write_text(json.dumps(man, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return filas, man


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args(argv)
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            _, man = build(tmp)
            distintas = [p.name for p in sorted(Path(tmp).iterdir())
                         if not (SALIDAS / p.name).exists() or (SALIDAS / p.name).read_bytes() != p.read_bytes()]
        ok = not distintas and all(man['controles'].values())
        print('CHECK', 'OK' if ok else 'FALLA', '| salidas distintas:', distintas or 'ninguna', '| controles:', man['controles'])
        return 0 if ok else 1
    filas, man = build(SALIDAS)
    for comp in ('e1', 'e2', 'e3', 'e4', 'escala_flujo_activo_consistente'):
        print(comp, dict(Counter(d[comp] for d in filas)))
    print('Controles:', man['controles'])
    return 0 if all(man['controles'].values()) else 1


if __name__ == '__main__':
    sys.exit(main())
