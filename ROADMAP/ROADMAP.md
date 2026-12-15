# ROADMAP: del sistema actual a un artefacto digno del artículo y de una revista Q1

> **Fecha:** 2026-12-11 · **Rama de partida:** `mejora` · **Código:** `noticias-ashaninka/`
> **Artículo de referencia:** «Servicio web de noticias en lengua asháninka…» (doc en claude.ai y
> `Servicio web de noticias en lengua asháninka (artículo).docx`), ya ajustado al sistema actual el 2026-12-11.

## 1. Punto de partida

El artículo se reescribió para describir lo que el sistema hace hoy. La cadena completa funciona: TV Perú →
BiTAM → normalización → MMS-VITS con duraciones reales → visemas → PWA sin conexión → avatar sincronizado
con el audio. Lo que falta se reunió en la sección **3.10 Limitaciones y trabajo futuro** del artículo.

Una revista Q1 no publica un sistema solo porque funciona. Pide evidencia de cada afirmación: mediciones
reales, evaluación con personas, comparación con líneas base, estadística preregistrada y un artefacto
reproducible. Este roadmap ordena el trabajo para llegar ahí. Cada ítem dice qué hay que cambiar, dónde, cómo
se verifica y qué sección del artículo actualiza.

### Brechas que este roadmap cierra

| Afirmación del artículo | Situación hoy | Ítems |
|---|---|---|
| Error de sincronía acotado (≤ 33 ms a 30 fps) | Medido solo en el equipo de desarrollo (Fase 3): −10,8 ms sistemático; 26 ms en régimen y 55 ms al arrancar; por clip, no concluyente | M1 |
| Unos 190 KB/min, alrededor de 97 % menos que un video 480p | Calculado, sin medir de punta a punta | M2 |
| Se reproduce en teléfonos Android de gama media (dispositivo objetivo, `PLAN_DESARROLLO.md` §1 y §11.4) | No probado en un teléfono | M3 |
| La tri-modalidad mejora la comprensión | Solo hay simulación (Fase 5) | H3 |
| La voz es inteligible y natural | Kit de escucha listo, sin oyentes | H2 |
| Las reglas lingüísticas son auditables y correctas | Casi todo es `SUPUESTO-LING` | L1–L5 |
| Pensado para conectividad intermitente | Sin descarga automática, sin desalojo, sin verificación | D7–D9 |

## 2. Reglas que no cambian

- **No inventar datos lingüísticos.** Toda regla nueva lleva estado (`validado`, `candidato-corpus`,
  `SUPUESTO-LING`). Los textos de la interfaz en asháninka, el consentimiento y los ítems de comprensión los
  escribe un hablante o el comité de ética, nunca el equipo de desarrollo.
- **Métricas antes de medir.** Cada métrica nueva se define en `docs/metrics.md` antes de la primera corrida,
  con semilla y parámetros. La inteligibilidad se mide solo en el split **test**, sin ajustar nada sobre él.
- **Cifras desde ejecuciones reales.** Todo número del artículo sale de un `eval/results/*.json`.
- **Entornos separados.** BiTAM sigue en `traductor/` con sus propias versiones de bibliotecas.
- **Licencias.** La voz MMS es CC BY-NC 4.0, y un modelo ajustado a partir de ella hereda la restricción. Se
  conservan el aviso de voz sintética y los metadatos de licencia.
- **Docker.** Hasta que se construya de verdad, no se afirma que la imagen funciona (ver R2).

## 3. Tablero

**Tipo:** D = solo desarrollo · P = requiere personas (hablante, lingüista, comité, participantes) ·
M = medición · R = reproducibilidad.
**Prioridad:** A = sin esto no hay artículo Q1 · B = lo fortalece mucho · C = deseable.

