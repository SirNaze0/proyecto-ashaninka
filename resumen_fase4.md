# Resumen de la Fase 4: Interfaz web (PWA) y condiciones experimentales C1–C4

> **Proyecto:** Servicio web de noticias en lengua asháninka con síntesis de voz, texto y avatar
> **Fecha:** 2026-10-12 · **Repositorio:** `Proyecto` (código en `noticias-ashaninka/`) · **Rama:** `feat/fase4-pwa` · **Base:** Fase 3 (`fc8b9`)
> **Estado:** **APROBADA el 2026-10-12.** Cumplen todos los criterios medibles en simulación. Pendientes externos que no bloquean la aprobación: verificación en un **Android de gama media físico** (requiere el dispositivo), **traducción de la interfaz al asháninka** por un hablante y **modelo VRM final** (≤ 2 MB).

Todas las cifras vienen de ejecuciones reales (`eval/results/fase_4.json` y `eval/fase4/out/*.json`). Las tablas de la sección 3, salvo la 3.6, son de la ejecución de aprobación de octubre (commit `c8faa73`). Desde el 2026-12-12, `eval/results/fase_4.json` contiene la **re-medición sobre la interfaz de la rama `mejora`**, actualizada tras corregir el sondeo de FPS del avatar (sección 3.6, con su comparación). Las definiciones de las métricas se escribieron **antes** de medir, en `docs/metrics.md` (sección «Fase 4»). Sus dos revisiones están fechadas antes de las mediciones que afectan: el material de 30 pseudo-noticias de 3 líneas (2026-10-12) y el sondeo de degradación (2026-12-12).

**Cierre previo (eSpeak-NG).** La línea base quedó cerrada el 2026-10-12: RTF de eSpeak 0,0105; CER sobre test 0,2291 [0,2203; 0,2382]; tareas 2.3, 2.8 y 2.10 al 100 %. La reejecución en el equipo Intel de 12 núcleos cambió el RTF de `mms_vits` a 0,2546 (antes 0,19). Con eSpeak instalado hay 139 pruebas de Python pasando y 1 omitida por diseño (la que solo corre sin eSpeak).

---

## 1. Qué hace el sistema hoy

Una PWA en Preact que presenta cada noticia en una de las 4 condiciones del experimento y funciona sin conexión:

| Condición | Qué ve y oye el participante |
|---|---|
| **C1 · solo texto** | El título y el cuerpo. No se descarga audio, manifiesto, three ni el modelo del avatar |
| **C2 · solo voz** | «Noticia N», controles y el aviso de voz sintética. Sin texto en asháninka ni avatar. Los segmentos bloqueados se omiten con un aviso |
| **C3 · voz + texto** | Texto con la palabra o fragmento original resaltado mientras suena (MINSA o 2026 se resaltan enteros). Los segmentos bloqueados (sin P2d) se ven como «solo texto» y la reproducción continúa |
| **C4 · voz + texto + avatar** | C3 + la presentadora (three-vrm, carga diferida) con visemas sincronizados. Si no hay WebGL o los FPS < 20, imagen fija y se registra el evento |

```
catálogo ─► lista ─► #/noticia/{id}?c=C1..C4
manifiesto 1.1 ─► SegmentPlayer (2 <audio>, precarga) ─► Highlighter (AudioClock) ─► texto original
seg_NNN.json ─► VisemeTrack ─► AvatarPanel (import() diferido)
eventos ─► IndexedDB ─► POST /api/events (por lotes, idempotente) · Service Worker: shell + audio en caché (206 a Range)
```

---

## 2. Qué se implementó

