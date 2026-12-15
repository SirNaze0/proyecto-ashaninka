"""Seguridad de la API (Fase 6): cabeceras, límite de tasa y modo público.

- **Sin roles.** Desde QuitarAdmin (2026-11) no hay token administrativo: todas las rutas son
  públicas, incluidas las de escritura de noticias y la exportación del experimento. Lo único que
  frena el abuso es el límite de tasa por IP (ver ``docs/limitations.md``).
- **Cabeceras** de seguridad y CSP en toda respuesta. HSTS solo cuando la conexión es HTTPS.
- **Límite de tasa** por IP, en memoria, para las rutas públicas de escritura y la síntesis.
- **Modo público** (``NA_MODO_PUBLICO=true``, despliegue en internet): solo existen las rutas de
  lectura que usa la PWA; el resto de la API responde 404 (ver ``docs/deployment.md``).

Los middlewares son ASGI puros (no ``BaseHTTPMiddleware``) para no interferir con el streaming
NDJSON de ``/api/synthesize`` ni con las respuestas parciales (``Range``) de ``/static``.
"""

from __future__ import annotations

import json
import os
import time
from collections.abc import Callable

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

RUTAS_SIN_CSP = ("/docs", "/redoc", "/openapi.json")  # Swagger carga scripts de un CDN

CSP = "; ".join(
    [
        "default-src 'self'",
        "script-src 'self'",
        "style-src 'self' 'unsafe-inline'",  # Preact escribe atributos style en línea
        "img-src 'self' data: blob:",
        "media-src 'self' blob:",
        "connect-src 'self' blob:",  # GLTFLoader (three.js) lee las texturas del VRM como blob:
        "worker-src 'self' blob:",
        "font-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ]
)
CABECERAS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
    "Cross-Origin-Opener-Policy": "same-origin",
}
HSTS = "max-age=31536000; includeSubDomains"


def _bool(v: str | None) -> bool:
    return (v or "").strip().lower() in {"1", "true", "yes", "si", "sí"}


def es_produccion() -> bool:
    return os.getenv("NA_ENV", "development").strip().lower() == "production"


# ------------------------------------------------------------------ cabeceras
class SecurityHeadersMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "")
        pedidos = {k.decode().lower(): v.decode() for k, v in scope.get("headers", [])}
        confiar = _bool(os.getenv("NA_TRUST_PROXY"))
        https = scope.get("scheme") == "https" or (
            confiar and pedidos.get("x-forwarded-proto", "").lower() == "https"
        )
        hsts = https or es_produccion()
        con_csp = not path.startswith(RUTAS_SIN_CSP)

        async def enviar(message: Message) -> None:
            if message["type"] == "http.response.start":
                h = MutableHeaders(scope=message)
                for k, v in CABECERAS.items():
                    h.setdefault(k, v)
                if con_csp:
                    h.setdefault("Content-Security-Policy", CSP)
                if hsts:
                    h.setdefault("Strict-Transport-Security", HSTS)
            await send(message)

        await self.app(scope, receive, enviar)


# ------------------------------------------------------------------ modo público (despliegue)
def modo_publico() -> bool:
    """``NA_MODO_PUBLICO=true``: despliegue en internet de solo lectura (lista de rutas permitidas)."""
    return _bool(os.getenv("NA_MODO_PUBLICO"))


def experimento_publico() -> bool:
    """Con el modo público, el experimento solo se abre con ``NA_MODO_PUBLICO_EXPERIMENTO=true``
    (p. ej. tras la aprobación del comité de ética). La exportación nunca se abre."""
    return _bool(os.getenv("NA_MODO_PUBLICO_EXPERIMENTO"))


# (método, prefijo o ruta exacta). Un prefijo termina en "/": cubre todo lo que cuelga de él.
_PERMITIDAS: tuple[tuple[str, str], ...] = (
    ("GET", "/api/health"),
    ("GET", "/api/health/"),
    ("GET", "/api/catalog"),  # tablón y noticia (lo que lee la PWA)
    ("GET", "/api/catalog/"),
    ("GET", "/api/synthesize/"),  # respaldo en vivo de la voz (con límite de tasa)
    ("POST", "/api/events"),  # telemetría anónima de la PWA
    ("GET", "/api/feed/status"),  # estado de TV Perú, sin los controles
)
_PERMITIDAS_EXPERIMENTO: tuple[tuple[str, str], ...] = (
    ("GET", "/api/experiment/config"),
    ("POST", "/api/experiment/sessions"),
    ("GET", "/api/experiment/sessions/"),
    ("POST", "/api/experiment/sessions/"),  # .../{code}/finish
    ("POST", "/api/experiment/responses"),
)
_DOCS = ("/docs", "/redoc", "/openapi.json")


