# Definición de las métricas de rendimiento (Fase 2)

> Escrito **antes** de medir (2026-10-06). Las cifras se reportan aunque no cumplan las metas, y
> estas definiciones no se ajustan después de ver los resultados.

## Métricas

| Métrica | Definición | Unidad | Estadísticos |
|---|---|---|---|
| **RTF** (*real-time factor*) | Tiempo de síntesis en caliente ÷ duración del audio generado, por segmento. El tiempo de síntesis va desde el texto validado hasta el WAV en memoria; **no** incluye codificar ni escribir en disco. | adimensional | media, desviación estándar, p50, p95, n |
| **Carga en frío** | Tiempo de `warmup()` de un motor recién creado (leer el modelo y prepararlo). | ms | valor por motor |
| **TTFA del servidor** (bajo demanda) | Tiempo desde que la solicitud llega al endpoint `/api/synthesize/{id}` hasta que el servidor emite el primer evento NDJSON `segment` (audio ya escrito en la caché). Es el campo `t_ms` de ese evento. | ms | p50, p95, p99, n |
| **TTFA del cliente** (bajo demanda) | Medido desde un cliente HTTP real en la misma máquina: desde que se envía la solicitud hasta que se reciben los **primeros bytes** del primer archivo de audio (Opus), es decir, recibir el evento `segment` + `GET` del audio + primer bloque. | ms | p50, p95, p99, n |
| **TTFA por lotes** | Con la caché ya caliente: `GET` del manifiesto + `GET` de los primeros bytes del audio del primer segmento con audio. | ms | p50, p95, p99, n |
| **Rendimiento** | Segundos de audio producidos ÷ segundos de reloj, con la caché fría, para cada nivel de concurrencia. | s de audio / s | valor por nivel |
| **Memoria** | Pico de memoria residente (RSS) del proceso servidor con el modelo cargado y bajo carga (`psutil`, muestreo cada 0,2 s). | MB | pico |

## Protocolo

- **Noticias.** No hay noticias reales, así que se usan pseudo-noticias armadas con oraciones del split *dev* que quedan **listas para el TTS**. Se concatenan en un orden aleatorio con semilla fija hasta sumar entre 300 y 500 caracteres. Son al menos 100 noticias distintas, y todas cumplen el criterio del plan: "hasta 500 caracteres".
- **Motores.** `mms_vits` (adaptador activo, tokenización por defecto) y `espeak_ng` en modo `texto-es`, si está instalado.
- **Caliente o frío.** El RTF y los TTFA se miden con el modelo ya cargado; la carga en frío se reporta aparte. Los TTFA del modo bajo demanda se miden con la **caché de audio fría**, porque si no se estaría midiendo la caché y no la síntesis. Para eso cada nivel de concurrencia usa una carpeta estática nueva.
- **Concurrencia.** Con 1, 4 y 8 clientes simultáneos, cada nivel envía al menos 100 solicitudes, y cada solicitud pide una noticia distinta.
- **Configuración.** Se hace un barrido de `NA_TORCH_THREADS` ∈ {1, 4, 8, 16} × `NA_TTS_WORKERS` ∈ {1, 2, 4}, con al menos 30 síntesis por combinación (RTF y rendimiento). La configuración por defecto es la de **mayor rendimiento cuyo RTF p95 sea < 1**. Con esa configuración se miden los TTFA.
- **Entorno.** El servidor es uvicorn real (HTTP en `127.0.0.1`) en un proceso separado. El cliente es `httpx`, con un hilo por cliente simultáneo. Cada resultado guarda el commit, el hardware, las versiones fijadas, la semilla, los hilos de torch, los trabajadores y el `adapter_id`.

## Metas (PLAN_DESARROLLO.md, criterios de aceptación)

- RTF < 1,0 (se reportan la media y la desviación).
- TTFA p95 < 2 s para noticias de hasta 500 caracteres. Se evalúa con 1 cliente; con 4 y 8 clientes se reporta para el dimensionamiento.


---

# Definición de las métricas de la Fase 3 (alineación, visemas y avatar)

> Escrito **antes** de medir (2026-10-12), con el mismo criterio que la Fase 2: las cifras se
> reportan aunque no cumplan las metas y estas definiciones no se ajustan después de ver los
> resultados. Todo el material sale del split **dev**; el split test no se usa en esta fase.

## Material

- **Selección.** Las primeras 40 noticias de dev (orden de id) cuya única oración tiene audio y
  dura entre 2 y 12 s (`eval/fase3/prepare.py`, `selection.json`). Los 40 clips de 3.7 y 3.8 y las
  oraciones de 3.2 salen de esa misma lista. Se sintetiza con `mms_vits`, adaptador H1, semilla
  derivada del texto, y se usa el Opus que oye el usuario.
- **Avatar.** Modelo VRM provisional (`VRM1_Constraint_Twist_Sample`, pixiv, redistribución
  permitida), con las texturas recomprimidas a 1024 px. **No es la presentadora final.**

## Métricas

| Métrica | Definición | Unidad | Meta |
|---|---|---|---|
| **Error de alineación (3.2)** | Para cada palabra: tiempo de VITS (`durations.char_times`) − tiempo del alineador forzado CTC de `mms-1b-all` (adaptador `cni`) sobre el mismo audio, en inicio, fin y centro. Se reporta sesgo (con signo), MAE, mediana, p90 y fracción dentro de 50 y 80 ms. IC 95 % del MAE del centro: bootstrap por oración (1000 remuestreos, semilla fija) | ms | informativa |
| **Error contra anotación manual (3.2)** | Error medio de los límites de palabra y de fonema contra 20 oraciones anotadas a mano en Praat (`eval/fase3/praat.py`). **Requiere a una persona**; sin anotaciones queda `pendiente` | ms | informativa |
| **Apertura de la boca renderizada** | Se dibuja el avatar fotograma a fotograma (50 Hz). La máscara de la boca sale de comparar el reposo con cada vocal VRM al 100 %; la apertura es la diferencia media de gris con el reposo dentro de la máscara, normalizada por la de la forma `aa`. 1 = boca abierta | 0..1 | — |
| **Desfase directo (3.8)** | Correlación cruzada normalizada (lags de ±300 ms) entre la envolvente RMS del audio (ventana de 40 ms, 50 Hz) y la apertura renderizada. El lag del máximo, refinado con una parábola, es el desfase; positivo = la boca va después del audio. Por clip; se reportan media, mediana, p95 y **máximo en valor absoluto** | ms | **máximo ≤ 80 ms** |
| **Error del reloj del cliente** | En reproducción real en Chromium, desviación del instante usado para evaluar los visemas respecto de una recta ajustada (mínimos cuadrados) a `audio.currentTime` frente a `performance.now()` durante todo el clip. Se reporta el máximo en valor absoluto y el p95 | ms | parte del presupuesto de 80 ms |
| **Desfase total estimado** | Desfase directo (peor clip) + error del reloj (máximo). No incluye la latencia de salida de audio del dispositivo, que no se puede medir desde el navegador sin hardware | ms | ≤ 80 ms |
| **LSE-D / LSE-C (3.8)** | SyncNet (`syncnet_v2`, Chung y Zisserman) como en Wav2Lip: distancia media mínima entre rasgos de vídeo y audio con desplazamientos de ±15 fotogramas (LSE-D, menor = mejor sincronía) y mediana − mínimo de esa distancia (LSE-C, mayor = mejor). Vídeo a 25 fps, recorte de 224×224 del rostro (cámara fija: no se usa detector de caras) | adimensional | informativa |
| **Control negativo de SyncNet** | Las mismas métricas con el audio de OTRO clip (desplazamiento circular de la lista). Si LSE-C no baja claramente, SyncNet no discrimina con este avatar | adimensional | — |
| **FPS** | Fotogramas por segundo medidos con `requestAnimationFrame` durante la reproducción real: (a) Chromium con GPU/ANGLE del equipo de desarrollo, (b) con la CPU 4× más lenta (CDP `Emulation.setCPUThrottlingRate`) y (c) con renderizado por software (SwiftShader) | fps | 60 (equipo) · ≥ 20 (umbral de degradación del plan) |
| **Peso** | Tamaño del paquete inicial (gzip) y de los fragmentos de carga diferida (three, three-vrm, VRM) medidos con `vite build` | KB / MB | inicial < 3 MB; VRM final ≤ 2 MB |

## Limitaciones declaradas de antemano

1. CTC emite picos de ~20 ms: el inicio de palabra es posterior y el fin anterior al sonido real. El
   **centro** de palabra es la medida de referencia.
