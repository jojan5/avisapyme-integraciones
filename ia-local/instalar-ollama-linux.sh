#!/bin/sh
# Instala Ollama en Linux (PC o servidor) y lo abre a la red local para GPSRastreo SMS.
#   sudo sh instalar-ollama-linux.sh [modelo]
set -e
MODELO="${1:-llama3.2}"

if ! command -v ollama >/dev/null 2>&1; then
  echo "1) Instalando Ollama…"
  curl -fsSL https://ollama.com/install.sh | sh
fi

echo "2) Escuchando en todas las interfaces (puerto 11434)…"
mkdir -p /etc/systemd/system/ollama.service.d
cat > /etc/systemd/system/ollama.service.d/red-local.conf <<'EOF'
[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"
EOF
systemctl daemon-reload
systemctl restart ollama
sleep 3

echo "3) Descargando el modelo $MODELO…"
ollama pull "$MODELO"

if command -v ufw >/dev/null 2>&1; then
  echo "4) Abriendo el puerto 11434 en ufw solo para la red local…"
  ufw allow from 192.168.0.0/16 to any port 11434 proto tcp || true
fi

IP=$(hostname -I | awk '{print $1}')
echo ""
echo "Listo. En la app usa:"
echo "  URL:    http://$IP:11434/v1/chat/completions"
echo "  Modelo: $MODELO"
echo "  Clave:  (vacía)"
