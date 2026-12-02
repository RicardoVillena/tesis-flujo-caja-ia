"""Descarga de los 16 años de prueba del Avance 04 (PROTOCOLO_CONFIRMATORIO.md §2).

obtener_FlujoEfectivo -> fuente/flujo/ y obtener_BalanceGeneral -> fuente/balance/,
Periodo=A, Tipo=I. gzip sin marca de tiempo; descargas.jsonl con el SHA-256 de
los bytes originales; nunca sobrescribe. Basado en src/ingestion/ingest_smv.py.

Uso, desde la raíz: python mejora_dataset/avance_04_panel_completo/descargar_anios_prueba.py
"""
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time
import urllib.request

URL = 'https://mvnet.smv.gob.pe/ws_od_eeff/WebServiceInfoFinanciera.asmx'
ANIOS_GENERADORES = (2009, 2010, 2015, 2016, 2017)
ANIOS_PRUEBA = tuple(a for a in range(2005, 2026) if a not in ANIOS_GENERADORES)
OPERACIONES = {'obtener_FlujoEfectivo': ('flujo', 'smv_flujoefectivo'),
               'obtener_BalanceGeneral': ('balance', 'smv_balancegeneral')}
PERIODO, TIPO = 'A', 'I'
FUENTE = Path(__file__).resolve().parent / 'fuente'


def cuerpo(op, anio):
    return f'''<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
<soap:Body><{op} xmlns="http://tempuri.org/">
<Ejercicio>{anio}</Ejercicio><Periodo>{PERIODO}</Periodo><Tipo>{TIPO}</Tipo>
</{op}></soap:Body></soap:Envelope>'''.encode()


def main():
    fallos = 0
    for op, (carpeta, prefijo) in OPERACIONES.items():
        destino = FUENTE / carpeta
        destino.mkdir(parents=True, exist_ok=True)
        for anio in ANIOS_PRUEBA:
            nombre = f'{prefijo}_{anio}_{PERIODO}_{TIPO}.xml'
            dest = destino / (nombre + '.gz')
            if dest.exists():
                print(f'Conservado: {carpeta}/{dest.name}')
                continue
            ev = dict(fecha_utc=datetime.now(timezone.utc).isoformat(timespec='seconds'), url=URL, operacion=op,
                      ejercicio=anio, periodo=PERIODO, tipo=TIPO)
            try:
                req = urllib.request.Request(URL, data=cuerpo(op, anio), headers={
                    'Content-Type': 'text/xml; charset=utf-8', 'SOAPAction': f'http://tempuri.org/{op}'})
                with urllib.request.urlopen(req, timeout=180) as resp:
                    datos = resp.read()
                    ev['http_status'] = resp.status
                with dest.open('xb') as f:
                    f.write(gzip.compress(datos, compresslevel=9, mtime=0))
                ev.update(estado='ok', archivo=nombre, bytes=len(datos), sha256=hashlib.sha256(datos).hexdigest())
            except Exception as exc:
                fallos += 1
                ev.update(estado='error', error=f'{type(exc).__name__}: {exc}')
            with (destino / 'descargas.jsonl').open('a', encoding='utf-8') as f:
                f.write(json.dumps(ev, ensure_ascii=False) + '\n')
            print(carpeta, anio, ev['estado'], ev.get('bytes', ''))
            time.sleep(1)
    return 1 if fallos else 0


if __name__ == '__main__':
    sys.exit(main())