2. La correlación audio–boca mide cuándo coinciden las energías, no la fonética: una boca que se abre en
   las vocales y se cierra en las consonantes correlaciona bien, pero no prueba que los visemas sean los
   correctos (el mapa es SUPUESTO-LING, pendiente de P1).
3. SyncNet se entrenó con rostros reales; con un avatar estilizado su valor absoluto no es comparable
   con el de vídeos reales (riesgo R8). El control negativo mide si discrimina.
4. Los FPS sin GPU real no representan un Android de gama media; la verificación en dispositivo
   (criterio de cierre de la Fase 4) sigue pendiente.

## Revisión del desfase directo (2026-10-12, tras la primera medición)

> Esta sección se escribió **después** de ejecutar el desfase directo definido arriba y se
> declara como tal. La definición original no se borra: sus resultados se siguen reportando.

**Qué pasó.** El estimador definido de antemano (correlación cruzada por clip entre la envolvente
RMS del audio y la apertura de la boca) dio correlaciones bajas (r mediana ≈ 0,3) y lags que saltan
a ±190–210 ms, el periodo silábico del habla: el máximo de la curva es ambiguo. Con eso, el
«máximo en valor absoluto sobre los clips» es ruido del estimador, no desfase del sistema.

**Calibración (`docs/metrics.md` no la tenía prevista).** Se desplazó la señal de la boca de cada
clip en cantidades conocidas (±40 y ±80 ms) y se midió cuánto sigue cada estimador ese
desplazamiento (error relativo: `lag(d) − lag(0) − d`, independiente del desfase real del sistema):

| Estimador | Descripción | MAE | Máximo |
|---|---|---|---|
| `energia` (por clip) | el definido de antemano | 60,2 ms | 680 ms |
| `plantilla` (por clip) | boca vs campanas gaussianas en las vocales según el alineador CTC | 30,3 ms | 680 ms |
| `energia_agrupado` | promedio de las curvas de los 40 clips | 0,4 ms | 0,7 ms |
| `plantilla_agrupado` | ídem con la plantilla CTC | 1,7 ms | 2,7 ms |

**Regla adoptada** (fijada antes de calcular el desfase con los estimadores nuevos; la primera
versión de la calibración usaba el error absoluto y ya dejaba ver que el desfase sistemático era de
unos pocos ms, así que esa información no era ciega):

1. El desfase **sistemático** del sistema es el pico de la curva **agrupada** de los 40 clips, con IC 95 % por
   bootstrap sobre los clips. El estimador principal es `plantilla_agrupado` (usa el alineador CTC, que no
   depende de las duraciones de VITS) y `energia_agrupado` es la comprobación independiente.
2. El criterio «≤ 80 ms» se evalúa sobre ese desfase sistemático (valor y límite superior del IC).
3. Los lags por clip se reportan, pero **no concluyen**: su error de calibración (30–60 ms de media y
   hasta 680 ms) es del orden del propio criterio. Un clip individual con |lag| > 80 ms no prueba un
   desfase real. Para verificar el criterio clip a clip hace falta un método con más resolución
   (por ejemplo, anotar a mano o grabar la pantalla con audio real).

---

# Fase 4: interfaz web (PWA), condiciones C1–C4

> Esta sección se escribió el 2026-10-12, **antes** de construir el banco de pruebas de la Fase 4
> (`eval/fase4/`, `frontend/scripts/fase4_bench.mjs`). Si una definición cambia después, se agrega una
> revisión fechada debajo, como en la Fase 3, sin borrar esta.

## Material

- **Noticias.** Las primeras 30 noticias de dev (por id) con **todas** sus oraciones sintetizadas o
  bloqueadas (sin errores), de 1 a 6 oraciones, más las noticias con al menos un segmento bloqueado que
  existan en esa muestra (para medir C3/C4 con bloqueados). Selección con regla fija en
  `eval/fase4/prepare.py`; se sintetiza con `mms_vits`, adaptador H1, y se sirve el Opus real.
- **Servidor.** `uvicorn` local sirviendo `frontend/dist` y `/static` en el mismo origen. Por lotes
  (manifiesto ya generado). El modo bajo demanda solo se prueba funcionalmente.
- **Navegador.** Chromium de Playwright 1.64 (la versión del `package.json`), con GPU del equipo salvo
  indicación. Perfil nuevo en cada medición «en frío».
- **Perfil móvil simulado.** CPU 4× más lenta (`Emulation.setCPUThrottlingRate`, rate 4) y red 4G de
  referencia: 9 Mbps de bajada, 1,5 Mbps de subida y 150 ms de latencia (`Network.emulateNetworkConditions`),
  que es el perfil «Regular 4G» de Chrome DevTools. Se reporta también sin limitación.

## Métricas

| Métrica | Definición | Unidad | Meta |
|---|---|---|---|
| **Carga inicial** | Suma de `encodedDataLength` de todas las respuestas (CDP `Network.loadingFinished`) desde la navegación a la noticia (condición C3, caché y Service Worker vacíos) hasta el evento `canplay` del audio del primer segmento. Incluye *shell*, catálogo, manifiesto, JSON del segmento y primer audio. **Excluye** el avatar de carga diferida (three, three-vrm, VRM), que solo se descarga en C4; se reporta aparte (`carga_c4`) | MB | **< 3 MB** |
| **TTFA del cliente (por lotes)** | Desde el clic en «Reproducir» hasta el primer evento `playing` del audio. 30 noticias × 3 repeticiones, en frío (caché vacía) y en caliente (Service Worker con la noticia guardada). Se reportan media, DE, p50, p95 y p99 | ms | **p95 < 2000 ms** |
| **TTFA de arranque completo** | Desde la navegación hasta `playing` tras el clic automático en «Reproducir». Informativa: incluye carga del *shell* | ms | informativa |
| **Hueco entre segmentos** | Para cada par de segmentos consecutivos con audio: instante de `playing` del segmento k+1 − instante de `ended` del k. Negativo = solapamiento por precarga | ms | mediana ≤ 50 ms; p95 ≤ 150 ms |
| **Desfase del resaltado** | En cada cambio de fragmento activo, el cliente registra el instante del cambio en el reloj de audio (`AudioClock.now()`) y se resta el `t0` del fragmento en `seg_NNN.json`. Es el error del resaltado frente al audio estimado, **sin** la latencia de salida del dispositivo. Se reportan media, p95 y máximo en valor absoluto, en C3 y C4, sin limitación y con CPU 4× | ms | **\|p95\| ≤ 80 ms** |
| **Cobertura del resaltado** | Fracción de fragmentos con `t1 > t0` que se resaltaron al menos una vez durante la reproducción completa | % | 100 % |
| **FPS en C4** | `requestAnimationFrame` durante 5 s de reproducción: (a) GPU del equipo, (b) con CPU 4× más lenta, (c) sin GPU (SwiftShader). Como en la Fase 3 | fps | 60 (equipo) · ≥ 20 (umbral de degradación) |
| **Degradación** | Los tres casos de `degradation.ts` en C4 dentro de la PWA: sin WebGL → `sin-webgl`; CPU 20× → `fps-bajos`; normal → `avatar-ok`. Debe: mostrar imagen fija, mantener audio y texto, registrar el evento en la cola y recibirlo el servidor | caso/resultado | los 3 casos correctos |
| **Segmentos bloqueados** | En C3/C4 se muestran como solo texto con su aviso; en C2 se omiten con aviso. En todos los casos la reproducción continúa hasta el último segmento | sí/no | sí |
| **Offline** | Se reproduce una noticia completa, se guarda para uso sin conexión, se pasa a modo sin red (`context.setOffline`) y se recarga: la app debe abrir, listar las noticias guardadas y reproducir la noticia completa (C1–C3; C4 si el avatar se había cargado antes) | sí/no | sí |
| **Cola de eventos** | Eventos generados sin red se guardan en IndexedDB y llegan al servidor al volver la conexión, sin duplicados (`event_id`) | % entregados | 100 %, 0 duplicados |
| **Accesibilidad** | Violaciones de axe-core (reglas WCAG 2.1 A y AA) en la lista y en C1–C4. Se cuentan por impacto | n | **0 críticas y 0 graves** |
| **Peso del *shell*** | Paquete inicial (gzip) por `vite build`, calculado desde `dist/.vite/manifest.json` | KB | < 3 MB (referencia) |

## Reglas fijadas de antemano