| ID | Trabajo | Componente | Tipo | Prioridad | Depende de |
|---|---|---|---|---|---|
| H1 | Aprobación del comité de ética y consentimiento en asháninka | Evaluación | P | A | — |
| H2 | Prueba de escucha: inteligibilidad y MOS | 4 | P | A | H1, L1 |
| H3 | Experimento de comprensión C1–C4 con 64 participantes | 9 | P | A | H1, L4, H4 |
| H4 | 4 noticias revisadas por un hablante e ítems de comprensión | Evaluación | P | A | — |
| H5 | Preregistro del análisis confirmatorio | Evaluación | R | A | H3 (antes de recoger datos) |
| M1 | Completar la medición de sincronía: por clip, latencia de audio y teléfonos | 5, 9 | M | A | M3 |
| M2 | Medir los bytes reales por minuto frente a un video 480p | 6, 7 | M | A | D4 |
| M3 | Rendimiento en teléfonos Android de gama media | 9 | M | A | — |
| M4 | TTFA del modo en vivo dentro de la meta (p95 < 2 s) | 4, 7 | M/D | B | — |
| M5 | Ablación y línea base: eSpeak-NG frente a MMS, y C1–C4 | 4, 9 | M | A | H2, H3 |
| L1 | Alfabeto e inventario fonológico validados (P1) | 3 | P | A | — |
| L2 | Tasa de error de fonemas con léxico de referencia (P5) | 3 | P/M | B | L1 |
| L3 | Validación del mapa de visemas | 5 | P | B | L1 |
| L4 | Reglas de castellano a asháninka (P2d) y numerales | 3 | P | B | L1 |
| L5 | Interfaz y avisos en asháninka (`cni.json`) | 9 | P | B | — |
| L6 | Diseño del avatar con la comunidad | 9 | P | B | H1 |
| D1 | Unicode NFC en la adquisición | 1 | D | C | — |
| D2 | Deduplicación por TF-IDF de notas del mismo día | 1 | D | C | — |
| D3 | División de oraciones largas | 1 | D | C | — |
| D4 | Normalización de sonoridad a −16 LUFS | 6 | D | B | — |
| D5 | Manifiesto con SHA-256 y bytes de cada archivo | 6 | D | B | — |
| D6 | Boletín por fecha con ETag | 7 | D | C | D5 |
| D7 | Verificación de hash en el cliente | 8 | D | B | D5 |
| D8 | Descarga automática al volver la conexión | 8 | D | B | D6 |
| D9 | Desalojo por cuota de almacenamiento | 8 | D | B | — |
| D10 | Subtítulo opcional y en español; repetir oración | 9 | D | C | — |
| D11 | Confianza por oración en BiTAM | 2 | D | B | — |
| D12 | Cola de revisión y glosario | 2 | D/P | C | D11 + decisión del dueño |
| D13 | Factor de velocidad λ configurable | 4 | D | C | — |
| V1 | Ajuste de la voz con un corpus propio | 4 | P/D | C | H1, L1 |
| R1 | Paquete de artefacto con DOI | Todo | R | A | — |
| R2 | Construir y ejecutar Docker de verdad | 7 | R | A | — |
| R3 | Declaración de datos y acuerdo de gobernanza (CARE) | Todo | R/P | A | H1 |

**Ruta crítica.** H1 y H4 dependen de terceros y tardan meses: hay que **pedirlos ya**. Mientras tanto
avanzan en paralelo M1–M3, R1–R2 y los ítems D de prioridad B.

## 4. Fases

### Fase A: medir lo que el artículo afirma (sin personas, 2–3 semanas)

**M1. Error de sincronía audio–boca.**
- *Qué hay:* la Fase 3 (`resumen_fase3.md`, `eval/fase3/sync_estimators.py`, `syncnet.py`) midió sobre 40
  clips en el equipo de desarrollo un desfase sistemático de −10,8 ms (IC 95 %: −18,5 a −2,1) y un total de
  26 ms en régimen y 55 ms al arrancar el audio.
- *Qué falta para un revisor Q1:*
  - El desfase **por clip**: los estimadores de correlación no lo resuelven.
  - La **latencia de salida de audio** de cada dispositivo (`AudioClock.latencyMs`).
  - La medición en **teléfonos reales**.
  - Además, SyncNet no discrimina con este avatar (limitación 29).
- *Cómo:*
  1. Registrar por cuadro, en `frontend/src/avatar/clock.ts` y `viseme-track.ts`, el tiempo del audio y el
     fotograma clave aplicado.
  2. Medir el desfase por clip con captura de pantalla y audio real, o con anotación manual de 10 clips.
  3. Medir la latencia de salida con hardware (micrófono junto al altavoz y la pantalla filmada a alta
     velocidad).
- *Verificación:* se amplía `eval/fase3/` y los resultados van a `eval/results/fase_3_lipsync.json`. La
  métrica nueva se define antes en `docs/metrics.md`.
- *Artículo:* 3.9 (Algoritmo de reproducción) y Novedad.

**M2. Bytes reales por minuto.**
- *Qué:* medir lo que de verdad viaja por la red al reproducir una noticia completa: manifiesto, `seg_NNN.json`
  con la compresión de Caddy, y Opus.