def _coincide(reglas: tuple[tuple[str, str], ...], method: str, path: str) -> bool:
    for m, r in reglas:
        if method != m and not (method == "HEAD" and m == "GET"):
            continue
        if r.endswith("/"):  # prefijo: algo debe colgar de él
            if path.startswith(r) and len(path) > len(r):
                return True
        elif path == r:
            return True
    return False


def ruta_publica(method: str, path: str, experimento: bool = False) -> bool:
    """¿Existe esta ruta en el modo público? Lo que no es de la API (PWA y ``/static``) sí; de la API,
    solo la lista de arriba. Una ruta nueva de la API queda cerrada hasta que se añada aquí."""
    if path.startswith(_DOCS):
        return False
    if path != "/api" and not path.startswith("/api/"):
        return True
    if _coincide(_PERMITIDAS, method, path):
        return True
    if experimento and _coincide(_PERMITIDAS_EXPERIMENTO, method, path):
        if path.startswith("/api/experiment/sessions/") and method == "POST":
            return path.endswith("/finish") and path.count("/") == 5
        return True
    return False


class PublicModeMiddleware:
    """Con ``NA_MODO_PUBLICO=true`` responde 404 a toda ruta de la API fuera de la lista permitida
    (escrituras de noticias, controles de TV Perú, traducción, exportación, ``/docs``...). No es un
    rol ni un token: en ese despliegue esas rutas simplemente no existen. Sin la variable no hace
    nada (desarrollo local igual que antes)."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if (
            scope["type"] != "http"
            or not modo_publico()
            or ruta_publica(scope["method"], scope["path"], experimento_publico())
        ):
            await self.app(scope, receive, send)
            return
        cuerpo = json.dumps({"detail": "Not Found"}).encode()
        await send(
            {
                "type": "http.response.start",
                "status": 404,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(cuerpo)).encode()),
                ],
            }
        )
        await send({"type": "http.response.body", "body": cuerpo})


# ------------------------------------------------------------------ límite de tasa
LIMITE_POR_DEFECTO = (
    1200  # peticiones por minuto y por IP (varios dispositivos pueden compartir IP)
)
_MAX_CLAVES = 20_000


def limite_por_minuto() -> int:
    try:
        return int(os.getenv("NA_RATE_LIMIT_PER_MIN", str(LIMITE_POR_DEFECTO)))
    except ValueError:
        return LIMITE_POR_DEFECTO


def _limitada(method: str, path: str) -> bool:
    """Escrituras de la API y síntesis: lo que cuesta CPU o llena la base de datos."""
    if path == "/api/health" or path.startswith("/api/health/"):
        return False
    if path.startswith("/api/synthesize"):
        return True
    return path.startswith("/api/") and method in {"POST", "PUT", "PATCH", "DELETE"}


class RateLimitMiddleware:
    """Cubeta de fichas por IP (capacidad = límite por minuto; se repone de forma continua)."""

    def __init__(self, app: ASGIApp, reloj: Callable[[], float] = time.monotonic) -> None:
        self.app = app
        self.reloj = reloj
        self.cubetas: dict[str, tuple[float, float]] = {}

    def _ip(self, scope: Scope) -> str:
        if _bool(os.getenv("NA_TRUST_PROXY")):
            for k, v in scope.get("headers", []):
                if k == b"x-forwarded-for":
                    return v.decode().split(",")[0].strip() or "?"
        c = scope.get("client")
        return c[0] if c else "?"

    def _permitir(self, ip: str, limite: int) -> float:
        """0 si pasa; si no, segundos hasta poder reintentar."""
        ahora = self.reloj()
        fichas, t = self.cubetas.get(ip, (float(limite), ahora))
        fichas = min(float(limite), fichas + (ahora - t) * limite / 60.0)
        if fichas >= 1.0:
            self.cubetas[ip] = (fichas - 1.0, ahora)
            ok = 0.0
        else:
            self.cubetas[ip] = (fichas, ahora)
            ok = (1.0 - fichas) * 60.0 / limite
        if len(self.cubetas) > _MAX_CLAVES:  # evita que la memoria crezca sin límite
            self.cubetas = {k: v for k, v in self.cubetas.items() if v[0] < limite}
        return ok

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        limite = limite_por_minuto()
        if scope["type"] != "http" or limite <= 0 or not _limitada(scope["method"], scope["path"]):
            await self.app(scope, receive, send)
            return
        # la cubeta es por (IP, límite): cambiar el límite en caliente no hereda fichas gastadas
        espera = self._permitir(f"{self._ip(scope)}|{limite}", limite)
        if espera == 0.0:
            await self.app(scope, receive, send)
            return
        cuerpo = json.dumps(
            {"detail": "demasiadas peticiones; reintente en unos segundos"}
        ).encode()
        await send(
            {
                "type": "http.response.start",
                "status": 429,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(cuerpo)).encode()),
                    (b"retry-after", str(max(1, int(espera + 0.999))).encode()),
                ],
            }
        )
        await send({"type": "http.response.body", "body": cuerpo})
