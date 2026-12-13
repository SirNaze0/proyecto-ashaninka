# Changelog

## Cierre del artefacto v1.0 (2026-12-13, rama `feat/cierre-v1`)

### Añadido
- **E2E de C4 sin conexión** (`frontend/e2e/avatar-offline.spec.ts`). El protocolo y sus revisiones están en
  `docs/metrics.md`, «Cierre del artefacto v1.0»; no cambia el código de la PWA.
  - **Con la caché HTTP del navegador (uso real en Chromium):** pasa. Tras abrir C4 una vez con red, three,
    three-vrm, el visor y el VRM quedan en `na-runtime-v1`; sin red, el avatar queda en `avatar` y el
    audio se reproduce completo. Incluye un control que comprueba que la emulación sin red corta también
    las peticiones del SW.
  - **Control negativo:** la prueba también pasa si se borra `na-runtime-v1`, así que no atribuye el
    resultado al SW.
  - **Versión estricta, sin caché HTTP:** fallaba por un defecto del SW (limitación 84). Pasa desde su
    corrección (ver «Corregido»).
- **M2: bytes reales por minuto frente a video.** Lo forman `eval/fase6/bytes.py`,
  `frontend/scripts/bytes_m2.mjs` y `backend/tests/unit/test_bytes_m2.py`, con el resultado en
  `eval/results/bytes.json`. El protocolo y el resultado están en `docs/metrics.md`.
  - **Capas:** archivos con gzip 6; red en Chromium con CDP, contra la app local; video del mismo avatar con
    libx264 CRF 23, de un hilo y con el SHA-256 verificado.
  - **KB/min:** C1 3,30; C2 196,55; C3/C4 236,26. El avatar cuesta 2,76 MB una sola vez.
  - **Ahorro de C4 frente al video:** 96,9 % con la referencia nominal de 480p, pero solo **59,7 %** con
    480p codificado y 53,4 % con 360p. El avatar se amortiza tras 7,9 min frente a 480p codificado.
  - **Validación:** la capa 2 se aparta más de un 10 % en C1 y en C3/C4. La diferencia son las cabeceras
    HTTP (633–787 B por respuesta, de ellos 271 B de CSP), que la capa 1 no cuenta.

### Corregido
- **El shell de la PWA no arrancaba sin red desde la caché del SW** (limitación 84, detectada y corregida
  el 2026-12-13, con aprobación del responsable del proyecto).
  - **Causa:** `strategyFor()` manda `/assets/*` a `runtime-cache-first`, que no consultaba el precaché
    (`na-shell-*`). Sin red, la app arrancaba solo gracias a la caché HTTP del navegador.
  - **Cambio:** `runtimeCacheFirst()` pasa a `src/sw-logic.ts`, con la Cache Storage y `fetch` inyectados.
    Consulta primero el precaché del shell, después `na-runtime-v1` y luego la red. Las demás estrategias
    no cambian.
  - **Pruebas:**
    - 4 vitest en `tests/app-logic.test.ts`; la del precaché falló antes del cambio.
    - Se quita el `fixme` de la versión estricta de `avatar-offline.spec.ts` (C4).
    - `e2e/offline-sw-estricto.spec.ts` (nueva): C1–C3 sin red y sin la caché HTTP.
  - **Controles negativos:**
    - Sin la corrección, las 4 pruebas estrictas fallan.
    - Con la corrección, C4 falla si se borran `na-shell-*` y `na-runtime-v1`, o solo los `/assets/*` del
      precaché.
  - **Documentación:** `docs/metrics.md`, «C4 sin conexión tras la primera carga».

### Verificación
- **`scripts/verify.sh` completo** sobre `ab56e`: código 0 en 7 min 29 s (2026-12-13).
  `eval/results/fase_6.json` queda con 14 criterios cumplidos, 5 pendientes y 0 en fallo.
  - **pytest:** 400/403 (+10 de M2). Las 3 omitidas son las mismas: servicio BiTAM no levantado, sin
    binario de Caddy y la prueba que solo corre sin eSpeak-NG.
  - **vitest:** 99/99 (+4 del SW).
  - **E2E:** 40/40, 0 omitidas (+5 sin conexión: 2 de C4 y 3 de C1–C3).
  - **Documentación:** `test_docs_fase6.py` 14/14.
  - **Sin cambios:** carga inicial 0,030 MB gzip, regresión de la Fase 5 (13 cumplidos) y hashes de los
    modelos (12/12). `docker build` sigue pendiente porque el demonio estaba apagado.
  - **Actualizados:** las dos copias de `resumen_fase6.md` y la tabla B.6 de la guía del artículo.
    `docs/architecture.md` no cambia al regenerarlo.

