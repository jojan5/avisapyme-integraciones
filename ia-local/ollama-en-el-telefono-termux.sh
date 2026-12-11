#!/data/data/com.termux/files/usr/bin/sh
# IA dentro del mismo teléfono, sin PC: Ollama en Termux.
# 1. Instala Termux desde F-Droid (la versión de Google Play está desactualizada).
# 2. En Termux:  sh ollama-en-el-telefono-termux.sh
# Recomendado: teléfono con 6 GB de RAM o más. Usa modelos pequeños (1B–3B).
set -e
MODELO="${1:-llama3.2:1b}"

pkg update -y
pkg install -y ollama

# Evita que Android duerma Termux mientras genera textos
termux-wake-lock 2>/dev/null || true

echo "Arrancando Ollama…"
OLLAMA_HOST=127.0.0.1:11434 nohup ollama serve > "$HOME/ollama.log" 2>&1 &
sleep 5

echo "Descargando $MODELO…"
ollama pull "$MODELO"

echo ""
echo "Listo. En la app: Proveedor → \"Ollama dentro del teléfono (Termux)\""
echo "  URL:    http://127.0.0.1:11434/v1/chat/completions"
echo "  Modelo: $MODELO"
echo "Para arrancarlo de nuevo tras reiniciar:  OLLAMA_HOST=127.0.0.1:11434 ollama serve &"
