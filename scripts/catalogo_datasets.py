"""Catálogo de datasets y esquema del panel canónico (solo lectura de `data/processed/`).

Escribe `reports/auditoria_github_local/catalogo_datasets.csv` (archivo, rol, filas, columnas, % de faltantes, SHA-256,
productor y consumidores) y `reports/auditoria_github_local/esquema_panel_canonico.csv` (cada columna del panel de
entrenamiento con su rol y su % de faltantes en todas las filas, en las supervisadas y en entrenamiento).
No modifica datos ni entrena modelos.

    python scripts/catalogo_datasets.py
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/auditoria_github_local'
CANONICO = 'data/processed/panel_financiero_macro_bursatil.csv'

# Linaje verificado en el código (búsqueda de rutas en src/, scripts/, notebooks/ y tests/, 27 de noviembre de 2026).
LINAJE = {
    'panel_fcl_preliminar.csv': ('panel base SMV: empresa-ejercicio con FCO, CAPEX y FCL preliminar',
                                 'no disponible: el script original de consolidación no está en el repositorio (reports/procedimiento_smv.md); trazabilidad parcial con scripts/trace_smv.py',
                                 'scripts/reproduce_features.py; src/feature_engineering.py (vía notebook 02); src/auditoria_calidad.py; src/clasificacion_sectorial.py; src/alineacion_investigacion.py'),
    'features_financieras.csv': ('panel + 22 características financieras y controles de elegibilidad y partición',
                                 'notebooks/02_feature_engineering.ipynb; scripts/reproduce_features.py (byte a byte, --check)', 'notebooks 04 y 07; tests/test_delivery.py'),
    'macroeconomia_peru_2005_2025.csv': ('auxiliar: 5 indicadores macroeconómicos anuales del BCRP', 'notebooks/03_extraccion_macroeconomica.ipynb',
                                         'notebook 04; src/auditoria_calidad.py; src/variantes_importancia.py; src/optimizacion_hiperparametros.py'),
    'panel_financiero_macroeconomico.csv': ('intermedio: features + macroeconomía (por Ejercicio t)', 'notebooks/04_integracion_datos.ipynb', 'notebook 06'),
    'bursatil_mercado_anual.csv': ('auxiliar: indicadores bursátiles anuales del mercado (BVL)', 'notebooks/05_extraccion_bursatil.ipynb',
                                   'notebook 06; src/auditoria_calidad.py; src/variantes_importancia.py; src/optimizacion_hiperparametros.py'),
    'bursatil_mercado_diario.csv': ('auxiliar: serie diaria del índice (BVL); no entra al modelo', 'notebooks/05_extraccion_bursatil.ipynb', 'notebook 06 (para agregar a anual)'),
    'bursatil_mercado_mensual.csv': ('auxiliar: serie mensual del índice (BVL); no entra al modelo', 'notebooks/05_extraccion_bursatil.ipynb', 'notebook 06 (verificación diario-mensual)'),
    'bursatil_registro_smv.csv': ('auxiliar: registro de valores SMV; no entra al modelo', 'notebooks/05_extraccion_bursatil.ipynb', 'notebook 05'),
    'bursatil_instrumentos_smv.csv': ('auxiliar: instrumentos inscritos SMV; no entra al modelo', 'notebooks/05_extraccion_bursatil.ipynb', 'notebook 05'),
    'bursatil_empresas_cobertura.csv': ('auxiliar: cobertura bursátil por empresa; no entra al modelo', 'notebooks/05_extraccion_bursatil.ipynb', 'notebook 05'),
    'panel_financiero_macro_bursatil.csv': ('CANÓNICO DE ENTRENAMIENTO: features + macro + bursátil anual; filtro utilizable_supervisado y particion',
                                            'notebooks/06_integracion_bursatil.ipynb',
                                            'src/auditoria_calidad.load_inputs (verifica 4.221/3.560/2.869/691 y reconstrucción exacta); src/ablacion_variables; src/comparacion_modelos; '
                                            'src/variantes_importancia; src/alineacion_investigacion; src/experimento_final; src/optimizacion_hiperparametros; notebooks 07, 08, 10–15'),
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rol_columna(c: str, spec: dict) -> str:
    if c in ('RPJ', 'RUC', 'NombreEmpresa'):
        return 'identificador de empresa'
    if c == 'Ejercicio':
        return 'variable temporal (año fiscal t)'
    if c == 'anio_objetivo':
        return 'variable temporal del objetivo (t+1)'
    if c in ('Moneda', 'moneda_objetivo'):
        return 'moneda'
    if c in ('TipoSector', 'CIIU', 'TipoEmpresa'):
        return 'sector o tipo de empresa'
    if c == 'objetivo_fcl_t1':
        return 'VARIABLE OBJETIVO: FCL_preliminar(t+1) = FCO(t+1) + CAPEX_reportado(t+1)'
    if c in ('utilizable_supervisado', 'particion', 'objetivo_moneda_consistente'):
        return 'control de elegibilidad o partición (no es predictor)'
    if c in spec['financieros']:
        return 'predictor financiero (E0)'
    if c in spec['macroeconomicos']:
        return 'predictor macroeconómico (E1/E2)'
    if c in spec['bursatiles']:
        return 'predictor bursátil (E2/E3)'
    if c in spec.get('redundantes_excluidas_por_definicion', []):
        return 'característica exportada, excluida por redundancia'
    if c in ('ActivoTotal', 'PasivoTotal', 'PatrimonioTotal', 'TotalIngreso', 'UtilidadNeta', 'FCO', 'CAPEX_reportado', 'FCL_preliminar'):
        return 'cuenta fuente SMV (año t)'
    return 'control, bandera o metadato (no es predictor)'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    spec = json.loads((ROOT / 'reports/sprint_08/especificacion_e2.json').read_text(encoding='utf-8'))
    for k in ('financieros', 'E2'):
        if isinstance(spec[k], str):
            spec[k] = ast.literal_eval(spec[k])  # lista guardada como texto en el JSON original
    filas = []
    for p in sorted((ROOT / 'data/processed').glob('*.csv')):
        d = pd.read_csv(p, low_memory=False, dtype={'RPJ': 'string', 'RUC': 'string'})
        rol, prod, cons = LINAJE.get(p.name, ('sin clasificar', 'no identificado', 'no identificado'))
        anio = next((c for c in ('Ejercicio', 'anio') if c in d.columns), None)
        filas.append({'archivo': f'data/processed/{p.name}', 'rol': rol, 'tipo': 'entrenamiento' if 'CANÓNICO' in rol else ('base' if 'panel base' in rol else ('intermedio' if rol.startswith(('intermedio', 'panel +')) else 'auxiliar')),
                      'filas': len(d), 'columnas': d.shape[1], 'faltantes_pct': round(d.isna().to_numpy().mean() * 100, 2),
                      'periodo': f'{int(d[anio].min())}-{int(d[anio].max())}' if anio else ('{}-{}'.format(d['fecha'].min(), d['fecha'].max()) if 'fecha' in d else ''),
                      'empresas': d['RPJ'].nunique() if 'RPJ' in d else '', 'bytes': p.stat().st_size, 'sha256': sha(p), 'producido_por': prod, 'consumido_por': cons})
    pd.DataFrame(filas).to_csv(OUT / 'catalogo_datasets.csv', index=False)
    d = pd.read_csv(ROOT / CANONICO, low_memory=False, dtype={'RPJ': 'string', 'RUC': 'string'})
    sup = d[d.utilizable_supervisado]
    tr = sup[sup.particion.eq('entrenamiento')]
    esquema = [{'columna': c, 'tipo': str(d[c].dtype), 'rol': rol_columna(c, spec), 'en_E2': 'sí' if c in spec['E2'] else 'no',
                'faltantes_pct_todas': round(d[c].isna().mean() * 100, 2), 'faltantes_pct_supervisadas': round(sup[c].isna().mean() * 100, 2),
                'faltantes_pct_entrenamiento': round(tr[c].isna().mean() * 100, 2)} for c in d.columns]
    pd.DataFrame(esquema).to_csv(OUT / 'esquema_panel_canonico.csv', index=False)
    resumen = {'archivo': CANONICO, 'sha256': sha(ROOT / CANONICO), 'filas': len(d), 'columnas': d.shape[1], 'empresas': int(d.RPJ.nunique()),
               'ejercicios': [int(d.Ejercicio.min()), int(d.Ejercicio.max())], 'supervisadas': len(sup), 'empresas_supervisadas': int(sup.RPJ.nunique()),
               'por_moneda_y_particion': {f'{m}|{p}': int(n) for (m, p), n in sup.groupby(['Moneda', 'particion']).size().items()},
               'por_tiposector_supervisadas': {k: int(v) for k, v in sup.TipoSector.value_counts().items()},
               'predictores_E2': len(spec['E2']), 'faltantes_pct_E2_entrenamiento': round(tr[spec['E2']].isna().to_numpy().mean() * 100, 2)}
    (OUT / 'panel_canonico_resumen.json').write_text(json.dumps(resumen, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(resumen, ensure_ascii=False))


if __name__ == '__main__':
    main()
