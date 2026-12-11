"""
Envía SMS a una lista de clientes desde un archivo CSV.

El CSV necesita las columnas: telefono, mensaje
Columnas opcionales: contexto (datos para la IA, Pro), ai (si / no)
En el mensaje puedes usar {columna} para rellenar con datos de esa fila, por ejemplo:
    telefono,nombre,pedido,mensaje
    +527220000000,Ana,4521,"Hola {nombre}, tu pedido {pedido} llega hoy."

Uso:
    python envio_desde_csv.py clientes.csv --url http://192.168.1.50:8082 --clave TU-CLAVE
    python envio_desde_csv.py clientes.csv --simular      (solo muestra lo que enviaría)

Respeta el límite del teléfono: si responde 429, espera y reintenta.
Envía solo a personas que hayan aceptado recibir tus mensajes.
"""
import argparse
import csv
import os
import sys

from gpsrastreo_sms import GpsRastreoSms

# La consola de Windows no siempre usa UTF-8: evita errores con acentos y símbolos
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


class _Faltante(dict):
    def __missing__(self, clave):
        return "{" + clave + "}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--url", default=os.environ.get("GPSR_URL"))
    p.add_argument("--clave", default=os.environ.get("GPSR_CLAVE"))
    p.add_argument("--ai", action="store_true", help="personalizar todos con IA")
    p.add_argument("--espera", type=int, default=60, help="segundos de espera si hay límite (429)")
    p.add_argument("--simular", action="store_true", help="no envía nada, solo muestra")
    a = p.parse_args()

    with open(a.csv, newline="", encoding="utf-8-sig") as f:
        filas = list(csv.DictReader(f))
    if not filas or "telefono" not in filas[0] or "mensaje" not in filas[0]:
        sys.exit("El CSV debe tener las columnas 'telefono' y 'mensaje'.")

    if not a.simular and (not a.url or not a.clave):
        p.error("faltan --url y --clave (o usa --simular)")
    sms = None if a.simular else GpsRastreoSms(a.url, a.clave)

    ok = fallos = 0
    for i, fila in enumerate(filas, 1):
        texto = fila["mensaje"].format_map(_Faltante(fila))
        usar_ai = a.ai or fila.get("ai", "").strip().lower() in ("si", "sí", "1", "true")
        if a.simular:
            print(f"[{i}/{len(filas)}] {fila['telefono']}: {texto}{'  (IA)' if usar_ai else ''}")
            continue
        r = sms.enviar_con_reintento(
            fila["telefono"], texto, espera=a.espera, ai=usar_ai, context=fila.get("contexto") or None
        )
        if r["ok"]:
            ok += 1
            print(f"[{i}/{len(filas)}] {fila['telefono']}: en cola")
        else:
            fallos += 1
            print(f"[{i}/{len(filas)}] {fila['telefono']}: ERROR {r['error']}")

    if not a.simular:
        print(f"\nListo: {ok} en cola, {fallos} con error.")


if __name__ == "__main__":
    main()
