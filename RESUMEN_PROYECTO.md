# Resumen del proyecto · Noticias en asháninka

> Escrito el 2026-11-15 (actualizado ese mismo día tras cada cambio) para dárselo a un chat nuevo de Claude y
> que no rompa el proyecto.
> **Fuente de verdad:** `CLAUDE.md` (raíz) y la documentación de `noticias-ashaninka/docs/`. Si este resumen
> y esos archivos dicen cosas distintas, mandan ellos.

---

## 1. Qué es

Es un **artefacto de tesis**: un servicio de noticias en **asháninka** (código ISO `cni`), con texto, **voz
sintética** (TTS) y **avatar 3D** (VRM) sincronizado con la voz. Se usa en un experimento con hablantes que
compara cuatro condiciones de presentación:

| Condición | Qué ve el usuario |
|---|---|
| C1 | Solo texto |
| C2 | Voz |
| C3 | Voz + texto resaltado |
| C4 | Voz + texto + avatar |

Partes que tiene hoy:

- un **traductor castellano → asháninka**, BiTAM (tesis de un colega), que corre como servicio aparte;
- la **ingesta automática de noticias de TV Perú**, que se traducen con BiTAM y se publican marcadas como
  «traducción automática sin revisar».

---

## 2. Dónde está cada cosa

La **raíz git** solo contiene planes y resúmenes. **Todo el código está en `noticias-ashaninka/`**, y todos los
comandos se ejecutan desde ahí.

```
proyecto-ashaninka/                  ← raíz git (rama de trabajo: mejora; principal: main)
├── CLAUDE.md                        ← instrucciones para Claude (LEER PRIMERO)
├── PLAN_DESARROLLO.md, PROMPT_FASE1..6.md, resumen_fase1..6.md   ← plan y resultados de las 6 fases
├── MejoraEIntegracion/              ← integración del traductor BiTAM (plan y resúmenes)
├── QuitarAdmin/                     ← eliminación del rol de administrador (plan y resúmenes)
├── NoticiasTVPeru/                  ← ingesta de TV Perú (plan, fases y README)
├── NazeParte*.md                    ← notas temporales de una sesión antigua (no son reglas)
├── mockup-v0/                       ← maqueta de diseño (no es código en producción)
└── noticias-ashaninka/
    ├── backend/app/                 ← FastAPI + SQLModel (Python 3.11, gestionado con uv)
    │   ├── pipeline/                ← texto cni → normalización → G2P → adaptador MMS → TTS
    │   ├── batch/                   ← audio por lotes (caché por hash, manifest.json)
    │   ├── api/                     ← news, catalog, synthesize, events, experiment, feed
    │   ├── experiment/              ← cuadrado latino de Williams, cuestionarios, exportación, privacidad
    │   ├── translation/             ← cliente HTTP de BiTAM (+ motor «fake» para las pruebas)
    │   ├── feed/                    ← TV Perú: tvperu.py (lector), servicio.py (ciclo), planificador.py
    │   ├── security.py              ← cabeceras, CSP y límite de peticiones (middlewares ASGI puros)
    │   ├── config.py                ← todas las variables NA_* (desde .env)
    │   └── cli.py                   ← import / process / report / corpus / experiment / feed / db-backup
    ├── backend/tests/               ← pytest (unit, integration, fixtures)
    ├── frontend/                    ← PWA en Preact + Vite (TypeScript), vitest y Playwright
    │   └── src/app/                 ← App.tsx, router.ts, player.ts, highlight.ts, sw.ts, components/…
    ├── traductor/                   ← servicio BiTAM (ENTORNO PROPIO, no se mezcla con el backend)
    ├── eval/                        ← experimentos y mediciones; resultados en eval/results/*.json
    ├── docs/                        ← documentación técnica (algunos archivos son GENERADOS)
    ├── scripts/                     ← verify.sh, e2e_server.py, verify_models.py, backup.sh…
    ├── Dockerfile, docker-compose.yml, Caddyfile   ← despliegue (nunca construido en esta máquina)
    └── .env.example                 ← todas las variables documentadas (lo exige una prueba)
```

