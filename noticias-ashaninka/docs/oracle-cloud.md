# Despliegue en Oracle Cloud (capa gratuita) con BiTAM en otro PC

Guía para publicar el tablón en internet con la **capa gratuita de Oracle Cloud** (*Always Free*), con
el traductor **BiTAM en el PC con GPU de un compañero**. Completa a [deployment.md](deployment.md), que
explica el `docker compose`, la seguridad y la operación en general.

> **Estado (2026-12-13).** Los archivos de esta guía (modo público, scripts y Compose) están probados
> en la máquina de desarrollo, pero **nada se ha ejecutado aún en Oracle** y la imagen de Docker
> **todavía no se ha construido** (la máquina de desarrollo no tiene la virtualización activada). El
> primer `docker compose up --build` en la VM es su primera prueba real.

```
 visitantes ──HTTPS──► VM Oracle (Ampere A1, arm64, Ubuntu)                 PC del compañero (GPU)
                        ├─ Caddy :443 ── app :8000 (NA_MODO_PUBLICO=true)    └─ BiTAM :8100
                        │                  │                                     escucha SOLO en su
                        │                  └── ciclo de TV Perú ──Tailscale──►  IP de Tailscale
                        └─ volúmenes: SQLite, audio, modelo MMS                   (100.x.y.z)
```

- **La aplicación** (PWA, API de solo lectura, voz MMS en CPU) vive en la VM. Le bastan 2 vCPU y
  2–3 GB; la capa gratuita da hasta 4 núcleos ARM y 24 GB.
- **BiTAM** sigue en el PC con GPU (necesita ~5 GB de VRAM; Oracle gratis no tiene GPU). El ciclo
  de TV Perú de la VM lo llama por **Tailscale**, una red privada cifrada: el puerto 8100 nunca se
  abre a internet. Si el PC está apagado, las noticias nuevas quedan «pendiente» y no se publica nada
  en castellano; el tablón sigue sirviendo lo ya publicado.
- **Modo público** (`NA_MODO_PUBLICO=true`): la API es de solo lectura; lo administrativo se hace por
  SSH con la CLI (ver [deployment.md](deployment.md), «Modo público»).

## 1. Antes de empezar

| Qué | Nota |
|---|---|
| Cuenta de Oracle Cloud | Pide tarjeta para verificar identidad; la capa *Always Free* no cobra. Elija bien la **región de origen**: no se puede cambiar y la capacidad ARM varía por región |
| Dominio | Let's Encrypt necesita un nombre, no una IP. Sirve uno propio o un subdominio gratuito (p. ej. DuckDNS) con un registro A hacia la IP pública de la VM |
| Cuenta de Tailscale | Gratuita para uso personal. La VM y el PC de BiTAM entran en la misma red (*tailnet*) |
| Permisos | Licencia de reutilización de TV Perú (limitación 80), licencia del avatar VRM antes de servirlo, y acuerdo del autor de BiTAM para usar sus pesos (CC BY-NC) desde este servicio |

## 2. Crear la VM

En la consola de Oracle: **Compute → Instances → Create instance**.

1. **Image:** Canonical Ubuntu 24.04 (o 22.04), versión **aarch64**.
2. **Shape:** `VM.Standard.A1.Flex` (Ampere). Recomendado: **2 OCPU y 12 GB** (deja margen dentro de
   la capa gratuita). Si aparece *Out of capacity*, reintente más tarde o pruebe otro *availability domain*.
3. **Boot volume:** 50 GB (la capa gratuita incluye 200 GB en total). La imagen con torch y el modelo
   ocupan varios GB.
4. **SSH:** suba su clave pública.
5. **Red:** después de crearla, en la VCN → *Security Lists* → *Default*, añada reglas de **ingreso**
   desde `0.0.0.0/0`: **TCP 80**, **TCP 443** y **UDP 443** (HTTP/3). El 22 ya viene abierto.

> Oracle puede **reclamar instancias gratuitas inactivas** (uso de CPU, red y memoria muy bajo durante
> días). Con el ciclo de TV Perú corriendo no suele ocurrir, pero revise el correo de la cuenta.

## 3. Preparar la VM

```bash
ssh ubuntu@IP_DE_LA_VM
git clone <repositorio> proyecto && cd proyecto/noticias-ashaninka
sudo bash scripts/oracle_preparar.sh     # Docker + compose, Tailscale, iptables 80/443, grupo docker
sudo tailscale up                         # abre un enlace para unir la VM a su tailnet
exit                                      # vuelva a entrar para que el grupo docker tenga efecto
```

