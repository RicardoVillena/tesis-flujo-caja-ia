"""Inventario científico del proyecto y comparación con GitHub (solo lectura).

Recorre la copia de trabajo completa, incluidos los archivos sin seguimiento y los excluidos por `.gitignore`, y compara cada
archivo con las ramas remotas por hash de blob de Git (no por nombre). No modifica, mueve ni borra nada: solo escribe la
carpeta de salida. No usa red salvo que se pida `--fetch`.

Uso (desde la raíz del repositorio):

    python scripts/auditoria_inventario.py                      # salida en reports/auditoria_github_local/<equipo>_<fecha>/
    python scripts/auditoria_inventario.py --fetch              # actualiza antes las referencias remotas (git fetch, sin merge)
    python scripts/auditoria_inventario.py --salida /tmp/inv    # otra carpeta

Salidas: inventario.csv, solo_en_remoto.csv, ramas.csv, commits.csv, mayores_30.csv, almacenamiento.json,
hallazgos_sensibles.csv y resumen.md. Los criterios de clasificación están en CRITERIOS y se copian en resumen.md.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GITHUB_AVISO, GITHUB_LIMITE = 50 * 2**20, 100 * 2**20  # GitHub advierte sobre 50 MiB y rechaza archivos de más de 100 MiB
DIRS_ENTORNO = {'.venv', 'venv', 'env', '.conda', 'node_modules'}
DIRS_CACHE = {'__pycache__', '.ipynb_checkpoints', '.cache', '.pytest_cache', '.mypy_cache', '.ruff_cache'}
EXT_TEMP = {'.pyc', '.pyo', '.log', '.tmp', '.bak', '.swp', '.orig'}
NOMBRES_SENSIBLES = re.compile(r'(^\.env$|credential|secret|token|id_rsa|\.pem$|\.key$|\.p12$)', re.I)
PATRONES_SENSIBLES = {
    'token_github': re.compile(r'gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}'),
    'clave_openai_anthropic': re.compile(r'sk-(?:ant-)?[A-Za-z0-9_-]{20,}'),
    'clave_aws': re.compile(r'AKIA[0-9A-Z]{16}'),
    'clave_google': re.compile(r'AIza[0-9A-Za-z_-]{30,}'),
    'clave_privada': re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    'asignacion_secreta': re.compile(r'(?i)\b(password|passwd|api[_-]?key|secret|token)\b\s*[:=]\s*["\'][^"\'\s]{8,}["\']'),
}
CRITERIOS = """\
- **Grupo A (publicación necesaria):** código (`src/`, `scripts/`, `tests/`, `*.py`), notebooks, configuración y dependencias,
  protocolos, métricas, predicciones, informes y gráficos de `reports/`, y documentación (`*.md`, `docs/`).
- **Grupo B (publicación condicionada):** datos (`data/`), modelos serializados y archivos grandes (≥ 50 MiB). Requieren
  comprobar licencia, confidencialidad, tamaño y necesidad para reproducir.
- **Grupo C (no publicar):** entornos virtuales, cachés, temporales y registros (`*.log`, `*.pyc`…), archivos con nombre de
  credencial, y archivos accidentales (salida de comandos guardada como archivo).
- **Importancia alta:** protocolos, métricas y resúmenes de resultados, predicciones, informes, código de reproducción y los
  datasets procesados. **Media:** el resto de resultados, notebooks y datos originales. **Baja:** auxiliares, registros y temporales.
