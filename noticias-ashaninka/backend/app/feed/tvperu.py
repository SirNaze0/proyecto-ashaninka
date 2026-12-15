"""Lector del RSS de TV Perú (``https://www.tvperu.gob.pe/rss.xml``).

Formato observado el 2026-11-02 (RSS 2.0 de Drupal, 15 ``item``):

- ``title``, ``link`` (``/noticias/{categoria}/{slug}``), ``pubDate`` (RFC 822, UTC), ``guid``
  («144385 at https://www.tvperu.gob.pe») y ``description`` con el **cuerpo completo** en HTML.
- El cuerpo trae párrafos ``<p>``, enlaces «[Lee también: …]», tuits incrustados (``blockquote``),
  vídeos (``iframe``) y, al final, «TAMBIÉN TE PUEDE INTERESAR:» con titulares relacionados y pies de foto.
- El documento empieza con un salto de línea antes de ``<?xml``: se recorta antes de parsear.

Respaldo por la portada (2026-11-15): ese día el RSS respondía 200 pero **sin ningún ``item``**
mientras la portada mostraba ~18 noticias. Si el RSS viene vacío, el ciclo lee la portada
(``enlaces_de_portada``) y la página de cada noticia nueva (``parsear_noticia``). Formato observado en
la página de una noticia:

- título en ``<meta property="og:title">``; URL canónica en ``og:url``;
- fecha «15 de Noviembre del 2026 21:22 horas» (hora de Lima, UTC−5) en la cabecera, antes del cuerpo;
- cuerpo dentro de ``<div class="edit-text-news …">``, con los mismos «[Lee también: …]» y
  «TAMBIÉN TE PUEDE INTERESAR:» que el RSS. Fuera de ese ``div`` hay pies de foto y titulares
  relacionados («Redacción: …»), que se ignoran.

Solo biblioteca estándar (``urllib``, ``xml.etree``, ``html.parser``). Con el RSS: UNA petición por
ciclo. Con el respaldo: la portada + una página por noticia nueva (como mucho ``max_por_ciclo``), con
una pausa entre peticiones (``NA_FEED_PAUSA_S``, 10 s por defecto, el ``Crawl-delay`` que pedía el
``robots.txt`` en 2026-11-02). ``robots.txt`` permite ``/`` y ``/noticias/``.
"""

from __future__ import annotations

import html as html_mod
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

from app.pipeline.segment import Segmenter

UA_POR_DEFECTO = (
    "Mozilla/5.0 (compatible; NoticiasAshaninka/1.0; lector RSS de un proyecto de tesis "
    "sin fines comerciales)"
)
MAX_BYTES = 5 * 1024 * 1024
# Recorte por noticia (decisión del 2026-11-02: «resumen corto»): BiTAM tarda ~2–6 s por oración
MAX_ORACIONES = 12
MAX_CARACTERES = 2500
MAX_CARACTERES_ORACION = 1000  # límite del servicio BiTAM por oración
MAX_CARACTERES_TITULO = 300

_FIN_DEL_CUERPO = re.compile(r"^tambi[eé]n te puede interesar", re.IGNORECASE)
_LEE_TAMBIEN = re.compile(r"^\[?\s*(lee|lea|mira|ver) tambi[eé]n\b", re.IGNORECASE)
_CUERPO_NOTICIA = "edit-text-news"  # clase del div con el cuerpo en la página de una noticia
_LIMA = timezone(timedelta(hours=-5))  # Perú no usa horario de verano
_MESES = {
    m: i
    for i, m in enumerate(
        (
            "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre "
            "diciembre"
        ).split(),
        start=1,
    )
}
_MESES["setiembre"] = 9
_FECHA_PAGINA = re.compile(
    r"(\d{1,2})\s+de\s+([a-záéíóú]+)\s+del?\s+(\d{4})\s+(\d{1,2}):(\d{2})", re.IGNORECASE
)
_HREF_NOTICIA = re.compile(r'href="([^"]*/noticias/[^"]+)"')
_OG = re.compile(r'<meta\s+property="og:(title|url)"\s+content="([^"]*)"', re.IGNORECASE)
_SECCIONES_NO_NOTICIA = {"seccion", "tags"}
_IGNORAR_DENTRO = {"blockquote", "aside", "script", "style", "iframe", "figure", "figcaption"}


