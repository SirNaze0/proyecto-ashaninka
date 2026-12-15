#!/usr/bin/env bash
# Comprueba un despliegue en marcha desde fuera (solo curl): salud, HTTPS, cabeceras de seguridad,
# PWA y que el MODO PÚBLICO cierre lo que debe. No escribe nada en el servidor.
#
#   bash scripts/verificar_despliegue.sh https://noticias.su-dominio.org
#   bash scripts/verificar_despliegue.sh https://localhost --inseguro   # certificado propio de Caddy
#
# Sale con 1 si alguna comprobación falla. Ver docs/oracle-cloud.md.
set -uo pipefail

BASE="${1:-}"
if [ -z "$BASE" ]; then
  echo "uso: $0 https://su-dominio [--inseguro]" >&2
  exit 2
fi
BASE="${BASE%/}"
CURL=(curl -sS --max-time 20)
[ "${2:-}" = "--inseguro" ] && CURL+=(-k)

FALLOS=0
ok() { printf '  ok    %s\n' "$1"; }
mal() { printf '  FALLO %s\n' "$1"; FALLOS=$((FALLOS + 1)); }
contiene() { [[ "$1" == *"$2"* ]]; }
# si <mensaje-ok> <mensaje-fallo> <comando...>: ok o FALLO según el resultado del comando
si() {
  local bien="$1" malo="$2"
  shift 2
  if "$@"; then ok "$bien"; else mal "$malo"; fi
}

codigo() {  # codigo <método> <ruta>
  "${CURL[@]}" -o /dev/null -w '%{http_code}' -X "$1" -H 'content-type: application/json' \
    --data-binary '{}' "$BASE$2" 2>/dev/null || echo 000
}

echo "== Servicio"
salud="$("${CURL[@]}" "$BASE/api/health" 2>/dev/null)"
si "/api/health" "/api/health -> $salud" contiene "$salud" '"status":"ok"'
listo="$("${CURL[@]}" "$BASE/api/health/ready" 2>/dev/null)"
si "/api/health/ready ($listo)" \
  "/api/health/ready -> $listo (¿falta el modelo? docker compose --profile setup run --rm setup)" \
  contiene "$listo" '"status":"ok"'
si "PWA en /" "PWA en / no responde 200" test "$(codigo GET /)" = 200
si "/api/catalog" "/api/catalog no responde 200" test "$(codigo GET /api/catalog)" = 200

echo "== Cabeceras"
cab="$("${CURL[@]}" -D - -o /dev/null "$BASE/" 2>/dev/null | tr -d '\r' | tr '[:upper:]' '[:lower:]')"
for h in "content-security-policy:" "x-content-type-options: nosniff" "x-frame-options: deny" "strict-transport-security:"; do
  si "$h" "falta $h" contiene "$cab" "$h"
done

echo "== Modo público (deben responder 404)"
for par in "GET /api/news" "DELETE /api/news/1" "POST /api/news" "PUT /api/feed/config" \
  "POST /api/feed/run" "POST /api/news/translate" "GET /api/experiment/export" \
  "GET /api/events/summary" "GET /docs" "GET /openapi.json"; do
  read -r m r <<<"$par"
  c="$(codigo "$m" "$r")"
  si "$m $r -> 404" "$m $r -> $c (¿NA_MODO_PUBLICO=true en .env?)" test "$c" = 404
done
estado="$("${CURL[@]}" "$BASE/api/feed/status" 2>/dev/null)"
si "/api/feed/status sin controles (editable: false)" "/api/feed/status no dice editable:false" \
  contiene "$estado" '"editable":false'

echo
if [ "$FALLOS" -eq 0 ]; then
  echo "Todo correcto."
else
  echo "$FALLOS comprobación(es) fallaron."
  exit 1
fi