- *Cómo:* un HAR de Playwright sobre 20 noticias del catálogo. La comparación debe ser justa: la misma narración
  con el avatar grabado como video 480p H.264 con ffmpeg a una tasa típica, y también a 360p.
- *Verificación:* `eval/fase6/bytes.py` → `eval/results/bytes.json` con KB/min por modalidad.
- *Artículo:* Novedad (el 97 %), 3.6 y 3.8 (tiempo de descarga).

**M3. Teléfonos Android de gama media.**
- *Qué hay:* la Fase 3 midió 60 fps con GPU (también con la CPU 4× más lenta) y solo 17–18 fps sin GPU, en
  el equipo de desarrollo. No se probó en un Android. Hay que probarlo en dos o tres teléfonos Android
  reales de **gama media**, el dispositivo objetivo del plan (§1 y §11.4); hay que anotar modelo, RAM y
  versión de Chrome. Un teléfono de gama baja sirve solo como prueba adicional de estrés: no se afirman
  60 fps en gama baja sin esa medición.
- *Cómo:* medir fps del avatar, tiempo hasta el primer cuadro, memoria, cuántas veces se activa la imagen
  fija (`degradation.ts`) y consumo de batería en 10 minutos.
- *Verificación:* `eval/fase4/dispositivos.json` con el protocolo en `docs/metrics.md`.
- *Artículo:* 3.9 y Discusión.

**M4. TTFA del modo en vivo.**
- *Qué:* hoy el p95 es 2,32 s en C1 y 5,0 s en C4 (`eval/results/fase_2.json`), y la meta era menos de 2 s.
  Hay que bajarlo o declarar que el modo en vivo es secundario.
- *Cómo:* sintetizar primero la oración inicial con prioridad, precalentar el pool de instancias y revisar
  `NA_TORCH_THREADS`/`NA_TTS_WORKERS`.
- *Verificación:* `python -m eval.rtf_ttfa.bench all`.
- *Artículo:* 3.4 (Eficiencia) y 3.7.

**M5. Líneas base y ablación.** La comparación de condiciones C1–C4 es en sí la ablación de modalidades.
Además se añade una línea base de voz: eSpeak-NG frente a MMS en inteligibilidad y MOS, con el mismo kit de
H2. Sin línea base, un revisor Q1 no puede saber cuánto aporta MMS.

### Fase B: cerrar brechas de desarrollo (sin personas, 3–4 semanas)

Cada ítem lleva pruebas en `backend/tests` o `frontend/tests`, y `scripts/verify.sh` debe pasar.

| ID | Cambio | Dónde | Criterio de aceptación |
|---|---|---|---|
| D1 | `unicodedata.normalize("NFC", …)` sobre titular y cuerpo | `backend/app/feed/tvperu.py` | Prueba con texto NFD de la fixture |
| D2 | TF-IDF con similitud del coseno (stdlib, sin dependencias nuevas) contra los `FeedItem` del mismo día; umbral θ en `.env.example` | `backend/app/feed/servicio.py` | Dos notas casi iguales: la segunda queda `duplicado` |
| D3 | Dividir oraciones de más de L_max palabras en comas o conjunciones; desactivado por defecto porque cambia la segmentación del corpus | `backend/app/pipeline/segment.py` | No altera el corpus cuando está apagado |
| D4 | Normalización a −16 LUFS (ffmpeg `loudnorm` en dos pasadas) antes de codificar; el objetivo de LUFS entra en la clave de caché | `backend/app/audio.py`, `batch/service.py` | Sonoridad medida dentro de ±1 LU |
| D5 | El manifiesto declara `sha256` y `bytes` de cada audio y de cada `seg_NNN.json`; actualizar el JSON Schema | `batch/manifest.py`, `docs/manifest.schema.json` | El esquema valida y el hash coincide con el archivo |
| D6 | `GET /api/boletines/{fecha}` con ETag y 304, más `Cache-Control` corto en Caddy | `backend/app/api/catalog.py`, `Caddyfile` | 304 si no cambió |
| D7 | Antes de marcar una noticia como disponible, el cliente comprueba cada archivo con `crypto.subtle.digest` | `frontend/src/app/offline.ts`, `sw.ts` | Un archivo alterado no queda disponible |
| D8 | Con el evento `online` y el boletín del día, descargar en segundo plano lo que falte (Background Sync si existe) | `frontend/src/app/offline.ts`, `App.tsx` | Prueba E2E con red cortada y luego restaurada |
| D9 | Desalojo de lo menos reciente según `navigator.storage.estimate()` y una cuota configurable | `frontend/src/sw.ts` | La caché no pasa de la cuota en la prueba |
| D10 | Mostrar u ocultar el subtítulo; subtítulo en español por oración (BiTAM traduce oración por oración, así que la correspondencia es 1:1); repetir la oración además del párrafo | `Presentation.tsx`, `player.ts`, datos del feed | Sin efecto en el experimento: allí el control queda bloqueado |
| D11 | El servicio BiTAM devuelve la log-probabilidad media por token (`output_scores`) y el backend la guarda por oración | `traductor/servidor.py`, `backend/app/translation/` | Se mide en dev la correlación con el chrF por oración |
| D12 | Cola de revisión según la confianza y glosario de validadores. **Requiere decisión del dueño**: la PWA quitó a propósito las pantallas de traducción | backend primero | Solo con aprobación explícita |
| D13 | `NA_TTS_SPEAKING_RATE` → `length_scale`, documentada en `.env.example` | `pipeline/tts/mms_vits.py`, `config.py` | La prueba de `.env.example` pasa |

