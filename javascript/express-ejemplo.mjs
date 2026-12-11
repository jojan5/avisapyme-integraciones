// Ejemplo con Express: tu página web llama a /api/sms y tu servidor reenvía al teléfono.
//   npm install express
//   AVISAPYME_URL=http://192.168.1.50:8082 AVISAPYME_CLAVE=xxxx node express-ejemplo.mjs
import express from 'express';
import { AvisaPyme } from './avisapyme.mjs';

const app = express();
app.use(express.json());
const sms = new AvisaPyme(process.env.AVISAPYME_URL, process.env.AVISAPYME_CLAVE);

app.post('/api/sms', async (req, res) => {
  // Aquí comprueba que el usuario tiene sesión iniciada antes de enviar nada.
  const { para, mensaje, ai } = req.body ?? {};
  if (!para || !mensaje) return res.status(400).json({ error: 'Falta para o mensaje' });
  const r = await sms.enviar(para, mensaje, ai ? { ai: true } : {});
  res.status(r.ok ? 200 : r.codigo || 502).json(r);
});

app.listen(3000, () => console.log('Escuchando en http://localhost:3000'));
