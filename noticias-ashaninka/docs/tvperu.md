# Noticias automáticas de TV Perú (NoticiasTVPeru)

El tablón (`#/noticias`) se puede llenar solo con las últimas noticias de **TV Perú**. Cada X minutos, o al
pulsar «Refrescar ahora», el servidor:

1. descarga el RSS de TV Perú (si viene vacío, lee las noticias de la portada) o, si se configuró una
   sección (`NA_FEED_SECCION_URL`, p. ej. **Nacionales**), solo las noticias de esa sección;
2. traduce un resumen al asháninka con **BiTAM**;
3. lo pasa por el pipeline y sintetiza la voz;
4. lo publica marcado como **«Traducción automática sin revisar»**, con un enlace a la noticia original.

Plan, prompts y resúmenes por fase: `../../NoticiasTVPeru/`.

## Flujo

```
https://www.tvperu.gob.pe/rss.xml ──(1 petición por ciclo, UA propio)──▶ app/feed/tvperu.py
   parsear_rss: <p> sin «Lee también», tuits, vídeos ni «TAMBIÉN TE PUEDE INTERESAR»
   └─ RSS sin ningún <item> (2026-11-15) y NA_FEED_PORTADA=true:
      portada https://www.tvperu.gob.pe/ ─▶ enlaces_de_portada (/noticias/{categoria}/{slug})
      ─▶ página de cada noticia NUEVA, hasta «noticias por ciclo», con NA_FEED_PAUSA_S entre peticiones
      ─▶ parsear_noticia: og:title, fecha de la cabecera (hora de Lima) y <p> de div.edit-text-news
   recortar: ≤ 12 oraciones y ≤ 2.500 caracteres (oraciones completas)
        │
        ▼  FeedItem (guid único: nunca se duplica; texto es guardado para reintentar)
app/feed/servicio.py::ejecutar_ciclo   (un ciclo a la vez; hasta 3 noticias, las más recientes)
   traducir_noticia (BiTAM, servicio aparte) ─▶ NewsIn (traduccion_automatica, revisado_por_hablante=false,
                                                fuente_original = URL de TV Perú)
   import_payloads ─▶ process_news (normalización, adaptador MMS, G2P) ─▶ run_batch (voz por lotes)
        │
        ▼
/api/catalog?orden=recientes ──▶ tablón de la PWA (etiqueta + «Fuente: TV Perú»; enlace en la noticia)
```

Quién lo dispara:

- **El planificador** (`app/feed/planificador.py`): un hilo de fondo del backend que cada 30 s revisa si venció
  el intervalo guardado en la base (`FeedConfig`). Solo existe con `NA_FEED_ENABLED=true`.
- **«Refrescar ahora»** en el tablón (`POST /api/feed/run`).
- **La CLI**: `uv run python -m app.cli feed run`. Sirve también desde cron, aunque `NA_FEED_ENABLED` esté
  apagado.

## Configuración

| Variable | Defecto | Uso |
|---|---|---|
| `NA_FEED_ENABLED` | `false` (`true` en `.env.local.example`) | Arranca el planificador y habilita `POST /api/feed/run` (si no, responde 503) |
| `NA_FEED_URL` | `https://www.tvperu.gob.pe/rss.xml` | Feed RSS 2.0 |
| `NA_FEED_USER_AGENT` | vacío = `NoticiasAshaninka/1.0` (compatible) | Por si la fuente rechaza el UA por defecto |
| `NA_FEED_TIMEOUT` | `30` | Segundos de espera de la descarga |
| `NA_FEED_INTERVALO_MIN` | `0` | Intervalo inicial si la base aún no tiene uno |
| `NA_FEED_TRANSLATOR_LOTE` | `4` | Textos por petición a BiTAM dentro del ciclo (0 = la noticia entera en una petición, como hasta la Fase 4). Ver «Traducción en trozos» |
| `NA_FEED_TRANSLATOR_TIMEOUT` | `900` | Espera del traductor dentro del ciclo (s). Es mayor que `NA_TRANSLATOR_TIMEOUT` (120 s, Redacción) porque el lote de una noticia superó los 120 s en la GTX 1060 (primer intento de medición) |
| `NA_FEED_PORTADA` | `true` | Si el RSS llega vacío, leer las noticias de la portada (ver «Respaldo por la portada»). `false` = solo RSS |
| `NA_FEED_PAUSA_S` | `10` | Pausa entre las peticiones del respaldo por la portada o de la sección |
| `NA_FEED_SECCION_URL` | vacío | Leer **solo** esta sección en lugar del RSS (ver «Leer una sección»). Vacío = RSS + portada |
| `NA_TRANSLATOR_URL` | vacío | **Obligatoria para publicar**: sin BiTAM, las noticias quedan en cola (`pendiente`) |

El intervalo (apagado, 15 min, 30 min, 1 h, 3 h o 6 h) y las noticias por ciclo (de 1 a 5; 3 por defecto) se
cambian desde la PWA, o con `PUT /api/feed/config`, y se guardan en la base de datos.

## API (pública, como todo desde QuitarAdmin)