- Los archivos ya rastreados conservan su clasificación, pero se marcan los riesgos (licencia de terceros, datos sin fuente).
"""


def git(*args, check=True) -> str:
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True, check=check).stdout


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def blob(p: Path) -> str:
    """Hash de blob de Git calculado en Python (equivale a `git hash-object` sin filtros)."""
    data = p.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def estado_git() -> dict[str, str]:
    out = {}
    for item in git('status', '--porcelain=v1', '-z', '--ignored', '--untracked-files=all').split('\0'):
        if len(item) < 4:
            continue
        xy, path = item[:2], item[3:]
        out[path] = {'??': 'no_rastreado', '!!': 'ignorado'}.get(xy, 'modificado' if 'M' in xy else ('nuevo_preparado' if 'A' in xy else f'cambio_{xy.strip()}'))
    return out


def arboles_remotos() -> dict[str, dict[str, tuple[str, int]]]:
    ramas = [r.split('|')[1] for r in git('for-each-ref', '--format=%(refname)|%(refname:short)', 'refs/remotes').split() if not r.split('|')[0].endswith('/HEAD')]
    arbol = {}
    for r in ramas:
        d = {}
        for line in git('ls-tree', '-r', '-l', r).splitlines():
            meta, path = line.split('\t', 1)
            _, kind, obj, size = meta.split()
            if kind == 'blob':
                d[path] = (obj, int(size) if size.isdigit() else 0)
        arbol[r] = d
    return arbol


def funcion(rel: str) -> str:
    p, n = rel.lower(), Path(rel).name.lower()
    reglas = [
        (p.startswith('data/raw/'), 'datos originales'), (p.startswith('data/processed/'), 'datos procesados'),
        (p.startswith('data/'), 'datos'), (p.startswith('tests/'), 'prueba automatizada'),
        (p.startswith('scripts/reproduce') or 'reproduce' in n, 'script de reproducción'),
        ('feature' in n and n.endswith('.py'), 'ingeniería de características'), (p.startswith('src/ingestion'), 'ingesta de datos'),
        (p.startswith('src/') or p.startswith('scripts/'), 'código de experimentos y procesamiento'),
        (n.endswith('.ipynb'), 'notebook'), ('protocolo' in n, 'protocolo experimental'),
        (n.startswith('predicciones'), 'predicciones'), (any(k in n for k in ('metricas', 'resumen_proced', 'resumen_compar', 'comparaciones', 'resultados_exp')), 'métricas y comparaciones'),
        (n.endswith(('.png', '.svg', '.jpg')), 'gráfico'), (p.startswith('reports/') and n.endswith('.md'), 'informe'),
        (p.startswith('reports/'), 'resultado o evidencia'), (p.startswith('docs/'), 'documentación'),
        (n.startswith(('requirements', 'environment', 'pyproject', 'setup')), 'dependencias del entorno'),
        (n in ('.gitignore', '.gitattributes'), 'configuración de Git'), (n.endswith('.md'), 'documentación'),
        (n.endswith('.pdf'), 'documento PDF'),
        (n.endswith(('.pkl', '.joblib', '.pt', '.h5', '.onnx', '.cbm')), 'modelo entrenado'),
    ]
    return next((v for c, v in reglas if c), 'otro')


def clasificar(rel: str, size: int) -> tuple[str, str, str]:
    """(grupo, importancia, riesgo)."""
    parts, n, suf = set(Path(rel).parts), Path(rel).name, Path(rel).suffix.lower()
    f = funcion(rel)
    if parts & DIRS_ENTORNO:
        return 'C', 'baja', 'entorno virtual: se reconstruye desde las dependencias'
    if parts & DIRS_CACHE or suf in EXT_TEMP:
        return 'C', 'baja', 'caché, temporal o registro'
    if NOMBRES_SENSIBLES.search(n):
        return 'C', 'baja', 'posible credencial: no publicar'
    if re.search(r'(diff --|--cached|=-blank)', n):
        return 'C', 'baja', 'archivo accidental (salida de un comando guardada con nombre de opción)'
    riesgo = ''
    if rel.startswith('data/'):
        if rel.startswith('data/raw/smv/') and suf == '.xml':
            riesgo = 'SMV, licencia ODbL (atribución y compartir igual)'
        elif rel.startswith('data/raw/smv/') and suf != '.md':
            return 'C', 'baja', 'registro local de descarga SMV (excluido por .gitignore)'
        elif n == 'base_de_datos.xlsx':
            riesgo = 'Excel sin fuente ni permisos verificados (data/README.md): no publicar'
        elif rel.startswith('data/raw/sectorial') and suf in ('.pdf', '.xlsx', '.html', '.txt'):
            riesgo = 'documento de terceros (memorias o estadísticas públicas); licencia de redistribución no verificada'
        elif rel.startswith('data/raw/damodaran'):
            riesgo = 'datos públicos de A. Damodaran (NYU); verificar condiciones de redistribución'
        elif rel.startswith('data/raw/bvl'):
            riesgo = 'respuestas de la BVL; verificar condiciones de uso'
        elif rel.startswith('data/processed/'):
            riesgo = 'derivado de SMV/BCRP/BVL; ODbL según data/README.md'
        imp = 'alta' if rel.startswith('data/processed/') and ('panel' in n or 'features' in n) else 'media'
        return 'B', imp, riesgo
    if f == 'modelo entrenado' or size >= GITHUB_AVISO:
        return 'B', 'media', 'archivo grande o modelo serializado'
    alta = f in ('protocolo experimental', 'métricas y comparaciones', 'predicciones', 'informe', 'script de reproducción',
                 'ingeniería de características', 'código de experimentos y procesamiento', 'dependencias del entorno')
    return 'A', 'alta' if alta else ('baja' if f == 'otro' else 'media'), riesgo


def buscar_sensibles(p: Path, rel: str, out: list):
    if p.stat().st_size > 2 * 2**20 or p.suffix.lower() in ('.pdf', '.xlsx', '.png', '.bin', '.jpg', '.pyc'):
        return
    try:
        texto = p.read_text(encoding='utf-8', errors='ignore')
    except OSError:
        return
    for nombre, rx in PATRONES_SENSIBLES.items():
        for m in rx.finditer(texto):
            linea = texto.count('\n', 0, m.start()) + 1
            out.append({'ruta': rel, 'linea': linea, 'tipo': nombre, 'muestra': m.group(0)[:6] + '…(oculto)'})


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--salida')
    ap.add_argument('--etiqueta', default=socket.gethostname(), help='nombre del equipo que figura en las salidas (por defecto, el hostname)')
    ap.add_argument('--fetch', action='store_true', help='git fetch --all --prune antes de comparar (no hace merge)')
    a = ap.parse_args()
    if a.fetch:
        git('fetch', '--all', '--prune')
    hoy = dt.date.today().isoformat()
    equipo = a.etiqueta
    salida = Path(a.salida) if a.salida else ROOT / 'reports/auditoria_github_local' / f'{equipo}_{hoy}'
    salida.mkdir(parents=True, exist_ok=True)
    estado, arbol = estado_git(), arboles_remotos()
    rama = git('rev-parse', '--abbrev-ref', 'HEAD').strip()
    head = git('rev-parse', 'HEAD').strip()
    filas, sensibles, tamanos, agregados = [], [], Counter(), Counter()
    salida_rel = salida.resolve().relative_to(ROOT) if salida.resolve().is_relative_to(ROOT) else None
    for dirpath, dirnames, filenames in os.walk(ROOT):
        d = Path(dirpath)
        if d == ROOT:
            dirnames[:] = [x for x in dirnames if x != '.git']
        rel_d = d.relative_to(ROOT)
        if salida_rel and (rel_d == salida_rel or salida_rel in rel_d.parents):
            dirnames[:] = []
            continue
        if set(rel_d.parts) & (DIRS_ENTORNO | {'node_modules'}):  # entornos: solo tamaño agregado
            agregados[str(Path(*rel_d.parts[:[i for i, x in enumerate(rel_d.parts) if x in DIRS_ENTORNO][0] + 1]))] += sum(
                (d / f).stat().st_size for f in filenames if (d / f).is_file())
            continue
        for fn in filenames:
            p = d / fn
            if p.is_symlink():  # enlace simbólico: se registra con el hash de su destino textual, como lo guarda Git
                rel = p.relative_to(ROOT).as_posix()
                destino = os.readlink(p).encode()
                b = hashlib.sha1(b'blob %d\0' % len(destino) + destino).hexdigest()
                filas.append({'ruta': rel, 'tipo': 'enlace_simbolico', 'bytes': len(destino), 'sha256': hashlib.sha256(destino).hexdigest(),
                              'estado_git': estado.get(rel, 'rastreado_sin_cambios'), 'ramas_remotas_identicas': ';'.join(r for r, t in arbol.items() if t.get(rel, ('',))[0] == b),
                              'ramas_remotas_con_otra_version': ';'.join(r for r, t in arbol.items() if rel in t and t[rel][0] != b), 'solo_local': 'no' if any(rel in t for t in arbol.values()) else 'sí',
                              'funcion': 'enlace simbólico → ' + os.readlink(p), 'importancia': 'baja', 'grupo_publicacion': 'A', 'riesgo': '',
                              'supera_aviso_github': 'no', 'supera_limite_github': 'no'})
                continue
            if not p.is_file():
                continue
            rel = p.relative_to(ROOT).as_posix()
            size = p.stat().st_size
            b = blob(p)
            st = estado.get(rel) or next((v for k, v in estado.items() if k.endswith('/') and rel.startswith(k)), 'rastreado_sin_cambios')
            iguales = [r for r, t in arbol.items() if t.get(rel, ('',))[0] == b]
            distintos = [r for r, t in arbol.items() if rel in t and t[rel][0] != b]
            grupo, imp, riesgo = clasificar(rel, size)
            filas.append({'ruta': rel, 'tipo': p.suffix.lower().lstrip('.') or 'sin_extension', 'bytes': size, 'sha256': sha256(p),
                          'estado_git': st, 'ramas_remotas_identicas': ';'.join(iguales), 'ramas_remotas_con_otra_version': ';'.join(distintos),
                          'solo_local': 'sí' if not iguales and not distintos else 'no', 'funcion': funcion(rel), 'importancia': imp,
                          'grupo_publicacion': grupo, 'riesgo': riesgo,
                          'supera_aviso_github': 'sí' if size >= GITHUB_AVISO else 'no', 'supera_limite_github': 'sí' if size > GITHUB_LIMITE else 'no'})
            cat = rel.split('/')[0] if '/' in rel else '(raíz)'
            sub = '/'.join(rel.split('/')[:2]) if rel.startswith(('data/', 'reports/')) else cat
            tamanos[sub] += size
            if grupo != 'C' or 'credencial' in riesgo:
                buscar_sensibles(p, rel, sensibles)
    locales = {f['ruta'] for f in filas}
    solo_remoto = sorted({(r, path, sz) for r, t in arbol.items() for path, (_, sz) in t.items() if path not in locales})
    # ---------- escritura
    campos = list(filas[0].keys())
    with (salida / 'inventario.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, campos); w.writeheader(); w.writerows(sorted(filas, key=lambda x: x['ruta']))
    with (salida / 'solo_en_remoto.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['rama_remota', 'ruta', 'bytes']); w.writerows(solo_remoto)
    with (salida / 'hallazgos_sensibles.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, ['ruta', 'linea', 'tipo', 'muestra']); w.writeheader(); w.writerows(sensibles)
    mayores = sorted(filas, key=lambda x: -x['bytes'])[:30]
    with (salida / 'mayores_30.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, ['ruta', 'bytes', 'grupo_publicacion', 'estado_git', 'riesgo'], extrasaction='ignore'); w.writeheader(); w.writerows(mayores)
    ramas = []
    for r in sorted(arbol):
        log = git('log', '-1', '--format=%H|%ad|%s', '--date=short', r).strip().split('|', 2)
        ancestro = subprocess.run(['git', 'merge-base', '--is-ancestor', r, 'HEAD'], cwd=ROOT).returncode == 0
        ramas.append({'rama': r, 'commit': log[0][:10], 'fecha': log[1], 'mensaje': log[2], 'archivos': len(arbol[r]),
                      'contenida_en_HEAD': 'sí' if ancestro else 'no',
                      'notebooks': sum(p.endswith('.ipynb') for p in arbol[r]), 'informes_md': sum(p.endswith('.md') for p in arbol[r]),
                      'modulos_src': sum(p.startswith('src/') and p.endswith('.py') for p in arbol[r]), 'pruebas': sum(p.startswith('tests/') for p in arbol[r])})
    with (salida / 'ramas.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(ramas[0].keys())); w.writeheader(); w.writerows(ramas)
    commits = [dict(zip(('commit', 'fecha', 'autor', 'mensaje'), l.split('|', 3))) for l in git('log', '--all', '-60', '--format=%h|%ad|%an|%s', '--date=short').splitlines()]
    with (salida / 'commits.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, ['commit', 'fecha', 'autor', 'mensaje']); w.writeheader(); w.writerows(commits)
    git_bytes = sum(p.stat().st_size for p in (ROOT / '.git').rglob('*') if p.is_file())
    por_grupo = defaultdict(lambda: [0, 0])
    for f_ in filas:
        por_grupo[f_['grupo_publicacion']][0] += 1; por_grupo[f_['grupo_publicacion']][1] += f_['bytes']
    almac = {'fecha': hoy, 'equipo': equipo, 'rama': rama, 'head': head,
             'total_copia_trabajo_bytes': sum(f_['bytes'] for f_ in filas) + sum(agregados.values()), 'git_bytes': git_bytes,
             'archivos': len(filas), 'por_carpeta_bytes': dict(sorted(tamanos.items(), key=lambda x: -x[1])),
             'entornos_virtuales_bytes': dict(agregados), 'por_grupo': {k: {'archivos': v[0], 'bytes': v[1]} for k, v in sorted(por_grupo.items())},
             'por_estado_git': dict(Counter(f_['estado_git'] for f_ in filas)),
             'archivos_sobre_aviso_github_50MiB': [f_['ruta'] for f_ in filas if f_['supera_aviso_github'] == 'sí'],
             'archivos_sobre_limite_github_100MiB': [f_['ruta'] for f_ in filas if f_['supera_limite_github'] == 'sí']}
    (salida / 'almacenamiento.json').write_text(json.dumps(almac, ensure_ascii=False, indent=1), encoding='utf-8')
    mb = lambda x: f'{x / 2**20:,.1f} MiB'
    no_subidos = [f_ for f_ in filas if f_['solo_local'] == 'sí']
    modificados = [f_ for f_ in filas if f_['estado_git'] == 'modificado']
    md = [f'# Inventario del proyecto — {equipo}, {hoy}', '',
          f'- Rama local: `{rama}` · HEAD `{head[:10]}` · generado por `scripts/auditoria_inventario.py` (solo lectura).',
          f'- Archivos en la copia de trabajo (sin `.git` ni entornos virtuales): **{len(filas)}**, {mb(almac["total_copia_trabajo_bytes"])}; `.git`: {mb(git_bytes)}.',
          f'- Por estado en Git: ' + ', '.join(f'{k} {v}' for k, v in almac['por_estado_git'].items()) + '.',
          f'- Archivos que no están en ninguna rama remota (`solo_local`): **{len(no_subidos)}**; modificados sin commit: **{len(modificados)}**.',
          f'- Archivos de ramas remotas ausentes en esta copia: **{len({p for _, p, _ in solo_remoto})}** rutas distintas (ver `solo_en_remoto.csv`).',
          f'- Sobre el aviso de 50 MiB de GitHub: {len(almac["archivos_sobre_aviso_github_50MiB"])}; sobre el límite de 100 MiB: {len(almac["archivos_sobre_limite_github_100MiB"])}.',
          f'- Posibles secretos detectados: **{len(sensibles)}** (ver `hallazgos_sensibles.csv`; la muestra se oculta).', '',
          '## Grupos de publicación', '', '| Grupo | Archivos | Tamaño |', '|---|---|---|']
    md += [f'| {k} | {v["archivos"]} | {mb(v["bytes"])} |' for k, v in almac['por_grupo'].items()]
    md += ['', '## Archivos locales que no están en GitHub', '']
    md += ['| Ruta | Tamaño | Estado Git | Grupo | Riesgo |', '|---|---|---|---|---|'] + [
        f'| `{f_["ruta"]}` | {mb(f_["bytes"])} | {f_["estado_git"]} | {f_["grupo_publicacion"]} | {f_["riesgo"] or "—"} |' for f_ in sorted(no_subidos, key=lambda x: x['ruta'])[:200]] if no_subidos else ['Ninguno.']
    md += ['', '## Ramas remotas', '', '| Rama | Commit | Fecha | Archivos | Contenida en HEAD |', '|---|---|---|---|---|'] + [
        f'| {r["rama"]} | `{r["commit"]}` | {r["fecha"]} | {r["archivos"]} | {r["contenida_en_HEAD"]} |' for r in ramas]
    md += ['', '## Criterios de clasificación', '', CRITERIOS]
    (salida / 'resumen.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print(f'Inventario escrito en {salida} ({len(filas)} archivos, {len(no_subidos)} solo locales, {len(sensibles)} posibles secretos).')


if __name__ == '__main__':
    sys.exit(main())