1. Las metas no se ajustan después de ver los datos. Si una no se cumple, se reporta con su causa.
2. El TTFA de la meta es el **por lotes** en la configuración con CPU 4× y 4G, caché fría; los demás
   valores se reportan como contexto.
3. Se descartan (y se cuentan) las repeticiones en que el navegador rechace `play()` por la política de
   reproducción automática; el banco de pruebas hace un gesto de usuario real (clic) antes.
4. La carga inicial se mide con el Service Worker aún sin instalar (primera visita).

## Limitaciones declaradas de antemano

1. La red 4G y la CPU 4× son **simuladas**: no sustituyen a un Android de gama media real (criterio de
   cierre de la tarea 4.7). Esa verificación es un pendiente que requiere el dispositivo.
2. El desfase del resaltado se mide contra el reloj estimado del audio; no incluye la latencia de salida de
   audio del dispositivo ni la del navegador (no medible sin hardware). La Fase 3 estimó el error del reloj.
3. Las noticias son pseudo-noticias del corpus AmericasNLP (frases sueltas, 1–6 oraciones); no son
   representativas de noticias reales más largas. El TTFA por lotes no depende de la longitud de la noticia
   (solo del primer segmento), pero la precarga y el hueco entre segmentos sí.
4. El modelo VRM es provisional (2,41 MB) y los textos de interfaz en asháninka están pendientes de
   traducción por un hablante.

## Revisión del material (2026-10-12, antes de medir)

> Se escribió **antes** de ejecutar cualquier medición de la Fase 4; no usa ningún resultado.

El corpus AmericasNLP trae **una oración por línea**, de modo que «las primeras 30 noticias de dev
con 1 a 6 oraciones» no existe tal cual. La selección definitiva (`eval/fase4/prepare.py`) es:
**30 pseudo-noticias, cada una con 3 líneas consecutivas del split dev** (líneas 1-2 en el párrafo
1 y línea 3 en el párrafo 2), desde la línea 1 y en orden, sin descartar ninguna. Los segmentos
bloqueados (sin P2d) entran tal como vienen. Reemplaza al párrafo «Noticias» de la sección *Material*.
El split test no se usa.

## Revisión del sondeo de degradación (2026-12-12, antes de volver a medir)

> Se escribió el 2026-12-12, **antes** de volver a medir los FPS y la degradación de la Fase 4 con este
> cambio. No cambian `FPS_MIN` (20 FPS), la ventana del sondeo (2 s), las metas ni los casos de
> degradación.

**Motivo.** La E2E `[gpu] avatar.spec.ts:17` es la primera de la tanda y corre en un navegador recién
abierto. Falló en las dos ejecuciones de `scripts/verify.sh` de ese día porque el avatar pasó a imagen
fija. Se probaron 4 navegadores nuevos con la GPU del equipo:
- en la 1.ª carga de C4, el sondeo dio 13,4 · 6 · 11,9 · 1,5 FPS (`fps-bajos`);
- en la 2.ª carga del mismo navegador, dio 52–55 FPS.

`create-avatar.ts` lanzaba `probeFps()` justo después de `viewer.start()`, así que la ventana de 2 s
incluía el arranque en frío del primer dibujo: compilación de shaders y subida de texturas. Ese coste se
paga una sola vez y no es el rendimiento en régimen que el umbral pretende medir. El banco ya lo reflejaba,
porque abre un navegador por caso: en la medición del 2026-12-12, el sondeo con GPU dio 32,7, 23,3 y
24,8 FPS, frente a 60 FPS en régimen.

**Definición nueva del sondeo** (solo fuera del modo determinista; la captura de la Fase 3 no cambia):
1. Tras cargar el VRM, se compilan los shaders de la escena con `renderer.compileAsync(escena, cámara)`
   (three 0.186). Si el renderizador no ofrece ese método, se usa `renderer.compile()`. Un fallo de
   compilación no se oculta: el avatar degrada con el motivo `error-carga` y el evento se registra.
2. Se dibujan **3 cuadros de calentamiento**, cada uno en su propio `requestAnimationFrame` y sin
   avanzar el reloj del avatar. Es un número fijo, decidido aquí antes de medir.
3. Después arranca el bucle del visor y el sondeo de **2 s**, con el mismo criterio:
   **< 20 FPS → `fps-bajos`**.

**Qué se vuelve a medir.**
- Solo las secciones del banco que dependen del sondeo: `fps` (GPU, CPU 4× y SwiftShader) y
  `degradacion` (sus 3 casos).
- El resto de `fase_4.json` (carga, TTFA, reproducción, sin conexión y cola de eventos) no pasa por el
  sondeo y se conserva de la medición de ese mismo día.

**Controles negativos.** Deben seguir degradando a imagen fija:
- sin WebGL (`sin-webgl`);
- SwiftShader con la CPU 20× más lenta (`fps-bajos`);
- los dos casos sin GPU del banco de FPS: SwiftShader sin limitar y SwiftShader con CPU 4×.

SwiftShader sin limitar es un caso límite: en octubre (c8faa73) no degradó, porque el sondeo dio 24,8 FPS
y el avatar se mostró a 15,9 FPS durante la reproducción; el 2026-12-12 sí degradó, con 17,7 FPS.

Si alguno deja de degradar, se informa y se revisa antes de seguir. No se ajusta el umbral ni el número
de cuadros para recuperarlo.

**Corrección del alcance (2026-12-12, también antes de medir).** La lista de «Qué se vuelve a medir» era
incompleta. Además de `fps` y `degradacion`, abren C4 y pasan por `createAvatar` (y, por tanto, por el
calentamiento):
- `carga`: 5 noticias en C4, con los bytes del avatar diferido;
- `ttfa`: el bloque de C4, con el avatar cargándose en paralelo;
- `reproduccion`: el bloque de C4, del que sale el peor caso de los huecos.

El banco solo ejecuta secciones completas, así que se repiten enteras: `carga`, `ttfa`, `reproduccion`,
`fps` y `degradacion`, con sus partes de C1–C3. Se conservan `offline` y `eventos`, que solo usan C1–C3.
Las E2E se repiten sobre el código corregido.

**Comprobación de la corrección.** Para comprobar la corrección se repite el diagnóstico en frío (3 o más
navegadores nuevos con GPU) y se ejecuta la E2E. No es una medición de la tesis y no se usa para elegir
parámetros.

---

# Fase 5: instrumentación del experimento y plan de análisis

> **Esta sección se escribió el 2026-10-12, antes de ejecutar la simulación o cualquier análisis de la Fase 5.** Cualquier cambio posterior se agrega abajo como revisión fechada, sin borrar lo escrito.

## Diseño

- **Intra-sujeto:** cada participante recibe **las 4 condiciones** (C1 solo texto, C2 solo voz, C3 voz + texto, C4 voz + texto + avatar), una por bloque, con **4 noticias distintas**, una por bloque.
- **Orden de las condiciones, cuadrado latino de Williams 4×4** (balanceado frente al efecto de arrastre: cada transición ordenada A→B aparece exactamente una vez):

  | Fila | Pos. 1 | Pos. 2 | Pos. 3 | Pos. 4 |
  |---|---|---|---|---|
  | 0 | C1 | C2 | C4 | C3 |
  | 1 | C2 | C3 | C1 | C4 |
  | 2 | C3 | C4 | C2 | C1 |
  | 3 | C4 | C1 | C3 | C2 |

- **Asignación determinista** a partir del índice `i` del participante (0, 1, 2…): fila = `i mod 4`; desplazamiento de noticias `s = ⌊i/4⌋ mod 4`; en la posición `k` (0..3) se presenta la noticia con índice `(k + s) mod 4` del conjunto fijo de 4 noticias del experimento. El patrón se repite cada 16 participantes. En cada ciclo de 16, cada par condición×posición, condición×noticia y noticia×posición aparece exactamente 4 veces.
- **El índice** sale del código anónimo del participante (`P007` → 6). No se guarda ningún dato personal.
- **Noticias:** 4 aptas (revisadas por un hablante, `apta_experimento`) y, por defecto, **sin segmentos bloqueados** (limitación 42). Si una noticia tiene bloqueados, la proporción `bloqueados_prop` se registra como covariable. El **modo piloto** (`NA_EXPERIMENT_PILOTO=true`) admite pseudo-noticias del corpus y marca todo lo generado como `piloto`; los datos piloto **nunca** entran en el análisis confirmatorio. *Revisión del 2026-12-12 (no cambia el análisis):* ni el modo real ni el piloto admiten la traducción automática sin revisar ni las noticias con algún segmento procesado con la tabla P2d provisional (`pool.excluidas`, limitaciones 46 y 83).

