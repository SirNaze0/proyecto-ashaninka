#!/usr/bin/env bash
# Arranca el servicio BiTAM es->cni en 127.0.0.1 (un solo worker: el modelo ocupa ~3 GB).
# Uso (desde noticias-ashaninka/traductor):  ./run.sh [puerto] [auto|cuda|cpu]
# BITAM_HOST: dirección de escucha (por defecto 127.0.0.1). Para el servidor en la nube, la IP de
# Tailscale de este PC (100.x.y.z); NUNCA 0.0.0.0 en una red pública (el servicio no tiene autenticación).
set -euo pipefail
cd "$(dirname "$0")"
PUERTO="${1:-8100}"
HOST="${BITAM_HOST:-127.0.0.1}"
export BITAM_DEVICE="${2:-auto}"
export BITAM_MODELS_DIR="${BITAM_MODELS_DIR:-$(cd ../../../bitam_modelos_entrega/modelos && pwd)}"
echo "Modelos: $BITAM_MODELS_DIR | dispositivo: $BITAM_DEVICE | http://$HOST:$PUERTO"
exec uv run uvicorn servidor:app --host "$HOST" --port "$PUERTO" --workers 1
