"""
Prueba un servidor de IA con las mismas instrucciones que usa GPSRastreo SMS,
antes de configurarlo en la app.

    python probar_ia.py --url http://192.168.1.10:11434/v1/chat/completions --modelo llama3.2
    python probar_ia.py --proveedor anthropic --url https://api.anthropic.com/v1/messages \
        --modelo claude-haiku-5-5 --clave sk-ant-...
"""
import argparse
import json
import sys
import re
import urllib.request

# La consola de Windows no siempre usa UTF-8: evita errores con acentos y símbolos
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

INSTRUCCIONES = (
    "Reescribe el siguiente SMS en español con una redacción natural y un poco distinta cada vez, "
    "como lo escribiría una persona. Conserva exactamente todos los datos: nombres, números, "
    "fechas, horas, direcciones, enlaces y códigos. No inventes información. Máximo 300 caracteres. "
    "Responde solo con el texto del SMS, sin comillas ni explicaciones."
)


def post(url, headers, cuerpo):
    req = urllib.request.Request(url, data=json.dumps(cuerpo).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def generar(a, mensaje):
    usuario = f"Mensaje original:\n{mensaje}"
    if a.proveedor == "anthropic":
        r = post(a.url, {"Content-Type": "application/json", "x-api-key": a.clave or "",
                         "anthropic-version": "2023-06-01"},
                 {"model": a.modelo, "max_tokens": 300, "system": INSTRUCCIONES,
                  "messages": [{"role": "user", "content": usuario}]})
        return "".join(b.get("text", "") for b in r["content"] if b.get("type") == "text")
    headers = {"Content-Type": "application/json"}
    if a.clave:
        headers["Authorization"] = f"Bearer {a.clave}"
    r = post(a.url, headers, {"model": a.modelo, "temperature": 0.9, "max_tokens": 300, "stream": False,
                              "messages": [{"role": "system", "content": INSTRUCCIONES},
                                           {"role": "user", "content": usuario}]})
    return r["choices"][0]["message"]["content"]


def valido(original, texto):
    """Misma comprobación que la app: no puede perder números ni enlaces."""
    tokens = re.findall(r"https?://\S+|\d[\d:.,/-]*\d|\d", original)
    return 0 < len(texto) <= 480 and all(t in texto for t in tokens)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--proveedor", choices=["openai", "anthropic"], default="openai")
    p.add_argument("--url", required=True)
    p.add_argument("--modelo", required=True)
    p.add_argument("--clave")
    p.add_argument("--mensaje", default="Hola Ana, tu pedido 4521 llega hoy entre 3 y 5 pm.")
    p.add_argument("--veces", type=int, default=3)
    a = p.parse_args()

    print(f"Original: {a.mensaje}\n")
    for i in range(1, a.veces + 1):
        texto = generar(a, a.mensaje).strip().strip('"“”').strip()
        estado = "OK" if valido(a.mensaje, texto) else "RECHAZADO (la app enviaría el original)"
        print(f"{i}. [{estado}] {texto}")


if __name__ == "__main__":
    main()