---

## 3. Cómo se ejecuta (Windows, desarrollo local)

El entorno ya está instalado (`.venv`, `.env`, modelos, avatar provisional, `frontend/dist`).

```bash
cd noticias-ashaninka

# 1) Traductor BiTAM (puerto 8100). Necesita GPU (GTX 1060 6 GB) y los pesos en
#    ../../bitam_modelos_entrega/modelos (fuera del repo, licencia CC BY-NC, no redistribuibles)
(cd traductor && ./run.sh 8100 auto)

# 2) Backend + PWA (puerto 8000). Sirve frontend/dist en / y la API en /api, documentación en /docs
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- PWA: `http://127.0.0.1:8000/`. Rutas por hash: `#/` y `#/noticias` (tablón + barra de TV Perú),
  `#/noticia/{id}?c=C1..C4`, `#/ajustes`, `#/experimento/...`. **Desde 2026-11-15 no hay pantalla de
  traducción ni Sala de redacción** (`#/redaccion` lleva a la lista). Las noticias a mano se cargan por la CLI
  (`app.cli import` / `process`, `app.batch build`) o la API.
- Estado del traductor: `GET /api/news/translate/status`. Estado del feed: `GET /api/feed/status`.
- **Ojo:** la PWA tiene un Service Worker. Aunque el servidor esté apagado, el navegador sigue mostrando la
  interfaz desde su caché. Para quitarla: DevTools → Application → Storage → *Clear site data*.
- En la consola de Windows, los JSON con tildes enviados con `curl -d '...'` dan 400: hay que mandarlos desde un
  archivo UTF-8 (`--data-binary @archivo.json`).

### Verificación (ejecutar SIEMPRE antes de dar algo por terminado)

```bash
uv run ruff check backend eval scripts
uv run ruff format --check backend eval scripts
uv run pytest                      # ~3 min; estado 2026-11-15: 387 pasan, 2 se saltan (sin caddy ni eSpeak-NG)
uv run pytest -m smoke             # subconjunto rápido (también es el hook de pre-commit)
(cd frontend && npm test && npm run typecheck && npm run build && npm run e2e)   # 83 vitest + 35 E2E
scripts/verify.sh [--sin-e2e]      # todo lo anterior en un solo comando
(cd traductor && BITAM_FAKE=1 uv run pytest)   # pruebas del traductor sin GPU ni pesos
```

---

## 4. Reglas que NO se deben romper

### Lingüísticas y de datos (lo más delicado)

1. **Nunca inventar datos en asháninka.** Ninguna palabra, traducción, regla, texto de interfaz ni ítem de
   comprensión. Cada entrada de los YAML (`pipeline/**/resources`, `rules/`, `adapters/*.yaml`) lleva un estado:
   `validado`, `candidato-corpus` o `SUPUESTO-LING` (pendiente de que la valide un hablante o lingüista).
2. `frontend/src/app/i18n/cni.json` está **vacío a propósito** (valores `null`): espera la traducción de un
   hablante.
3. El texto de consentimiento y los ítems de comprensión son **marcadores de posición**, pendientes del comité de
   ética y de un hablante. No se rellenan.
4. Todo el texto `cni` de TV Perú (y de `POST /api/news/translate`) sale de BiTAM: es **borrador**, `traduccion_automatica`,
   `revisado_por_hablante=false`, y **nunca** apto para el experimento real.
5. **Evaluación:** se definen las métricas en `docs/metrics.md` **antes** de medir. La inteligibilidad se evalúa
   solo con el split **test** y nunca se ajusta nada con él (train → reglas, dev → ajuste).
6. Licencias: la voz MMS es **CC-BY-NC 4.0** (no comercial). Se conservan el aviso de voz sintética y los
   metadatos de licencia en el audio (`LICENSES.md`).