| Ruta | Respuesta |
|---|---|
| `GET /api/feed/status` | `habilitado`, `intervalo_min`, `ejecutando`, `ultima_ejecucion`, `proxima_ejecucion`, `ultimo_resultado` (nuevas, publicadas, errores, pendientes, `motivo`, `fuente` = `rss`, `portada` o `seccion`, duración); `fuente_url` es la sección si está configurada y conteo de ítems por estado |
| `PUT /api/feed/config` `{intervalo_min?, max_por_ciclo?}` | El estado actualizado; 422 si el valor no está permitido |
| `POST /api/feed/run` | 202 si arranca el ciclo; 409 si ya hay uno en curso; 503 si la función está apagada |
| `GET /api/catalog?orden=recientes` | El catálogo de siempre, ordenado de lo más reciente a lo más antiguo, con `traduccion_automatica`, `fuente_url` y `fuente_nombre` |

El castellano guardado (`titulo_es`, `cuerpo_es` y el texto de `FeedItem`) **nunca** sale por la API.

## Qué pasa cuando algo falla

| Situación | Comportamiento |
|---|---|
| TV Perú no responde, devuelve un error o cambia el formato | No se registra nada nuevo; en el estado queda «TV Perú: …». Se reintenta en el próximo ciclo |
| BiTAM apagado o sin `NA_TRANSLATOR_URL` | Las noticias quedan `pendiente` y no se publica nada (nunca se muestra castellano como si fuera asháninka). El estado dice «traductor no disponible» |
| Error de traducción o del pipeline | La noticia pasa a `error` y se reintenta; al tercer intento, a `descartada` |
| RSS válido pero vacío | Con `NA_FEED_PORTADA=true` se leen la portada y las noticias nuevas (`fuente: portada`); una página que da error HTTP se salta y se vuelve a intentar en el ciclo siguiente |
| Noticia sin texto (solo vídeo o galería) | `descartada` al registrarla |
| Nombres propios, números o palabras en castellano en la salida | Con `NA_P2D_PROVISIONAL=true` (opción B, 2026-11-15) la voz los lee con la aproximación provisional `es_to_cni_provisional.yaml` (SUPUESTO-LING, limitación 83). Sin ella, esos segmentos quedan como «solo texto», sin audio (P2d), igual que en el resto del sistema |
| Dos peticiones de «Refrescar ahora» a la vez | La segunda responde 409 |

## Despliegue

- El traductor **no forma parte de Docker** (necesita GPU y sus pesos no son redistribuibles). En producción, sin
  `NA_TRANSLATOR_URL` apuntando a un servicio BiTAM accesible, los ciclos descargan las noticias pero no publican
  ninguna.
- Con varios procesos de uvicorn habría un planificador por proceso. El despliegue usa uno solo y, aunque hubiera
  varios, el candado evita los ciclos simultáneos solo dentro de cada proceso; la tabla `FeedItem` (con `guid`
  único) evita duplicados.
- `robots.txt` de TV Perú pedía `Crawl-delay: 10` (2026-11-02): con el RSS, el lector hace una sola petición
  por ciclo, y el intervalo mínimo es de 15 minutos. Con el respaldo por la portada hace 1 + «noticias por
  ciclo» peticiones (4 por defecto), separadas por `NA_FEED_PAUSA_S` (10 s). El `robots.txt` del 2026-11-15 ya
  no trae `Crawl-delay`, pero se mantiene la pausa; permite `/` y `/noticias/`.

## Leer una sección (2026-11-15)

Con `NA_FEED_SECCION_URL=https://www.tvperu.gob.pe/noticias/seccion/nacionales` el ciclo **no lee el RSS**
(que mezcla todas las categorías): lee esa página y la de cada noticia nueva, igual que el respaldo por la
portada, y **descarta los enlaces de otras categorías** (solo `/noticias/nacionales/…`). El 2026-11-15 la
página tenía 24 noticias nacionales, de la más reciente a la más antigua. Se eligió Nacionales por ser lo más
relevante para la comunidad del país (decisión del responsable del proyecto). Las noticias ya publicadas de
otras categorías no se borran.

## Respaldo por la portada (2026-11-15)

Ese día `https://www.tvperu.gob.pe/rss.xml` respondía 200 con un canal **sin ningún `<item>`**, mientras la
portada mostraba unas 18 noticias: «Refrescar ahora» terminaba en 0,3 s sin nada nuevo y sin error. Desde
entonces, si el RSS llega vacío, el ciclo:

1. descarga la portada (la raíz del sitio de `NA_FEED_URL`) y toma los enlaces `/noticias/{categoria}/{slug}`,
   sin páginas de sección (`/noticias/ultimas-noticias`, `/noticias/seccion/…`) ni otros sitios;
2. se queda con los que no están ya en `FeedItem` (por `guid` o por URL) y descarga como mucho «noticias por
   ciclo» de ellos;
3. de cada página toma el título (`og:title`), la URL canónica (`og:url`), la fecha de la cabecera
   («15 de Noviembre del 2026 21:22 horas», hora de Lima → UTC) y los `<p>` de `div.edit-text-news`, con la
   misma limpieza que el RSS («Lee también», tuits, vídeos, «TAMBIÉN TE PUEDE INTERESAR»).