## Variables

| Variable | Definición | Unidad / escala |
|---|---|---|
| **comprension** | Aciertos de los 4 ítems de comprensión de opción múltiple de la noticia / 4 (los ítems los redacta un hablante; modalidad oral) | proporción 0–1 |
| **esfuerzo** | Escala de esfuerzo mental de Paas | entero 1–9 |
| **aceptabilidad** | Media de 3 ítems Likert: facilidad, agrado, confianza | 1–5 |
| **t_pantalla_ms** | `block-end` − `block-start` del bloque | ms |
| **t_escucha_ms** | Suma de `(segment-end − segment-start)` de los segmentos con audio del bloque (C1: 0) | ms |
| **repeticiones, pausas, cambios_velocidad** | Cantidad de eventos `repeat-paragraph`, `pause` y `rate` del bloque | conteo |
| **degradacion_avatar** | 1 si hubo un evento `degradacion` en un bloque C4 | 0/1 |
| **completado** | 1 si el bloque terminó (fin del audio, o `read-done` en C1) y se respondió el cuestionario | 0/1 |
| **bloqueados_prop** | Segmentos bloqueados / segmentos de la noticia | proporción 0–1 |
| Covariables | variante dialectal, rango de edad, alfabetización autodeclarada, familiaridad con la tecnología (cuestionario final) | categorías |

## Plan de análisis

1. **Exclusión (fijada de antemano):** se excluye al participante que abandona o completa menos de 4 bloques. Se reporta cuántos y por qué.
2. **Análisis primario, comprensión:** modelo lineal mixto (statsmodels `MixedLM`, máxima verosimilitud restringida) `comprension ~ C(condicion) + C(posicion) + C(noticia) + covariables + (1 | participante)`. La noticia entra como efecto **fijo** porque solo tiene 4 niveles (la varianza de un efecto aleatorio con 4 niveles no se estima bien); el modelo con un componente de varianza por noticia se reporta como **sensibilidad**. Referencia: C1.
3. **Contrastes:** C2−C1, C3−C2 y C4−C3, con corrección de **Holm** (familia de 3). IC 95 % de cada diferencia.
4. **Secundarios, no paramétricos intra-sujeto** (comprensión, esfuerzo, aceptabilidad): prueba de **Friedman** sobre las 4 condiciones y **Wilcoxon** de rangos con signo para los 3 contrastes, con Holm y tamaño de efecto `r = Z/√N`.
5. **Bootstrap:** IC 95 % por percentiles de la diferencia media de cada contraste, remuestreando **participantes** (B = 2000, semilla fija).
6. **Sensibilidad:** el mismo modelo sin los bloques C4 con `degradacion_avatar = 1`, y con la covariable `bloqueados_prop`.
7. **Potencia:** simulación sobre el mismo modelo de análisis, con un efecto de d = 0,5 de C3 frente a C1, para estimar el **N mínimo con potencia 0,80** (α = 0,05, bilateral).

## Criterios de la simulación de verificación

La simulación sintética **no es un resultado científico**: demuestra que el pipeline funciona de punta a punta. Se escribe con un modelo generativo declarado (efectos verdaderos por condición, efecto de orden, efecto de noticia, intercepto aleatorio por participante) y se exige:

- Asignación balanceada (cuadrado de Williams y rotación de noticias, 16 participantes).
- Reenviar sesiones, eventos y respuestas no crea duplicados (idempotencia).
- La exportación no contiene identificadores personales (prueba automática de privacidad).
- El diccionario de datos cubre el 100 % de las columnas.
- **Recuperación de parámetros:** los efectos verdaderos de los 3 contrastes caen dentro del IC 95 % del modelo mixto.
- La carga inicial de la PWA sigue < 3 MB con el flujo del experimento.

## Limitaciones declaradas de antemano

- Los ítems de comprensión y el texto del consentimiento los aportan un hablante y el comité de ética: hasta entonces, **marcadores `PENDIENTE-HABLANTE` / `PENDIENTE-COMITE-ETICA`**.
- El piloto con 2–3 personas (5.8) y las pruebas de escucha (5.7) requieren personas y **no se ejecutan** en esta fase.

## Revisión de la simulación (2026-10-12, antes de ejecutarla)

Fija los detalles que faltaban para ejecutar el plan de análisis. Se escribió antes de la primera ejecución de `eval.fase5.run`; ningún resultado la motivó.

- **Modelo generativo y semilla:** `eval/fase5/modelo.py` (`PARAMETROS`, semilla `20261012`). Efectos verdaderos de los contrastes: C2−C1 = 0,05, C3−C2 = 0,10, C4−C3 = 0,02; efecto de orden y de noticia aditivos; abandono 6 %; degradación del avatar en C4 10 %.
- **Tamaño:** 32 participantes sintéticos que pasan por la API real (sesiones, eventos, cuestionarios, reenvíos). Ajuste único con la semilla declarada, **sin reajustar**.
- **Recuperación de parámetros:** (a) los 3 efectos verdaderos dentro del IC 95 % del ajuste único; (b) cobertura del IC 95 % ≥ 0,90 en **200 réplicas** de 32 participantes (semillas `20261012 + 104729 + r`).
- **Potencia:** rejilla de N = 16, 24, 32, 48, 64, 96, 128; 200 réplicas por N; d = 0,5 en desviaciones típicas de la comprensión de un bloque (se mide con 4 000 participantes sin efectos de condición); α = 0,05; meta 0,80. El N mínimo es el primero de la rejilla que la alcanza.
- **Optimizador:** `MixedLM` con REML y `method = ["bfgs", "powell"]`. El primer intento con `lbfgs` falló con *Singular matrix* en los datos simulados (los demás optimizadores dieron estimaciones idénticas entre sí), así que se cambió antes de registrar cualquier resultado.
- **Covariables del modelo:** alfabetización como efecto principal (la interacción con la condición, R6, queda para los datos reales); `bloqueados_prop` solo si varía entre noticias.
- **Verdad de la exportación:** los valores, conteos y tiempos exportados se comparan con la verdad de la simulación (tolerancia de 5 ms en `t_pantalla_ms` y `t_escucha_ms`).

---

# Fase 6: pruebas de escucha (5.7), seguridad y despliegue

> **Esta sección se escribió el 2026-10-12, antes de construir el kit de escucha y de ejecutar ninguna comprobación de la Fase 6.** Los cambios posteriores se agregan abajo como revisión fechada, sin borrar.

## Pruebas de escucha (tarea 5.7)

Mide dos cosas, en la misma sesión y con las mismas oraciones, para **MMS (`mms_vits`) frente a eSpeak-NG**:

| Métrica | Definición | Unidad |
|---|---|---|
| **Acierto por palabra clave** | Por oración se toman las **3 primeras palabras de 5 o más letras** (regla fija, sin criterio lingüístico propio). El oyente escribe lo que oye. Una palabra acierta si, en minúsculas y sin signos de puntuación, es igual a la de la clave | proporción 0–1 |
| **CER de palabra clave** | Distancia de edición entre lo escrito y la clave, entre la longitud de la clave, agregada sobre todas las palabras (`corpus_cer`) | proporción |
| **MOS de naturalidad** | Puntuación de 1 (muy artificial) a 5 (muy natural) por audio | escala 1–5 |
| **Diferencia MMS − eSpeak** | Pareada por oración y oyente, de cada métrica anterior | igual que la métrica |

Reglas fijadas de antemano:

1. **Material:** oraciones del split **test** del corpus (semilla fija); nunca se ajusta nada con ellas. Cada oración se sintetiza con ambos motores y se presenta en orden aleatorio, con nombres de archivo codificados y sin indicar el motor.
2. **Ítems repetidos** (el 10 % de los audios) para medir la fiabilidad del propio oyente: diferencia absoluta media del MOS y concordancia de los aciertos entre la primera y la segunda vez.
3. **Intervalos:** IC 95 % por *bootstrap por oyente* (remuestreando oyentes; B = 2 000, semilla fija) para cada motor y para la diferencia pareada; con menos de 2 oyentes no se calcula el IC ni el acuerdo, y se dice.
4. **Acuerdo entre oyentes:** alfa de Krippendorff **ordinal** para el MOS y acuerdo medio por pares para los aciertos. Con menos de 2 oyentes: «no calculable».
5. **Por variante:** resultados desglosados por la variante autodeclarada del oyente (`SUPUESTO-LING`, P3); un grupo con menos de 3 oyentes se marca «insuficiente».
6. **Sin datos personales:** el oyente solo informa un identificador y su variante.
7. **Verificación del kit sin personas:** oyentes simulados con acierto y MOS verdaderos conocidos; `score.py` debe recuperarlos dentro del IC 95 %. **No es una medición**: la inteligibilidad y el MOS reales requieren a un hablante y siguen pendientes.