### Técnicas

7. **Dos ortografías.** El texto canónico usa la ortografía mayoritaria del corpus (`k`, `b`, `ts`, `ñ`). El
   modelo `facebook/mms-tts-cni` se entrenó con otra y su tokenizador **descarta en silencio** `k/b/ñ/z`. Por eso
   el **adaptador ortográfico** (`pipeline/tts/adapters/`, `mms_cni.yaml`, `NA_MMS_ADAPTER`) y la **validación
   estricta** son obligatorios antes de sintetizar.
8. **Tokenización MMS manual** (`NA_MMS_TOKENIZATION=manual`). No cambiar a `hf` sin leer
   `docs/tokenization.md`: el `VitsTokenizer` de HF rompe la entrada (su token en blanco es la letra `a`).
9. Los segmentos bloqueados por falta de reescritura castellano→cni (P2d) **nunca se sintetizan**: se entregan
   solo como texto. Por eso hay «fragmentos solo texto». **Excepción (opción B, 2026-11-15):** con
   `NA_P2D_PROVISIONAL=true` (activado en el `.env` local) las noticias de TV Perú usan
   `es_to_cni_provisional.yaml` (SUPUESTO-LING) y la voz lee su castellano («León» → «reon»). La tabla P2d
   oficial `es_to_cni_phonology.yaml` sigue vacía; nunca aplicar la provisional al corpus, a lo revisado
   ni al experimento (limitación 83).
10. **El traductor tiene su propio entorno** (torch 2.6 cu124, transformers 4.57.3, peft 0.17.1), incompatible
    con el del backend (transformers 5, torch 2.14). **Nunca fusionarlos.** Fuerza fp16 en GPUs sin bf16 nativo.
11. Los middlewares de seguridad y de límite de peticiones son **ASGI puros**. No pasarlos a
    `BaseHTTPMiddleware`: rompería el streaming NDJSON y las peticiones `Range` del audio.
12. CSP: `connect-src` permite `blob:` porque three.js lee así las texturas del avatar. No quitarlo.
13. **three / three-vrm / VRM se cargan solo con `import()` diferido** (presupuesto de carga inicial < 3 MB).
14. El Service Worker (`sw.ts`) está escrito a mano y responde 206 a las peticiones `Range`. Caddy comprime solo
    texto, **nunca audio ni NDJSON**.
15. **No hay rol de administrador** (QuitarAdmin, 2026-11): toda la API es pública, `DELETE` incluido. Una prueba
    comprueba que ninguna ruta responde 403. **No reintroducir un token** salvo que se pida (limitación 77).
16. SQLite en modo WAL con un commit por segmento (evita bloqueos con varios streams a la vez).
17. **Toda variable `NA_*` que lea el código tiene que estar en `.env.example`** (lo comprueba una prueba).
18. Las pruebas **nunca contactan a TV Perú**: usan las páginas de muestra de `backend/tests/fixtures/`
    (`tvperu_rss_muestra.xml`, `tvperu_portada_muestra.html`, `tvperu_noticia_muestra.html`). **Las pruebas
    cargan el `.env` local**, así que `conftest.py` neutraliza lo que este activa: `temp_db` fuerza
    `NA_FEED_ENABLED=false`, vacía `NA_FEED_SECCION_URL` y quita `NA_FEED_PORTADA`, y un fixture autouse quita
    `NA_P2D_PROVISIONAL`. Si se añade otra variable al `.env` que cambie el comportamiento, neutralizarla ahí
    también (el 2026-11-15, sin eso, 8 pruebas fueron al sitio real de TV Perú).
19. **Docker nunca se construyó ni se ejecutó aquí** (el daemon estaba apagado). Los artefactos se validan con
    pruebas y con `docker compose config`. No afirmar que hay un build.