### Documentación
- `resumen_fase3.md` (las dos copias): nota de procedencia de `fase_3.json`.
- **`docs/articulo_correcciones_y_resultados.md`**, una guía para corregir el artículo sin tocar el
  `.docx`:
  - **Bloque A:** textos de reemplazo para las 19 discrepancias de la auditoría, más la fila
    «7. Servicio web» de la tabla de limitaciones. La A17 (preentrenamiento de MMS) queda marcada para
    verificar en Pratap et al. (2024).
  - **Bloque B:** tablas de resultados de `fase_1`–`fase_6`, `bytes.json`, el traductor y TV Perú, con el
    archivo y la clave de cada cifra y su estado (medido en desarrollo, simulado o pendiente en campo).
  - **Bloque C:** lista de correcciones editoriales.

## Estabilización de la rama `mejora` (2026-12-12)

### Corregido
- **Piloto del experimento (alerta A1):** `app/experiment/pool.py` admitía en el modo piloto cualquier
  noticia con audio; como la opción B deja sin bloquear los segmentos de TV Perú, esas noticias se
  elegían antes que las pseudo-noticias del corpus. Ahora `excluidas()` saca del modo real y del piloto
  la traducción automática sin revisar y toda noticia con algún segmento procesado con
  `es_to_cni_provisional.yaml` (rastreado por `Segment.resources_hash` → `ResourceVersion`), registra
  cada exclusión con su motivo y la cuenta en el error 409. Pruebas: `test_experiment_pool.py`.
  Limitaciones 46 y 83.
- **i18n:** `cni.json` no tenía la clave `studio.onAir` (añadida en `es.json` con el estudio C4). Se añade
  en `null` (sin texto en asháninka; se muestra el castellano).
- **Sondeo de FPS del avatar en C4:** con GPU, la 1.ª carga de C4 en un navegador recién abierto
  degradaba a imagen fija (`fps-bajos`). El sondeo de 2 s empezaba justo después de `viewer.start()` y
  medía la compilación de shaders y la subida de texturas: 13,4 · 6 · 11,9 · 1,5 FPS en 4 navegadores
  nuevos, frente a 52–55 FPS en la 2.ª carga.
  - **Cambio:** `createAvatar` llama a `AvatarViewer.warmUp()` antes del bucle y del sondeo. El nuevo
    `src/avatar/warmup.ts` compila con `renderer.compileAsync` (o `compile` si no existe) y dibuja 3
    cuadros fijos de calentamiento. Si ahí algo falla, el avatar degrada con `error-carga`.
  - **Lo que no cambia:** `FPS_MIN` (20), la ventana de 2 s y el modo determinista (captura de la Fase 3).
  - **Protocolo:** la revisión se fechó en `docs/metrics.md` antes de volver a medir.
  - **Pruebas:** `avatar-sondeo.test.ts` y `avatar-warmup.test.ts`. En 4 navegadores nuevos, la 1.ª carga
    da 60 FPS en el sondeo. Pasa la E2E `[gpu] avatar.spec.ts`, y los controles negativos siguen
    degradando: sin WebGL y SwiftShader con CPU 20×.
  - **Coste:** el arranque en frío no desaparece, sale del sondeo. En la 1.ª carga el avatar tarda unos
    2 s más en aparecer.
- **Rótulo del arranque completo en `docs/architecture.md`:** el generador (`eval/fase6/architecture.py`)
  le ponía la meta «p95 < 2 s», pero `docs/metrics.md`, fijado antes de medir, lo define como
  informativa. Ahora figura `informativa (docs/metrics.md)`. No cambia ninguna cifra ni la meta del TTFA
  por lotes (p95 < 2 s). Prueba: `test_architecture_md_respeta_las_metas_fijadas_en_metrics_md`.

### Añadido
- `frontend/tests/i18n-paridad.test.ts`: `cni.json` debe tener exactamente las claves de `es.json`
  (comparación recursiva) y todos sus valores en `null` salvo los que figuren, con su fuente, en
  `TRADUCCIONES_VALIDADAS` (hoy vacía a propósito).

