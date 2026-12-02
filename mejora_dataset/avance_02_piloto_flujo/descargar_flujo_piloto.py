"""Descarga acotada del piloto preregistrado de obtener_FlujoEfectivo (SMV).

Solo los 5 ejercicios fijados en PROTOCOLO_PILOTO.md, Periodo=A, Tipo=I.
Guarda los bytes originales comprimidos sin pérdida (fuente/*.xml.gz, gzip sin
marca de tiempo), nunca sobrescribe y registra en fuente/descargas.jsonl el
SHA-256 de los bytes originales sin comprimir. Basado en src/ingestion/ingest_smv.py.

Uso, desde la raíz del repositorio:
  python mejora_dataset/avance_02_piloto_flujo/descargar_flujo_piloto.py
"""
from datetime import datetime, timezone
import hashlib
import gzip
import json
from pathlib import Path
import sys
import time
import urllib.request

URL = 'https://mvnet.smv.gob.pe/ws_od_eeff/WebServiceInfoFinanciera.asmx'
OPERACION = 'obtener_FlujoEfectivo'
EJERCICIOS = (2009, 2010, 2015, 2016, 2017)  # PROTOCOLO_PILOTO.md, sección 3
PERIODO, TIPO = 'A', 'I'
FUENTE = Path(__file__).resolve().parent / 'fuente'


def nombre(ejercicio):
    return f'smv_flujoefectivo_{ejercicio}_{PERIODO}_{TIPO}.xml'


def cuerpo(ejercicio):
    return f'''<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
<soap:Body><{OPERACION} xmlns="http://tempuri.org/">
<Ejercicio>{ejercicio}</Ejercicio><Periodo>{PERIODO}</Periodo><Tipo>{TIPO}</Tipo>
</{OPERACION}></soap:Body></soap:Envelope>'''.encode()


def main():
    FUENTE.mkdir(parents=True, exist_ok=True)
    fallos = 0
    for ejercicio in EJERCICIOS:
        dest = FUENTE / (nombre(ejercicio) + '.gz')
        if dest.exists():
            print(f'Conservado: {dest.name}')
            continue
        evento = dict(fecha_utc=datetime.now(timezone.utc).isoformat(timespec='seconds'), url=URL,
                      operacion=OPERACION, ejercicio=ejercicio, periodo=PERIODO, tipo=TIPO)
        try:
            req = urllib.request.Request(URL, data=cuerpo(ejercicio), headers={
                'Content-Type': 'text/xml; charset=utf-8',
                'SOAPAction': f'http://tempuri.org/{OPERACION}'})
            with urllib.request.urlopen(req, timeout=180) as resp:
                datos = resp.read()
                evento['http_status'] = resp.status
            with dest.open('xb') as f:
                f.write(gzip.compress(datos, compresslevel=9, mtime=0))
            evento.update(estado='ok', archivo=nombre(ejercicio), bytes=len(datos), sha256=hashlib.sha256(datos).hexdigest())
        except Exception as exc:  # se registra y se continúa
            fallos += 1
            evento.update(estado='error', error=f'{type(exc).__name__}: {exc}')
        with (FUENTE / 'descargas.jsonl').open('a', encoding='utf-8') as f:
            f.write(json.dumps(evento, ensure_ascii=False) + '\n')
        print(ejercicio, evento['estado'], evento.get('bytes', ''))
        time.sleep(1)
    return 1 if fallos else 0


if __name__ == '__main__':
    sys.exit(main())
