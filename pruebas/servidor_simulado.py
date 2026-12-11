"""
Servidor que imita la API de GPSRastreo SMS para probar integraciones sin el teléfono.
No envía SMS: solo los muestra en pantalla.

    python servidor_simulado.py [--puerto 8082] [--clave clave-de-prueba] [--limite 30] [--pro]

Con --pro no hay límite (como la versión Pro).
"""
import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# La consola de Windows no siempre usa UTF-8: evita errores con acentos y símbolos
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


def crear_manejador(clave, limite):
    estado = {"enviados": 0}

    class Manejador(BaseHTTPRequestHandler):
        def _responder(self, codigo, texto=""):
            cuerpo = texto.encode("utf-8")
            self.send_response(codigo)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)

        def do_GET(self):
            lim = f"{estado['enviados']}/{limite}" if limite else "sin límite"
            self._responder(200, f"<p>Servidor simulado GPSRastreo SMS. Enviados: {lim}</p>")

        def do_POST(self):
            if self.headers.get("Authorization") != clave:
                return self._responder(401)
            largo = int(self.headers.get("Content-Length") or 0)
            try:
                datos = json.loads(self.rfile.read(largo).decode("utf-8"))
                assert isinstance(datos, dict)
            except Exception as e:
                return self._responder(400, f"JSON inválido: {e}")
            if not datos.get("to") or not datos.get("message"):
                return self._responder(400, "Missing phone or message")
            if limite and estado["enviados"] >= limite:
                return self._responder(429, f"Límite de la versión normal: {limite} SMS cada 30 minutos.")
            estado["enviados"] += 1
            extra = " [IA]" if datos.get("ai") else ""
            print(f"  SMS #{estado['enviados']} → {datos['to']}: {datos['message']}{extra}")
            self._responder(200)

        def log_message(self, *args):
            pass

    return Manejador


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--puerto", type=int, default=8082)
    p.add_argument("--clave", default="clave-de-prueba")
    p.add_argument("--limite", type=int, default=30)
    p.add_argument("--pro", action="store_true")
    a = p.parse_args()
    limite = 0 if a.pro else a.limite
    srv = ThreadingHTTPServer(("127.0.0.1", a.puerto), crear_manejador(a.clave, limite))
    print(f"Servidor simulado en http://127.0.0.1:{a.puerto}  clave: {a.clave}  "
          f"límite: {limite or 'sin límite'}")
    srv.serve_forever()


if __name__ == "__main__":
    main()
