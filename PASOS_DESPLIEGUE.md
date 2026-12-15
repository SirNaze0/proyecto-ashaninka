# Pasos pendientes del despliegue (2026-12-13)

Lista de lo que hay que hacer después de reiniciar, en orden. El código ya está listo y confirmado en la
rama `mejora`: modo público, scripts de Oracle y guía (`noticias-ashaninka/docs/oracle-cloud.md`).

**Decisión tomada:** la aplicación web va en **Oracle Cloud gratis** (VM ARM) con `NA_MODO_PUBLICO=true`.
**BiTAM** corre en el **PC con GPU del compañero** y la VM lo alcanza por **Tailscale** (red privada).

> **Hecho el 2026-12-13:** pasos 1 y 2 (virtualización activa; Docker construye y arranca en local,
> `verificar_despliegue.sh` pasa entero). Con Hyper-V activo, la E2E se corre con
> `E2E_PORT=5765 scripts/verify.sh`. Falta desde el paso 3.

---

## Paso 1. Activar la virtualización en este PC ✅

Docker Desktop no arranca: WSL2 dice `HCS_E_HYPERV_NOT_INSTALLED` (la virtualización está apagada).

1. **BIOS/UEFI** (al reiniciar, F2, Supr o F10 según la placa): active **Intel Virtualization Technology
   (VT-x)** o, en AMD, **SVM Mode**. Guarde y reinicie.
2. En Windows, abra **PowerShell como administrador** y ejecute:
   ```powershell
   wsl.exe --install --no-distribution
   ```
   (activa «Plataforma de máquina virtual» y el Subsistema de Windows para Linux). **Reinicie otra vez.**
3. Compruebe: en el Administrador de tareas → Rendimiento → CPU debe decir **Virtualización: Habilitado**.
4. Abra Docker Desktop, espere a que diga *Engine running* y compruebe en una terminal:
   ```bash
   docker info --format '{{.ServerVersion}} {{.OSType}}'
   ```

## Paso 2. Probar Docker en local (opcional pero recomendado) ✅

Así el primer `docker build` no se descubre en el servidor. Desde `noticias-ashaninka/`:

```bash
cp .env .env.desarrollo                   # GUARDAR el .env de desarrollo (Compose lee .env)
cp .env.production.example .env           # NA_DOMAIN=localhost ya viene así
docker compose --profile setup run --rm setup     # baja mms-tts-cni y verifica SHA-256
docker compose up -d --build                      # construye la imagen (amd64) y arranca app + Caddy
docker compose ps                                 # app: healthy
bash scripts/verificar_despliegue.sh https://localhost --inseguro
uv run python -m eval.fase6.run                   # registra el build real en eval/results/fase_6.json
docker compose down                               # parar (los volúmenes se conservan)
cp .env.desarrollo .env                           # RESTAURAR el .env de desarrollo
```

Si todo sale bien, pedirle a Claude que actualice `resumen_fase6.md`, la limitación 59 de
`docs/limitations.md` y la nota de `CLAUDE.md` («Docker was never built»), y que haga el commit.

## Paso 3. Oracle Cloud (detalle en `noticias-ashaninka/docs/oracle-cloud.md`)

1. Crear la cuenta (pide tarjeta; no cobra). Elegir bien la región de origen.
2. Crear la VM: Ubuntu 24.04 **aarch64**, shape `VM.Standard.A1.Flex`, **2 OCPU / 12 GB**, disco 50 GB.
3. En la *Security List* de la VCN abrir ingreso **TCP 80, TCP 443 y UDP 443**.
4. Conseguir un dominio (propio o DuckDNS) con registro A hacia la IP pública de la VM.
5. En la VM:
   ```bash
   git clone <repositorio> proyecto && cd proyecto/noticias-ashaninka
   sudo bash scripts/oracle_preparar.sh
   sudo tailscale up
   ```
   Salir y volver a entrar por SSH.

## Paso 4. BiTAM en el PC del compañero

1. Instalar Tailscale y entrar en la **misma** red que la VM.
2. `tailscale ip -4` → anotar la IP (100.x.y.z).
3. `cd noticias-ashaninka\traductor` y `.\run.ps1 -Escucha 100.x.y.z` (permitir en redes privadas).
4. Desde la VM: `curl -s http://100.x.y.z:8100/salud`.

## Paso 5. Arrancar en Oracle

```bash
cp .env.production.example .env && nano .env
#   NA_DOMAIN=su-dominio
#   NA_TRANSLATOR_URL=http://100.x.y.z:8100
#   NA_FEED_ENABLED=true
#   NA_FEED_INTERVALO_MIN=60
#   NA_FEED_SECCION_URL=https://www.tvperu.gob.pe/noticias/seccion/nacionales   (opcional)
#   NA_P2D_PROVISIONAL=true   (opcional, opción B)
chmod 600 .env
docker compose --profile setup run --rm setup
docker compose up -d --build
bash scripts/verificar_despliegue.sh https://su-dominio
```

## Antes de abrirlo al público

- [ ] Licencia de reutilización de TV Perú (limitación 80).
- [ ] Licencia del avatar VRM (si no se puede redistribuir, la PWA usa C3).
- [ ] Permiso del autor de BiTAM para usar sus pesos (CC BY-NC) desde el servicio.
- [ ] El experimento queda cerrado (`NA_MODO_PUBLICO_EXPERIMENTO=false`) hasta la aprobación del comité.