### Evidencia
- **Fase 4 re-medida sobre la interfaz actual** (`eval/results/fase_4.json`; mismo protocolo, material
  y equipo que en octubre). Se cumplen los 11 criterios medibles y pasan 35/35 E2E.
- **Lo que empeora**, guardado sin alterar (detalle y causas probables en `resumen_fase4.md` §3.6):
  - arranque completo, que es informativo;
  - huecos entre segmentos con CPU 4×;
  - coste por cuadro del avatar; sin GPU ahora degrada a imagen fija.
- **Fase 4 tras corregir el sondeo (commit `c6014`).** Es la versión vigente de `fase_4.json`.
  - **Qué se repitió:** las secciones del banco que abren C4 (`carga`, `ttfa`, `reproduccion`, `fps` y
    `degradacion`) y las 35 E2E. Se conservaron `offline` y `eventos`.
  - **Resultado:** se cumplen los 11 criterios y pasan 35/35 E2E.
    - El sondeo con GPU da 60 FPS, también con CPU 4×.
    - Sin GPU degrada con 12,9 FPS.
    - Los 3 casos de degradación siguen siendo correctos.
  - **Lectura corregida:** el «+27 % por cuadro» era un artefacto de los cuadros en frío (p95 de 2,2 a
    2,3 ms; ahora 1,3 ms). Con CPU 4×, el p95 del dibujo sube a 7,8 ms.
  - **Variación entre tandas:** el TTFA y el arranque (C3, sin avatar) varían sin cambio de código (p95
    móvil de 73,5 y 1 454 ms).
- **Sincronía de la Fase 3:** sin cambios, verificada byte a byte con 2 clips.
- **Verificación completa (`scripts/verify.sh`, código 0, 2026-12-13, commit `8639c`).**
  `eval/results/fase_6.json`: 14 criterios cumplidos, 5 pendientes y 0 en fallo.
  - pytest 390/393 (3 omitidas: servicio BiTAM no levantado, sin binario de Caddy y la prueba que
    solo corre sin eSpeak-NG), vitest 95/95, E2E 35/35 y `test_docs_fase6.py` 14/14.
  - Carga inicial 0,030 MB gzip. Regresión de la Fase 5: 13 cumplidos, 0 en fallo (`fase_5.json`
    regenerado).
  - La prueba del `.dockerignore` que fallaba el 2026-11-02 vuelve a pasar.
  - `docker build` sigue pendiente: el demonio estaba apagado y la imagen no se construyó.

### Documentación
- `PLAN_DESARROLLO.md` v1.3, anexo §11:
  - BiTAM, TV Perú, QuitarAdmin y la opción B como desvío aislado del experimento;
  - estado de la Fase 1;
  - P4 = 4 noticias y dispositivo Android de gama media;
  - evidencia y pendientes.
- `ROADMAP/ROADMAP.md`: M3 pasa a gama media.
- Resúmenes de fase: P4 = 4. Las copias de la raíz y de `noticias-ashaninka/` son idénticas, con tablas Markdown corregidas.
- `resumen_fase6.md` (las dos copias): nota posterior fechada (2026-12-13) con el resultado de la
  verificación completa; las cifras de octubre no se reescriben.

## Voz para el castellano de las noticias automáticas — opción B (2026-11-15)

### Añadido
- `es_to_cni_provisional.yaml`: 18 reglas SUPUESTO-LING que aproximan el castellano a letras de la
  ortografía canónica (l→r, d→t, f→p, g/q/c→k, c ante e/i→s, z→s, u→o, ll→y, h muda, sin tildes…).
- `NA_P2D_PROVISIONAL` (false por defecto): `process_news` usa esa tabla solo para noticias
  `traduccion_automatica` sin revisar (TV Perú). El corpus, lo revisado y el experimento no cambian; la
  tabla P2d oficial sigue vacía. Limitación 83.

## TV Perú: leer solo la sección Nacionales (2026-11-15)

### Añadido
- `NA_FEED_SECCION_URL`: si tiene valor, el ciclo lee solo esa sección de TV Perú (p. ej.
  `/noticias/seccion/nacionales`) en lugar del RSS y descarta los enlaces de otras categorías.
  `GET /api/feed/status` informa `fuente: seccion` y la URL de la sección.

## PWA sin Traductor ni Sala de redacción (2026-11-15)

