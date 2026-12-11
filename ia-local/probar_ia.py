"""
Prueba un servidor de IA con las mismas instrucciones que usa AvisaPyme,
antes de configurarlo en la app.

    python probar_ia.py --url http://192.168.1.10:11434/v1/chat/completions --modelo llama3.2
    python probar_ia.py --proveedor anthropic --url https://api.anthropic.com/v1/messages \
        --modelo claude-haiku-5-5 --clave sk-ant-...
    python probar_ia.py --proveedor warp --url https://app.warp.dev/api/v1 \
        --modelo claude-5-5-haiku-low --clave wk-1...
"""
import argparse
import json
import re
import sys
import time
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
    "fechas, horas, direcciones, enlaces y códigos. No inventes información. No uses emojis. Máximo 300 caracteres. "
    "Responde solo con el texto del SMS, sin comillas ni explicaciones."
)


def post(url, headers, cuerpo):
    req = urllib.request.Request(url, data=json.dumps(cuerpo).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def get(url, headers):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
        return json.load(r)


def generar_warp(a, usuario):
    """Warp: cada SMS es una ejecución de agente en la nube (unos 15 s)."""
    base = a.url.rstrip("/")
    cab = {"Authorization": f"Bearer {a.clave}", "Content-Type": "application/json"}
    prompt = (f"<instrucciones>\n{INSTRUCCIONES}\n</instrucciones>\n\n{usuario}\n\n"
              "Escribe solo el SMS final. No ejecutes comandos, no edites archivos ni uses herramientas.")
    run_id = post(f"{base}/agent/runs", cab, {"prompt": prompt, "title": "AvisaPyme",
                                              "config": {"model_id": a.modelo, "idle_timeout_minutes": 0}})["run_id"]
    limite = time.time() + 300
    while time.time() < limite:
        time.sleep(2)
        run = get(f"{base}/agent/runs/{run_id}", cab)
        if run["state"] in ("SUCCEEDED", "FAILED", "ERROR", "CANCELLED", "BLOCKED"):
            break
    if run["state"] != "SUCCEEDED":
        raise RuntimeError(f"Warp terminó en {run['state']}")
    textos = []

    def recorrer(pasos):
        for paso in pasos or []:
            for m in paso.get("messages", []):
                if m.get("role") == "assistant":
                    t = "".join(b.get("text", "") for b in m.get("content", []) if b.get("type") == "text")
                    if t.strip():
                        textos.append(t)
            recorrer(paso.get("steps"))

    recorrer(get(f"{base}/agent/runs/{run_id}/conversation?scope=final_message", cab).get("steps"))
    return textos[-1] if textos else ""


def generar(a, mensaje):
    usuario = f"Mensaje original:\n{mensaje}"
    if a.contexto:
        usuario += f"\n\nDatos del destinatario para personalizar:\n{a.contexto}"
    if a.proveedor == "warp":
        return generar_warp(a, usuario)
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
    inventa = any(c in texto and c not in original for c in "[]{}")
    return 0 < len(texto) <= 480 and all(t in texto for t in tokens) and not inventa


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--proveedor", choices=["openai", "anthropic", "warp"], default="openai")
    p.add_argument("--url", required=True)
    p.add_argument("--modelo", required=True)
    p.add_argument("--clave")
    p.add_argument("--mensaje", default="Hola Ana, tu pedido 4521 llega hoy entre 3 y 5 pm.")
    p.add_argument("--contexto", help="datos del destinatario para personalizar (como el campo context)")
    p.add_argument("--veces", type=int, default=3)
    a = p.parse_args()

    print(f"Original: {a.mensaje}\n")
    for i in range(1, a.veces + 1):
        texto = generar(a, a.mensaje).strip().strip('"“”').strip()
        estado = "OK" if valido(a.mensaje, texto) else "RECHAZADO (la app enviaría el original)"
        print(f"{i}. [{estado}] {texto}")


if __name__ == "__main__":
    main()
