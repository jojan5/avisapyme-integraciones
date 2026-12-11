"""
Cliente Python (3.8+, sin dependencias) para la pasarela GPSRastreo SMS.

Como librería:
    from gpsrastreo_sms import GpsRastreoSms
    sms = GpsRastreoSms("http://192.168.1.50:8082", "TU-CLAVE")
    r = sms.enviar("+527220000000", "Tu pedido llega hoy", ai=True)

Desde la terminal:
    python gpsrastreo_sms.py --url http://192.168.1.50:8082 --clave TU-CLAVE +527220000000 "Hola"
    (o pon GPSR_URL y GPSR_CLAVE como variables de entorno)
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

# La consola de Windows no siempre usa UTF-8: evita errores con acentos y símbolos
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

TEXTOS = {
    400: "Datos incorrectos",
    401: "Clave del sitio no válida o desactivada",
    429: "Límite alcanzado o cola llena",
}


class GpsRastreoSms:
    def __init__(self, url, clave, timeout=15):
        self.url = url.rstrip("/") + "/"
        self.clave = clave
        self.timeout = timeout

    def enviar(self, para, mensaje, ai=False, context=None, prompt=None, slot=None):
        """Devuelve {'ok': bool, 'codigo': int, 'error': str|None}."""
        datos = {"to": para, "message": mensaje}
        if ai:
            datos["ai"] = True
        if context:
            datos["context"] = context
        if prompt:
            datos["prompt"] = prompt
        if slot is not None:
            datos["slot"] = int(slot)

        req = urllib.request.Request(
            self.url,
            data=json.dumps(datos, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": self.clave},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as res:
                return {"ok": res.status == 200, "codigo": res.status, "error": None}
        except urllib.error.HTTPError as e:
            detalle = e.read().decode("utf-8", "replace").strip()
            texto = TEXTOS.get(e.code, f"Error HTTP {e.code}")
            return {"ok": False, "codigo": e.code, "error": f"{texto}: {detalle}" if detalle else texto}
        except (urllib.error.URLError, OSError) as e:
            return {"ok": False, "codigo": 0, "error": f"Sin conexión con el teléfono: {e}"}

    def enviar_con_reintento(self, para, mensaje, espera=60, reintentos=30, **opciones):
        """Si el teléfono responde 429 (límite de la versión normal), espera y vuelve a intentar."""
        r = None
        for _ in range(reintentos + 1):
            r = self.enviar(para, mensaje, **opciones)
            if r["codigo"] != 429:
                return r
            print(f"  límite alcanzado, esperando {espera} s…", file=sys.stderr)
            time.sleep(espera)
        return r


def main():
    p = argparse.ArgumentParser(description="Enviar un SMS con GPSRastreo SMS")
    p.add_argument("para")
    p.add_argument("mensaje")
    p.add_argument("--url", default=os.environ.get("GPSR_URL"))
    p.add_argument("--clave", default=os.environ.get("GPSR_CLAVE"))
    p.add_argument("--ai", action="store_true", help="personalizar con IA")
    p.add_argument("--contexto", help="datos del destinatario para la IA (Pro)")
    a = p.parse_args()
    if not a.url or not a.clave:
        p.error("faltan --url y --clave (o las variables GPSR_URL y GPSR_CLAVE)")

    r = GpsRastreoSms(a.url, a.clave).enviar(a.para, a.mensaje, ai=a.ai, context=a.contexto)
    print("SMS en cola." if r["ok"] else f"Error: {r['error']}")
    sys.exit(0 if r["ok"] else 1)


if __name__ == "__main__":
    main()