### Quitado
- **Pantalla de traducción** (`#/`, `TranslatePanel.tsx`, `translator.ts`) y **Sala de redacción**
  (`#/redaccion`, `Newsroom.tsx`, `newsroom.ts`), con sus pruebas (`tests/translator`, `newsroom`,
  `newsroom-translate`; `e2e/translate`, `newsroom-translate` y tres pruebas de `noticiero.spec.ts`),
  sus estilos y 78 claves de `es.json`/`cni.json`. Por decisión del responsable del proyecto.

### Cambiado
- `#/` muestra la lista de noticias. `#/redaccion` y las rutas desconocidas llevan a la lista.
- La navegación queda en Noticias · Estudio TV · Ajustes.
- Las E2E de CSP y accesibilidad comprueban el avatar en una noticia C4 (antes, en la pantalla de traducción).

### Sin cambios
- Backend: `app/translation/`, `POST /api/news/translate`, `GET /api/news/translate/status`, el ciclo de
  TV Perú y `traductor/`. Las noticias se cargan a mano por la CLI o la API.

## Respaldo por la portada de TV Perú (2026-11-15)

### Añadido
- Si el RSS de TV Perú llega vacío, el ciclo lee la portada y la página de cada noticia nueva
  (`NA_FEED_PORTADA`, `NA_FEED_PAUSA_S`). Ver `docs/tvperu.md` y la limitación 82.

## Avatar provisional automático (2026-11-03)

### Añadido
- `./init.sh` descarga `VRM1_Constraint_Twist_Sample` (pixiv, licencia VRM 1.0) desde el commit `5a3242b` de
  three-vrm, verifica su SHA-256 y lo reduce con `scripts/optimize_vrm.py` (10,8 MB → 2,5 MB) a
  `frontend/public/models/presentadora_provisional.vrm`. `--check` informa si falta.
- `pillow` en el grupo `dev` (lo necesita `optimize_vrm.py` sin `--with-audio-eval`).

### Corregido
- `test_dockerignore_deja_pasar_lo_que_el_runtime_necesita_y_excluye_lo_sensible`, que fallaba en cada clon
  porque el VRM no existía.

## NoticiasTVPeru — Tablón automático con noticias de TV Perú (2026-11-02)

Plan, prompts y resúmenes en `../NoticiasTVPeru/`.

### Añadido
- **Backend (`backend/app/feed/`):** lector del RSS de TV Perú (solo biblioteca estándar), ciclo que traduce un resumen (≤ 12 oraciones) con BiTAM, procesa, sintetiza y publica como `traduccion_automatica` no revisada; tablas `FeedItem` (guid único) y `FeedConfig`; planificador de fondo (`NA_FEED_ENABLED`); API `/api/feed/status|config|run`; CLI `app.cli feed run|status`.
- **Catálogo:** `?orden=recientes`, `traduccion_automatica`, `fuente_url` y `fuente_nombre`.
- **PWA:** barra «Noticias de TV Perú» en el tablón (intervalo, «Refrescar ahora», estado), etiqueta «Traducción automática sin revisar» y enlace a la fuente.
- `docs/tvperu.md`, limitaciones 78 a 81, medición definida en `docs/metrics.md` y `eval/tvperu/run.py` → `eval/results/tvperu.json`.

### Fase 5 (mejora de velocidad)
- `EnTrozos` y `NA_FEED_TRANSLATOR_LOTE` (4 por defecto): el ciclo envía las oraciones a BiTAM en trozos de 4. Medido: −49,5 % de tiempo de traducción en 3 noticias reales (978 s → 494 s) y chrF++ 26,32 frente a 26,39 en el dev (umbral 0,5). `traductor/fidelidad.py --lote`.

### Cambiado
- El tablón ordena de lo más reciente a lo más antiguo; «Guardar para uso sin conexión» también guarda esa lista y el Service Worker recurre a la misma ruta sin parámetros.

## QuitarAdmin — Sin rol administrativo (2026-11-02)

Decisión del responsable del proyecto: quitar la distinción Ciudadano/Administrador. Plan, prompts y
resúmenes en `../QuitarAdmin/`.

### Quitado
- **Backend:** `require_admin`, `check_admin` y el resto del token de `backend/app/security.py`; las rutas `/api/news*` (incluido `DELETE`), `/api/events/summary`, `/api/experiment/export` y `engine` en `/api/synthesize` son públicas. `NA_ADMIN_TOKEN` y `NA_EXPORT_TOKEN` desaparecen de los `.env*.example` (si siguen en un `.env`, se ignoran).
- **PWA:** `frontend/src/app/role.ts`, el selector de rol y el formulario del token; la Sala de redacción se ve siempre y no envía cabeceras. Claves i18n `role.*`, `masthead.access.admin`, `newsroom.guard` y `newsroom.error.forbidden`.

