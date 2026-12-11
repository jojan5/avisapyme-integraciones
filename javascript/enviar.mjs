#!/usr/bin/env node
// Envía un SMS desde la línea de comandos.
//   GPSR_URL=http://192.168.1.50:8082 GPSR_CLAVE=xxxx node enviar.mjs +527220000000 "Hola" [--ai]
import { GpsRastreoSms } from './gpsrastreo-sms.mjs';

const [para, mensaje, ...resto] = process.argv.slice(2);
if (!para || !mensaje || !process.env.GPSR_URL || !process.env.GPSR_CLAVE) {
  console.error('Uso: GPSR_URL=... GPSR_CLAVE=... node enviar.mjs <numero> "<mensaje>" [--ai]');
  process.exit(2);
}

const sms = new GpsRastreoSms(process.env.GPSR_URL, process.env.GPSR_CLAVE);
const r = await sms.enviar(para, mensaje, resto.includes('--ai') ? { ai: true } : {});
console.log(r.ok ? 'SMS en cola.' : `Error: ${r.error}`);
process.exit(r.ok ? 0 : 1);