| Tarea | Componente | Dónde está |
|---|---|---|
| 4.1 | Rutas por hash, lista, ajustes, i18n (`es.json` completo; `cni.json` con las mismas claves en `null`, **pendiente de traducción**), Web App Manifest e íconos | `frontend/src/app/`, `public/manifest.webmanifest` |
| 4.2 | Reproductor por segmentos: 2 `<audio>`, precarga, Opus con respaldo MP3, 0,75–1,25×, repetir párrafo, pausa, teclado, respaldo NDJSON bajo demanda | `player.ts`, `queue.ts`, `data.ts` |
| 4.3 | Resaltado del fragmento **original** con `spans` y `AudioClock`; 4 tamaños de texto | `highlight.ts`, `Presentation.tsx` |
| 4.4 | Service Worker propio (206 a `Range`), «guardar para escuchar sin conexión», cola de eventos en IndexedDB | `sw.ts`, `sw-logic.ts`, `offline.ts`, `events.ts` |
| 4.5 | Avisos de voz y avatar sintéticos, licencia, variante dialectal, marca de pseudo-noticia | `components/Notices.tsx` |
| 4.6 | Un componente con las 4 condiciones | `components/Presentation.tsx` |
| 4.7 | Banco de pruebas en Chromium real con CDP; consolidación | `frontend/scripts/fase4_bench.mjs`, `eval/fase4/` |
| API | `/api/catalog` (lista, detalle, meta; nunca el castellano), `/api/events` (lote ≤ 500, idempotente, lista cerrada de claves), gzip solo para texto, sirve `frontend/dist` | `backend/app/api/{catalog,events}.py`, `main.py` |
| Pruebas | 41 de vitest (24 nuevas), 18 E2E de Playwright (con axe-core), 17 nuevas de Python (API 8 + evaluación 9) | `frontend/tests`, `frontend/e2e`, `backend/tests` |

---

## 3. Resultados

**Material:** 30 pseudo-noticias de 3 líneas consecutivas del split **dev** (69 segmentos con audio, 21 bloqueados = 23 %, hasta 25,7 s de audio), sintetizadas con `mms_vits` (`eval/fase4/prepare.py`). **Perfil móvil simulado:** CPU 4× más lenta + 4G (9 Mbps, 150 ms). Chromium 156 con una RTX 3060 Ti. **No son noticias reales ni un teléfono real.**

### Carga inicial (MB transferidos hasta el primer audio listo, primera visita, gzip)

| Condición | Máximo | Meta |
|---|---|---|
| C1 | 0,021 | < 3 MB |
| C2 | 0,039 | < 3 MB |
| C3 | 0,099 | < 3 MB |
| C4 (sin el avatar diferido) | 0,048 | < 3 MB |
| C4 total (con three, three-vrm y el VRM) | 2,81 | referencia |

Paquete inicial por `vite build`: 18,7 KB gzip; el avatar diferido, 234 KB gzip; el VRM provisional, 2,53 MB (**supera la meta de 2 MB del modelo final**). El Service Worker precarga 20,4 KB y **no incluye el avatar**.

### TTFA del cliente por lotes (clic → primer audio; 30 noticias × 3 repeticiones)

| Perfil | Caché | p50 | p95 | p99 |
|---|---|---|---|---|
| Sin límite | fría | 13,6 ms | **15,3 ms** | 17,5 ms |
| Sin límite | caliente | 14,0 ms | 17,1 ms | 18,3 ms |
| **Móvil 4× + 4G** | **fría** | 87,5 ms | **113 ms** ✓ (< 2 s) | 148,6 ms |
| Móvil 4× + 4G | caliente | 11,3 ms | 14,2 ms | 24,4 ms |
| C4, móvil 4× + 4G (10 noticias) | fría | 77,9 ms | 87,1 ms | |

*Arranque completo* (navegación → primer audio), móvil 4× + 4G en frío: p50 892 ms, **p95 948 ms**; sin límite, p95 147 ms. El TTFA «clic → audio» es corto porque el primer segmento se precarga al abrir la noticia (ver `docs/limitations.md`, 40); por eso se reporta también el arranque completo, que también cumple < 2 s.

### Reproducción continua y resaltado (reproducción completa)

| Caso | Noticias completas | Hueco entre segmentos (mediana / p95) | Desfase del resaltado \|p95\| / máx. | Cobertura |
|---|---|---|---|---|
| C3, sin límite | 30/30 | 1,3 / 6,1 ms | 15,4 / 18,5 ms | 100 % (383 fragmentos) |
| C3, móvil 4× | 30/30 | 4,4 / 9,0 ms | 15,8 / 17,9 ms | 100 % |
| C4, sin límite | 10/10 | 0,8 / 6,3 ms | 15,7 / 17,7 ms | 100 % (127) |
| C4, móvil 4× | 10/10 | 3,5 / 9,9 ms | 15,2 / 17,9 ms | 100 % |