`oracle_preparar.sh` abre 80/443 también en el **iptables** de la imagen de Ubuntu de Oracle, que por
defecto rechaza todo menos el 22 (además de la *security list* de la VCN, que se abre en la consola).

## 4. BiTAM en el PC del compañero

En el PC con la GPU (Windows), con Tailscale instalado y unido a la **misma tailnet**:

```powershell
tailscale ip -4                                   # p. ej. 100.101.102.103
cd noticias-ashaninka\traductor
.\run.ps1 -Escucha 100.101.102.103                # o: $env:BITAM_HOST="100.101.102.103"; .\run.ps1
```

- Escuchar en la IP de Tailscale (y **no** en `0.0.0.0`) hace que solo los equipos de la tailnet lleguen
  al traductor, que no tiene autenticación.
- El cortafuegos de Windows preguntará la primera vez: permita el acceso en redes **privadas**.
- Recomendado: en la consola de Tailscale, una *ACL* que solo deje a la VM hablar con el puerto 8100.
- Desde la VM, compruebe: `curl -s http://100.101.102.103:8100/salud`.

## 5. Configurar y arrancar

```bash
cd ~/proyecto/noticias-ashaninka
cp .env.production.example .env
nano .env
```

Valores que cambian respecto del ejemplo:

```ini
NA_DOMAIN=noticias.su-dominio.org
NA_MODO_PUBLICO=true                       # ya viene así
NA_TRANSLATOR_URL=http://100.101.102.103:8100
NA_FEED_ENABLED=true
NA_FEED_INTERVALO_MIN=60                   # cada hora (0 = apagado); luego: app.cli feed config
NA_FEED_SECCION_URL=https://www.tvperu.gob.pe/noticias/seccion/nacionales   # opcional
NA_P2D_PROVISIONAL=true                    # opcional: opción B (limitación 83)
NA_TORCH_THREADS=2                         # = OCPU asignadas
```

```bash
chmod 600 .env
docker compose --profile setup run --rm setup    # baja mms-tts-cni y verifica sus SHA-256
docker compose up -d --build                     # primera vez: compila la PWA y la imagen (arm64)
docker compose ps                                # app: healthy
bash scripts/verificar_despliegue.sh https://noticias.su-dominio.org
```

`verificar_despliegue.sh` comprueba desde fuera la salud, la PWA, las cabeceras de seguridad, el HTTPS
y que el modo público responda 404 en todo lo administrativo. Sale con 1 si algo falla.

La imagen se construye **en la VM**, nativa para arm64 (`uv.lock` incluye torch CPU para
`manylinux_2_28_aarch64` y `package-lock.json` los binarios de Rolldown para `linux-arm64`).

## 6. Operación diaria (por SSH)

```bash
docker compose exec app python -m app.cli feed status                 # estado de TV Perú
docker compose exec app python -m app.cli feed config --intervalo 60  # cambiar el intervalo
docker compose exec app python -m app.cli feed run                    # un ciclo ahora
docker compose logs -f app                                            # registros
scripts/backup.sh                                                     # copia de SQLite (ver deployment.md)
git pull && docker compose up -d --build                              # actualizar
```

**Copiar las noticias ya publicadas en el PC de desarrollo** (opcional; si no, el ciclo de TV Perú
llena el tablón solo):

```bash
# en la VM, con la base y el audio copiados por scp a ~/migracion/
docker compose stop app
docker compose cp ~/migracion/noticias.db app:/data/noticias.db
docker compose cp ~/migracion/static/. app:/srv/static/
docker compose run --rm --no-deps --user root --cap-add CHOWN app chown -R app:app /data /srv/static
docker compose start app
```

Copie la base con la aplicación local **detenida** (o use `python -m app.cli db-backup --out FILE`),
para no llevarse un SQLite a medio escribir.

## 7. Qué falta verificar (pendiente)

- El `docker build` y el arranque reales (en la VM: primera vez).
- El HTTPS real con Let's Encrypt y el dominio.
- La latencia del ciclo de TV Perú a través de Tailscale (se espera que la domine BiTAM, no la red).
- El rendimiento de la voz MMS en ARM (Ampere) frente a lo medido en x86 en la Fase 2.