20. **La PWA no tiene Traductor ni Sala de redacción (2026-11-15), pero el backend de traducción se
    mantiene** (`app/translation/`, `/api/news/translate*`, ciclo de TV Perú, `traductor/`). No borrarlo ni
    reintroducir esas pantallas salvo que se pida.

### Archivos GENERADOS (no se editan a mano: se regeneran)

| Archivo | Comando |
|---|---|
| `docs/normalization_rules.md` | `uv run python -m app.cli build-docs` |
| `docs/corpus_report.md`, `data/candidates/*.yaml` | `uv run python -m app.cli corpus report` / `corpus extract` |
| `data/DATA_DICTIONARY.md` | `uv run python -m app.cli experiment dictionary` |
| `docs/architecture.md` | `uv run python -m eval.fase6.architecture` |

Están en `.gitignore` (salida generada): `static/`, `eval/rtf_ttfa/out/`, `data/corpus/`, `models/`.

### Convenciones

- Código, comentarios, documentación y commits **en español**. Ruff con línea de 100 caracteres.
- Commits con prefijo convencional (`feat(feed): …`, `docs: …`, `chore: …`). Commit solo cuando se pida y en una
  rama (no en `main`).
- Los números de los `resumen_*.md` salen de ejecuciones reales (`eval/results/*.json`). No inventar resultados.

---

## 5. Flujo principal

```
texto cni → segmentar → clasificar → unificar / verbalizar (números, fechas) / siglas / reescritura es→cni
          → TEXTO CANÓNICO → G2P → adaptador ortográfico MMS → validación estricta → texto para TTS
          → TTSEngine (mms_vits | espeak_ng | fake) → WAV + duraciones reales
          → Opus/MP3 en caché por contenido → manifest.json (lotes) / NDJSON por oración (/api/synthesize/{id})
          → alineación + visemas → PWA (resaltado de texto + avatar VRM)
```

Ingesta de TV Perú (`backend/app/feed/`, documentación en `docs/tvperu.md`):

```
NA_FEED_SECCION_URL (local: https://www.tvperu.gob.pe/noticias/seccion/nacionales) → solo esa sección
  └─ si está vacía: RSS https://www.tvperu.gob.pe/rss.xml
       └─ si viene VACÍO y NA_FEED_PORTADA=true → portada → página de cada noticia nueva (pausa NA_FEED_PAUSA_S)
→ recorte (≤ 12 oraciones, ≤ 2.500 caracteres) → FeedItem (pendiente; sin duplicar por guid ni URL)
→ BiTAM en trozos de 4 → noticia «traducción automática sin revisar» → pipeline → audio por lotes → tablón
Sin traductor: las noticias quedan «pendiente» y no se publica nada en castellano.
```

Variables clave en `.env`: `NA_TTS_ENGINE=mms_vits`, `NA_TRANSLATOR_URL=http://127.0.0.1:8100`,
`NA_FEED_ENABLED=true` (activada localmente el 2026-11-15), `NA_FEED_INTERVALO_MIN`, `NA_FEED_PORTADA`,
`NA_FEED_PAUSA_S`, `NA_FEED_SECCION_URL` (local: sección Nacionales), `NA_P2D_PROVISIONAL=true` (local,
opción B), `NA_EXPERIMENT_PILOTO`, `NA_ALLOW_CANDIDATES`, `NA_ENV` (`production` oculta `/docs`).

---

## 6. Estado actual (2026-11-15)

- **Fases 1 a 6 implementadas**, más MejoraEIntegracion (BiTAM), QuitarAdmin y NoticiasTVPeru (fases 1 a 5).
  Lo que todavía necesita personas o infraestructura está en cada `resumen_faseN.md`.