Meta del desfase: |p95| ≤ 80 ms → **cumple** (≈ un cuadro de pantalla). Es el error del resaltado frente al reloj estimado del audio; **no incluye la latencia de salida del dispositivo** (limitación 39). Los segmentos bloqueados se mostraron como solo texto en todas las reproducciones (21 en C3, 5 en C4) sin cortarlas.

### FPS y degradación en C4 (dentro de la PWA)

| Caso | Modo | FPS (5 s) | Evento |
|---|---|---|---|
| GPU del equipo | avatar | **60** (dibujo p95 2,2 ms) | `avatar-ok` |
| GPU + CPU 4× más lenta | avatar | **60** (p95 4,7 ms) | `avatar-ok` |
| Software (SwiftShader) | avatar | 15,9 | `avatar-ok` |
| Software + CPU 4× | imagen fija | n/a (sin avatar) | `fps-bajos` |
| Sin WebGL | imagen fija | — | `sin-webgl` |
| CPU 20× + software | imagen fija | — | `fps-bajos` (0,3 FPS) |

Con SwiftShader sin limitar la CPU, el sondeo de 2 s dejó pasar el avatar (≥ 20 FPS) y luego sostuvo solo 15,9: el sondeo es de una sola vez (limitación de la Fase 3, 31). La degradación se probó también con audio y texto funcionando.

### Sin conexión, eventos y accesibilidad

| Medida | Resultado |
|---|---|
| Sin conexión (C1, C2, C3 × 3 noticias, una con bloqueado) | 9/9 abren y se reproducen completas desde la caché; el Service Worker contesta **206** a `Range` |
| Cola de eventos | 25 eventos sin red → 25 pendientes → 100 % entregados al volver (26 en el servidor con el `view-start`), 0 pendientes, 0 duplicados al reenviar |
| axe-core (WCAG 2.1 A/AA) en lista, ajustes y C1–C4 | **0 violaciones críticas o graves** (se corrigió un `aria-prohibited-attr` real del avatar) |

### 3.6 Re-medición del 2026-12-12 (interfaz de la rama `mejora`)

**Condiciones de la medición:**

- **Protocolo:** mismo banco (`eval.fase4.prepare` → `serve` → `fase4_bench.mjs all` → E2E → `eval.fase4.run`), con el mismo material: 30 pseudo-noticias, `seg_*.json` y MP3 idénticos byte a byte.
- **Equipo:** el mismo (i5-12400F, RTX 3060 Ti, Chromium 156.0.8078.4).
- **Interfaz medida:** estudio C4, `noticiero.css`, gestos procedurales acotados (`ae111`), FeedBar de TV Perú y API sin rol administrativo.
- **Commit:** `34af88e` (`fase_4.json` se guardó en `85c7e`).
- **Re-medición tras corregir el sondeo (columna «Tras el fix»).**
  - **Corrección:** el sondeo de FPS del avatar empieza después de compilar los shaders y dibujar 3 cuadros de calentamiento (revisión fechada en `docs/metrics.md`; commit `c6014`).
  - **Qué se repitió:** las secciones del banco que abren C4 (`carga`, `ttfa`, `reproduccion`, `fps` y `degradacion`, enteras) y las 35 E2E.
  - **Qué se conservó:** `offline` y `eventos`, que solo usan C1–C3.
  - **Equipo y material:** los mismos que en la columna «12-dic».