## Seguridad (criterios verificables)

| Criterio | Cómo se comprueba |
|---|---|
| Sin rol administrativo (QuitarAdmin, sustituye a «endpoints administrativos cerrados por defecto») | Ninguna ruta `/api/` responde 403 sin token; crear y borrar una noticia, exportar y el resumen de eventos responden sin cabecera |
| La PWA no se rompe | Las pruebas E2E pasan sin token, incluida la Sala de redacción |
| Cabeceras | `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy` y CSP en toda respuesta; HSTS solo por HTTPS |
| CSP sin romper la app | Cero violaciones de CSP en consola en C1–C4 (con avatar) y en el flujo del experimento, en Chromium real |
| Límite de tasa | Superado el límite por IP se responde 429; `/api/health` queda exento |
| Producción | `NA_ENV=production` apaga `/docs`, `/redoc` y `/openapi.json` |

## Despliegue y reproducibilidad (criterios verificables)

| Criterio | Cómo se comprueba | Si falta infraestructura |
|---|---|---|
| Artefactos válidos | Pruebas sobre `Dockerfile`, `docker-compose.yml`, `Caddyfile`, `.dockerignore` y `.env.example` | — |
| Configuración de Compose | `docker compose config -q` (no necesita el demonio) | «pendiente» si no hay CLI |
| Build e inicio reales | `docker build`, `docker compose up` y `GET /api/health` por Caddy | **«pendiente»** con el mensaje exacto de `docker info` si el demonio no responde |
| Hashes de los modelos | `scripts/verify_models.py` contra `models.lock.json` (SHA-256 de los pesos) | — |
| Un solo comando | `scripts/verify.sh` ejecuta lint, pruebas, compilación, E2E y `eval.fase6.run` | — |
| Banco de pruebas en el servidor (6.3) | Repetir Fases 2 a 4 con `BASE` apuntando al servidor | **«pendiente»** (no hay servidor) |
| README probado por una persona ajena (6.4) | Una persona revisora reproduce todo solo con el README | **«pendiente»** (requiere a la persona) |

## Revisión del kit de escucha (2026-10-13, registrada al terminar el kit y antes de puntuar respuestas)

Las reglas de la sección anterior (palabras clave, MOS, bootstrap por oyente, acuerdo) se escribieron antes de construir. Esto documenta los detalles de implementación que se concretaron al construir el kit; **no hay respuestas de personas puntuadas** ni se ajustó nada con resultados:

- **Tamaño:** 24 oraciones del split test × 2 motores = 48 audios, más el 10 % repetido (mínimo 2) = unos 53. Solo entran oraciones de 20 a 140 caracteres con exactamente 3 palabras clave (regla fija) y texto TTS dentro del vocabulario de MMS.
- **Volumen:** todos los audios se igualan en RMS (0,08) sin recortar (pico máximo 0,95), para que el volumen no delate el motor ni sesgue el MOS. La voz sigue siendo reconocible: se declara como limitación.
- **Presentación:** orden aleatorio fijo con semilla; la misma oración con los dos motores nunca va seguida; los repetidos aparecen al menos 10 puestos después del original y con otro nombre de archivo.
- **Respuesta:** el oyente escribe lo que entiende (la oración o las palabras que reconozca) y puntúa la naturalidad. Una palabra clave **acierta** si aparece entre las palabras escritas; el CER de palabra usa la mínima distancia de edición contra ellas.
- **Variante del oyente:** `asháninka`, `ashéninka`, `alto_perene`, `otra` o `no_sabe` (`SUPUESTO-LING`, P3); con menos de 3 oyentes en un grupo, se marca «insuficiente».
- **Estadística:** IC 95 % por *bootstrap de oyentes* (B = 2 000, semilla 20261012); alfa de Krippendorff ordinal, implementado y verificado contra el ejemplo publicado por Krippendorff (2011): 0,743 nominal, 0,815 ordinal y 0,849 de intervalo.
- **Verificación sin personas:** 30 oyentes simulados con acierto 0,85 (MMS) y 0,55 (eSpeak) y MOS 3,6 y 2,2 verdaderos; el kit debe recuperar cada valor dentro del IC 95 % (acierto) o a menos de 0,2 (MOS). Es una prueba del kit, **no** una medición.
- **Seguridad, límite de tasa:** cubeta de fichas por IP con capacidad igual al límite por minuto (1 200 por defecto); cada par (IP, límite) tiene su propia cubeta.
- **Criterio de CSP:** `connect-src` admite `blob:` porque `GLTFLoader` lee las texturas del avatar así; se descubrió al ejecutar la comprobación de Chromium (violaciones de `connect-src blob:` en C4) y se corrigió antes de cualquier medición de despliegue.

# Integración del traductor BiTAM (MejoraEIntegracion, Fase 4)

Definido el 2026-11-02, **antes** de ejecutar `eval.traductor.run`. No evalúa la calidad de la traducción: eso pertenece a la tesis BiTAM (contrato §2 de `PLAN_DESARROLLO.md`). Lo que se mide es la **compatibilidad** de su salida con el pipeline de este sistema (normalización, adaptador MMS y G2P) y la latencia del servicio.

## Material

- **N = 100 oraciones** del split **dev** de AmericasNLP (`dev.es`), con semilla **13** (`random.Random(13).sample`), filtradas a pares con las dos líneas no vacías y SHA-256 verificado. **Nunca el test**: es el de evaluación de BiTAM. El script lo rechaza.
- Referencias asháninka: las mismas líneas de `dev.cni`. Solo se usan para comparar la frecuencia de vocales dobles. No se calcula chrF aquí; la fidelidad por dtype ya está en `traductor_fidelidad_*.json`.
- Servicio BiTAM en la GTX 1060 con fp16 (configuración final de la Fase 1). El backend no se usa: se llama al servicio y a `app.translation` / `Pipeline` directamente.
- Los resultados **no guardan texto del corpus**: solo recuentos, números de línea y hashes.

## Métricas

| Métrica | Definición |
|---|---|
| Latencia | s/oración con una petición por oración (media, p50, p95, tras un calentamiento descartado), y s del lote completo (100 oraciones en una petición troceada por el cliente) |
| Segmentos bloqueados | % de segmentos con `tts_ready = false` tras `Pipeline.process_text` (salida **restaurada**). Se informa también el carácter fuera del vocabulario más frecuente |
| Letras ajenas | % de palabras de la salida con alguna letra fuera de `native_letters` del normalizador (préstamos y nombres que BiTAM copia del castellano) |
| Nombres propios: candidatos | palabras de la fuente con mayúscula inicial fuera del inicio de oración, o siglas (la misma regla que `restaurar_mayusculas`) |
| … copiados | candidatos cuya forma sin tildes ni mayúsculas aparece en la salida cruda |
| … detectados por `classify` | spans `nombre_propio` / `nombre_propio_nativo` en `alignment_map`, **antes** (salida cruda) y **después** (salida restaurada) |
| Vocales dobles | secuencias `aa/ee/ii/oo` por 100 palabras en la salida frente a la referencia `dev.cni` (efecto de la normalización MINEDU 2024 de BiTAM) |
| Salidas vacías | número de oraciones sin traducción |

## Reglas fijadas de antemano

- Una sola ejecución con N y semilla fijos. **No se ajusta nada** (ni la regla de mayúsculas, ni el pipeline, ni el adaptador) después de ver los resultados de esta muestra. Si algo debe cambiar, se documenta como pendiente y se mide con **otra** muestra.
- Si el colapso de vocales dobles afecta a la pronunciación, es un pendiente lingüístico (P1) y no se «corrige» con reglas inventadas.
- La latencia se mide sin otra carga en la GPU ni en la CPU (sin pytest ni E2E en paralelo).

## Limitaciones declaradas de antemano

- Las oraciones del dev de AmericasNLP no son noticias: son frases cortas de dominio general. Sirven para medir compatibilidad, no la experiencia con noticias reales.
- «Detectado como nombre propio» no implica que esté bien pronunciado: la reescritura castellano→asháninka (P2d) sigue siendo `SUPUESTO-LING`.

# Noticias automáticas de TV Perú (NoticiasTVPeru, Fase 3)