Desde ahí todo sigue igual: recorte, BiTAM, pipeline, voz y «Traducción automática sin revisar». El `guid` es la
URL de la noticia (la página no publica el id de Drupal que usa el RSS); como también se deduplica por URL, una
noticia leída por la portada no se repite si luego vuelve a aparecer en el RSS. Pruebas con páginas ficticias:
`tests/fixtures/tvperu_portada_muestra.html` y `tvperu_noticia_muestra.html` (nunca se contacta a TV Perú).

## Medición

Definida antes de medir en `docs/metrics.md` (sección «Noticias automáticas de TV Perú») y ejecutada con
`uv run python -m eval.tvperu.run` → `eval/results/tvperu.json`. Resultados: ver «Resultados medidos» abajo.

## Limitaciones

Ver los puntos 78 a 83 de `docs/limitations.md`:

- 78: traducción sin revisar;
- 79: dependencia del formato del feed;
- 80: licencia de reutilización no verificada;
- 81: solo se traduce un resumen y se pierden nombres propios;
- 82: el respaldo por la portada depende del HTML de TV Perú;
- 83: la voz lee el castellano con una aproximación provisional (opción B).

## Resultados medidos (2026-11-02, `eval/results/tvperu.json`)

Un ciclo real con BiTAM (GTX 1060, fp16), la voz `mms_vits` en CPU y sin otra carga, con lo definido en `docs/metrics.md`:

| Noticia (categoría) | Enviado a BiTAM | Traducción | s/oración | Síntesis | Segmentos (con audio / bloqueados) | Audio |
|---|---|---|---|---|---|---|
| cultural | 12 oraciones, 2.007 car. | 315 s | 24,3 | 41 s (carga en frío) | 9 (8 / 1) | 150 s |
| política | 12 oraciones, 1.776 car. | 198 s | 15,3 | 17 s | 9 (5 / 4) | 78 s |
| nacionales | 10 oraciones, 1.950 car. | 341 s | 31,0 | 19 s | 8 (4 / 4) | 84 s |

- **Ciclo completo: 933 s (≈ 15,5 min)** para 3 noticias. 15 nuevas en el feed: 3 publicadas y 12 en cola. Sin errores.
- **Audio:** 17 de 26 segmentos con voz (65 %); 9 bloqueados para TTS, que quedan como «solo texto».
- Hay menos segmentos que oraciones enviadas (26 frente a 34) porque BiTAM a veces pierde el punto final y une oraciones (limitación 73).
- **El cuello de botella es la traducción en lote:** de 15 a 31 s/oración, cuando una oración suelta tardó 6,4 s en la misma GPU justo antes de medir. La síntesis es mucho más rápida (17–41 s por noticia).
- **Primer intento** (`tvperu_intento1.json`): 0 publicadas, porque la primera traducción superó los 120 s de espera del cliente. Por eso existe `NA_FEED_TRANSLATOR_TIMEOUT` (900 s). Ver la revisión en `docs/metrics.md`.

**Consecuencia práctica (hasta la Fase 4):** con esta GPU, un ciclo de 3 noticias tardaba unos 15 minutos. La Fase 5 lo reduce (ver abajo).

## Traducción en trozos (Fase 5, `eval/results/tvperu_lotes.json` y `traductor_fidelidad_float16_lote4.json`)

Medición definida antes en `docs/metrics.md`. Tres noticias reales, cada una traducida en trozos de 4 y entera, en orden alternado:

| Noticia | Textos | Trozos de 4 | Entera | Ahorro |
|---|---|---|---|---|
| penal El Milagro → Challapalca | 13 | 157 s | 304 s | 48 % |
| reserva nacional de Tambopata | 13 | 197 s | 483 s | 59 % |
| carretera Federico Basadre | 11 | 140 s | 192 s | 27 % |
| **Total** | 37 | **494 s** | **978 s** | **49,5 %** |

- **Fidelidad** (dev de AmericasNLP, los mismos 200 pares): chrF++ **26,32** en trozos de 4 frente a **26,39** en lotes de 32 (diferencia 0,07 ≤ 0,5, el criterio fijado). 176 de 200 salidas idénticas. En las noticias cambiaron 9 de 37 salidas: el agrupamiento altera algunas traducciones (fp16), sin efecto medible en chrF++.
- **Por eso el valor por defecto es `NA_FEED_TRANSLATOR_LOTE=4`.** Un ciclo de 3 noticias pasa de ≈ 15,5 min a unos **9–10 min** (estimación: 494 s de traducción medida más ≈ 77 s de síntesis de la Fase 3).
- **Atención, solo para oraciones largas:** con las oraciones **cortas** del dev, los trozos de 4 fueron **8 veces más lentos** (1.210 s frente a 146 s en lotes de 32). Por eso el cambio se limita al ciclo de TV Perú, cuyas oraciones son largas. La Redacción y los demás usos no cambian.
- Recomendación: intervalo de **15–30 min** con 3 noticias por ciclo.
