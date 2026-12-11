#!/bin/sh
# Enviar un SMS con curl (Linux, macOS, Git Bash).
#   GPSR_URL=http://192.168.1.50:8082 GPSR_CLAVE=xxxx ./enviar.sh +527220000000 "Hola"
set -e
: "${GPSR_URL:?Falta GPSR_URL}"
: "${GPSR_CLAVE:?Falta GPSR_CLAVE}"
[ $# -ge 2 ] || { echo "Uso: $0 <numero> \"<mensaje>\"" >&2; exit 2; }

# Escapa comillas y barras del mensaje para el JSON
MSG=$(printf '%s' "$2" | sed 's/\\/\\\\/g; s/"/\\"/g')

curl -sS -w '\nHTTP %{http_code}\n' -X POST "$GPSR_URL/" \
  -H "Authorization: $GPSR_CLAVE" \
  -H "Content-Type: application/json" \
  --data-binary "{\"to\":\"$1\",\"message\":\"$MSG\"}"