Definido el 2026-11-02, **antes** de ejecutar `eval.tvperu.run`. Igual que en la sección anterior, **no evalúa la calidad de la traducción** (contrato §2): mide el comportamiento del ciclo de ingesta con noticias reales y su compatibilidad con el pipeline.

## Material

- **Un ciclo** del lector contra `https://www.tvperu.gob.pe/rss.xml` en el momento de la ejecución, con `max_por_ciclo = 3` (configuración por defecto) y el recorte fijado en la Fase 1 (≤ 12 oraciones y ≤ 2.500 caracteres por noticia).
- Base de datos **temporal** (no toca `data/noticias.db`), servicio BiTAM real (GTX 1060, fp16) y voz `mms_vits` (la del servicio).
- El resultado **no guarda texto** de TV Perú ni de BiTAM: solo URL, recuentos, tiempos y hashes (el contenido no es nuestro, limitación 80).

## Métricas

| Métrica | Definición |
|---|---|
| Ítems | noticias del feed, nuevas, descartadas al registrar (sin texto) |
| Recorte | oraciones y caracteres enviados a BiTAM por noticia (y párrafos originales) |
| Latencia de traducción | s por noticia y s/oración (`BorradorTraduccion.segundos`) |
| Latencia de síntesis | s de `run_batch` por noticia (incluye la carga en frío del modelo en la primera) |
| Duración del ciclo | s de principio a fin (`duracion_s`) |
| Segmentos | por noticia: total, con audio y bloqueados (`tts_ready = false`), y el motivo de bloqueo más frecuente |
| Duración del audio | s de audio por noticia (`total_duration_s` del manifiesto) |

## Reglas fijadas de antemano

- Una sola ejecución; **no se ajusta** el recorte, el parser ni el pipeline después de ver el resultado. Lo que deba cambiar se documenta como pendiente.
- Sin otra carga en GPU ni CPU (sin pytest ni E2E en paralelo); si no se cumple, se declara.
- Si BiTAM o TV Perú no responden, se registra el motivo y la medición queda **pendiente**: nunca se inventan cifras.

## Limitaciones declaradas de antemano

- Tres noticias de un solo día no representan la variedad del feed (temas, nombres propios, cifras).
- Los segmentos bloqueados por nombres propios en castellano dependen de P2d (`SUPUESTO-LING`); un bloqueo es el comportamiento correcto del sistema, no un fallo.

## Revisión tras el primer intento (2026-11-02, antes de repetir)

- **Primer intento** (`eval/results/tvperu_intento1.json`): BiTAM disponible (cuda:0, fp16) y 15 noticias nuevas, pero **0 publicadas**. La primera traducción (una noticia de ≈ 13 oraciones en un lote) superó la espera de 120 s del cliente (`NA_TRANSLATOR_TIMEOUT`, pensada para la Redacción), y las 15 quedaron `pendiente`. La GPU estaba al 100 % y la VRAM llena (6.004 de 6.144 MiB).
- **Cambio (del sistema, no de la medición):** el ciclo de fondo usa su propia espera, `NA_FEED_TRANSLATOR_TIMEOUT = 900 s`. No cambian el recorte, el parser, el pipeline, el material ni las métricas.
- Se repite **una vez** con lo definido arriba. El primer intento se conserva y se informa.

# Traducción en trozos dentro del ciclo de TV Perú (NoticiasTVPeru, Fase 5)

Definido el 2026-11-02, **antes** de ejecutar `eval.tvperu.lotes` y `traductor/fidelidad.py --lote 4`. Se mide si enviar las oraciones a BiTAM en trozos de 4 (`NA_FEED_TRANSLATOR_LOTE=4`) acelera la traducción del ciclo frente a enviar la noticia entera en una petición (comportamiento hasta la Fase 4) y si cambia la fidelidad. **No evalúa la calidad de BiTAM** (contrato §2) y **no** se tocan los parámetros de generación del modelo.

## Antecedente (ensayo exploratorio, no cuenta como medición)

Una noticia del RSS del 2026-11-02 18:00 UTC (13 textos: título y oraciones), enviada una vez en cada configuración:

| Envío | Tiempo |
|---|---|
| de 1 en 1 | 224 s |
| de 2 en 2 | 185 s |
| de 4 en 4 | 160 s |
| todo junto | 255 s |

Entre configuraciones cambiaron de 2 a 3 de las 13 salidas. De este ensayo sale **4** como valor por defecto; el valor queda fijado **antes** de la medición.

## Velocidad (`eval/tvperu/lotes.py` → `eval/results/tvperu_lotes.json`)

- **Material:** las **3 primeras noticias con texto** del RSS de TV Perú descargado una vez al empezar, recortadas igual que en el ciclo (≤ 12 oraciones y ≤ 2.500 caracteres). Se guardan el SHA-256 del RSS y las URL, no el texto.
- **Configuraciones:** `lote = 4` y `lote = 0` (todo junto). Cada noticia se traduce **una vez** con cada una, en orden alternado (noticia 1: 4 y luego 0; noticia 2: 0 y luego 4; noticia 3: 4 y luego 0), tras una traducción de calentamiento que se descarta.
- **Métricas:** s por noticia, s por texto, ahorro relativo por noticia y total (`1 − t4 / t0`), y número de salidas distintas entre las dos configuraciones (comparando hashes).
- Servicio BiTAM en la GTX 1060 con fp16 y sin otra carga.

## Fidelidad (`traductor/fidelidad.py --lote 4` → `eval/results/traductor_fidelidad_float16_lote4.json`)

- Los **mismos 200 pares del dev** (semilla 13) que `traductor_fidelidad_float16.json`, que se envió en lotes de 32 desde el cliente (8 dentro del servicio). **Nunca el test.**
- **Métricas:** chrF++ y chrF frente a esa referencia, y salidas idénticas oración a oración.
- **Criterio fijado de antemano:** se acepta el cambio si la diferencia absoluta de chrF++ es **≤ 0,5 puntos**. Es un umbral pequeño frente al chrF++ de ≈ 26 de BiTAM; como referencia, el cambio bf16→fp16 aceptado en MejoraEIntegracion movió 0,02. Si la supera, se informa y el valor por defecto vuelve a 0.

## Reglas

- Una sola ejecución de cada script. **No se ajusta** el tamaño del trozo después de ver los resultados.
- Si BiTAM no responde, la medición queda **pendiente**. Nunca se inventan cifras.

# Cierre del artefacto v1.0 (rama `feat/cierre-v1`)

## C4 sin conexión tras la primera carga (definido el 2026-12-13, antes de ejecutar la prueba)

- **Motivo.** El artículo afirma que la noticia se ve, se escucha y se lee sin internet, pero la Fase 4 solo
  probó C1–C3 sin red (`fase_4.json`, `offline`: 9 casos). El precaché del Service Worker no incluye
  three, three-vrm ni el VRM. `sw.ts` los guarda en `na-runtime-v1` la primera vez que se piden, y solo
  si en ese momento el SW ya controla la página.
- **Prueba.** `frontend/e2e/avatar-offline.spec.ts`, proyecto `gpu` de Playwright (Chromium con la GPU
  del equipo), servidor `scripts/e2e_server.py` y noticia 1 (3 segmentos con audio). No cambia el código
  de la PWA.
- **Pasos.**
  1. Con red, abrir la lista con el SW registrado y esperar a que controle la página.
  2. En el mismo documento, entrar en C4 de la noticia 1 y esperar `data-avatar-mode="avatar"`. Pulsar
     «Guardar para escuchar sin conexión» y esperar «Guardada».
  3. Comprobar que `na-runtime-v1` contiene el VRM y al menos un fragmento de `three`.
  4. Activar `context.setOffline(true)`.
  5. **Control de que no hay red:** un `fetch` desde la página a una ruta de `/models/` que no está en
     caché debe fallar. Si responde el servidor, la emulación no corta la red del SW y la prueba falla.
  6. Recargar C4 sin red y reproducir la noticia.
- **Criterio (se exigen todos).**
  - En la carga sin red, el avatar queda en modo `avatar` y se registra un único evento `avatar-ok`.
  - El audio se reproduce completo: aparece «Fin de la noticia» y hay 3 eventos `segment-end`.
  - El visor avanza: `viewer.time > 0,5 s`.
  - Sin red no falla ninguna petición, salvo `POST /api/events`, que por diseño se guarda en la cola de
    IndexedDB.
- **Sin GPU** (fuera de esta prueba): el avatar debe degradar a imagen fija y registrar `degradacion`.
  Eso ya lo cubren, con red, `avatar-software.spec.ts` y `avatar-sin-webgl.spec.ts`.