| Métrica | Octubre (`c8faa73`) | 12-dic (`34af88e`) | Tras el fix (`c6014`) | Meta | Cumple |
|---|---|---|---|---|---|
| Carga inicial, máx. transferido (C3) | 0,099 MB | 0,118 MB | 0,118 MB | < 3 MB | sí |
| Paquete inicial (gzip) | 18,7 KB | **31,9 KB** | 31,9 KB (+3 B) | — | — |
| Inicial + avatar + VRM (gzip) | 2 778 833 B | 2 792 203 B | 2 792 348 B | — | — |
| VRM provisional | 2 525 972 B | 2 525 972 B | 2 525 972 B (sin cambios) | ≤ 2 MB (VRM final) | no (pendiente) |
| TTFA p95 clic → audio, frío, sin límite | 15,3 ms | 16,0 ms | 13,3 ms | — | — |
| **TTFA p95 clic → audio, frío, móvil 4× + 4G** | 113 ms | **124,7 ms** | **73,5 ms** | < 2 s | sí |
| TTFA p95 en C4, sin límite / móvil | 44,1 / 87,1 ms | 16,2 / 101,1 ms | 35,5 / 54,3 ms | — | — |
| Arranque completo p95, sin límite / móvil (informativo) | 147 / 948 ms | **636 / 3 198 ms** | 347 / 1 454 ms | informativa (`docs/metrics.md`) | — |
| Desfase del resaltado \|p95\| (máx.) | 15,79 (18,47) ms | 15,99 (17,85) ms | 15,91 (17,90) ms | ≤ 80 ms | sí |
| Cobertura del resaltado | 100 % | 100 % | 100 % | 100 % | sí |
| Huecos entre segmentos, peor mediana / peor p95 | 4,4 / 9,9 ms | **14,4 / 28,1 ms** | 7,6 / 20,1 ms | ≤ 50 / ≤ 150 ms | sí |
| FPS en C4 con GPU, CPU normal / CPU 4× | 60 / 60 | 60 / 60 | 60 / 60 | 60 | sí |
| Dibujo por cuadro con GPU, media (p95) | 2,93 (2,2) ms | 3,73 (2,3) ms | 0,81 (1,3) ms | — | — |
| Dibujo por cuadro con GPU + CPU 4×, media (p95) | 5,45 (4,7) ms | 5,75 (5,0) ms | 4,31 (**7,8**) ms | — | — |
| Sondeo de FPS (2 s): GPU / GPU + CPU 4× / software | 35,5 / 28,3 / 24,8 | 32,7 / **23,3** / **17,7** | **60 / 60 / 12,9** | ≥ 20 para mostrar el avatar | — |
| Software (SwiftShader) sin limitar la CPU | avatar a 15,9 FPS | **imagen fija** (`fps-bajos`) | imagen fija (`fps-bajos`, 12,9) | degradación correcta | sí |
| Software (SwiftShader) con CPU 4× | imagen fija (19,8) | imagen fija (15,8) | imagen fija (13,9) | degradación correcta | sí |
| Degradación (sin WebGL, CPU 20×, GPU normal) | 3/3 | 3/3 | 3/3 (CPU 20×: sondeo 6,9) | — | sí |
| Sin conexión | 9/9 | 9/9 | 9/9 (conservado) | — | sí |
| Cola de eventos | 100 % | 107,7 % (ver abajo) | 107,7 % (conservado) | 100 % y 0 duplicados | sí |
| E2E en Chromium (incluye axe-core) | 18/18 | 35/35 | 35/35 | todas | sí |

**Variación entre tandas.** El TTFA y el arranque completo se miden en C3, que no carga el avatar, y el fix
no toca ese camino: el paquete inicial solo crece 3 B. Por eso sus diferencias entre «12-dic» y «Tras el fix»
(p. ej., TTFA p95 móvil 124,7 → 73,5 ms; arranque p95 móvil 3 198 → 1 454 ms) son **variación entre
ejecuciones del mismo código**, no un efecto de la corrección.

**Lectura honesta de lo que empeora** (los valores se guardaron sin alterar; las viñetas «Tras el fix» corresponden a la última columna):