### Cambiado
- Pruebas (pytest, vitest y Playwright): las del 403 ahora comprueban el acceso abierto; `test_docs_fase6.py` exige que ninguna ruta responda 403 sin token.
- Las dos pruebas axe emulan `prefers-reduced-motion` (evita una carrera previa: la opacidad de `.btn` se medía a mitad de su transición).
- `eval/fase6` (criterio de seguridad y diagrama), `docs/architecture.md` regenerado, `docs/deployment.md`, `pwa.md`, `translation.md`, `metrics.md`, `limitations.md` (55 y 67 actualizadas; **77 nueva: la API no tiene autenticación**) y README.

## Fase 6 — Despliegue, seguridad y kit de escucha (2026-10-13)

### Añadido
- **Seguridad (`backend/app/security.py`):** token administrativo `NA_ADMIN_TOKEN` (alias `NA_EXPORT_TOKEN`) en la cabecera `x-admin-token`, **cerrado por defecto**; protege `/api/events/summary`, `/api/news*`, la exportación y la elección del motor en `/api/synthesize`. Cabeceras de seguridad y CSP en toda respuesta, HSTS por HTTPS, límite de tasa por IP y `NA_ENV=production` (sin `/docs`). `/api/health/ready`.
- **Contenedores (6.1, 6.2):** `Dockerfile` multi-etapa (Node → PWA; Python 3.11 + uv + eSpeak-NG + ffmpeg, usuario sin privilegios), `docker-compose.yml` (solo Caddy publica puertos, volúmenes con nombre, servicio `setup` para el modelo), `Caddyfile` (HTTPS automático, zstd/gzip solo para texto, audio con `Range` e inmutable), `.dockerignore` y `.env.production.example`.
- **Reproducibilidad (6.4):** `models.lock.json` con los SHA-256 de los pesos (contrastados con Hugging Face) y `scripts/verify_models.py` (`init.sh` los verifica), `app.cli db-backup`, `scripts/backup.sh` y `scripts/verify.sh` (toda la batería en un comando).
- **Kit de escucha (5.7, `eval/listening/inteligibilidad_mos/`):** construcción con MMS y eSpeak (mismo volumen, clave fuera del zip, repetidos), hoja HTML sin conexión y puntuación (acierto y CER por palabra clave, MOS, bootstrap por oyente, alfa de Krippendorff verificado con el ejemplo publicado, fiabilidad, desglose por variante), con un simulador de oyentes para probarlo.
- **Documentación (6.5):** `docs/deployment.md`, `docs/architecture.md` (generado con las latencias medidas), README con el mapa de las Fases 1 a 6, `LICENSES.md` corregido y limitaciones 59 a 69.
- `eval/fase6/run.py` → `eval/results/fase_6.json` (Docker con exactitud: lo no construido queda «pendiente»).

### Cambiado
- Los endpoints administrativos exigen token (pruebas, specs de Playwright, `scripts/e2e_server.py` y el banco de la Fase 4 se adaptaron).
- `_PwaFiles` normaliza la ruta: la cabecera inmutable de `assets/` no se aplicaba en Windows.
- `connect-src` de la CSP admite `blob:` (texturas del avatar, descubierto con Chromium real).

### Pendiente (requiere personas o infraestructura)
- `docker build`/`up` y HTTPS reales, banco de pruebas en el servidor (6.3), README probado por una persona ajena (6.4) y sesiones de escucha con hablantes.

## Fase 5 — Instrumentación del experimento (2026-10-12)