- **Reglas.** Una ejecución de la prueba aislada. Si falla, se informa tal cual: no se relaja el criterio
  ni se tocan los tiempos de espera de las E2E existentes.
- **Revisión (2026-12-13, tras el primer control negativo; la prueba se endurece y no se relaja ningún
  criterio).** La prueba pasó (12,8 s). Después se repitió el mismo flujo borrando `na-runtime-v1` antes de
  cortar la red, y **también pasó**. Chromium sirvió three y el VRM desde su caché HTTP: `/assets/*` lleva
  `immutable` con un año de vigencia, y el VRM tiene `Last-Modified` de octubre, que el navegador toma
  como frescura heurística. Por lo tanto, la prueba no atribuía el resultado al SW. Nuevo paso **3b**:
  antes de cortar la red se borra la caché HTTP del navegador con CDP (`Network.clearBrowserCache`, que no
  toca la Cache Storage del SW). Con ese paso:
  - la prueba debe pasar;
  - el control negativo (borrar también `na-runtime-v1`) debe fallar.

  En el uso real, las dos cachés suman, pero solo la del SW es la que la PWA gestiona de forma explícita.
- **Resultado de la versión estricta (2026-12-13).** **Falla**, pero no por C4: tras recargar sin red, la
  página queda en blanco porque fallan `index-*.js`, `index-*.css` y `preload-helper-*.js`
  (`net::ERR_FAILED`). Esos tres archivos están en el precaché (`na-shell-*`), pero `strategyFor()`
  (`src/sw-logic.ts`) manda todo `/assets/*` a `runtime-cache-first`, que solo consulta `na-runtime-v1`. En la
  primera visita se descargaron antes de que el SW controlara la página, así que nunca entraron en esa
  caché. En cambio, las partes del avatar sí estaban en `na-runtime-v1` (three, three-vrm, el visor y el
  VRM). Es un **defecto del SW que afecta al arranque sin red de todas las condiciones** (limitación 84).
  La prueba sin red de la Fase 4 y la E2E de C3 no lo detectan porque no borran la caché HTTP.
- **Decisión (2026-12-13).** Corregirlo exige cambiar `sw-logic.ts`, código de la PWA que queda fuera del
  alcance autorizado para este cierre. Queda así:
  1. La 1.ª prueba (con la caché HTTP del navegador, como en un teléfono) pasa. Demuestra el
     comportamiento que ve el usuario, pero **no** que lo garantice el SW.
  2. La versión estricta queda en el mismo archivo con `test.fixme`: cuenta como **omitida**, no como
     aprobada, y es la prueba de aceptación de la corrección.
  3. El criterio de esta sección **no se da por cumplido**.
- **Corrección y cierre (2026-12-13, aprobada por el responsable del proyecto; sustituye a la decisión
  anterior).** Ni el criterio ni los tiempos de espera cambian.
  - **Cambio.** `runtimeCacheFirst()` pasa de `sw.ts` a `sw-logic.ts`, con la Cache Storage y `fetch`
    inyectados. Consulta primero el precaché del shell (`na-shell-*`), después `na-runtime-v1` y solo
    entonces la red, y guarda en `na-runtime-v1` lo que baja. Las demás estrategias no cambian.
  - **Prueba unitaria** (`tests/app-logic.test.ts`, 4 casos). La de un asset que solo está en el precaché
    falló antes del cambio (`TypeError: Failed to fetch`: iba a la red) y pasa después.
  - **Versión estricta** (paso 3b, sin `fixme`). **Pasa** (10,2 s), igual que la 1.ª prueba (12,9 s):
    `avatar-offline.spec.ts` da 2 de 2, ninguna omitida.
  - **Ampliación a C1–C3.** `e2e/offline-sw-estricto.spec.ts` aplica el mismo esquema: con red, SW al mando
    y «Guardar»; luego borrar la caché HTTP, cortar la red con su control y recargar. C1 comprueba el
    texto; C2 y C3 reproducen los 3 segmentos. Sin red no falla ninguna petición, salvo `POST /api/events`.
    **Pasan** las 3.
  - **Controles negativos** (ejecuciones temporales, no versionadas):
    1. **Sin la corrección**, desactivada en el código, la versión estricta de C4 y las 3 de C1–C3
       **fallan**: tras recargar sin red la app no arranca (no aparecen `[data-avatar-mode]`, `body` ni
       `play`). La 1.ª prueba, con la caché HTTP, sigue pasando.
    2. **Con la corrección**, la versión estricta de C4 **falla** si se borran también `na-shell-*` y
       `na-runtime-v1`: la recarga da `net::ERR_FAILED`.
    3. **Con la corrección**, la versión estricta de C4 **falla** si solo se quitan del precaché las 3
       entradas `/assets/*` (`index-*.css`, `index-*.js` y `preload-helper-*.js`) y se conserva
       `index.html`: la app no arranca en 60 s. Esos 3 archivos no estaban en `na-runtime-v1`, así que
       el arranque sin red se debe a la consulta del precaché.
  - **Resultado.** El criterio de esta sección **se cumple** en Chromium de escritorio con GPU, y C1–C4 se
    abren sin red solo desde la Cache Storage del SW. **Queda pendiente** comprobarlo en un teléfono.

## M2: bytes reales por minuto frente a video (definido el 2026-12-13, antes de implementar y medir)

**Pregunta.** ¿Cuántos bytes cuesta un minuto de noticia en cada condición (C1–C4) y cuánto se ahorra frente
a distribuir la misma presentación como video? El artículo afirma hoy «≈ 97 % menos que un video 480p
(190 KB frente a 7,5 MB por minuto)», un cálculo sin medir (ROADMAP, M2).

- **Material.** Las 30 pseudo-noticias de la Fase 4 (`eval/fase4/out/static` y `bench.db`; split dev):
  90 segmentos, 69 con audio y 21 bloqueados, 350,6 s de audio. Se guarda una huella SHA-256 del conjunto
  (ruta y tamaño de cada archivo) y el commit. Se mide el audio **actual, sin normalizar la sonoridad**:
  D4 sigue pendiente y, si se implementa, M2 se repite.
- **Unidades.** La duración de cada noticia es su `total_duration_s`, la suma de su audio. La C1 se
  normaliza con esa misma duración. KB = 1 000 B y MB = 10⁶ B. La tasa es KB/min = bytes / 1 000 /
  (duración / 60).
- **Capa 1 · archivos (determinista).** Qué pide cada condición, según `Presentation.tsx`:
  - **C1:** `GET /api/catalog/{id}`.
  - **C2:** `GET /api/catalog/{id}/meta`, `manifest.json` y el Opus de cada segmento con audio.
  - **C3:** lo de C2 y el `seg_NNN.json` de cada segmento con tiempos.
  - **C4:** lo de C3 por noticia y, **una sola vez**, los fragmentos diferidos del avatar (`frontend/dist`)
    y el VRM.

  El audio se cuenta tal cual. El texto (JSON y JS) se cuenta sin comprimir y con gzip de nivel 6 y
  `mtime = 0`, como hace `_Files` en la app; Caddy, que también comprime el texto, puede usar otro nivel.
  Hay una tercera variante, **como sirve la app local**: estáticos de texto con gzip 6 y JSON del API sin
  comprimir; es la que se compara con la capa 2. Los cuerpos del API se piden al servidor de la Fase 4.
  Esta capa no cuenta cabeceras HTTP. **Es la cifra
  principal**, porque modela el despliegue, que comprime todo el texto.
- **Capa 2 · red (Chromium real).** `frontend/scripts/bytes_m2.mjs red` contra `eval.fase4.serve`:
  - **Entorno:** puerto 8766, argumentos de GPU del proyecto `gpu` y un contexto nuevo por condición.
  - **Sin Service Worker** (`?nosw=1`), para que todo el tráfico se vea desde la página. La caché HTTP
    queda activa, así que el avatar se descarga una sola vez.
  - **Recorrido:** se abre la lista (cuenta como arranque, una vez) y luego cada noticia en el mismo
    documento. En C1 se espera al texto; en C2–C4 se reproduce a 1× hasta «Fin de la noticia».
  - **Conteo:** suma de `encodedDataLength` de CDP (`Network.loadingFinished`), que incluye las
    cabeceras. Las respuestas servidas desde la caché del navegador cuentan 0. Se separan el arranque,
    el avatar (una vez), lo de cada noticia y `POST /api/events`, que se informa aparte.
  - **Compresión:** la app local comprime los estáticos de texto (gzip 6), pero no las respuestas JSON
    del API. Caddy no se ejecutó. Si un tramo supera el tiempo de una ejecución, se reanuda por noticia.