- **Arranque completo.**
  - **Qué mide:** el tiempo desde la navegación hasta el primer audio, incluida la acción automática de Playwright entre «botón listo» y «clic».
  - **Cuánto sube:** en las dos tandas del 2026-12-12 sale peor que en octubre.
    - La tanda oficial dio un p95 móvil de 3 198 ms.
    - Una repetición diagnóstica del mismo banco dio 1 554 ms en móvil y 286 ms sin límite.
    - La variación entre tandas es grande y depende del estado del equipo.
  - **Qué no lo explica:** con la CPU sin limitar y medido directamente, el botón queda habilitado 100–150 ms después de navegar, sin tareas largas del hilo principal.
  - **Causa probable, no aislada:** el *shell* pesa más: JS de 17,6 a 28,7 KB, CSS de 1,5 a 5,3 KB y `/api/catalog/{id}/meta` de 1,4 a 3,0 KB, lo que cuesta más con CPU 4× + 4G.
  - **Lo que no cambia:** el TTFA de la meta (clic → audio) sigue en el orden de 100 ms.
  - **Tras el fix:** p95 de 347 ms sin límite y 1 454 ms en móvil, en línea con la repetición diagnóstica. Es la misma variación entre tandas, no un efecto del fix.
  - **Rótulo corregido:** `docs/architecture.md`, que se genera automáticamente, rotulaba esta fila con «p95 < 2 s», en contra de la definición registrada antes de medir. Por decisión del responsable, el generador la rotula ahora `informativa (docs/metrics.md)`. No cambia ninguna cifra.
- **Huecos entre segmentos.** Solo empeoran con la CPU 4× más lenta. Sin límite no cambian: 1,2–1,3 ms de mediana.
  - **Tras el fix:** la peor mediana es 7,6 ms (C3 móvil, que no carga el avatar: 6,5 → 7,6) y el peor p95 es 20,1 ms (C4 móvil: 14,4 / 28,1 → 6,1 / 20,1 ms de mediana / p95). No se aisló la causa de la mejora en C4.
  - **Causa probable:** más trabajo en el hilo principal durante la reproducción, por los indicadores animados del estudio (`.wave-on` y `.on-air-live`) y, en C4, los gestos procedurales.
  - **Margen:** siguen muy por debajo del umbral.
- **Coste del avatar.** La lectura del 12-dic se corrige con la medición tras el fix.
  - **El «+27 % por cuadro» era un artefacto.** La media del dibujo incluía los primeros cuadros en frío (compilación de shaders y subida de texturas), mientras que el p95 apenas se movió (2,2 → 2,3 ms). Tras el fix, esos cuadros quedan en el calentamiento y no entran en la estadística: la media con GPU es 0,81 ms y el p95 1,3 ms. Por eso las medias de octubre y del 12-dic no son comparables con la nueva.
  - **Con CPU 4×:** la media baja a 4,31 ms, pero el p95 sube a 7,8 ms (antes 5,0). Se reporta tal cual. Sigue lejos de los 16,7 ms de un cuadro a 60 FPS, y los FPS medidos son 60.
  - **Sondeo:** con GPU da 60 FPS, también con CPU 4×. Desaparece el margen de 3,3 FPS sobre el umbral que se veía el 12-dic, porque ese margen era el arranque en frío medido dentro del sondeo. El Android de gama media físico sigue pendiente: allí el arranque en frío puede ser más largo y ahora retrasa la aparición del avatar en lugar de degradarlo.
  - **Sin GPU:** el sondeo mide el régimen de SwiftShader, 12,9 FPS sin limitar la CPU y 13,9 con CPU 4×, y la página degrada a imagen fija, con más margen que el 12-dic (17,7). En octubre, SwiftShader mostraba el avatar a 15,9 FPS sostenidos porque el sondeo había dado 24,8. Es la regla de degradación prevista.
  - **Coste del calentamiento:** el arranque en frío no desaparece, sale del sondeo. En la 1.ª carga de C4 en un navegador nuevo, el avatar tarda unos 2 s más en decidirse: 6,8–7,1 s desde la navegación, frente a unos 4,7 s en caliente, con GPU y medido en 4 navegadores. La E2E con SwiftShader y CPU 20× pasa de 16 a 28 s.
- **Cola de eventos al 107,7 %.** No hay duplicados ni pérdidas.
  - **Qué se encontró:** la sesión de la prueba tiene los mismos 28 eventos únicos que en octubre: 25 pausas, `view-start`, `rate` y `offline-sync`.
  - **Por qué sale más de 100:** el banco divide `después − antes` del contador del servidor entre 26. Hoy `view-start` y `rate` llegaron después de la foto «antes».
  - **Conclusión:** es una carrera del banco, no de la aplicación.