class FuenteNoDisponible(RuntimeError):
    """No se pudo contactar con la fuente (sin red, DNS, tiempo agotado)."""


class FuenteError(RuntimeError):
    """La fuente respondió, pero con un error HTTP o con un documento que no se puede leer."""


@dataclass
class ItemFuente:
    guid: str
    url: str
    titulo: str
    publicado_en: datetime | None
    categoria: str | None
    parrafos: list[str] = field(default_factory=list)


# ------------------------------------------------------------------ descarga
def descargar_rss(url: str, timeout: float = 30.0, user_agent: str = "") -> bytes:
    return descargar(
        url, timeout, user_agent, "application/rss+xml, application/xml;q=0.9, */*;q=0.5"
    )


def descargar(
    url: str,
    timeout: float = 30.0,
    user_agent: str = "",
    accept: str = "text/html, application/xhtml+xml;q=0.9, */*;q=0.5",
) -> bytes:
    req = urllib.request.Request(
        url, headers={"User-Agent": user_agent or UA_POR_DEFECTO, "Accept": accept}
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            datos = r.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as e:  # antes que URLError: es subclase
        raise FuenteError(f"la fuente respondió {e.code}") from e
    except TimeoutError as e:
        raise FuenteNoDisponible(f"la fuente no respondió en {timeout:g} s") from e
    except urllib.error.URLError as e:
        if isinstance(e.reason, TimeoutError):
            raise FuenteNoDisponible(f"la fuente no respondió en {timeout:g} s") from e
        raise FuenteNoDisponible(f"no se pudo conectar con la fuente ({e.reason})") from e
    except OSError as e:
        raise FuenteNoDisponible(f"no se pudo conectar con la fuente ({e})") from e
    if len(datos) > MAX_BYTES:
        raise FuenteError(f"el documento supera {MAX_BYTES // (1024 * 1024)} MB")
    return datos


# ------------------------------------------------------------------ HTML del cuerpo -> párrafos
class _Parrafos(HTMLParser):
    """Texto de cada ``<p>`` que no esté dentro de un tuit, vídeo, recuadro o script.

    Con ``contenedor`` solo cuenta los ``<p>`` dentro del ``<div>`` que tenga esa clase.
    """

    def __init__(self, contenedor: str | None = None) -> None:
        super().__init__(convert_charrefs=True)
        self.parrafos: list[str] = []
        self._contenedor = contenedor
        self._divs = 0  # profundidad de <div> dentro del contenedor (0 = fuera)
        self._ignorar = 0
        self._en_p = 0
        self._buf: list[str] = []

    def _activo(self) -> bool:
        return self._contenedor is None or self._divs > 0

    def handle_starttag(self, tag, attrs):
        if self._contenedor and tag == "div":
            if self._divs:
                self._divs += 1
            elif self._contenedor in (dict(attrs).get("class") or "").split():
                self._divs = 1
            return
        if not self._activo():
            return
        if tag in _IGNORAR_DENTRO:
            self._ignorar += 1
        elif tag == "p":
            self._en_p += 1
            self._buf = []
        elif tag == "br" and self._en_p:
            self._buf.append(" ")

    def handle_endtag(self, tag):
        if self._contenedor and tag == "div":
            self._divs = max(0, self._divs - 1)
            return
        if not self._activo():
            return
        if tag in _IGNORAR_DENTRO:
            self._ignorar = max(0, self._ignorar - 1)
        elif tag == "p" and self._en_p:
            self._en_p -= 1
            if not self._ignorar:
                self.parrafos.append(" ".join("".join(self._buf).split()))
            self._buf = []

    def handle_data(self, data):
        if self._en_p and not self._ignorar and self._activo():
            self._buf.append(data)


def parrafos_del_html(html: str, contenedor: str | None = None) -> list[str]:
    """Párrafos del cuerpo: sin vacíos ni «Lee también»; se corta en «También te puede interesar».

    ``contenedor``: clase del ``<div>`` del cuerpo (página de una noticia); ``None`` = todo el HTML.
    """
    p = _Parrafos(contenedor)
    p.feed(html or "")
    p.close()
    salida: list[str] = []
    for texto in p.parrafos:
        limpio = texto.replace("\xa0", " ").strip()
        if _FIN_DEL_CUERPO.match(limpio):
            break
        if not limpio or _LEE_TAMBIEN.match(limpio):
            continue
        salida.append(limpio)
    return salida


# ------------------------------------------------------------------ RSS
def _categoria(url: str) -> str | None:
    partes = [x for x in urlparse(url).path.split("/") if x]
    return partes[1] if len(partes) >= 3 and partes[0] == "noticias" else None


def _fecha(texto: str | None) -> datetime | None:
    if not texto:
        return None
    try:
        d = parsedate_to_datetime(texto.strip())
    except (TypeError, ValueError):
        return None
    return d.astimezone(UTC) if d.tzinfo else d.replace(tzinfo=UTC)


def parsear_rss(datos: bytes) -> list[ItemFuente]:
    """Items del feed, en el orden del documento (el más reciente primero en TV Perú)."""
    try:
        raiz = ET.fromstring(datos.lstrip())
    except ET.ParseError as e:
        raise FuenteError(f"el feed no es XML válido ({e})") from e
    canal = raiz.find("channel")
    if canal is None:
        raise FuenteError("el feed no tiene <channel>")
    items: list[ItemFuente] = []
    for it in canal.findall("item"):
        url = (it.findtext("link") or "").strip()
        titulo = " ".join((it.findtext("title") or "").split())
        guid = (it.findtext("guid") or url).strip()
        if not (url and titulo and guid):
            continue
        items.append(
            ItemFuente(
                guid=guid,
                url=url,
                titulo=titulo,
                publicado_en=_fecha(it.findtext("pubDate")),
                categoria=_categoria(url),
                parrafos=parrafos_del_html(it.findtext("description") or ""),
            )
        )
    return items


# ------------------------------------------------------------------ respaldo: portada y página de noticia
def portada_de(feed_url: str) -> str:
    """Raíz del sitio del feed (``https://www.tvperu.gob.pe/rss.xml`` → ``https://www.tvperu.gob.pe/``)."""
    u = urlparse(feed_url)
    return f"{u.scheme}://{u.netloc}/"


def _es_noticia(url: str, host: str) -> bool:
    u = urlparse(url)
    partes = [x for x in u.path.split("/") if x]
    return (
        u.netloc == host
        and len(partes) == 3
        and partes[0] == "noticias"
        and partes[1] not in _SECCIONES_NO_NOTICIA
    )


def categoria_de_seccion(url: str) -> str | None:
    """``https://www.tvperu.gob.pe/noticias/seccion/nacionales`` → ``nacionales``; otra URL → ``None``."""
    partes = [x for x in urlparse(url).path.split("/") if x]
    if len(partes) == 3 and partes[:2] == ["noticias", "seccion"]:
        return partes[2]
    return None


def enlaces_de_portada(html: str, base: str, categoria: str | None = None) -> list[str]:
    """URLs de noticias (``/noticias/{categoria}/{slug}``) de una página, sin repetir, en su orden.

    Sirve para la portada y para una página de sección (``/noticias/seccion/nacionales``, observada
    el 2026-11-15: 24 enlaces, de la más reciente a la más antigua). Descarta las páginas de sección
    (``/noticias/ultimas-noticias``, ``/noticias/seccion/…``) y los enlaces a otros sitios; con
    ``categoria``, también las noticias de otras categorías (recuadros de «lo más visto», etc.).
    TV Perú repite enlaces con un espacio al final: se recortan.
    """
    host = urlparse(base).netloc
    vistos: list[str] = []
    for href in _HREF_NOTICIA.findall(html or ""):
        url = urljoin(base, html_mod.unescape(href).strip()).split("#")[0].split("?")[0]
        if not _es_noticia(url, host) or url in vistos:
            continue
        if categoria is not None and _categoria(url) != categoria:
            continue
        vistos.append(url)
    return vistos


def _fecha_pagina(html: str) -> datetime | None:
    """Última fecha «15 de Noviembre del 2026 21:22 horas» antes del cuerpo (hora de Lima → UTC)."""
    fin = html.find(_CUERPO_NOTICIA)
    ultima = None
    for m in _FECHA_PAGINA.finditer(html[: fin if fin >= 0 else len(html)]):
        ultima = m
    if ultima is None:
        return None
    dia, mes, anio, hora, minuto = ultima.groups()
    num_mes = _MESES.get(mes.lower())
    if num_mes is None:
        return None
    try:
        local = datetime(int(anio), num_mes, int(dia), int(hora), int(minuto), tzinfo=_LIMA)
    except ValueError:
        return None
    return local.astimezone(UTC)


def parsear_noticia(html: str, url: str) -> ItemFuente | None:
    """Noticia a partir de su página HTML; ``None`` si no tiene título (no es una noticia).

    El ``guid`` es la URL pedida (la que enlaza la portada: la página no publica el id de Drupal que
    usa el RSS) y ``url`` la canónica (``og:url``). El ciclo deduplica por ambas, así que una noticia
    leída por la portada no se repite en el ciclo siguiente ni si luego vuelve a aparecer en el RSS.
    """
    og = {k.lower(): html_mod.unescape(v).strip() for k, v in _OG.findall(html or "")}
    titulo = " ".join(og.get("title", "").split())
    if not titulo:
        return None
    canonica = urljoin(url, og.get("url") or url)
    return ItemFuente(
        guid=url,
        url=canonica,
        titulo=titulo,
        publicado_en=_fecha_pagina(html),
        categoria=_categoria(canonica),
        parrafos=parrafos_del_html(html, _CUERPO_NOTICIA),
    )


# ------------------------------------------------------------------ recorte
def recortar(
    parrafos: list[str],
    max_oraciones: int = MAX_ORACIONES,
    max_caracteres: int = MAX_CARACTERES,
    segmenter: Segmenter | None = None,
) -> list[str]:
    """Primeras oraciones completas (sin partir ninguna) dentro de los dos límites.

    Usa el mismo ``Segmenter`` que la traducción, así que el recorte coincide con las oraciones que
    luego recibe BiTAM. Las oraciones de más de 1.000 caracteres (tablas, listas pegadas) se omiten.
    """
    seg = segmenter or Segmenter.from_files()
    por_parrafo: dict[int, list[str]] = {}
    n = total = 0
    for span in seg.segment("\n".join(parrafos)):
        texto = span.text.strip()
        if not texto or len(texto) > MAX_CARACTERES_ORACION:
            continue
        if n >= max_oraciones or (n and total + len(texto) > max_caracteres):
            break
        por_parrafo.setdefault(span.paragraph_idx, []).append(texto)
        n += 1
        total += len(texto) + 1
    return [" ".join(v) for _, v in sorted(por_parrafo.items())]


def titulo_recortado(titulo: str) -> str:
    return (
        titulo
        if len(titulo) <= MAX_CARACTERES_TITULO
        else titulo[: MAX_CARACTERES_TITULO - 1] + "…"
    )