### Añadido
- **5.2 Asignación:** cuadrado de Williams 4×4 con rotación de noticias, determinista a partir del código anónimo (`backend/app/experiment/latin.py`); las 4 noticias del experimento se fijan en `ExperimentMaterial` (`pool.py`), con preferencia por las que no tienen segmentos bloqueados.
- **5.1/5.3/5.4 Flujo y registro:** consentimiento, 4 bloques en el orden asignado, cuestionario tras cada noticia y final (`frontend/src/app/experiment.ts`, `components/ExperimentFlow.tsx`); guardia de rutas que impide cambiar la condición; IndexedDB v2 y cola de respuestas idempotente. API `/api/experiment` (config, sesiones, respuestas, cierre, exportación) y siete tipos de evento nuevos en `/api/events`.
- **5.5 Privacidad:** código anónimo, edad por rangos, comentario filtrado y verificación automática de la exportación (`privacy.py`) con control negativo.
- **5.6 Exportación:** CSV, JSON y Parquet (`app.cli experiment export`), `manifest.json` con hashes y `data/DATA_DICTIONARY.md` generado desde `export.COLUMNAS`.
- **5.7 Análisis (paquete reproducible, `eval/fase5/`):** simulación sintética por la API real, modelo mixto, Friedman, Wilcoxon, bootstrap, sensibilidad, potencia y cobertura por réplicas; consolidado en `eval/results/fase_5.json`.
- Pruebas: 43 de Python del experimento y 9 de la evaluación, 24 de vitest y 3 E2E en Chromium real.

### Cambiado
- `/api/events`: nuevos tipos (`consent`, `block-start`, `block-end`, `read-done`, `questionnaire-submit`, `session-finish`, `abandon`) y claves de payload (`posicion`, `participant`, `blocks`).
- IndexedDB `na-events` pasa a la versión 2 (migración que conserva los eventos pendientes). `Presentation` admite `experiment` y `onDone` sin cambiar su uso anterior.
- Grupo `eval`: `pandas`, `statsmodels` y `pyarrow`.

### Pendiente (requiere personas)
- Texto del consentimiento y su audio (comité de ética), ítems de comprensión (hablante), noticias revisadas (P4), piloto con 2–3 personas (5.8) y pruebas de escucha (5.7).

## Fase 4 — Interfaz web (PWA) y condiciones C1–C4 (2026-10-12)

### Añadido
- **4.1:** PWA en `frontend/src/app/` (Preact + TypeScript): rutas por hash, lista de noticias, ajustes, i18n `es.json`/`cni.json` (asháninka **pendiente de traducción**, con respaldo al castellano), Web App Manifest e íconos.
- **4.2:** reproductor por segmentos (`player.ts`, `queue.ts`): dos `<audio>` alternos con precarga, Opus con respaldo MP3, velocidad 0,75–1,25×, repetir párrafo, pausa, teclado, segmentos bloqueados saltados sin cortar y respaldo bajo demanda por NDJSON.
- **4.3:** resaltado sincronizado del fragmento **original** con `spans` de `seg_NNN.json` y `AudioClock` (`highlight.ts`); tamaños de texto 100–200 %.
- **4.4:** Service Worker propio (`sw.ts`, `sw-logic.ts`): *shell* precargado sin el avatar, audio y tiempos en caché con respuestas `206` a `Range`, catálogo red primero, «guardar para escuchar sin conexión» y cola de eventos en IndexedDB.
- **4.5:** avisos de voz y avatar sintéticos, licencia (CC-BY-NC), variante dialectal y marca de pseudo-noticia.
- **4.6:** componente único con las condiciones **C1 solo texto, C2 solo voz, C3 voz + texto, C4 voz + texto + avatar** (carga diferida de three y del VRM; degradación `sin-webgl` / `fps-bajos` / `avatar-ok` registrada).
- **4.7:** banco de pruebas del cliente en Chromium real (`frontend/scripts/fase4_bench.mjs`, `eval/fase4/`) y `eval/results/fase_4.json`.
- **API:** `GET /api/catalog`, `/api/catalog/{id}`, `/api/catalog/{id}/meta` (nunca devuelven el castellano), `POST /api/events` (por lotes, idempotente, con lista cerrada de claves) y `GET /api/events/summary`; tabla `ClientEvent`. `app.main` sirve `frontend/dist` y comprime con gzip solo los archivos de texto.
- Pruebas: 24 de vitest nuevas (41 en total), 18 E2E de Playwright en Chromium real (incluye axe-core) y 8 de Python para la API y 9 para la evaluación.
- `docs/pwa.md`, `docs/metrics.md` (Fase 4, escrita antes de medir) y `docs/limitations.md` (36–45).

### Corregido
- `eval/results/fase_2.json`/resúmenes: la línea base eSpeak-NG (RTF 0,0105; CER 0,2291) quedó **cerrada**; tareas 2.3, 2.8 y 2.10 al 100 %. La reejecución en el equipo Intel de 12 núcleos cambió el RTF de `mms_vits` a 0,2546.
- `AvatarPanel`: `role="img"` (axe-core: `aria-prohibited-attr`).

## Fase 3 — Alineación, visemas y avatar (2026-10-12)

