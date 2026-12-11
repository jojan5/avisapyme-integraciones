# AvisaPyme · Integraciones

**AvisaPyme** convierte un teléfono Android en el centro de avisos de tu pyme: confirmaciones de pedidos, recordatorios de pago y de citas, alertas de rastreo o mensajes a clientes, enviados por SMS desde tu propio número y, si quieres, personalizados con IA.

Scripts para enviar SMS desde tus páginas web, sistemas y servicios a través del teléfono con **AvisaPyme** (versión normal o Pro). También incluye la configuración de IA local (Ollama, llama.cpp) para personalizar los mensajes.

| Carpeta | Para qué |
|---|---|
| [`php/`](php) | Cliente PHP y un formulario listo para tu sitio web |
| [`javascript/`](javascript) | Cliente Node.js, uso desde la terminal y ejemplo con Express |
| [`python/`](python) | Cliente Python y envío a una lista de clientes desde un CSV |
| [`curl/`](curl) | Un solo comando para Linux, macOS o Windows (PowerShell) |
| [`traccar/`](traccar) | Avisos de Traccar por SMS |
| [`ia-local/`](ia-local) | Instalar Ollama o llama.cpp y probar la IA |
| [`pruebas/`](pruebas) | Servidor simulado para probar sin el teléfono |

## 1. Preparar el teléfono

1. Abre **AvisaPyme Pasarela** (o **AvisaPyme Pasarela Pro**) y marca **Activar servicio**.
2. Anota la dirección de **Direcciones**, por ejemplo `http://192.168.1.50:8082`.
   - Versión normal: puerto **8082**.
   - Versión Pro: puerto **8083**.
3. En **Sitios web y sistemas conectados**, crea un sitio para cada página o sistema (Tienda, Moodle, Traccar…). Toca el sitio y elige **Copiar clave**.

El equipo que envía debe poder llegar al teléfono. Si están en la misma red Wi-Fi funciona directo. Si tu sitio está en internet, usa una VPN como Tailscale o WireGuard entre el servidor y el teléfono. No abras el puerto del teléfono a internet.

## 2. La API

```
POST http://IP-DEL-TELEFONO:8082/
Authorization: CLAVE-DEL-SITIO
Content-Type: application/json

{
  "to": "+527220000000",
  "message": "Hola Ana, tu pedido 4521 llega hoy.",
  "ai": true,
  "context": "Ana, clienta desde 2023",
  "prompt": "Escribe en tono formal",
  "slot": 0
}
```

| Campo | Obligatorio | Descripción |
|---|---|---|
| `to` | sí | Número de destino |
| `message` | sí | Texto del SMS |
| `ai` | no | `true` para que la IA reescriba este mensaje |
| `context` | no (Pro) | Datos del destinatario para que la IA personalice |
| `prompt` | no (Pro) | Instrucciones propias para este mensaje |
| `slot` | no | SIM que se usa (0 o 1) en teléfonos con dos SIM |

Respuestas:

| Código | Significado |
|---|---|
| `200` | Aceptado: el SMS quedó en la cola del teléfono |
| `400` | Faltan datos o el JSON está mal formado |
| `401` | La clave no existe o el sitio está desactivado |
| `429` | Límite alcanzado (versión normal: 30 SMS cada 30 min) o cola llena. Espera y reintenta |

El teléfono envía los SMS de la cola uno a uno, con el intervalo configurado (fijo, o aleatorio con curva gaussiana en Pro). Un `200` significa que el mensaje está en cola, no que ya se entregó.

## 3. Versión normal y Pro

| | Normal | Pro |
|---|---|---|
| SMS | 30 cada 30 minutos | Sin límite, o el que configures |
| Intervalo entre SMS | 5 s fijos | Fijo o aleatorio (curva gaussiana) |
| Sitios conectados | 2 | Ilimitados |
| IA | 20 mensajes al día, instrucciones de fábrica | Sin límite, instrucciones propias, `context` y `prompt` |

## 4. Ejemplos rápidos

**PHP**

```php
require 'php/AvisaPyme.php';
$sms = new AvisaPyme('http://192.168.1.50:8082', 'TU-CLAVE');
$r = $sms->enviar('+527220000000', 'Tu pedido llega hoy', ['ai' => true]);
```

**Node.js**

```js
import { AvisaPyme } from './javascript/avisapyme.mjs';
const sms = new AvisaPyme('http://192.168.1.50:8082', 'TU-CLAVE');
await sms.enviar('+527220000000', 'Tu pedido llega hoy');
```

**Python**

```
python python/avisapyme.py --url http://192.168.1.50:8082 --clave TU-CLAVE +527220000000 "Hola"
python python/envio_desde_csv.py python/clientes.ejemplo.csv --simular
```

**PowerShell**

```
.\curl\enviar.ps1 -Url http://192.168.1.50:8082 -Clave TU-CLAVE -Para +527220000000 -Mensaje "Hola"
```

Llama a la API **desde tu servidor**, nunca desde JavaScript en el navegador: la clave quedaría a la vista de cualquiera.

## 5. IA para personalizar mensajes

En la app: **Mensajes personalizados con IA → Activar IA → Proveedor**.

| Opción | Script | URL en la app |
|---|---|---|
| Ollama en una PC con Windows | `ia-local/instalar-ollama-windows.ps1` | `http://IP-PC:11434/v1/chat/completions` |
| Ollama en Linux | `ia-local/instalar-ollama-linux.sh` | `http://IP-PC:11434/v1/chat/completions` |
| Ollama dentro del teléfono | `ia-local/ollama-en-el-telefono-termux.sh` | `http://127.0.0.1:11434/v1/chat/completions` |
| llama.cpp | `ia-local/llama-cpp-servidor.md` | `http://IP-PC:8080/v1/chat/completions` |
| OpenAI o compatible | no hace falta | `https://api.openai.com/v1/chat/completions` y tu clave |
| Claude (Anthropic) | no hace falta | `https://api.anthropic.com/v1/messages` y tu clave |
| Warp (agentes en la nube) | no hace falta | `https://app.warp.dev/api/v1`, modelo `claude-5-5-haiku-low` y tu clave `wk-1…` |

Con Warp, cada SMS es una ejecución de agente en la nube: tarda unos 15 s y gasta créditos de tu cuenta (unos 0.005 USD por SMS con `claude-5-5-haiku-low`). Funciona mejor si pasas datos del cliente en `context`; sin ellos, casi no cambia el texto.

Antes de configurarlo en la app, pruébalo desde la PC:

```
python ia-local/probar_ia.py --url http://192.168.1.10:11434/v1/chat/completions --modelo llama3.2
python ia-local/probar_ia.py --proveedor warp --url https://app.warp.dev/api/v1 --modelo claude-5-5-haiku-low --clave wk-1... --contexto "Luis, cliente desde 2022" --veces 1
```

La app descarta cualquier texto de la IA que pierda o cambie un número, una fecha o un enlace del mensaje original. En ese caso envía el original.

## 6. Probar sin el teléfono

```
python pruebas/servidor_simulado.py
```

Arranca en `http://127.0.0.1:8082` con la clave `clave-de-prueba` y se comporta como la versión normal: acepta 30 SMS y luego responde `429`. Nunca envía SMS reales.

## Buen uso

Envía SMS solo a personas que aceptaron recibirlos (clientes, usuarios, avisos de servicio) y respeta a quien pida no recibir más. El límite y el intervalo existen para no saturar la línea; los operadores bloquean los números que envían mensajes no deseados.
