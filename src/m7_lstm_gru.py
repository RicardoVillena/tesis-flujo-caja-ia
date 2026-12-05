"""M7. Piloto de redes recurrentes LSTM y GRU (protocolo preregistrado en e902f15).

Ver reports/mejoras_metodologicas/m7_lstm_gru/PROTOCOLO.md. Corrección de la persistencia con secuencias de
cuatro ejercicios por emisora, ventanas expansivas por moneda y comparación con E1 publicado.

Uso, desde la raíz:  python -m src.m7_lstm_gru [--check]
"""
import argparse
import hashlib
import json

import numpy as np
import pandas as pd
import torch
from torch import nn

from src import ablacion_variables as ab
from src import experimento_final as ef
from src import variantes_importancia as vi
from src.alineacion_investigacion import SECTORES_FINANCIEROS

OUT = ab.ROOT / 'reports/mejoras_metodologicas/m7_lstm_gru'
SALIDAS = OUT / 'salidas'
PANEL = ab.ROOT / 'data/processed/panel_financiero_macro_bursatil.csv'
E1 = 'persistencia|boosting_abs:E1'


def cargar_protocolo():
    protocolo = json.loads((OUT / 'protocolo.json').read_text(encoding='utf-8'))
    for archivo, valor in protocolo['fuentes_sha256'].items():
        if hashlib.sha256((ab.ROOT / archivo).read_bytes()).hexdigest() != valor:
            raise ValueError(f'Cambió la fuente del protocolo: {archivo}')
    return protocolo


def cargar(protocolo):
    panel = pd.read_csv(PANEL, dtype={'RPJ': str})
    panel['CAPEX_valido'] = panel.CAPEX_reportado.where(panel.CAPEX_reportado.le(0))
    panel['FCL_valido'] = ab.fcl_t(panel)
    datos = ab.separar_entrenamiento(panel.loc[panel.Ejercicio.lt(max(protocolo['anios_objetivo']))])
    datos = datos.loc[~datos.TipoSector.isin(SECTORES_FINANCIEROS)].sort_index()
    publicadas = pd.read_csv(ef.OUT / 'predicciones.csv', dtype={'RPJ': str}, float_precision='round_trip')
    publicadas = publicadas.loc[publicadas.procedimiento.isin(protocolo['referencias'])]
    return panel, datos, publicadas


def secuencias(panel, datos, protocolo):
    """Tensor crudo (filas, L, variables) y presencia (filas, L); solo ejercicios <= t de la misma serie."""
    columnas = protocolo['monetarias'] + protocolo['ratios'] + protocolo['macro']
    largo = protocolo['longitud_secuencia']
    indice = {k: i for i, k in enumerate(zip(panel.RPJ, panel.Moneda, panel.segmento_temporal, panel.Ejercicio))}
    valores = panel[columnas].to_numpy(float)
    x = np.full((len(datos), largo, len(columnas)), np.nan)
    presente = np.zeros((len(datos), largo))
    for f, (rpj, mon, seg, t) in enumerate(zip(datos.RPJ, datos.Moneda, datos.segmento_temporal, datos.Ejercicio)):
        for paso, anio in enumerate(range(t - largo + 1, t + 1)):
            i = indice.get((rpj, mon, seg, anio))
            if i is not None:
                x[f, paso] = valores[i]
                presente[f, paso] = 1.0
    assert presente[:, -1].all(), 'el ejercicio t debe estar presente'
    return x, presente


