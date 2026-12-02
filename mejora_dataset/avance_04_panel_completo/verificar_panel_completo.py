"""Avance 04: verificación confirmatoria H1-H6 en el panel completo (PROTOCOLO_CONFIRMATORIO.md).

Reutiliza sin cambios conciliar() del Avance 02 (C1-C5) y evaluar() del Avance 03
(E1-E4); solo se amplían los ejercicios a 2005-2025 y los pares t->t+1.
Las hipótesis se evalúan en los 16 años de prueba; los 21 años se informan como
descripción. Verifica el SHA-256 de la muestra y de cada reporte descargado.

Uso, desde la raíz (Python >= 3.10, solo biblioteca estándar, sin red):
  python mejora_dataset/avance_04_panel_completo/verificar_panel_completo.py
  python mejora_dataset/avance_04_panel_completo/verificar_panel_completo.py --check
"""
import argparse
import csv
import hashlib
import io
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'mejora_dataset/avance_02_piloto_flujo'))
sys.path.insert(0, str(ROOT / 'mejora_dataset/avance_03_escala'))
import conciliar_flujo_piloto as c2  # noqa: E402
import verificar_escala as v3  # noqa: E402

SALIDAS = HERE / 'salidas'
MUESTRA = HERE / 'muestra_panel_completo.csv'
MUESTRA_SHA = HERE / 'muestra_panel_completo.sha256'
ANIOS = tuple(range(2005, 2026))
GENERADORES = (2009, 2010, 2015, 2016, 2017)
PRUEBA = tuple(a for a in ANIOS if a not in GENERADORES)
VERSION = 'avance_04 v1.0'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def csv_text(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def fuente(tipo, anio):
    if tipo == 'flujo':
        return (ROOT / 'mejora_dataset/avance_02_piloto_flujo/fuente' if anio in GENERADORES else HERE / 'fuente/flujo'), 'smv_flujoefectivo'
    return (ROOT / 'mejora_dataset/avance_03_escala/fuente' if anio in GENERADORES else HERE / 'fuente/balance'), 'smv_balancegeneral'


def cargar():
    flujos, balances, hashes = {}, {}, {}
    for a in ANIOS:
        d, p = fuente('flujo', a)
        flujos[a], hashes[f'flujo_{a}'] = v3.leer(d, p, a)
        d, p = fuente('balance', a)
        balances[a], hashes[f'balance_{a}'] = v3.leer(d, p, a)
    return flujos, balances, hashes


def familia(r, cuentas):
    """Prefijo del codigo_FCO del panel; si falta, el único prefijo de dos caracteres del reporte de flujo."""
    if r['codigo_FCO']:
        return r['codigo_FCO'][:2]
    pref = {k[:2] for k in cuentas}
    return pref.pop() if len(pref) == 1 else ''


def hipotesis(muestra, conc, escala, flujos):
    """Devuelve (filas de resultado por hipótesis, contradicciones) en los años de prueba."""
    prueba = {str(a) for a in PRUEBA}
    cidx = {(d['RPJ'], d['Ejercicio'], d['partida']): d for d in conc}
    res, contra = [], []

    def registrar(hid, universo, fallos):
        res.append([hid, universo, len(fallos), 'NO_REFUTADA' if not fallos else 'REFUTADA'])
        contra.extend([hid] + f for f in fallos)

    # H1: toda partida con valor coincide con Monto1 del reporte de t
    u = [d for d in conc if d['Ejercicio'] in prueba and d['valor_panel'] != '']
    registrar('H1', len(u), [[d['RPJ'], d['Ejercicio'], d['partida'], d['estado']] for d in u if not d['estado'].startswith('IDENTICO')])
    # H2: bandera <=> reexpresión de FCO o CAPEX (t <= 2024, evaluable)
    u, f = 0, []
    for r in muestra:
        if r['Ejercicio'] not in prueba or int(r['Ejercicio']) > 2024:
            continue
        c3 = {cidx[(r['RPJ'], r['Ejercicio'], p)]['c3_reexpresion'] for p in ('FCO', 'CAPEX')} - {''}
        if not c3:
            continue
        u += 1
        reexp = 'DIFIERE' in c3
        if (r['revision_interanual'] == 'True') != reexp:
            f.append([r['RPJ'], r['Ejercicio'], 'bandera=' + r['revision_interanual'], 'c3=' + ('DIFIERE' if reexp else 'IGUAL')])
    registrar('H2', u, f)
    # H3: CAPEX = 0 -> cuenta presente con 0
    u = [d for d in conc if d['Ejercicio'] in prueba and d['partida'] == 'CAPEX' and d['valor_panel'] == '0']
    registrar('H3', len(u), [[d['RPJ'], d['Ejercicio'], 'CAPEX', d['c4_capex_vacio_o_cero']] for d in u
                             if d['c4_capex_vacio_o_cero'] != 'cuenta_presente_con_0'])
    # H4: FCO vacío de formato D -> reporte con 3D08ST y sin 3D01ST
    u, f, otros = 0, [], 0
    for r in muestra:
        if r['Ejercicio'] not in prueba or r['FCO'] != '':
            continue
        cu = flujos[int(r['Ejercicio'])].get(r['RPJ'], {})
        if familia(r, cu) != '3D':
            otros += 1
            continue
        u += 1
        if not ('3D08ST' in cu and '3D01ST' not in cu):
            f.append([r['RPJ'], r['Ejercicio'], 'FCO', f'3D08ST={"3D08ST" in cu}; 3D01ST={"3D01ST" in cu}'])
    registrar('H4', u, f)
    res[-1].append(f'{otros} FCO vacíos de otros formatos o sin reporte, fuera del universo de H4')
    # H5: CAPEX vacío -> cuenta CAPEX de la familia ausente en la fuente
    u, f, sin_fam = 0, [], 0
    for r in muestra:
        if r['Ejercicio'] not in prueba or r['CAPEX_reportado'] != '':
            continue
        cu = flujos[int(r['Ejercicio'])].get(r['RPJ'], {})
        cod = c2.CAPEX_POR_FAMILIA.get(familia(r, cu), '')
        if not cod:
            sin_fam += 1
            continue
        u += 1
        if cod in cu:
            f.append([r['RPJ'], r['Ejercicio'], 'CAPEX', f'{cod} presente, Monto1={cu[cod]["Monto1"]}'])
    registrar('H5', u, f)
    res[-1].append(f'{sin_fam} sin familia determinable')
    # H6: E2 y E3 en formato D. Criterio literal del protocolo: se refuta si alguna fila
    # evaluable da NO_CUMPLE; CUENTA_NO_IDENTIFICABLE no es evaluable y se informa en la nota.
    evaluables = ('CUMPLE', 'NO_CUMPLE')
    d_ = [e for e in escala if e['Ejercicio'] in prueba and e['formato_D'] == 'True']
    u = [e for e in d_ if e['e2'] in evaluables and e['e3'] in evaluables]
    registrar('H6', len(u), [[e['RPJ'], e['Ejercicio'], 'E2/E3', f'e2={e["e2"]}; e3={e["e3"]}'] for e in u
                             if 'NO_CUMPLE' in (e['e2'], e['e3'])])
    no_ident = Counter(e['Ejercicio'] for e in d_ if e not in u)
    res[-1].append(f'{sum(no_ident.values())} filas de formato D no evaluables (cuenta no identificable): '
                   + '; '.join(f'{a}: {n}' for a, n in sorted(no_ident.items())))
    for fila in res:
        if len(fila) == 4:
            fila.append('')
    return res, contra


def build(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    esperado = MUESTRA_SHA.read_text(encoding='utf-8').split()[0]
    if sha(MUESTRA.read_bytes()) != esperado:
        raise ValueError('Muestra distinta de la preregistrada')
    with MUESTRA.open(encoding='utf-8', newline='') as f:
        muestra = list(csv.DictReader(f))
    with v3.PANEL.open(encoding='utf-8-sig', newline='') as f:
        panel = {(r['RPJ'], r['Ejercicio']): r for r in csv.DictReader(f)}
    flujos, balances, hashes = cargar()
    # Ampliación declarada en el protocolo: mismos algoritmos, todos los pares t -> t+1.
    pares = {a: a + 1 for a in ANIOS[:-1]}
    c2.SIGUIENTE, v3.SIGUIENTE = pares, pares
    conc = c2.conciliar(muestra, flujos)
    escala = v3.evaluar(muestra, panel, flujos, balances)
    res, contra = hipotesis(muestra, conc, escala, flujos)

    def resumen(filas, campo, nombre):
        cnt = Counter((d['Ejercicio'], d[campo]) for d in filas)
        estados = sorted({d[campo] for d in filas})
        return [[nombre, e] + [cnt[(str(a), e)] for a in ANIOS] + [sum(cnt[(str(a), e)] for a in ANIOS)] for e in estados]

    filas_res = []
    for p in ('FCO', 'CAPEX'):
        filas_res += resumen([d for d in conc if d['partida'] == p], 'estado', f'C1_{p}')
    for comp in ('e1', 'e2', 'e3', 'e4'):
        filas_res += resumen(escala, comp, comp.upper())
    reexp = [[e['RPJ'], e['NombreEmpresa'], e['Ejercicio'], e['activo_total_balance'], e['activo_total_comparativo_t1'],
              e['observaciones_avance_01']] for e in escala if e['e4'] == 'REEXPRESION_ESCALA_1000']
    ccols, ecols = list(conc[0].keys()), list(escala[0].keys())
    outputs = {
        'hipotesis_confirmatorias.csv': csv_text(['hipotesis', 'casos_evaluables_anios_prueba', 'contradicciones', 'resultado', 'nota'], res),
        'contradicciones.csv': csv_text(['hipotesis', 'RPJ', 'Ejercicio', 'partida', 'detalle'], contra),
        'resumen_por_anio.csv': csv_text(['comparacion', 'estado'] + [str(a) for a in ANIOS] + ['total'], filas_res),
        'reexpresiones_escala_1000.csv': csv_text(['RPJ', 'NombreEmpresa', 'Ejercicio', 'activo_total_reporte_t',
                                                   'mismo_dato_en_reporte_t1', 'observaciones_avance_01'], reexp),
        'conciliacion_partidas.csv': csv_text(ccols, [[d[k] for k in ccols] for d in conc]),
        'escala_por_fila.csv': csv_text(ecols, [[d[k] for k in ecols] for d in escala]),
    }
    controles = dict(panel_igual_a_referencia=sha(v3.PANEL.read_bytes()) == v3.PANEL_SHA256,
                     muestra_igual_a_preregistro=True, reportes_iguales_a_registro_de_descarga=True)
    man = dict(version=VERSION, comando='python mejora_dataset/avance_04_panel_completo/verificar_panel_completo.py',
               muestra_sha256=esperado, reportes_sha256_bytes_originales=hashes, controles=controles,
               salidas={n: sha(t.encode('utf-8')) for n, t in sorted(outputs.items())})
    if all(controles.values()):
        for n, t in outputs.items():
            (out_dir / n).write_text(t, encoding='utf-8', newline='')
        (out_dir / 'manifiesto.json').write_text(json.dumps(man, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return res, man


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
    res, man = build(SALIDAS)
    for r in res:
        print(r)
    print('Controles:', man['controles'])
    return 0 if all(man['controles'].values()) else 1


if __name__ == '__main__':
    sys.exit(main())
