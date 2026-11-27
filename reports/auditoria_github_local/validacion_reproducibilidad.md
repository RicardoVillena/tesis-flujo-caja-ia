# Validación de reproducibilidad: 27 de noviembre de 2026

**Condiciones:**
- Clon limpio de `origin/sprint-09-variantes-importancia` (`32d459a`).
- Equipo distinto del original, con Ubuntu (WSL2) y Python 3.12.3.
- Entorno aislado instalado desde `requirements-feature-engineering.txt` y `requirements-ia07.txt`: pandas 3.0.6, numpy 2.5.4, scikit-learn 1.9.1, optuna 4.9.0.
- `OMP_NUM_THREADS=1`.
- No se ejecutaron entrenamientos completos, notebooks ni la prueba 2022–2025.

## 1. Pruebas automatizadas

`python -m unittest discover -s tests` → **154 pruebas, 151 aprobadas, 3 fallos** (82,7 s). Los 3 fallos son los fallos históricos de integridad ya documentados en `reports/sprint_08/estado_verificacion.md`.

| Módulo | Resultado al ejecutarlo por separado |
|---|---|
| `test_ablacion_variables` | 21 OK |
| `test_alineacion_investigacion` | 9 OK |
| `test_auditoria_calidad` | 16, 1 fallo histórico: `notebooks/03_extraccion_macroeconomica.ipynb` y su auditoría se editaron después de registrarse |
| `test_clasificacion_sectorial` | 8, 1 fallo histórico: el JSON de referencia incluye `data/raw/base_de_datos.xlsx`, ausente en un clon, y el notebook 02 editado |
| `test_comparacion_modelos` | 15 OK |
| `test_delivery` | 1 OK con `discover -s tests`. Falla si se invoca como `tests.test_delivery`, porque importa `test_feature_engineering` como módulo de primer nivel. |
| `test_enriquecimiento_sectorial` | 12, 1 fallo histórico: catálogos y JSON de referencia, incluida la versión de Python registrada (3.12.15 frente a 3.12.3) |
| `test_experimento_final` | 9 OK |
| `test_feature_engineering` | 11 OK |
| `test_optimizacion_hiperparametros` | 30 OK (requiere optuna) |
| `test_sectorial_fase3` | 9 OK (requiere openpyxl) |
| `test_sprint_09` | 10 OK |
| `test_trace_smv` | 2 OK |

**Dependencia del entorno:** con un entorno sin `matplotlib`, `openpyxl` u `optuna`, cinco módulos no llegan a importarse. Por eso la guía exige instalar los dos archivos `requirements-*.txt`.

## 2. Integridad por hash

Se recorrieron todos los JSON de `reports/` que registran SHA-256 de archivos y se recalcularon los hashes. El script de la comprobación está en la sección 6.

| Resultado | Número | Detalle |
|---|---|---|
| Coinciden | **4.582** | incluye el panel canónico, los datasets procesados, los XML SMV, las predicciones y las métricas |
| Distintos | 29 | `notebooks/03_extraccion_macroeconomica.ipynb` y `reports/auditoria_extraccion_macroeconomica.md` (edición posterior); `src/enriquecimiento_sectorial.py` (documentado en `estado_verificacion.md`); `notebooks/README.md`; 13 salidas de la Fase 2 del Sprint 07 que la Fase 3 sustituyó a propósito (`reports/sprint_07/fase_3/referencia_fase2.json` es la referencia previa) |
| Faltan | 10 | todas son `data/raw/base_de_datos.xlsx`, excluido por `.gitignore` desde la Semana 5 |

**Ninguna discrepancia afecta a `data/processed/`, a las predicciones ni a las métricas.**

## 3. Rutas, importaciones y configuraciones

- Todas las rutas del código son relativas a `ROOT = Path(__file__).resolve().parents[1]`, y las rutas de datos que aparecen en `src/` y `scripts/` existen en el árbol.
- Rutas absolutas `/home/ricardo/...` solo aparecen en informes y salidas de notebooks (309 menciones), como enlaces `file://`. No afectan a la ejecución, pero esos enlaces no funcionan fuera del equipo original.
- `notebooks/08_clasificacion_sectorial.ipynb` es un enlace simbólico. En Windows sin soporte de enlaces se materializa como un archivo de texto.

## 4. Coherencia código-resultados

- `src/auditoria_calidad.load_inputs()` verifica, con aserciones que pasan, los conteos del panel (4.221, 3.560, 2.869 y 691) y la reconstrucción exacta de las características.
- `test_sprint_09` y `test_experimento_final` releen las salidas y repiten controles reducidos: OK.
- `reports/auditoria_avance_general.md` registra que las métricas recalculadas desde las predicciones coinciden hasta 6,33e-8.

## 5. Errores y observaciones (no corregidos: son decisiones del investigador)

1. Hay un archivo accidental versionado en la raíz: `pace=-blank-at-eol diff --cached --check`, de 15.915 bytes. Contiene la ayuda del comando `less`, guardada por un comando mal escrito.
2. `reports/auditoria_feature_engineering.md` está versionado, pero `.gitignore` lo marca como «Informe interno: nunca incorporar a una nueva publicación».
3. `data/raw/base_de_datos.xlsx` sigue publicado en `main`, `eda-2005-2025` y `feature-engineering-semana5-presentacion`, aunque `data/README.md` lo excluye por carecer de fuente y permisos verificados.
4. `reports/sprint_09/experimento_final/README.md` dice «sin commit», pero sus resultados se versionaron en `8239c27`.
5. La prueba 2022–2025 se describe como «no usada» en los informes del Sprint 09. Es cierto para ese sprint, pero el Sprint 06 y la sesión IA07 ya la evaluaron.

## 6. Script de la comprobación de hashes

```python
import json, glob, hashlib, os, re
def resolver(p, src):
    for c in (p, os.path.join(os.path.dirname(src), p), os.path.join('data/raw/smv', p)):
        if os.path.isfile(c): return c
def recorrer(o, src, out):
    if isinstance(o, dict):
        for k, v in o.items():
            h = v if isinstance(v, str) else (v.get('sha256') if isinstance(v, dict) else None)
            if isinstance(h, str) and re.fullmatch(r'[0-9a-f]{64}', h) and ('/' in k or '.' in k):
                q = resolver(k, src)
                out.append('falta' if not q else ('ok' if hashlib.sha256(open(q, 'rb').read()).hexdigest() == h else 'distinto'))
            else: recorrer(v, src, out)
    elif isinstance(o, list):
        for x in o: recorrer(x, src, out)
out = []
for f in glob.glob('reports/**/*.json', recursive=True):
    try: recorrer(json.load(open(f)), f, out)
    except Exception: pass
```