class Escalador:
    def __init__(self, x, presente, protocolo):
        n_m, n_r = len(protocolo['monetarias']), len(protocolo['ratios'])
        vistos = x[presente.astype(bool)]
        self.n_m, self.n_r = n_m, n_r
        self.s = np.nan_to_num(np.nanmedian(np.abs(vistos[:, :n_m]), axis=0), nan=1.0)
        self.s[self.s == 0] = 1.0
        ratios = vistos[:, n_m:n_m + n_r]
        self.lo, self.hi = np.nanquantile(ratios, 0.01, axis=0), np.nanquantile(ratios, 0.99, axis=0)
        resto = np.concatenate([np.clip(ratios, self.lo, self.hi), vistos[:, n_m + n_r:]], axis=1)
        self.media, self.desv = np.nanmean(resto, axis=0), np.nanstd(resto, axis=0)
        self.desv[~(self.desv > 0)] = 1.0

    def transformar(self, x, presente):
        z = x.copy()
        z[..., :self.n_m] = np.arcsinh(z[..., :self.n_m] / self.s)
        z[..., self.n_m:self.n_m + self.n_r] = np.clip(z[..., self.n_m:self.n_m + self.n_r], self.lo, self.hi)
        z[..., self.n_m:] = (z[..., self.n_m:] - self.media) / self.desv
        z = np.nan_to_num(z, nan=0.0) * presente[..., None]
        return np.concatenate([z, presente[..., None]], axis=2).astype(np.float32)


class Red(nn.Module):
    def __init__(self, tipo, entradas, ocultas):
        super().__init__()
        self.rnn = (nn.LSTM if tipo == 'LSTM' else nn.GRU)(entradas, ocultas, batch_first=True)
        self.salida = nn.Linear(ocultas, 1)

    def forward(self, x):
        h, _ = self.rnn(x)
        return self.salida(h[:, -1]).squeeze(-1)


def entrenar_predecir(tipo, x_tr, y_tr, x_va, protocolo):
    preds = []
    for semilla in protocolo['semillas']:
        torch.manual_seed(semilla)
        red = Red(tipo, x_tr.shape[2], protocolo['ocultas'])
        opt = torch.optim.Adam(red.parameters(), lr=protocolo['lr'], weight_decay=protocolo['weight_decay'])
        xt, yt = torch.from_numpy(x_tr), torch.from_numpy(y_tr.astype(np.float32))
        gen = torch.Generator().manual_seed(semilla)
        red.train()
        for _ in range(protocolo['epocas']):
            orden = torch.randperm(len(xt), generator=gen)
            for k in range(0, len(xt), protocolo['lote']):
                lote = orden[k:k + protocolo['lote']]
                opt.zero_grad()
                nn.functional.l1_loss(red(xt[lote]), yt[lote]).backward()
                opt.step()
        red.eval()
        with torch.no_grad():
            preds.append(red(torch.from_numpy(x_va)).numpy().astype(float))
    return np.mean(preds, axis=0)


def ejecutar(panel, datos, protocolo):
    x, presente = secuencias(panel, datos, protocolo)
    pos = {i: k for k, i in enumerate(datos.index)}
    filas, pliegues = [], []
    for moneda, bloque in datos.groupby('Moneda'):
        for anio in protocolo['anios_objetivo']:
            pasado, externo = bloque.loc[bloque.anio_objetivo.lt(anio)], bloque.loc[bloque.anio_objetivo.eq(anio)]
            assert pasado.anio_objetivo.max() < anio and len(externo)
            itr, iva = [pos[i] for i in pasado.index], [pos[i] for i in externo.index]
            b = ef.respaldo(pasado)
            cambio = ef.objetivo('persistencia', pasado, b).to_numpy()
            escala = float(np.quantile(np.abs(cambio), protocolo['cuantil_escala_objetivo'])) or 1.0
            esc = Escalador(x[itr], presente[itr], protocolo)
            x_tr, x_va = esc.transformar(x[itr], presente[itr]), esc.transformar(x[iva], presente[iva])
            base = ef.base_t(externo, b).to_numpy()
            pliegues.append(dict(moneda=moneda, anio_externo=anio, n_entrenamiento=len(pasado), n_evaluacion=len(externo),
                                 escala_objetivo=escala, pasos_presentes_medios_entrenamiento=float(presente[itr].sum(1).mean())))
            filas.append(externo[vi.IDENT].assign(moneda=moneda, procedimiento='persistencia',
                                                  y_real=externo.objetivo_fcl_t1, y_predicho=base))
            for tipo in protocolo['arquitecturas']:
                z = entrenar_predecir(tipo, x_tr, cambio / escala, x_va, protocolo)
                filas.append(externo[vi.IDENT].assign(moneda=moneda, procedimiento=tipo, y_real=externo.objetivo_fcl_t1,
                                                      y_predicho=base + z * escala))
    return pd.concat(filas, ignore_index=True), pd.DataFrame(pliegues)