La protección de entidades con marcadores ⟨E1⟩ **no** se recomienda sin experimento previo: NLLB con LoRA
puede romper los marcadores. Si se intenta, se mide el chrF++ en **dev** con y sin marcadores, y solo se
adopta si no empeora.

### Fase C: validación lingüística (con hablantes y lingüista; empezar ya, en paralelo)

| ID | Qué entrega la persona experta | Qué cambia en el repo |
|---|---|---|
| L1 | Alfabeto oficial e inventario fonológico (P1/P7), incluidas las vocales largas | `orthography_variants.yaml`, `g2p/rules/inventory.yaml` pasan a `validado`; el G2P emite fonemas y no grafemas |
| L2 | Léxico de referencia de unas 500 palabras del split test (P5; la muestra ya está en `eval/fase1/p5_sample.csv`) | Implementar el PER en `eval/fase1/` y reportarlo |
| L3 | Revisión del mapa grafema→visema | `pipeline/viseme/resources/map.yaml` validado (cambia su SHA-256) |
| L4 | Reglas de castellano a asháninka (P2d) y lectura de números | `es_to_cni_phonology.yaml` (hoy vacío) y `numerals_cni.yaml`; menos segmentos bloqueados |
| L5 | Traducción de la interfaz y de los avisos | `frontend/src/app/i18n/cni.json` |
| L6 | Apariencia, vestimenta y rasgos del avatar, decididos con la comunidad | Nuevo VRM, verificado por hash en `init.sh` |

### Fase D: evaluación con personas (el núcleo del artículo Q1, 3–6 meses)

**H1. Comité de ética.**
- *Qué se presenta:* protocolo, consentimiento (texto y audio en asháninka, escritos por un hablante), manejo
  de datos y compensación.
- *Qué cambia en el repo:* se reemplazan los marcadores `PENDIENTE-COMITE-ETICA` de `ExperimentFlow.tsx`.

**H2. Prueba de escucha.**
- *Base:* el kit `eval/listening/inteligibilidad_mos` ya existe.
- *Inteligibilidad:* tasa de error de caracteres y de palabras de lo que los oyentes transcriben, solo sobre
  el split test.
- *MOS:* naturalidad en escala de 1 a 5, con al menos 20 oyentes hablantes.
- *Condiciones:* MMS, eSpeak-NG y, si existe, una grabación humana como referencia superior.
- *Artículo:* 3.4 y una sección de Resultados.

**H3. Experimento de comprensión.**
- *Diseño:* intra-sujeto C1–C4 con cuadrado de Williams, ya implementado en la Fase 5.
- *Tamaño:* el análisis de potencia de `resumen_fase5.md` pide **64 participantes** para potencia 0,80 con
  d = 0,5. Con 32 la potencia es solo 0,575.
- *Antes de reclutar:* un piloto con 4 a 8 personas (`NA_EXPERIMENT_PILOTO=true`; el piloto no entra al
  análisis).
- *Análisis:* `python -m eval.fase5.analysis DIR` sobre la exportación real. Ese es el resultado principal
  del artículo.

**H4. Material.** Cuatro noticias revisadas por un hablante (P4), preferiblemente sin segmentos bloqueados, e
ítems de comprensión escritos por un hablante en `resources/questionnaire.yaml`.

**H5. Preregistro.** Publicar en OSF las hipótesis, el modelo mixto, las exclusiones y el N antes de recoger
datos. Se parte del plan que ya está en `docs/metrics.md`.