- **Cambios del 2026-11-15, todos con commit en la rama `mejora`** (sin push), del más antiguo al más nuevo:

  | Commit | Qué cambió |
  |---|---|
  | `011c40a` | TV Perú: si el RSS llega vacío, se lee la portada (`NA_FEED_PORTADA`, `NA_FEED_PAUSA_S`; limitación 82). Añade este resumen |
  | `b0b932c` | PWA sin Traductor (`#/`) ni Sala de redacción (`#/redaccion`); `#/` es la lista. El backend de traducción no cambia |
  | `7e738a1` | TV Perú: leer solo una sección (`NA_FEED_SECCION_URL`, local: Nacionales) en lugar del RSS |
  | `be8e7e3` | Opción B: la voz lee el castellano de las noticias automáticas (`NA_P2D_PROVISIONAL`, `es_to_cni_provisional.yaml`; limitación 83) |

- Después, un commit `docs:` corrigió la limitación 83 (decía «palabras inventadas por BiTAM»; en realidad son
  nombres propios y siglas que BiTAM adapta con terminaciones: «Barrial» → «barrialoki») y puso al día este
  resumen. La rama `mejora` está publicada en `origin`.
- **Base local:** 3 noticias de TV Perú, todas de la sección **Nacionales** (ids 16–18), con voz en todas sus
  oraciones gracias a la opción B. Se borraron a propósito las 15 anteriores de otras secciones (ids 1–15); sus
  registros en `FeedItem` se conservan para que el feed no las vuelva a importar. No hay noticias del corpus.
- **Servicios que se suelen dejar corriendo:** backend en el puerto 8000 y traductor en el 8100. En Windows, al
  detener la tarea quedan procesos hijos vivos (`uv` → `uvicorn` → `python`): hay que cerrarlos y comprobar que
  el puerto quedó libre antes de volver a arrancar.
- **Pendiente de personas:** revisión de un hablante (P1, P2a, P2d, P4, P7…), las 4 noticias revisadas para el
  experimento real, el comité de ética, la licencia de reutilización de TV Perú (limitación 80), la traducción de
  la interfaz (`cni.json`) y escuchar cómo suena la opción B («León» → «reon»).
- Limitaciones documentadas en `noticias-ashaninka/docs/limitations.md` (puntos 1–83).

---

## 7. Documentos que conviene leer según la tarea

| Si vas a tocar… | Lee primero |
|---|---|
| Cualquier cosa | `CLAUDE.md`, `noticias-ashaninka/README.md` |
| Normalización, G2P, adaptador | `docs/normalization_rules.md`, `docs/g2p.md`, `docs/mms_orthography.md`, `docs/tokenization.md` |
| Voz y audio | `resumen_fase2.md`, `docs/manifest_schema.md`, `docs/sizing.md` |
| Avatar y visemas | `docs/avatar.md`, `docs/avatar_decision.md`, `resumen_fase3.md` |
| PWA | `docs/pwa.md`, `resumen_fase4.md`, `resumen_ui_noticiero.md` |
| Experimento | `resumen_fase5.md`, `docs/metrics.md`, `backend/app/experiment/resources/questionnaire.yaml` |
| Despliegue y seguridad | `docs/deployment.md`, `resumen_fase6.md` |
| Traductor | `docs/translation.md`, `traductor/README.md`, `MejoraEIntegracion/` |
| TV Perú | `docs/tvperu.md`, `NoticiasTVPeru/README.md` |
| Pronunciación del castellano (opción B) | `normalize/resources/es_to_cni_provisional.yaml`, limitación 83, `tests/integration/test_p2d_provisional.py` |
| Métricas antes de medir | `docs/metrics.md` |

---

## 8. Instrucción sugerida para el chat nuevo

> Lee `CLAUDE.md` y `RESUMEN_PROYECTO.md` antes de cambiar nada. Responde en español. No inventes datos en
> asháninka. No toques archivos generados, no mezcles el entorno del traductor con el del backend y no
> reintroduzcas el rol de administrador. Antes de dar algo por terminado, ejecuta ruff y pytest (y las pruebas del
> frontend si tocas `frontend/`). Antes de hacer cambios grandes, dime qué vas a tocar.
