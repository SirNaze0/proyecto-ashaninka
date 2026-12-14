#!/usr/bin/env bash
# Prepara una VM de Oracle Cloud (Always Free, Ampere A1 / arm64, Ubuntu 22.04 o 24.04) para el
# despliegue con docker compose. Idempotente: se puede volver a ejecutar. Ver docs/oracle-cloud.md.
#
#   sudo bash scripts/oracle_preparar.sh            # Docker + Tailscale + cortafuegos
#   sudo bash scripts/oracle_preparar.sh --sin-tailscale
#
# Qué hace:
#   1. Instala Docker Engine y el plugin compose desde el repositorio oficial de Docker.
#   2. Instala Tailscale (red privada para llegar al traductor BiTAM del PC con GPU).
#   3. Abre 80/tcp, 443/tcp y 443/udp en el iptables de la imagen de Oracle (que por defecto solo
#      deja pasar el 22) y guarda las reglas. La «security list» de la VCN se abre aparte, en la consola.
#   4. Añade el usuario que invocó sudo al grupo docker.
set -euo pipefail

CON_TAILSCALE=1
for arg in "$@"; do
  case "$arg" in
    --sin-tailscale) CON_TAILSCALE=0 ;;
    *) echo "opción desconocida: $arg" >&2; exit 2 ;;
  esac
done

if [ "$(id -u)" -ne 0 ]; then
  echo "ejecútelo con sudo" >&2
  exit 1
fi
if ! command -v apt-get >/dev/null; then
  echo "este script es para Ubuntu (apt-get)" >&2
  exit 1
fi

echo "== 1/4 Docker Engine + compose (arquitectura: $(dpkg --print-architecture))"
if ! command -v docker >/dev/null || ! docker compose version >/dev/null 2>&1; then
  apt-get update
  apt-get install -y ca-certificates curl
  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
  chmod a+r /etc/apt/keyrings/docker.asc
  # shellcheck disable=SC1091
  codename="$(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")"
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${codename} stable" \
    > /etc/apt/sources.list.d/docker.list
  apt-get update
  apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
fi
systemctl enable --now docker
docker compose version

echo "== 2/4 Tailscale"
if [ "$CON_TAILSCALE" -eq 1 ]; then
  if ! command -v tailscale >/dev/null; then
    curl -fsSL https://tailscale.com/install.sh | sh
  fi
  echo "   Conecte la VM a su red Tailscale con:  sudo tailscale up"
else
  echo "   omitido (--sin-tailscale)"
fi

echo "== 3/4 Cortafuegos del sistema (iptables de la imagen de Oracle)"
abrir() {  # abrir <proto> <puerto>: inserta la regla antes del REJECT final si no existe
  if ! iptables -C INPUT -p "$1" --dport "$2" -m state --state NEW -j ACCEPT 2>/dev/null; then
    iptables -I INPUT 5 -p "$1" --dport "$2" -m state --state NEW -j ACCEPT
  fi
}
abrir tcp 80
abrir tcp 443
abrir udp 443
if command -v netfilter-persistent >/dev/null; then
  netfilter-persistent save
else
  echo "   aviso: no hay netfilter-persistent; las reglas no sobrevivirán un reinicio" >&2
fi

echo "== 4/4 Grupo docker"
if [ -n "${SUDO_USER:-}" ] && [ "$SUDO_USER" != "root" ]; then
  usermod -aG docker "$SUDO_USER"
  echo "   $SUDO_USER añadido al grupo docker (cierre y abra la sesión SSH)"
fi

cat <<'FIN'

Listo. Siguientes pasos (docs/oracle-cloud.md):
  1. En la consola de Oracle: abrir 80/tcp, 443/tcp y 443/udp en la security list de la VCN.
  2. sudo tailscale up            (y en el PC del traductor, el mismo tailnet)
  3. cd noticias-ashaninka && cp .env.production.example .env && nano .env
  4. docker compose --profile setup run --rm setup
  5. docker compose up -d --build
  6. bash scripts/verificar_despliegue.sh https://SU-DOMINIO
FIN