### Añadido
- **3.1:** comparativa de TalkingHead y three + three-vrm (`docs/avatar_decision.md`, `frontend/bench/`). **Se adopta three-vrm.**
- **3.2:** alineación por palabra y fonema (`pipeline/viseme/align.py`) y su validación contra el alineador forzado CTC de `mms-1b-all` (`eval/fase3/alignment.py`, `ctc.py`). Kit de anotación de Praat (`eval/fase3/praat.py`), pendiente de una persona.
- **3.3:** `pipeline/viseme/resources/map.yaml`, mapa grafema → visema `SUPUESTO-LING` versionado por hash (entra en `all_resource_paths()` y en `docs/normalization_rules.md`).
- **3.4:** pista de visemas con coarticulación y suavizado configurable (`pipeline/viseme/track.py`, `NA_VISEME_SMOOTH_MS`, `NA_VISEME_LEAD`). `seg_NNN.json` incluye `alignment` y `visemes`; el manifiesto sube a la **versión 1.1** (compatible con la 1.0).
- **3.5:** visor del avatar en `frontend/` (Vite + Preact + TypeScript): carga diferida de three-vrm, reloj sincronizado al audio, parpadeo, mirada, 4 gestos procedurales, `AvatarPanel` listo para la Fase 4 y `scripts/optimize_vrm.py`.
- **3.6:** degradación (sondeo de FPS de 2 s y detección de WebGL) con registro del evento; probada en Chromium real.
- **3.7:** captura de 40 clips MP4 a partir del split dev (`frontend/scripts/capture.mjs`, `eval/fase3/lipsync.py`).
- **3.8:** desfase directo (con calibración por desplazamientos conocidos), LSE-D y LSE-C con SyncNet y control negativo; peso del paquete (`eval/fase3/bundle.py`). `eval/results/fase_3.json`.
- Pruebas: 17 de visemas y alineación, 14 de utilidades de evaluación, 2 de integración del manifiesto y 17 del cliente (vitest).

### Cambiado
- `docs/metrics.md`: métricas de la Fase 3 definidas antes de medir y, aparte y fechada, la revisión del desfase directo tras la primera medición.
- `README`/`docs`: `docs/avatar.md`, `docs/avatar_decision.md`, `docs/manifest_schema.md` (1.1) y `docs/limitations.md` (26–35).

### Cierre de la Fase 2 (2026-10-12)
- Aprobada. Modo por lotes como modo principal; bajo demanda solo como respaldo. La línea base eSpeak-NG se cerró el 2026-10-12 (ver Fase 4).

## Fase 2 — Síntesis de voz (2026-10-06)

### Añadido
- **2.0:**
  - etiqueta `fase1`;
  - `pre-commit` desde la raíz del repositorio `Proyecto` (con `scripts/venv_exec.sh`);
  - `init.sh` detecta el repositorio con `git rev-parse` y busca eSpeak-NG;
  - opción `--with-tts`.
- **2.1:**
  - interfaz `TTSEngine`;
  - `FakeEngine`;
  - registro de motores con un solo parámetro (`NA_TTS_ENGINE`) y `EnginePool`.
- **2.2:** `MmsVitsEngine` con un *forward hook* sobre `duration_predictor`. Las duraciones se verifican en cada síntesis (`sum(frames) × hop == len(audio)`), y se mantiene la regresión R13 del tokenizador.
- **2.2b, hallazgo:** `VitsTokenizer` rompe el intercalado de blancos porque el blanco de MMS es la letra `a`. Experimento T1/T2 con regla fijada antes de ejecutar: **se adopta el intercalado manual (T2)** (CER −0,0034, p = 0,046).
- **2.3:** `ESpeakEngine` (línea base en modo `texto-es`; el modo por fonemas queda deshabilitado sin P1).
- **2.4 y 2.5:**
  - metadatos completos por audio (licencia, variante, aviso de voz sintética);
  - Opus (25,8 kbps reales) y MP3 con `soundfile`;
  - caché por contenido;
  - manifiesto por noticia con JSON Schema;
  - tiempos por fragmento original.
- **2.6:** modo por lotes idempotente (`python -m app.batch`) y tablas `AudioAsset` y `SynthesisRun`.
- **2.7:**
  - streaming NDJSON (`/api/synthesize/{id}`);
  - `/static` con soporte de `Range`;
  - límites 413 y 503;
  - precarga opcional (`NA_TTS_PRELOAD`).
