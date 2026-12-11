/**
 * Cliente Node.js (18+) para la pasarela GPSRastreo SMS.
 *
 *   import { GpsRastreoSms } from './gpsrastreo-sms.mjs';
 *   const sms = new GpsRastreoSms('http://192.168.1.50:8082', 'TU-CLAVE');
 *   await sms.enviar('+527220000000', 'Tu pedido llega hoy', { ai: true });
 *
 * Úsalo desde tu servidor (Node, Express, Next.js API...), no desde el navegador:
 * la clave quedaría a la vista y el teléfono no acepta peticiones de otro dominio (CORS).
 */
export class GpsRastreoSms {
  constructor(url, clave, { timeoutMs = 15000 } = {}) {
    this.url = url.replace(/\/+$/, '') + '/';
    this.clave = clave;
    this.timeoutMs = timeoutMs;
  }

  /**
   * @param {string} para
   * @param {string} mensaje
   * @param {{ai?: boolean, context?: string, prompt?: string, slot?: number}} opciones
   * @returns {Promise<{ok: boolean, codigo: number, error: string|null}>}
   */
  async enviar(para, mensaje, opciones = {}) {
    let res;
    try {
      res = await fetch(this.url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: this.clave },
        body: JSON.stringify({ to: para, message: mensaje, ...opciones }),
        signal: AbortSignal.timeout(this.timeoutMs),
      });
    } catch (e) {
      return { ok: false, codigo: 0, error: `Sin conexión con el teléfono: ${e.message}` };
    }
    if (res.status === 200) return { ok: true, codigo: 200, error: null };
    const textos = { 400: 'Datos incorrectos', 401: 'Clave no válida o desactivada', 429: 'Límite alcanzado o cola llena' };
    const detalle = (await res.text()).trim();
    return {
      ok: false,
      codigo: res.status,
      error: (textos[res.status] ?? `Error HTTP ${res.status}`) + (detalle ? `: ${detalle}` : ''),
    };
  }

  /**
   * Envía varios SMS. Si el teléfono responde 429 (límite), espera y reintenta.
   * @param {Array<{para: string, mensaje: string, opciones?: object}>} lista
   */
  async enviarVarios(lista, { esperaMs = 60000, reintentos = 30, onProgreso } = {}) {
    const resultados = [];
    for (const item of lista) {
      let r;
      for (let intento = 0; intento <= reintentos; intento++) {
        r = await this.enviar(item.para, item.mensaje, item.opciones);
        if (r.codigo !== 429) break;
        await new Promise((ok) => setTimeout(ok, esperaMs));
      }
      resultados.push({ ...item, ...r });
      onProgreso?.(resultados.length, lista.length, r);
    }
    return resultados;
  }
}