def anadir_mezclas(pred, publicadas, protocolo):
    clave = ['moneda', 'id_fila']
    e1 = publicadas.loc[publicadas.procedimiento.eq(E1), [*vi.IDENT, 'moneda', 'y_real', 'y_predicho']].assign(procedimiento=E1)
    per = pred.loc[pred.procedimiento.eq('persistencia')].set_index(clave).sort_index()
    pub = publicadas.loc[publicadas.procedimiento.eq('persistencia')].set_index(clave).sort_index()
    assert per.index.equals(pub.index)
    np.testing.assert_allclose(per.y_predicho, pub.y_predicho, rtol=1e-9, atol=1e-6)
    w = protocolo['mezcla_E1']
    salida = [pred, e1]
    referencia = e1.set_index(clave).y_predicho
    for tipo in protocolo['arquitecturas']:
        r = pred.loc[pred.procedimiento.eq(tipo)].copy()
        r['y_predicho'] = w * referencia.loc[list(zip(r.moneda, r.id_fila))].to_numpy() + (1 - w) * r.y_predicho.to_numpy()
        salida.append(r.assign(procedimiento=f'E1_{tipo}_75_25'))
    return pd.concat(salida, ignore_index=True)


def pares(protocolo):
    candidatos = protocolo['arquitecturas'] + [f'E1_{t}_75_25' for t in protocolo['arquitecturas']]
    return [(c, E1, 'frente_a_E1') for c in candidatos] + [(c, 'persistencia', 'frente_a_persistencia')
                                                          for c in [*candidatos, E1]]


def run(check=False):
    protocolo = cargar_protocolo()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    panel, datos, publicadas = cargar(protocolo)
    pred, pliegues = ejecutar(panel, datos, protocolo)
    pred = anadir_mezclas(pred, publicadas, protocolo)
    assert pred.groupby('procedimiento').size().nunique() == 1 and np.isfinite(pred.y_predicho).all()
    anual = vi.metricas_anuales(pred)
    por_anio, resumen = vi.comparar(anual, pred, pares(protocolo))
    persist = pred.loc[pred.procedimiento.eq('persistencia')]
    sse = ((persist.y_predicho - persist.y_real) ** 2).groupby([persist.moneda, persist.RPJ]).sum()
    excluida = {m: sse.loc[m].idxmax() for m in sse.index.get_level_values(0).unique()}
    q = pred.loc[[r != excluida[m] for m, r in zip(pred.moneda, pred.RPJ)]]
    _, resumen_sin = vi.comparar(vi.metricas_anuales(q), q, pares(protocolo))
    resumen_sin.insert(0, 'emisora_excluida', resumen_sin.moneda.map(excluida))
    tablas = {'predicciones': pred, 'metricas_anuales': anual, 'comparaciones_anuales': por_anio,
              'comparaciones_resumen': resumen, 'comparaciones_sin_emisora_dominante': resumen_sin, 'pliegues': pliegues}
    SALIDAS.mkdir(parents=True, exist_ok=True)
    for nombre, tabla in tablas.items():
        ruta = SALIDAS / f'{nombre}.csv'
        escrito = tabla.to_csv(index=False, float_format='%.15g').encode()
        if check:
            if ruta.read_bytes() != escrito:
                raise ValueError(f'No se reprodujo {ruta.name}')
        else:
            ruta.write_bytes(escrito)
    return tablas


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Reentrena y verifica las tablas sin reescribirlas')
    args = parser.parse_args()
    print(f'M7: {len(run(args.check))} tablas {"verificadas" if args.check else "escritas"}.')
