#!/usr/bin/env node
// Envía un SMS desde la línea de comandos.
//   AVISAPYME_URL=http://192.168.1.50:8082 AVISAPYME_CLAVE=xxxx node enviar.mjs +527220000000 "Hola" [--ai]
import { AvisaPyme } from './avisapyme.mjs';

const [para, mensaje, ...resto] = process.argv.slice(2);
if (!para || !mensaje || !process.env.AVISAPYME_URL || !process.env.AVISAPYME_CLAVE) {
  console.error('Uso: AVISAPYME_URL=... AVISAPYME_CLAVE=... node enviar.mjs <numero> "<mensaje>" [--ai]');
  process.exit(2);
}

const sms = new AvisaPyme(process.env.AVISAPYME_URL, process.env.AVISAPYME_CLAVE);
const r = await sms.enviar(para, mensaje, resto.includes('--ai') ? { ai: true } : {});
console.log(r.ok ? 'SMS en cola.' : `Error: ${r.error}`);
process.exit(r.ok ? 0 : 1);
