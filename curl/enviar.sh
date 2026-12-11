#!/bin/sh
# Enviar un SMS con curl (Linux, macOS, Git Bash).
#   AVISAPYME_URL=http://192.168.1.50:8082 AVISAPYME_CLAVE=xxxx ./enviar.sh +527220000000 "Hola"
set -e
: "${AVISAPYME_URL:?Falta AVISAPYME_URL}"
: "${AVISAPYME_CLAVE:?Falta AVISAPYME_CLAVE}"
[ $# -ge 2 ] || { echo "Uso: $0 <numero> \"<mensaje>\"" >&2; exit 2; }

# Escapa comillas y barras del mensaje para el JSON
MSG=$(printf '%s' "$2" | sed 's/\\/\\\\/g; s/"/\\"/g')

curl -sS -w '\nHTTP %{http_code}\n' -X POST "$AVISAPYME_URL/" \
  -H "Authorization: $AVISAPYME_CLAVE" \
  -H "Content-Type: application/json" \
  --data-binary "{\"to\":\"$1\",\"message\":\"$MSG\"}"