- **2.8 a 2.10:**
  - banco de pruebas de rendimiento;
  - dimensionamiento;
  - CER sobre el split test;
  - figuras;
  - `docs/metrics.md`, `docs/sizing.md`, `docs/manifest_schema.md`, `docs/intelligibility.md` y `docs/tokenization.md`.

### Corregido
- Bloqueo de SQLite con varios streams simultáneos: commit por segmento, modo WAL y `busy_timeout`.
- `torch` y `transformers` pasan a ser dependencias principales: `init.sh` sin opciones ya no los desinstala.

### Resultados
- RTF de `mms_vits`: 0,19 ± 0,007.
- TTFA p95 del cliente con 1 usuario: 2357 ms (**no cumple** la meta de 2 s); con la configuración de latencia, 1875 ms.
- Por lotes: < 70 ms p95.
- CER en test: 0,0516.
- Ver `resumen_fase2.md`.

## Fase 1 — Actualización posterior a la aprobación (2026-10-05)

### Añadido
- Hipótesis H2 (`ñ→y`) y H3 (`ñ→n`) del adaptador MMS, con una regla de decisión fijada antes de ejecutar.
- El experimento 1.9 agrega la consistencia en palabras con `ñ` (en el espacio MMS de cada hipótesis) y comparaciones pareadas frente a la hipótesis activa.

### Escucha de la ñ
- `eval/listening/enye_ab/`: kit de escucha A/B a ciegas (20 palabras con ñ, 60 pares H1/H2/H3, 4 controles), página HTML sin conexión, instrucciones para la persona oyente y script de puntuación con prueba binomial exacta.

### Resultado
- Ninguna supera a H1 de forma significativa (H2: −0,0008, IC [−0,0034; 0,0025]; H3: −0,0016, IC [−0,0046; 0,0013]). **Se mantiene H1.**
- La `ñ` queda pendiente de una escucha dirigida con un hablante.

## Fase 1 — Pipeline de texto (2026-10-05)

### Añadido
- **Esqueleto e `init.sh` (1.1, 1.1b):**
  - Instalación idempotente sin `sudo`.
  - Versiones fijadas y verificación SHA-256 del corpus y del vocabulario de MMS.
  - Opciones `--with-data`, `--with-audio-eval`, `--with-asr-eval`, `--with-monolingual`, `--check` y `--reset-db`.
  - `shellcheck` en `pre-commit`.
- **Corpus AmericasNLP (1.0):**
  - Carga con verificación de hashes.
  - Informe que reproduce el §3.2 del plan (`docs/corpus_report.md`, sin diferencias).
  - Extractores deterministas de candidatos (numerales, siglas, préstamos, nombres propios, variantes ortográficas y grafemas), solo sobre train y dev.
- **Modelo de datos (1.2):**
  - `News`, `Provenance` (obligatoria), `Segment` (texto canónico y TTS, dos mapas de alineación, fonemas, marcas, `unresolved`, hash de recursos, adaptador) y `ResourceVersion`.
- **Ingesta (1.3):**
  - API REST (CRUD, import, process, segments, editorial-report) que nunca expone el texto en castellano.
  - CLI.
  - Conversor de noticias de prueba (txt, docx, json, csv).
  - Pseudo-noticias del corpus para pruebas.
- **Segmentación (1.4):** párrafos y oraciones con offsets conservados, abreviaturas y enumeraciones.
- **Normalizador (1.5, 1.5b, 1.5c):**
  - Sub-etapas 2-0, 2a, 2b, 2c y 2d.
  - Detector editorial que marca sin modificar.
  - Mapa de alineación original↔canónico verificado por pruebas.
  - `docs/normalization_rules.md` generado.
- **G2P por reglas (1.6):**
  - Segmentación grafémica con `char_spans`.
  - Inventario candidato generado desde el corpus.
  - Justificación en `docs/g2p.md`.
- **Adaptador MMS y experimento (1.9):**
  - `OrthographyAdapter`, hipótesis H0 y H1 en YAML, validación estricta 2f (`OutOfVocabularyError`).
  - Regresión con `VitsTokenizer`.
  - Experimento TTS→ASR con CER, IC por bootstrap y comparación pareada (`docs/mms_orthography.md`).
- **Escucha (1.8) y P5:** hoja de validación auditiva con audio y lista de muestreo de 200 palabras.
- **Métricas:** `eval/results/fase_1.json`, generado por `eval/fase1/run.py`.
