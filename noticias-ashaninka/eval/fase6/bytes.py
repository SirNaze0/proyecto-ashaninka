"""M2 (cierre del artefacto v1.0): bytes reales por minuto por condición frente a video.

Protocolo fijado antes de medir en ``docs/metrics.md`` («M2: bytes reales por minuto frente a video»,
2026-12-13). Tres capas sobre las 30 pseudo-noticias del material de la Fase 4:

1. **archivos** (determinista): lo que pide cada condición según ``Presentation.tsx``, sin comprimir, con
   gzip 6 (modelo del despliegue) y «como sirve la app local» (estáticos de texto en gzip, API sin
   comprimir). Sin cabeceras.
2. **red**: Chromium real contra ``eval.fase4.serve`` (``frontend/scripts/bytes_m2.mjs red``), suma de
   ``encodedDataLength`` de CDP por petición.
3. **video**: referencia nominal (supuesto) y la misma narración con el avatar renderizado en modo
   determinista y codificado con libx264 (``bytes_m2.mjs video`` + ffmpeg).

Uso (cada paso arranca y detiene el servidor de la Fase 4 en el puerto 8766):
    uv run python -m eval.fase6.bytes red --cond C2      # una condición por ejecución; se reanuda
    uv run python -m eval.fase6.bytes video              # captura y codifica; se reanuda por noticia
    uv run python -m eval.fase6.bytes consolidar         # capa 1 + lecturas -> eval/results/bytes.json
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import subprocess
import sys
import time
import urllib.request
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATIC = ROOT / "eval" / "fase4" / "out" / "static"
DIST = ROOT / "frontend" / "dist"
VRM = ROOT / "frontend" / "public" / "models" / "presentadora_provisional.vrm"
OUT = ROOT / "eval" / "fase6" / "out" / "bytes"
RESULTADO = ROOT / "eval" / "results" / "bytes.json"
PUERTO = 8766
CONDICIONES = ("C1", "C2", "C3", "C4")

KB = 1000
FPS = 25
LADO_480 = 480
LADO_360 = 360
# Supuesto declarado (no es una medición): 480p a 1 000 kbps = los 7,5 MB/min del artículo; 360p con los
# mismos bits por píxel (640×360 frente a 854×480).
NOMINAL_KBPS = {"480p": 1000, "360p": round(1000 * 640 * 360 / (854 * 480))}
X264 = [
    "-c:v",
    "libx264",
    "-preset",
    "medium",
    "-crf",
    "23",
    "-pix_fmt",
    "yuv420p",
    "-threads",
    "1",
]
AUDIO_VIDEO = ["-c:a", "libopus", "-b:a", "24k", "-ac", "1"]
BITEXACT = ["-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact"]
_AVATAR = re.compile(
    r"^/assets/(AvatarPanel|create-avatar|viewer|three\.module|three-vrm\.module|GLTFLoader)-"
)


# ----------------------------------------------------------------------------- cálculos (probados)


def gz6(datos: bytes) -> int:
    """Bytes con gzip de nivel 6 y ``mtime = 0`` (como ``_Files`` de la app; determinista)."""
    return len(gzip.compress(datos, compresslevel=6, mtime=0))


def kb_por_min(nbytes: float, dur_s: float) -> float:
    if dur_s <= 0:
        raise ValueError("la duración debe ser positiva")
    return nbytes / KB / (dur_s / 60)


def kbps_a_kb_min(kbps: float) -> float:
    """KB por minuto de un flujo de ``kbps`` kilobits por segundo."""
    return kbps * 60 / 8


def ahorro(r_pvna: float, r_ref: float) -> float:
    """1 − r_PVNA / r_ref (negativo si el PVNA pesa más que la referencia)."""
    return 1 - r_pvna / r_ref


def minutos_equilibrio(
    unico_bytes: float, r_pvna_kb_min: float, r_ref_kb_min: float
) -> float | None:
    """Minutos de noticias tras los que el coste único del avatar queda amortizado frente al video."""
    if r_ref_kb_min <= r_pvna_kb_min:
        return None
    return unico_bytes / KB / (r_ref_kb_min - r_pvna_kb_min)


def t_descarga_s(nbytes: float, kbps: float) -> float:
    """t = 8·S/B."""
    return 8 * nbytes / (kbps * KB)


def peticiones(manifiesto: dict, cond: str) -> dict[str, list[str]]:
    """Lo que pide cada condición para una noticia, según ``Presentation.tsx`` (sin el avatar)."""
    nid = manifiesto["news_id"]
    if cond == "C1":
        return {"api": [f"/api/catalog/{nid}"], "texto": [], "audio": []}
    if cond not in ("C2", "C3", "C4"):
        raise ValueError(f"condición desconocida: {cond}")
    con_audio = [s for s in manifiesto["segments"] if s.get("tts_ready") and s.get("audio")]
    texto = [f"/static/news/{nid}/manifest.json"]
    if cond in ("C3", "C4"):  # prefetchAll(): los tiempos de cada segmento listo
        texto += [
            s["timings"] for s in manifiesto["segments"] if s.get("tts_ready") and s.get("timings")
        ]
    return {
        "api": [f"/api/catalog/{nid}/meta"],
        "texto": texto,
        "audio": [s["audio"]["opus"] for s in con_audio],
    }


def bytes_noticia(
    manifiesto: dict,
    cond: str,
    leer_api: Callable[[str], bytes],
    leer_estatico: Callable[[str], bytes],
) -> dict[str, int]:
    p = peticiones(manifiesto, cond)
    api = [leer_api(u) for u in p["api"]]
    texto = [leer_estatico(u) for u in p["texto"]]
    audio = sum(len(leer_estatico(u)) for u in p["audio"])
    return {
        "crudo": sum(map(len, api)) + sum(map(len, texto)) + audio,
        "gzip": sum(map(gz6, api)) + sum(map(gz6, texto)) + audio,
        "local": sum(map(len, api)) + sum(map(gz6, texto)) + audio,
        "audio": audio,
    }


def huella_material(carpeta: Path) -> str:
    """SHA-256 de la lista ordenada (ruta relativa, tamaño): identifica el material medido."""
    h = hashlib.sha256()
    for f in sorted(p for p in carpeta.rglob("*") if p.is_file()):
        h.update(f"{f.relative_to(carpeta).as_posix()}\t{f.stat().st_size}\n".encode())
    return h.hexdigest()


def categoria(ruta: str, news_id: int) -> str:
    """Clasifica una petición de la capa de red."""
    if _AVATAR.match(ruta) or ruta.startswith("/models/"):
        return "avatar"
    if ruta.startswith("/api/events"):
        return "eventos"
    if (
        ruta.startswith(f"/static/news/{news_id}/")
        or ruta.startswith("/static/audio/")
        or ruta in (f"/api/catalog/{news_id}", f"/api/catalog/{news_id}/meta")
    ):
        return "noticia"
    return "otros"


# ----------------------------------------------------------------------------- utilidades


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def ffmpeg_exe() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifiestos() -> list[dict]:
    rutas = sorted(STATIC.glob("news/*/manifest.json"), key=lambda p: int(p.parent.name))
    return [json.loads(p.read_text("utf-8")) for p in rutas]


def leer_estatico(url: str) -> bytes:
    return (STATIC / url.removeprefix("/static/")).read_bytes()


@contextmanager
def servidor(puerto: int = PUERTO) -> Iterator[str]:
    """Arranca ``eval.fase4.serve`` y lo detiene SIEMPRE al salir."""
    base = f"http://127.0.0.1:{puerto}"
    proc = subprocess.Popen(
        [sys.executable, "-m", "eval.fase4.serve", "--port", str(puerto)],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        limite = time.monotonic() + 120
        while True:
            try:
                with urllib.request.urlopen(f"{base}/api/health", timeout=2) as r:
                    if r.status == 200:
                        break
            except OSError:
                pass
            if proc.poll() is not None or time.monotonic() > limite:
                raise RuntimeError("el servidor de la Fase 4 no arrancó")
            time.sleep(0.5)
        yield base
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=15)


def _node(*args: str, presupuesto_s: int) -> None:
    """Ejecuta el script de Node; se detiene entre noticias al agotar ``presupuesto_s``."""
    subprocess.run(
        ["node", "scripts/bytes_m2.mjs", *args, str(presupuesto_s)],
        cwd=ROOT / "frontend",
        check=True,
        timeout=presupuesto_s + 300,
    )


def _ids_con_audio() -> list[int]:
    return [m["news_id"] for m in manifiestos() if m.get("segments_with_audio", 0) > 0]


# ----------------------------------------------------------------------------- capa 2: red


def cmd_red(cond: str, presupuesto_s: int) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ids = [m["news_id"] for m in manifiestos()] if cond == "C1" else _ids_con_audio()
    with servidor() as base:
        _node(
            "red",
            base,
            cond,
            str(OUT / f"red_{cond}.jsonl"),
            ",".join(map(str, ids)),
            presupuesto_s=presupuesto_s,
        )


def leer_red(cond: str, dur_por_id: dict[int, float]) -> dict | None:
    f = OUT / f"red_{cond}.jsonl"
    if not f.exists():
        return None
    filas = [json.loads(linea) for linea in f.read_text("utf-8").splitlines() if linea.strip()]
    corridas = sorted({r["run"] for r in filas})
    por_noticia: dict[int, dict] = {}
    avatar_primera = None
    arranque_primera = None
    for r in filas:
        if r["tipo"] == "arranque" and r["run"] == corridas[0]:
            arranque_primera = sum(p["bytes"] for p in r["peticiones"])
        if r["tipo"] != "noticia" or r["news_id"] in por_noticia:
            continue
        cat: dict[str, int] = {"noticia": 0, "avatar": 0, "eventos": 0, "otros": 0, "n": 0}
        for p in r["peticiones"]:
            k = categoria(p["path"], r["news_id"])
            cat[k] += p["bytes"]
            cat["n"] += k == "noticia"
        por_noticia[r["news_id"]] = cat
        if r["run"] == corridas[0] and avatar_primera is None and cat["avatar"]:
            avatar_primera = cat["avatar"]
    ids = sorted(por_noticia)
    dur = sum(dur_por_id[i] for i in ids)
    tot = {
        k: sum(c[k] for c in por_noticia.values())
        for k in ("noticia", "avatar", "eventos", "otros", "n")
    }
    return {
        "noticias": len(ids),
        "corridas": len(corridas),
        "duracion_s": round(dur, 3),
        "bytes_noticia": tot["noticia"],
        "peticiones_noticia": tot["n"],
        "kb_min": round(kb_por_min(tot["noticia"], dur), 2),
        "avatar_una_vez_bytes": avatar_primera,
        "arranque_bytes": arranque_primera,
        "eventos_bytes": tot["eventos"],
        "otros_bytes": tot["otros"],
        "nota": "encodedDataLength de CDP (incluye cabeceras); caché del navegador = 0; sin Service Worker",
    }


# ----------------------------------------------------------------------------- capa 3: video


def _tamanos_pistas(stderr: str) -> tuple[int, int]:
    """Bytes de las pistas de video y audio según la línea final de ffmpeg."""

    def num(clave: str) -> int:
        m = re.search(rf"{clave}:\s*([\d.]+)\s*(KiB|kB)", stderr)
        if not m:
            raise RuntimeError(f"ffmpeg no informó el tamaño de la pista {clave}")
        return round(float(m.group(1)) * (1024 if m.group(2) == "KiB" else 1000))

    return num("video"), num("audio")


def _audio_noticia(m: dict, destino: Path) -> None:
    """La narración de la noticia: los Opus de sus segmentos seguidos, decodificados a WAV mono."""
    opus = [
        STATIC / s["audio"]["opus"].removeprefix("/static/")
        for s in m["segments"]
        if s.get("tts_ready") and s.get("audio")
    ]
    entradas = [a for f in opus for a in ("-i", str(f))]
    filtro = "".join(f"[{i}:a]" for i in range(len(opus))) + f"concat=n={len(opus)}:v=0:a=1[a]"
    subprocess.run(
        [
            ffmpeg_exe(),
            "-y",
            "-loglevel",
            "error",
            *entradas,
            "-filter_complex",
            filtro,
            "-map",
            "[a]",
            "-ac",
            "1",
            str(destino),
        ],
        check=True,
    )


def _codificar(mkv: Path, wav: Path, lado: int, destino: Path) -> dict:
    escala = [] if lado == LADO_480 else ["-vf", f"scale={lado}:{lado}:flags=lanczos"]
    r = subprocess.run(
        [
            ffmpeg_exe(),
            "-y",
            "-hide_banner",
            "-nostats",
            "-i",
            str(mkv),
            "-i",
            str(wav),
            "-map",
            "0:v",
            "-map",
            "1:a",
            *escala,
            *X264,
            *AUDIO_VIDEO,
            *BITEXACT,
            "-map_metadata",
            "-1",
            "-movflags",
            "+faststart",
            str(destino),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    v, a = _tamanos_pistas(r.stderr)
    return {
        "bytes": destino.stat().st_size,
        "video_bytes": v,
        "audio_bytes": a,
        "sha256": sha256(destino),
    }


def cmd_video(presupuesto_s: int) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ids = _ids_con_audio()
    with servidor() as base:
        _node(
            "video",
            base,
            str(OUT),
            ffmpeg_exe(),
            ",".join(map(str, ids)),
            presupuesto_s=presupuesto_s,
        )
    por_id = {m["news_id"]: m for m in manifiestos()}
    for nid in ids:
        meta = OUT / f"video_{nid}.json"
        if not meta.exists():  # aún sin capturar (presupuesto agotado)
            continue
        info = json.loads(meta.read_text("utf-8"))
        if "mp4" in info:
            continue
        wav = OUT / f"video_{nid}.wav"
        _audio_noticia(por_id[nid], wav)
        mkv = OUT / f"video_{nid}.mkv"
        info["mp4"] = {
            "480p": _codificar(mkv, wav, LADO_480, OUT / f"video_{nid}_480.mp4"),
            "360p": _codificar(mkv, wav, LADO_360, OUT / f"video_{nid}_360.mp4"),
        }
        if nid == ids[0]:  # reproducibilidad: la primera noticia se codifica dos veces
            otra = _codificar(mkv, wav, LADO_480, OUT / f"video_{nid}_480_repeticion.mp4")
            info["sha256_repetido_igual"] = otra["sha256"] == info["mp4"]["480p"]["sha256"]
        meta.write_text(json.dumps(info, ensure_ascii=False, indent=1), "utf-8")
        print(f"[M2 video] noticia {nid}: {info['mp4']['480p']['bytes']} B (480p)", flush=True)


def leer_video(ids: list[int], dur_por_id: dict[int, float]) -> dict | None:
    infos = []
    for nid in ids:
        f = OUT / f"video_{nid}.json"
        if not f.exists():
            return None
        info = json.loads(f.read_text("utf-8"))
        if "mp4" not in info:
            return None
        infos.append(info)
    dur = sum(dur_por_id[i["news_id"]] for i in infos)
    out: dict = {
        "noticias": len(infos),
        "duracion_s": round(dur, 3),
        "fotogramas": sum(i["frames"] for i in infos),
    }
    for res in ("480p", "360p"):
        tot = sum(i["mp4"][res]["bytes"] for i in infos)
        vid = sum(i["mp4"][res]["video_bytes"] for i in infos)
        aud = sum(i["mp4"][res]["audio_bytes"] for i in infos)
        shas = [i["mp4"][res]["sha256"] for i in infos]
        out[res] = {
            "lado_px": LADO_480 if res == "480p" else LADO_360,
            "bytes": tot,
            "kb_min": round(kb_por_min(tot, dur), 2),
            "kbps_total": round(tot * 8 / dur / KB, 1),
            "kbps_video": round(vid * 8 / dur / KB, 1),
            "kbps_audio": round(aud * 8 / dur / KB, 1),
            "sha256_por_noticia": dict(zip([i["news_id"] for i in infos], shas, strict=True)),
            "sha256_lista": hashlib.sha256("\n".join(shas).encode()).hexdigest(),
        }
    out["sha256_repetido_igual"] = next(
        (i["sha256_repetido_igual"] for i in infos if "sha256_repetido_igual" in i), None
    )
    return out


# ----------------------------------------------------------------------------- consolidación


def cabeceras(base: str, manifiesto: dict) -> dict[str, dict]:
    """Bytes de la línea de estado y las cabeceras que envía la app local, por tipo de respuesta."""
    import http.client
    from urllib.parse import urlsplit

    nid = manifiesto["news_id"]
    seg = next(s for s in manifiesto["segments"] if s.get("tts_ready") and s.get("audio"))
    casos = {
        "api_json": (f"/api/catalog/{nid}/meta", {}),
        "estatico_json_gzip": (f"/static/news/{nid}/manifest.json", {"Accept-Encoding": "gzip"}),
        "audio_206": (seg["audio"]["opus"], {"Range": "bytes=0-"}),
    }
    u = urlsplit(base)
    out = {}
    for tipo, (ruta, h) in casos.items():
        c = http.client.HTTPConnection(u.hostname, u.port, timeout=30)
        try:
            c.request("GET", ruta, headers=h)
            r = c.getresponse()
            r.read()
            hs = r.getheaders()
            out[tipo] = {
                "estado": r.status,
                "bytes": len(f"HTTP/1.1 {r.status} {r.reason}")
                + 2  # + CRLF
                + sum(len(k) + len(v) + 4 for k, v in hs)
                + 2,
                "csp_bytes": next(
                    (len(v) for k, v in hs if k.lower() == "content-security-policy"), 0
                ),
            }
        finally:
            c.close()
    return out


def _avatar_una_vez() -> dict:
    from eval.fase4 import bundle

    diferidos = bundle.medir()["diferido_archivos"]
    js_crudo = sum((DIST / f).stat().st_size for f in diferidos)
    js_gz = sum(gz6((DIST / f).read_bytes()) for f in diferidos)
    vrm = VRM.stat().st_size
    return {
        "archivos_js": diferidos,
        "js_crudo": js_crudo,
        "js_gzip": js_gz,
        "vrm": vrm,
        "gzip": js_gz + vrm,
        "crudo": js_crudo + vrm,
    }


def _arranque() -> int:
    from eval.fase4 import bundle

    return sum(gz6((DIST / f).read_bytes()) for f in bundle.medir()["inicial_archivos"])


def _tasas_audio(ms: list[dict]) -> dict:
    segs = [s for m in ms for s in m["segments"] if s.get("tts_ready") and s.get("audio")]
    dur = sum(s["duration_s"] for s in segs)
    out = {"segmentos": len(segs), "duracion_s": round(dur, 3)}
    for fmt in ("opus", "mp3"):
        b = sum(len(leer_estatico(s["audio"][fmt])) for s in segs)
        out[fmt] = {
            "bytes": b,
            "kbps_archivos": round(b * 8 / dur / KB, 2),
            "kbps_media_manifiestos": round(
                sum(s["audio"][f"{fmt}_kbps"] for s in segs) / len(segs), 2
            ),
        }
    return out


def cmd_consolidar() -> dict:
    ms = manifiestos()
    dur_por_id = {m["news_id"]: m["total_duration_s"] for m in ms}
    dur = sum(dur_por_id.values())
    with servidor() as base:
        cache_api: dict[str, bytes] = {}

        def leer_api(url: str) -> bytes:
            if url not in cache_api:
                with urllib.request.urlopen(base + url, timeout=30) as r:
                    cache_api[url] = r.read()
            return cache_api[url]

        cab = cabeceras(base, ms[0])
        archivos = {}
        for cond in CONDICIONES:
            tot = {"crudo": 0, "gzip": 0, "local": 0, "audio": 0}
            for m in ms:
                for k, v in bytes_noticia(m, cond, leer_api, leer_estatico).items():
                    tot[k] += v
            archivos[cond] = {
                **{f"bytes_{k}": v for k, v in tot.items()},
                **{
                    f"kb_min_{k}": round(kb_por_min(v, dur), 2)
                    for k, v in tot.items()
                    if k != "audio"
                },
            }
    avatar = _avatar_una_vez()
    red = {c: leer_red(c, dur_por_id) for c in CONDICIONES}
    validacion = {}
    for c in CONDICIONES:
        if red[c]:
            local = archivos[c]["kb_min_local"]
            dif = (red[c]["kb_min"] - local) / local
            validacion[c] = {
                "capa2_kb_min": red[c]["kb_min"],
                "capa1_local_kb_min": local,
                "diferencia": round(dif, 4),
                "supera_10_pct": abs(dif) > 0.10,
                "bytes_de_mas": (extra := red[c]["bytes_noticia"] - archivos[c]["bytes_local"]),
                "bytes_de_mas_por_peticion": round(extra / red[c]["peticiones_noticia"], 1),
            }
    video = leer_video(_ids_con_audio(), dur_por_id)

    refs = {f"{r}_nominal": kbps_a_kb_min(k) for r, k in NOMINAL_KBPS.items()}
    if video:
        refs |= {f"{r}_codificado": video[r]["kb_min"] for r in ("480p", "360p")}
    r_pvna = {c: archivos[c]["kb_min_gzip"] for c in CONDICIONES}
    tabla_ahorro = {
        c: {ref: round(ahorro(r_pvna[c], v), 4) for ref, v in refs.items()}
        for c in ("C2", "C3", "C4")
    }
    equilibrio = {
        ref: (
            None
            if (m := minutos_equilibrio(avatar["gzip"], r_pvna["C4"], v)) is None
            else round(m, 2)
        )
        for ref, v in refs.items()
    }
    s6 = {c: r_pvna[c] * KB * 6 for c in ("C3", "C4")}  # 3 noticias de 2 min
    descarga = {
        "supuesto": "3 noticias de 2 min (6 min) a 256 kbps; t = 8·S/B; capa 1 con gzip",
        "C3": {"bytes": round(s6["C3"]), "s": round(t_descarga_s(s6["C3"], 256), 1)},
        "C4_sin_avatar": {"bytes": round(s6["C4"]), "s": round(t_descarga_s(s6["C4"], 256), 1)},
        "C4_con_avatar_primera_vez": {
            "bytes": round(s6["C4"] + avatar["gzip"]),
            "s": round(t_descarga_s(s6["C4"] + avatar["gzip"], 256), 1),
        },
    }
    res = {
        "fase": "M2",
        "commit": git("rev-parse", "HEAD"),
        "fecha": datetime.now(UTC).isoformat(timespec="seconds"),
        "protocolo": "docs/metrics.md, «M2: bytes reales por minuto frente a video» (2026-12-13)",
        "material": {
            "origen": "eval/fase4/out/static + bench.db (30 pseudo-noticias del split dev)",
            "noticias": len(ms),
            "segmentos": sum(len(m["segments"]) for m in ms),
            "segmentos_con_audio": sum(m["segments_with_audio"] for m in ms),
            "segmentos_bloqueados": sum(m["segments_blocked"] for m in ms),
            "duracion_s": round(dur, 3),
            "huella_sha256": huella_material(STATIC),
            "sonoridad": "sin normalizar (D4 pendiente)",
        },
        "unidades": "KB = 1 000 B; KB/min = bytes / 1 000 / (duración de audio / 60)",
        "capa1_archivos": archivos,
        "coste_unico": {"avatar": avatar, "arranque_gzip": _arranque()},
        "capa2_red": red,
        "validacion_capa2_frente_a_capa1_local": validacion,
        "cabeceras_http_app_local": cab,
        "explicacion_validacion": (
            "la capa 1 no cuenta cabeceras HTTP; la diferencia por petición coincide con las cabeceras "
            "que envía la app (cabeceras_http_app_local, CSP incluida). Pesa más donde los cuerpos son "
            "pequeños (C1, tiempos de C3/C4). Caddy y HTTP/2 (HPACK) las comprimirían en el despliegue."
        ),
        "tasas_audio": _tasas_audio(ms),
        "video": {
            "nominal_kbps": NOMINAL_KBPS,
            "nominal_kb_min": {r: kbps_a_kb_min(k) for r, k in NOMINAL_KBPS.items()},
            "nota_nominal": "supuesto declarado, no una medición: 480p = 7,5 MB/min del artículo; 360p con los mismos bits por píxel",
            "codificado": video,
            "parametros": {
                "x264": " ".join(X264),
                "audio": " ".join(AUDIO_VIDEO),
                "fps": FPS,
                "render": "visor.html determinista, busto, SwiftShader, lienzo cuadrado",
            },
            "sesgo": "lienzo cuadrado y avatar sin gestos: el video codificado sale más pequeño que un noticiero real; el ahorro es conservador",
        },
        "kb_min_pvna_gzip": r_pvna,
        "referencias_kb_min": {k: round(v, 2) for k, v in refs.items()},
        "ahorro": tabla_ahorro,
        "minutos_para_amortizar_avatar_C4": equilibrio,
        "descarga_3_8": descarga,
    }
    RESULTADO.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return res


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("red", help="capa 2 para una condición")
    r.add_argument("--cond", choices=CONDICIONES, required=True)
    r.add_argument("--presupuesto", type=int, default=420, help="segundos por ejecución")
    v = sub.add_parser("video", help="capa 3: captura y codificación")
    v.add_argument("--presupuesto", type=int, default=420, help="segundos por ejecución")
    sub.add_parser("consolidar", help="capa 1 y escritura de eval/results/bytes.json")
    a = ap.parse_args()
    if a.cmd == "red":
        cmd_red(a.cond, a.presupuesto)
    elif a.cmd == "video":
        cmd_video(a.presupuesto)
    else:
        res = cmd_consolidar()
        print(
            json.dumps(
                {k: res[k] for k in ("kb_min_pvna_gzip", "referencias_kb_min", "ahorro")},
                ensure_ascii=False,
                indent=1,
            )
        )


if __name__ == "__main__":
    main()