- **Capa 3 · video de referencia.**
  - **Nominal (supuesto, no es una medición):**
    - 480p a 1 000 kbps en total, que son los 7,5 MB/min que usa el artículo;
    - 360p a 562 kbps, con los mismos bits por píxel (640×360 frente a 854×480).
  - **Codificado (medición):**
    - **Captura:** la misma narración, con el avatar renderizado en `visor.html` en modo determinista
      (sin parpadeo, mirada ni gestos), encuadre de busto y SwiftShader para que el render se pueda
      reproducir. Las 30 noticias, fotograma a fotograma a 25 fps (`renderAt(t)` por cada segmento con
      audio), con los segmentos seguidos y sin pausas.
    - **Formato:** lienzo cuadrado de **480×480** («480p» = 480 líneas); el 360p sale de escalarlo con
      lanczos a 360×360. Intermedio sin pérdida (FFV1).
    - **Codificación:** libx264, preset `medium`, CRF 23, `yuv420p`, un hilo y banderas `bitexact`. El
      audio es la misma narración, decodificada de los Opus y vuelta a codificar con libopus a 24 kbps,
      mono, en MP4.
    - **Registro:** bytes del MP4, kbps de cada pista y SHA-256 de cada video. La primera noticia se
      codifica dos veces para comprobar que el SHA-256 se repite.
  - **Sesgo declarado:** el lienzo cuadrado y un avatar sin gestos se comprimen mejor que un noticiero
    real de 854×480 con movimiento. El video codificado sale más pequeño de lo normal, así que **el ahorro
    medido es conservador**: no favorece al PVNA.
- **Métricas derivadas** (capa 1 con gzip; la capa 2 valida y se informa al lado).
  - KB/min de C1–C4 y coste único: el avatar (JS diferido + VRM) y el arranque.
  - **Ahorro** = 1 − r_PVNA / r_video, para C2, C3 y C4 frente a cada referencia (480p y 360p, nominal y
    codificado).
  - **Minutos para amortizar el avatar:** m* = avatar / (r_video − r_C4). Si r_video ≤ r_C4, se anota
    «no se amortiza».
  - **Descarga (§3.8):** 3 noticias de 2 min a 256 kbps, con t = 8·S/B. Para C3 y C4, sin y con el
    avatar de la primera vez.
  - **Tasas de Opus y MP3:** Σ bytes · 8 / Σ duración sobre los archivos del material, y la media de
    `opus_kbps` y `mp3_kbps` de los manifiestos.
- **Reglas.**
  - Una ejecución por capa. No se ajustan CRF, preset, resolución ni el material después de ver
    resultados.
  - Si la capa 2 se aparta más de un 10 % de la variante «como sirve la app local» de la capa 1 en alguna
    condición, se informa y se explica antes de usar la cifra.
  - Si el ahorro frente al video codificado es menor que el 97 %, se informa tal cual. Nunca se inventan
    cifras.

### Resultado de M2 (2026-12-13, `eval/results/bytes.json`)

**Ejecución.**
- Una ejecución por capa. C4 en red y el video se reanudaron entre noticias para no pasar de 10 min por
  comando, sin repetir ninguna noticia.
- **Comprobaciones:**
  - en C4 el avatar quedó en modo `avatar` en las 30 noticias;
  - no hubo peticiones canceladas ni fallidas;
  - se capturaron 8 738 fotogramas a 480×480;
  - la doble codificación de la noticia 1 dio el mismo SHA-256.
- **Corrección antes de consolidar:** el clasificador de la capa 2 no reconocía
  `three-vrm.module-*.js` como parte del avatar (33 551 B quedaban en «otros»). Se corrigió con una
  prueba y se volvió a consolidar a partir de las mismas lecturas, sin medir de nuevo.

**KB por minuto de noticia** (350,6 s de audio; KB = 1 000 B):

| Condición | Capa 1 con gzip (despliegue) | Capa 1 como sirve la app local | Capa 2 en Chromium (con cabeceras) |
|---|---|---|---|
| C1 texto | 3,30 | 5,69 | 8,95 |
| C2 voz | 196,55 | 197,21 | 213,69 |
| C3 voz + resaltado | 236,26 | 236,92 | 262,48 |
| C4 voz + resaltado + avatar | 236,26 | 236,92 | 262,48 |

- **Coste único.**
  - **Avatar:** 2 761 332 B (capa 1, con gzip) y 2 767 051 B (capa 2). Se reparte en:
    - JS diferido: 235 360 B con gzip; 931 358 B sin comprimir;
    - VRM: 2 525 972 B.
  - **Arranque del shell:** 31 931 B con gzip. La capa 2 mide 49 842 B, porque además incluye el
    catálogo, el estado del feed y las cabeceras.
  - **Reutilización:** en la capa 2 el VRM se pidió en cada noticia, pero desde la segunda la sirvió la
    caché del navegador (0 B).
- **Validación de la capa 2.**
  - **Desvíos de más del 10 %** frente a la capa 1 «local»: C1 (+57,3 %) y C3/C4 (+10,8 %). C2 queda en
    +8,4 %.
  - **Causa:** las **cabeceras HTTP**, que la capa 1 no cuenta. La diferencia por petición (634 B en C1;
    747 B en C2; 754 B en C3/C4) coincide con las cabeceras que envía la app, medidas aparte:
    - 633 B en el JSON del API;
    - 769 B en un estático con gzip;
    - 787 B en un 206 de audio.

    En los tres casos, 271 B son de la CSP.
  - **Alcance:** las cabeceras pesan más donde los cuerpos son pequeños. Caddy con HTTP/2 (HPACK) las
    comprimiría, pero eso no se midió.
  - **Cifra principal:** se mantiene la capa 1 con gzip, como fija el protocolo.
- **Tasas de audio** (69 segmentos):
  - Opus: 25,21 kbps según los archivos y 26,01 kbps de media en los manifiestos;
  - MP3: 32,41 y 33,37 kbps.
- **Video de referencia:**

  | Referencia | kbps | KB/min | Ahorro C2 | Ahorro C3 / C4 |
  |---|---|---|---|---|
  | 480p nominal (supuesto) | 1 000 | 7 500 | 97,4 % | 96,9 % |
  | 360p nominal (supuesto) | 562 | 4 215 | 95,3 % | 94,4 % |
  | 480p codificado (480×480, CRF 23) | 78,2 (video 50,2) | 586,18 | 66,5 % | 59,7 % |
  | 360p codificado (360×360, CRF 23) | 67,7 (video 39,7) | 507,42 | 61,3 % | 53,4 % |

  SHA-256 de las listas por noticia:
  - 480p: `abf467752064a8bacb195f48e816831c30b7449a8e424b6d06ad11477aa55ae6`;
  - 360p: `b2a5b413a3f613fd4ebccb84d152c02223618f90e355096e0b29ecc3dde11db6`.

  Los SHA-256 de los 60 MP4 están en `bytes.json`.
- **Minutos para amortizar el avatar en C4:**
  - frente a 480p nominal, 0,38 min;
  - frente a 360p nominal, 0,69 min;
  - frente a 480p codificado, **7,89 min**;
  - frente a 360p codificado, **10,18 min**.
- **Descarga (§3.8)** de 3 noticias de 2 min a 256 kbps:
  - C3, y también C4 con el avatar ya en caché: 1,42 MB en **44,3 s**;
  - C4 la primera vez, con el avatar: 4,18 MB en **130,6 s**.
- **Lectura.**
  - El «≈ 97 % menos que un video 480p» del artículo **solo se sostiene frente a la referencia nominal**
    de 1 Mbps.
  - Frente a la misma presentación codificada de verdad, el ahorro por minuto es del **59,7 % en C4**
    (53,4 % frente a 360p) y del 66,5 % en C2. Además, el avatar solo se amortiza tras unos 8–10 min de
    noticias.
  - El video medido es de un avatar sin gestos sobre fondo liso en un lienzo cuadrado, así que su tasa
    es un **límite inferior**: un noticiero real con movimiento pesa más.
  - Por tanto, el ahorro real queda entre estas dos cotas (59,7 % y 96,9 % en C4). El artículo debe citar
    ambas.
- **Alcance:** audio sin normalizar la sonoridad (D4 pendiente) y servidor local sin Caddy. Si se
  implementa D4, M2 se repite.