### Fase E: voz propia (opcional, alto costo)

**V1. Ajuste de la voz.**
- *Datos:* grabar de 2 a 5 horas de un hablante con consentimiento informado.
- *Método:* ajustar MMS-VITS ampliando el vocabulario con los segmentos propios del asháninka.
- *Evaluación:* comparar con el modelo base en H2.
- *Licencia:* el resultado sigue siendo no comercial (hereda CC BY-NC 4.0).
- *Cuándo hacerlo:* solo si H2 muestra que la voz actual limita la comprensión.

### Fase F: reproducibilidad y publicación (2 semanas, en paralelo con la Fase D)

**R1. Paquete del artefacto.**
- *Contenido:* código con licencia, `models.lock.json`, semillas, `eval/results/*.json`, scripts que regeneran
  cada tabla y figura, y un README de reproducción.
- *Publicación:* archivarlo en Zenodo con DOI.
- *Qué no se incluye:* los pesos de BiTAM (CC BY-NC, no redistribuibles); el paquete explica cómo
  obtenerlos.

**R2. Docker real.** Ejecutar `docker compose --profile setup run --rm setup && docker compose up -d --build`,
correr `scripts/verify.sh` contra el contenedor y guardar el registro. Hoy la imagen solo está validada de
forma estática.

**R3. Datos y gobernanza.**
- *Declaración de datos:* origen del corpus AmericasNLP, licencias y variante dialectal.
- *Acuerdo CARE:* quién controla los datos de los participantes y cómo se devuelven los resultados a la
  comunidad.

## 5. Qué hace a la evaluación aceptable en una revista Q1

| Exigencia típica de un revisor Q1 | Cómo se cubre |
|---|---|
| Afirmaciones respaldadas por mediciones | M1–M4 sustituyen cifras calculadas por medidas |
| Evaluación con usuarios reales de la población objetivo | H2 y H3 con hablantes de asháninka |
| Líneas base y ablaciones | M5: eSpeak-NG frente a MMS; C1–C4 como ablación de modalidades |
| Estadística sólida | Modelo mixto, tamaños de efecto con intervalos, N por potencia, preregistro (H5) |
| Reproducibilidad | R1 y R2: DOI, scripts, semillas, Docker probado |
| Ética y gobernanza indígena | H1 y R3; avisos de contenido sintético ya implementados |
| Amenazas a la validez | Nueva sección: traducción no revisada, voz con licencia no comercial, una variante dialectal, tamaño de muestra, efecto novedad |
| Limitaciones honestas | Sección 3.10, actualizada al cerrar cada ítem |

**Revistas candidatas** (verificar el cuartil en SJR o JCR al momento de enviar; varía por año y área):
*Computer Speech & Language*, *Language Resources and Evaluation*, *IEEE/ACM Transactions on Audio, Speech,
and Language Processing*, *International Journal of Human-Computer Studies*. La elección decide el énfasis:
lenguaje y habla (H2, L1–L4) o interacción persona-computadora (H3, M3).

## 6. Mapa de ítems a secciones del artículo

| Sección del artículo | Ítems que la actualizan |
|---|---|
| 3 Idea general, Funcionamiento y Novedad | M1, M2, M3, M5 |
| 3.1 Adquisición | D1, D2, D3 |
| 3.2 Traducción | D11, D12 |
| 3.3 Normalización | L1, L2, L4 |
| 3.4 Síntesis | M4, D13, V1, H2 |
| 3.5 Línea de tiempo | L3, M1 |
| 3.6 Empaquetado | D4, D5, M2 |
| 3.7 Servicio web | D6, R2 |
| 3.8 Caché | D7, D8, D9 |
| 3.9 Reproductor | D10, L5, L6, M3 |
| 3.10 Limitaciones | Se reduce con cada ítem cerrado |
| Secciones nuevas: Evaluación, Resultados, Discusión, Amenazas a la validez | H2, H3, H5, M1–M5, R3 |

## 7. Definición de terminado (por ítem)

1. La métrica o el comportamiento está definido en `docs/metrics.md` o en la documentación del componente
   antes de implementarse.
2. Hay pruebas (pytest, vitest o E2E) y `scripts/verify.sh` pasa.
3. Las cifras están en `eval/results/*.json` y se regeneran con un comando.
4. Se actualizaron `docs/limitations.md`, la sección del artículo correspondiente y la tabla 3.10.
5. Los ítems de tipo P tienen la constancia de la persona experta: nombre del rol, fecha y estado `validado`
   en el YAML correspondiente.
