# Figura 2: diagrama de despliegue local del PVNA.
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(12, 8.2))
ax.set_xlim(0, 100); ax.set_ylim(0, 76); ax.axis("off")
VERDE, ROJO, GRIS = "#12402f", "#b5372b", "#555555"

def caja(x0, y0, x1, y1, titulo, cuerpo="", fondo="white", borde=VERDE, ls="-", tam=9.5, lw=1.4):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0.25,rounding_size=1.2",
                                fc=fondo, ec=borde, lw=lw, ls=ls))
    ax.text((x0 + x1) / 2, y1 - 1.6, titulo, ha="center", va="top", fontsize=tam + 0.5, weight="bold", color=borde)
    if cuerpo:
        ax.text((x0 + x1) / 2, y1 - 4.6, cuerpo, ha="center", va="top", fontsize=tam - 1, color="#222", linespacing=1.35)

def marco(x0, y0, x1, y1, etiqueta, borde, fondo):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0.3,rounding_size=1.8",
                                fc=fondo, ec=borde, lw=1.8))
    ax.text(x0 + 1.2, y1 - 1.0, etiqueta, ha="left", va="top", fontsize=10, weight="bold", color=borde)

def flecha(pts, texto="", pos=None, color=GRIS, ls="-", ha="center"):
    xs, ys = zip(*pts)
    ax.plot(xs[:-1] + (xs[-1],), ys[:-1] + (ys[-1],), color=color, lw=1.3, ls=ls, zorder=1)
    ax.annotate("", xy=pts[-1], xytext=pts[-2], arrowprops=dict(arrowstyle="-|>", color=color, lw=1.3, ls=ls))
    if texto:
        x, y = pos
        ax.text(x, y, texto, ha=ha, va="center", fontsize=8, color=color, style="italic",
                bbox=dict(fc="white", ec="none", pad=0.6))

# externos
caja(1, 38, 16, 52, "Cliente", "Navegador con la PWA\n(teléfono o escritorio)\nservice worker\ne IndexedDB", borde=ROJO)
caja(49, 66.5, 70, 74.5, "Portal de TV Perú", "RSS y páginas HTML (Internet)", borde=GRIS, tam=9)
caja(77, 66.5, 97.5, 74.5, "Hugging Face", "pesos de mms-tts-cni (Internet)", borde=GRIS, tam=9)

# equipo local y Docker (títulos abajo para que no los crucen los conectores)
ax.add_patch(FancyBboxPatch((19, 0.5), 80, 62.5, boxstyle="round,pad=0.3,rounding_size=1.8", fc="#f6f3ec", ec=VERDE, lw=1.8))
ax.text(20.2, 1.9, "Equipo local · Windows 11 · AMD Ryzen 7 5700X (8 núcleos, 16 hilos) · 24 GB RAM · NVIDIA GTX 1060 6 GB",
        ha="left", va="center", fontsize=9, weight="bold", color=VERDE)
ax.add_patch(FancyBboxPatch((21, 4.5), 53.5, 54, boxstyle="round,pad=0.3,rounding_size=1.8", fc="#eef4f8", ec="#1d5f8a", lw=1.8))
ax.text(23.5, 20.8, "Docker Desktop (WSL 2)\nDocker Compose", ha="left", va="center", fontsize=9.5, weight="bold", color="#1d5f8a")

caja(23.5, 39, 40, 54, "caddy", "caddy:2.8-alpine\núnico servicio con puertos\npublicados: 80 y 443\nTLS interno (localhost)\ncompresión solo de texto", tam=9)
caja(45, 39, 72.5, 54, "app", "imagen noticias-ashaninka\nPython 3.11 · Uvicorn · FastAPI\nPWA compilada · hilo del planificador\nMMS-VITS en CPU · eSpeak-NG · FFmpeg\nusuario sin privilegios · :8000 interno", tam=9)
caja(45, 23, 72.5, 33, "setup (perfil «setup»)", "se ejecuta una vez: descarga los\nmodelos y verifica su SHA-256\ncontra models.lock.json", ls="--", tam=9)

vol = [("na_data", "SQLite (WAL)", "app"), ("na_static", "audio y\nmanifiestos", "app"),
       ("na_models", "pesos de\nla voz", "app, setup"), ("na_export", "exportaciones\ny copias", "app"),
       ("caddy_data\ncaddy_config", "certificados", "caddy")]
for i, (n, d, quien) in enumerate(vol):
    x0 = 23.5 + i * 10.2
    ax.add_patch(FancyBboxPatch((x0, 6.5), 8.8, 10, boxstyle="round,pad=0.2,rounding_size=0.8", fc="#fffbe9", ec="#8a6d1d", lw=1.1))
    ax.text(x0 + 4.4, 15.8, n, ha="center", va="top", fontsize=7.6, weight="bold", color="#6b5312")
    ax.text(x0 + 4.4, 10.8, d, ha="center", va="center", fontsize=7.2, color="#333")
    ax.text(x0 + 4.4, 7.6, "monta: " + quien, ha="center", va="center", fontsize=6.6, color="#6b5312", style="italic")
ax.text(73, 18.2, "volúmenes persistentes", ha="right", fontsize=8.5, color="#6b5312", style="italic")

caja(77, 33, 97.5, 54, "Servicio de traducción", "BiTAM (NLLB-200 1,3B\n+ adaptadores)\nproceso del anfitrión, fuera\nde Docker (entorno uv propio)\ntorch 2.6 · CUDA 12.4\nGPU GTX 1060 en fp16 · :8100", borde=ROJO, tam=9)
caja(77, 20, 97.5, 28, "Pesos de BiTAM", "BITAM_MODELS_DIR\n(fuera del repositorio)", borde=GRIS, tam=8.5)

# conectores
flecha([(16, 46), (23.5, 46)], "HTTPS :443", (19.7, 48.3))
flecha([(40, 46.5), (45, 46.5)], "HTTP\n:8000", (42.5, 50.2))
flecha([(60, 54), (60, 66.5)], "HTTPS: RSS y HTML\n(cada intervalo)", (53.5, 60.3))
flecha([(72.5, 44), (77, 44)], "HTTP\n:8100", (75.7, 40.0), color=ROJO)
flecha([(87, 33), (87, 28)])
flecha([(72.5, 28), (73.7, 28), (73.7, 64.6), (87, 64.6), (87, 66.5)], "HTTPS (una vez)", (81, 61.5), ls="--")
fig.savefig(sys.argv[1], dpi=220, bbox_inches="tight", facecolor="white")