**Sincronía de la Fase 3: sin cambios.** Se capturaron de nuevo 2 clips (noticias 1 y 6) con `capture.mjs` sobre la interfaz actual. La señal de boca y los 170 JPEG coinciden byte a byte con octubre: el modo determinista no aplica gestos y `REST_POSE` no cambió. Por eso `fase_3.json` no se regeneró.

---

## 4. Cómo se usa

Comandos en Git Bash dentro de `Proyecto/noticias-ashaninka`.

```bash
(cd frontend && npm install && npm run build)            # PWA -> frontend/dist
uv run uvicorn app.main:app                               # http://127.0.0.1:8000  (PWA + /api + /static)
# abrir:  http://127.0.0.1:8000/#/noticia/1?c=C3          (C1, C2, C3 o C4)
(cd frontend && npm test && npm run typecheck && npm run e2e)

# evaluación (tarea 4.7)
uv run python -m eval.fase4.prepare                       # 30 pseudo-noticias dev -> eval/fase4/out/
uv run python -m eval.fase4.serve &                       # :8766
node frontend/scripts/fase4_bench.mjs all                 # ~35 min
uv run python -m eval.fase4.bundle && uv run python -m eval.fase4.run   # -> eval/results/fase_4.json
```

Detalle de la arquitectura en `docs/pwa.md`.

---

## 5. Criterios de cierre

| Criterio | Estado |
|---|---|
| Carga inicial < 3 MB | **Cumple** (máx. 0,099 MB; C4 con avatar y VRM: 2,81 MB) |
| TTFA p95 < 2 s por lotes | **Cumple** (113 ms con CPU 4× + 4G en frío; arranque completo 948 ms) |
| Desfase del resaltado ≤ 80 ms | **Cumple** (\|p95\| 15,8 ms; máx. 18,5 ms; sin latencia de salida) |
| 60 FPS | **Cumple con GPU** (60, también con CPU 4×). **No sin GPU** (15,9). No verificado en un Android real |
| Las 4 condiciones funcionan | **Cumple** (E2E y 80 reproducciones completas) |
| Segmentos bloqueados sin romper la reproducción | **Cumple** |
| Degradación probada y registrada | **Cumple** (3 casos) |
| Sin conexión, cola de eventos | **Cumple** |
| Accesibilidad (axe-core) | **Cumple** (0 críticas o graves) |
| Avisos éticos (voz/avatar sintéticos, licencia, variante) | **Cumple** |
| Verificación en un **Android de gama media real** | **Pendiente** (requiere el dispositivo) |
| Pruebas y lint | **Cumple**: 139 de Python (1 omitida por diseño), cobertura 97,6 %; 41 de vitest; 18 E2E; `ruff`, `ruff format --check` y `tsc` sin errores |

## 6. Pendientes que se arrastran

| Pendiente | Impacto | Acción |
|---|---|---|
| **Android de gama media real** | CPU 4× y 4G son simuladas; FPS y TTFA reales pueden ser peores | Medir con `fase4_bench.mjs` apuntando `BASE` al servidor desde el teléfono (Chrome remoto) |
| **Interfaz en asháninka** | `cni.json` vacío (`PENDIENTE-TRADUCCION`) | Lo traduce un hablante; no se inventa |
| **Noticias reales revisadas (P4)** | Se midió con pseudo-noticias del corpus | 4 noticias revisadas por un hablante (`PLAN_DESARROLLO.md` §11.3) |
| **C2 omite los bloqueados** | Amenaza a la validez entre condiciones (23 % de la muestra) | En el experimento usar noticias sin bloqueados o tratarlo como covariable |
| **VRM final de la presentadora** | El provisional pesa 2,53 MB (meta ≤ 2 MB) | Pista paralela (VRoid) |
| **Praat (20 oraciones), P1, P2d, P2a–P2c, P5** | Pendientes de la Fase 3 | Lingüista, hablantes, compañera |
| **Fase 5** | Consentimiento, cuadrado latino, cuestionario, exportación CSV | La cola de eventos y su privacidad ya están |

Las limitaciones completas están en `docs/limitations.md` (puntos 36 a 45, nuevos en esta fase).
