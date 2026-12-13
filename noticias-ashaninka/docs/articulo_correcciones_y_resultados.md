# Guía de correcciones y resultados verificados para el artículo

**Fecha:** 2026-12-13. **Rama:** `feat/cierre-v1`, que parte de `mejora` (`9644a`).
**Artículo:** `Servicio web de noticias en lengua asháninka (artículo).docx`, en la raíz del repo.

El `.docx` **no se modificó**: su SHA-256 sigue siendo
`be5f11721fc247c7cfe9c3ced3127aa2f6be2daaa16bb73417ac91f4b96d68a4`. Todo lo que hay aquí son propuestas
para que los autores las copien al artículo.

## Cómo leer esta guía

- **Bloque A:** texto de reemplazo para las 19 discrepancias de la auditoría del 2026-12-13, más la fila
  «7. Servicio web» que falta en la tabla de limitaciones (§3.10). Cada entrada da su ubicación, el texto
  actual (citado), el texto propuesto y la evidencia.
- **Bloque B:** tablas de resultados con el archivo y la clave de donde sale cada cifra.
- **Bloque C:** lista de correcciones editoriales.

En las tablas, cada cifra lleva uno de estos estados:

| Estado | Significado |
|---|---|
| **Medido (desarrollo)** | Ejecución real en el equipo de desarrollo (B.0), con el archivo de resultados indicado. |
| **Simulado** | Participantes u oyentes sintéticos con valores verdaderos conocidos. Sirve para comprobar que el análisis funciona; **no es un resultado con personas**. |
| **Pendiente (campo)** | Necesita personas, dispositivos o infraestructura que no hubo. **No se informa ninguna cifra.** |

Las cifras de este documento salen tal cual de `eval/results/*.json`. Los redondeos son a la cifra
significativa que usa el artículo.

---

## Bloque A · Textos de reemplazo

### A1 · §3 «Novedad»: dispositivos objetivo

- **Actual:** «…y la posibilidad de reproducción en teléfonos de gama baja sin GPU dedicada.»
- **Propuesto:** «…y la reproducción en teléfonos Android de gama media, que queda por verificar en
  dispositivos reales. En equipos sin aceleración gráfica suficiente, el reproductor cambia el avatar por
  una imagen fija y mantiene la voz y el texto resaltado.»
- **Evidencia:**
  - El dispositivo objetivo es la gama media (PLAN §11.4).
  - Los 60 FPS se midieron con una RTX 3060 Ti (`fase_4.json`, `criterios.fps_60_c4_con_gpu`).
  - Con render por software el sondeo da 12,9 FPS y degrada a imagen fija (`fase_4.json`, `degradacion`).
  - El teléfono real sigue pendiente (`fase_4.json`, `criterios.android_gama_media_real`).

### A2 · §3.9 «Finalidad»

- **Actual:** «…con controles sencillos y en dispositivos de gama baja.»
- **Propuesto:** «…con controles sencillos, en teléfonos de gama media y, sin aceleración gráfica, con una
  imagen fija en lugar del avatar.»
- **Evidencia:** la misma que A1.

### A3 · §3 «Novedad»: consumo de datos frente a video

- **Actual:** «…un consumo de datos alrededor de 97 % menor que el de un video de 480p de igual duración
  (unos 190 KB de audio Opus frente a 7,5 MB por minuto)…»
- **Propuesto:** «…un consumo de datos menor que el de un video de igual duración. Con el texto
  resaltado, una noticia cuesta 236 KB por minuto (audio Opus más archivos de tiempos, con gzip). La
  primera vez que se usa el avatar se suman 2,76 MB, que se descargan una sola vez. Frente a una
  referencia nominal de 480p a 1 Mbps (7,5 MB/min), el ahorro es del 96,9 %. Frente a la misma
  presentación grabada y codificada en H.264, que pesa 586 KB/min en 480p y 507 KB/min en 360p, el ahorro
  es del 59,7 % y del 53,4 %. En este último caso, el avatar se amortiza tras unos 8 a 10 minutos de
  noticias.»
- **Evidencia:** `eval/results/bytes.json` (M2): `kb_min_pvna_gzip`, `referencias_kb_min`, `ahorro` y
  `minutos_para_amortizar_avatar_C4`. El protocolo está en `docs/metrics.md`, «M2».
- **Nota para la discusión:** el video medido es un avatar sin gestos sobre fondo liso, así que su tasa
  es un límite inferior. El ahorro real frente a un noticiero en video queda entre 59,7 % y 96,9 %.

### A4 · §2.8, Tabla 1: fila «Propuesta», columna «Evaluación con hablantes»

- **Actual:** «Comprensión».
- **Propuesto:** «Comprensión (diseñada; pendiente)». Añadir al pie de la tabla: «En la propuesta, la
  evaluación con hablantes está diseñada (cuadrado latino de Williams, análisis validado con
  participantes simulados), pero no se ha ejecutado».
- **Evidencia:** `fase_5.json`, `criterios`. Se cumplen 13 de 18 criterios, todos en simulación. Siguen
  pendientes `consentimiento_comite`, `items_comprension_hablante`, `noticias_revisadas_p4`,
  `piloto_con_personas` y `escucha_mos_inteligibilidad`.

### A5 · §3 «Funcionamiento»: uso sin conexión

- **Actual:** «Así, el hablante ve, escucha y lee la noticia en su lengua aunque en ese momento no
  disponga de internet.»
- **Propuesto:** «Una vez abierta o guardada con conexión, la noticia se abre y se reproduce sin internet
  en las cuatro condiciones, avatar incluido, solo desde la caché del service worker, sin depender de la
  caché del navegador. Así lo verifican pruebas de extremo a extremo en Chromium de escritorio. Falta
  comprobarlo en teléfonos.»
- **Evidencia:**
  - `fase_4.json`, `offline`: C1–C3, 9 casos, con la caché HTTP del navegador.
  - `frontend/e2e/offline-sw-estricto.spec.ts` (C1–C3) y `frontend/e2e/avatar-offline.spec.ts` (C4):
    pasan sin la caché HTTP, solo con la Cache Storage del SW.
  - Controles negativos: sin la corrección, las cuatro pruebas estrictas fallan. La de C4 también falla
    si se borran las cachés del SW o solo los `/assets/*` del precaché.
  - `docs/limitations.md`, limitación 84 (corregida el 2026-12-13), y `docs/metrics.md`, «C4 sin conexión
    tras la primera carga».

### A6 · §3.7 «Proceso y estructura»: despliegue

- **Actual:** «El servicio es una aplicación FastAPI preparada para desplegarse con Docker detrás del
  proxy Caddy, que gestiona HTTPS y comprime solo las respuestas de texto, nunca el audio.»
- **Propuesto:** «El servicio es una aplicación FastAPI con artefactos de despliegue para Docker detrás
  del proxy Caddy, configurado para gestionar HTTPS y comprimir solo las respuestas de texto, nunca el
  audio. Los artefactos se validaron con pruebas automáticas y con `docker compose config`. La
  construcción de la imagen y el HTTPS con un dominio real quedan pendientes.»
- **Evidencia:**
  - `fase_6.json`, `criterios`: `docker_compose_config` se cumple; `docker_build_y_arranque` y
    `https_real_dominio` están pendientes.
  - `docs/limitations.md`, limitaciones 59 y 65.

### A7 · §3.7, Tabla 4: caché del audio

- **Actual:** «Inmutable, vigencia de un año».
- **Propuesto:** «Inmutable, vigencia de un año (cabecera que añade Caddy en el despliegue). El servidor de
  la aplicación por sí solo la sirve con ETag.»
- **Evidencia:**
  - `Caddyfile`, línea 45 (`header_down Cache-Control "public, max-age=31536000, immutable"`), nunca
    ejecutado.
  - `backend/app/main.py`: `_PwaFiles` pone `immutable` solo a `assets/`; el audio no lleva
    `Cache-Control`.

### A8 · §3.7: síntesis en vivo

- **Actual:** «Como alternativa al modo por lotes, una ruta de síntesis en vivo genera el audio de una
  noticia aún no procesada y lo entrega oración por oración en un flujo NDJSON.»
- **Propuesto:** añadir al final: «Solo el modo por lotes cumple la meta de latencia: hasta el primer
  audio tarda 13,3 ms en el p95, y 73,5 ms en un perfil móvil simulado. En vivo, con un solo cliente, el
  p95 es de 2,32 s en el servidor, por encima de la meta de 2 s, así que esa ruta queda como respaldo.»
- **Evidencia:**
  - `fase_4.json`, `criterios.ttfa_p95_menor_2s_por_lotes`.
  - `fase_2.json`, `ttfa_ms.bajo_demanda_servidor.c1.p95` = 2323,4 ms y `metas.ttfa_p95_menor_2s_c1` =
    `false`.

### A9 · §3.1 y §3.7: «operador» y consulta agregada

- **Actual §3.1:** «…con el intervalo que fija el operador…».
- **Propuesto:** «…con el intervalo que se fija en el panel de la aplicación…».
- **Actual §3.7:** «…y se consultan de forma agregada, en coherencia con los principios de gobernanza de
  datos indígenas [20].»
- **Propuesto:** «…y se consultan de forma agregada. En esta versión la interfaz no tiene
  autenticación: cualquier cliente puede leer el resumen de eventos, exportar los datos del experimento o
  cambiar el intervalo de adquisición. Antes de publicarla en el territorio habrá que restringir esas
  rutas, en coherencia con los principios de gobernanza de datos indígenas [20].»
- **Evidencia:** `docs/limitations.md`, limitaciones 67 y 77 (QuitarAdmin). `test_docs_fase6.py`
  comprueba que ninguna ruta responde 403.

### A10 · §3.10, tabla de limitaciones: falta el componente 7

- **Fila nueva**, entre «6. Empaquetado» y «8. Caché»:

  | Componente | Pendiente | Qué hace falta |
  |---|---|---|
  | 7. Servicio web | Construcción y arranque de la imagen Docker; HTTPS con dominio real; repetir las mediciones en el servidor desplegado; autenticación de las rutas de escritura y exportación; síntesis en vivo con primer audio en menos de 2 s | Servidor y dominio; desarrollo |

- **Fila «8. Caché»:** añadir a «Pendiente»: «comprobar en teléfonos el uso sin conexión, que en
  Chromium de escritorio ya funciona solo desde la caché del service worker».
- **Evidencia:**
  - `fase_6.json`, `criterios`: `docker_build_y_arranque`, `https_real_dominio` y
    `banco_en_servidor_6_3` están pendientes.
  - `fase_2.json`, `metas.ttfa_p95_menor_2s_c1` = `false`.
  - Limitaciones 59, 65 y 77, y la 84, corregida el 2026-12-13.

### A11 · §3.4 «Algoritmo»: alternativa de síntesis

- **Actual:** «Como alternativa puede usarse FastSpeech 2 (Ren et al., 2021) con el vocodificador
  HiFi-GAN (Kong et al., 2020)…»
- **Propuesto:** «Como línea base se implementó eSpeak-NG, un sintetizador por reglas. En el split de
  prueba su tasa de error de caracteres (CER) automática fue de 0,229, frente a 0,052 del modelo MMS.
  FastSpeech 2 (Ren et al., 2021) con HiFi-GAN (Kong et al., 2020) es una alternativa neuronal no
  implementada…»
- **Evidencia:** `fase_2.json`, `inteligibilidad_cer_test`: `espeak_ng.cer` = 0,2291 y `mms_vits.cer` =
  0,0516.

### A12 · §3.4 «Finalidad»: voz inteligible y natural

- **Actual:** «Generar la narración en asháninka con una voz inteligible y natural…»
- **Propuesto:** «Generar la narración en asháninka con una voz que se pretende inteligible y natural.
  Como indicador automático, el reconocimiento de voz transcribe el audio con un CER de 0,052 (IC 95 %:
  0,046–0,057) en el split de prueba. La inteligibilidad y la naturalidad percibidas se medirán con
  hablantes…»
- **Evidencia:** `fase_2.json`, `inteligibilidad_cer_test.mms_vits`. La escucha con personas está
  pendiente (`fase_6.json`, `criterios.escucha_real_5_7`; limitación 69).

### A13 · §3 «Novedad» y §3.9: cota de sincronía frente a lo medido

- **Actual (§3 Novedad):** «…un error de sincronía labial acotado por el redondeo al cuadro de animación
  (como máximo unos 33 ms a 30 cuadros por segundo)…»
- **Propuesto:** «…un error de sincronía labial pequeño y conocido, porque los tiempos no se estiman: en
  régimen, el redondeo al cuadro lo acota a unos 33 ms a 30 cuadros por segundo; al arrancar el audio se
  suma el error del reloj del navegador…»
- **Actual (§3.9):** «…fue de 26 ms en régimen y de 55 ms al arrancar el audio.»
- **Propuesto (§3.9):** añadir: «Los 55 ms del arranque superan la cota por cuadro, pero quedan dentro del
  criterio de 80 ms fijado antes de medir. Por clip, la medición resultó no concluyente. El resaltado del
  texto, medido sobre 30 noticias, se desvía como máximo 15,9 ms (|p95|) del reloj del audio.»
- **Evidencia:**
  - `fase_3.json`, `criterios`: `desfase_total_regimen_ms` = 26,0; `desfase_total_con_arranque_ms` =
    55,1; `desfase_por_clip` = «no concluyente».
  - `fase_4.json`, `criterios.desfase_resaltado_p95_le_80ms` (15,91 ms).

### A14 · §3.3 «Adaptación al sintetizador»: estado de las reglas

- **Actual:** «…salvo en las notas automáticas de TV Perú, donde una tabla provisional de 18 reglas permite
  que la voz los lea.»
- **Propuesto:** «…salvo en las notas automáticas de TV Perú, donde una tabla provisional de 18 reglas,
  todas pendientes de validación lingüística, permite que la voz los lea. La tabla oficial sigue vacía
  hasta que la revise un lingüista, y esas notas automáticas quedan excluidas del experimento.»
- **Evidencia:** `normalize/resources/es_to_cni_provisional.yaml` tiene 18 entradas en `SUPUESTO-LING`;
  `es_to_cni_phonology.yaml` está vacío. Limitaciones 46 y 83; el commit `4ee45` excluye las notas del
  piloto.

### A15 · §3.6 «Codificación»: tasas de Opus y MP3

- **Actual:** «…en mono con un objetivo de 24 kbps; la tasa medida fue de 25,8 kbps. Se genera además un
  MP3 de respaldo (33,4 kbps medidos)… se obtienen unos 190 KB por minuto en Opus.»
- **Propuesto:** «…en mono con un objetivo de 24 kbps. Sobre las 69 oraciones con audio del material de
  evaluación, la tasa medida fue de 25,2 kbps (suma de bytes entre suma de duraciones; la media por
  archivo es 26,0 kbps). El MP3 de respaldo da 32,4 kbps. Con esa tasa salen unos 189 KB por minuto de
  audio Opus.»
- **Evidencia:** `bytes.json`, `tasas_audio`: `opus.kbps_archivos` 25,21, `opus.kbps_media_manifiestos`
  26,01 y `mp3.kbps_archivos` 32,41. Hasta M2, `fase_2.json`, `codificacion` decía «no_medido».

### A16 · §3.8: ejemplo del tiempo de descarga

- **Actual:** «…tres noticias de dos minutos ocupan unos 1,14 MB y se descargan en cerca de 36 s con una
  conexión de 256 kbps…»
- **Propuesto:** «…tres noticias de dos minutos con texto resaltado (audio y archivos de tiempos) ocupan
  unos 1,42 MB y se descargan en cerca de 44 s con una conexión de 256 kbps. La primera vez que se usa el
  avatar se suman 2,76 MB, que se descargan una sola vez: en total, unos 131 s…»
- **Evidencia:** `bytes.json`, `descarga_3_8`: C3 1 417 560 B → 44,3 s; C4 la primera vez 4 178 892 B →
  130,6 s.

### A17 · §3 «Fundamentos»: preentrenamiento de MMS — **VERIFICAR en Pratap et al. (2024)**

- **Actual:** «El PVNA emplea un modelo de este tipo, el de asháninka del proyecto MMS (Pratap et al.,
  2024), preentrenado sobre más de mil lenguas…»
- **Para verificar:** según la lectura de la auditoría, en MMS el preentrenamiento sobre más de mil lenguas
  es el de wav2vec 2.0, que se usa para reconocimiento. Los modelos de síntesis serían VITS entrenados por
  separado para cada lengua. **No se puede confirmar desde el repositorio:** hay que leer la sección de
  síntesis del artículo original antes de cambiar el texto.
- **Propuesto (si se confirma):** «El PVNA emplea el modelo de síntesis de asháninka del proyecto MMS
  (Pratap et al., 2024), que entrenó voces para más de mil lenguas con datos escasos por lengua; su ajuste
  con datos propios queda como trabajo futuro.» En ese caso, conviene revisar también si el párrafo sigue
  sirviendo de ejemplo de transferencia entre lenguas.
- **Evidencia:** ninguna en el repo. Ver el Bloque C.

### A18 · Encabezado y estructura

- **Actual:** línea «Dec 11, 2026 · @marc» bajo el título; el cuerpo empieza en «2. Trabajos
  relacionados».
- **Propuesto:** borrar esa línea, que es un residuo de exportación. Añadir Resumen, 1. Introducción,
  4. Resultados, 5. Discusión y 6. Conclusiones. Para Resultados, el Bloque B da las cifras.
- **Evidencia:** extracción del `.docx`, párrafos 1–3.

### A19 · Referencias técnicas sin citar y número que falta

- **Actual:** la lista complementaria incluye Gorman (2016), Mohri (1997) y Wu et al. (2016), que no se
  citan en el texto. La numeración del corpus salta del [26] al [28].
- **Propuesto:** retirarlas o citarlas donde correspondan (ver el Bloque C). Cubrir la [27] o renumerar.
- **Evidencia:** el texto del `.docx` no contiene esas citas. En las referencias numeradas falta la [27].
  El código no usa Pynini ni transductores de estados finitos.

---

## Bloque B · Resultados verificados

### B.0 Entorno de medición

| Elemento | Valor | Fuente |
|---|---|---|
| Equipo de desarrollo | Intel Family 6 Model 151 (12 hilos), 15,8 GB de RAM, Windows 11 (build 26200/26300) | `fase_2.json`, `hardware`; `fase_4.json`, `hardware` |
| GPU (Fases 3–4, M2) | NVIDIA RTX 3060 Ti (ANGLE D3D11) | `fase_4.json`, `hardware.gpu_chromium` |
| Navegador | Chromium 156.0.8078.4, con Playwright 1.64.0 | `fase_4.json`, `navegador` |
| Corpus | AmericasNLP es–cni: train 3 883, dev 883 y test 1 003 oraciones | `fase_1.json`, `corpus` |

### B.1 Fase 1: texto (commit `eadad12`)

| Métrica | Valor | Estado | Fuente |
|---|---|---|---|
| Hipótesis ortográfica elegida para MMS | H1; CER canónico 0,0586 (IC 95 % 0,0509–0,0664), frente a 0,1499 sin adaptador (H0) | Medido (desarrollo, dev) | `fase_1.json`, `ortografia_mms` |
| Segmentos listos para síntesis (dev) | 83,44 % | Medido (desarrollo) | `fase_1.json`, `dev.segmentos_listos_tts_pct` |
| Reglas de normalización | 39: 7 validadas, 20 candidatas del corpus y 12 supuestos | Recuento | `fase_1.json`, `reglas` |
| Latencia p95 por documento | segmentación 0,014 ms; normalización 0,374 ms; adaptador 0,499 ms; G2P 0,095 ms | Medido (desarrollo) | `fase_1.json`, `latencia_ms` |
| Cobertura de pruebas del pipeline | 98,72 % | Medido | `fase_1.json`, `cobertura_tests_pct` |
| PER del G2P y reescritura aceptada | — | **Pendiente (hablante, P5)** | `fase_1.json`: `g2p_per` y `reescritura_aceptada_pct` |

### B.2 Fase 2: síntesis (commit `965c822`)

| Métrica | Valor | Estado | Fuente |
|---|---|---|---|
| RTF de MMS (n = 100, 4 hilos) | media 0,2546; p95 0,3032 | Medido (desarrollo) | `fase_2.json`, `rtf.mms_vits` |
| Carga en frío | MMS 4 352 ms; eSpeak-NG 153 ms | Medido (desarrollo) | `fase_2.json`, `carga_en_frio_ms` |
| CER automático en test (ASR) | MMS 0,0516 (IC 0,0459–0,0573); eSpeak-NG 0,2291; diferencia −0,178 (p < 0,001) | Medido (desarrollo, test) | `fase_2.json`, `inteligibilidad_cer_test` |
| Primer audio **en vivo**, p95 (1 / 4 / 8 clientes, servidor) | 2 323 / 5 002 / 8 487 ms; **no cumple** < 2 s | Medido (desarrollo) | `fase_2.json`, `ttfa_ms.bajo_demanda_servidor` |
| Memoria pico (1 / 4 / 8 clientes) | 1 484 / 1 988 / 2 156 MB | Medido (desarrollo) | `fase_2.json`, `memoria_pico_mb` |

### B.3 Fase 3: alineación y avatar (`fase_3.json` registra `965c822`; el código se confirmó en `fc8b9`, ver la nota en `resumen_fase3.md`)

| Métrica | Valor | Estado | Fuente |
|---|---|---|---|
| Error de alineación, centro de palabra (MAE) | 63,9 ms (IC 57,4–71,1), 211 palabras | Medido frente a la alineación CTC (dev) | `fase_3.json`, `alineacion_3_2` |
| Error de alineación, centro de carácter (MAE) | 28,4 ms; 89,8 % dentro de 50 ms | Medido (dev) | `fase_3.json`, `alineacion_3_2.centro_caracter` |
| Desfase sistemático boca–audio | −10,8 ms (IC −18,5 a −2,1), 40 clips | Medido (desarrollo) | `fase_3.json`, `criterios.desfase_sistematico_ms` |
| Desfase total, en régimen / al arrancar | 26,0 / 55,1 ms (criterio ≤ 80 ms) | Medido (desarrollo) | `fase_3.json`, `criterios` |
| Desfase por clip | no concluyente | Medido (desarrollo) | `fase_3.json`, `criterios.desfase_por_clip` |
| FPS con GPU / por software | 60 / 18,2 (16,6 con CPU 4× más lenta) | Medido (desarrollo) | `fase_3.json`, `criterios.fps_media_por_configuracion` |
| Alineación manual en Praat | — | **Pendiente (anotación humana)** | `fase_3.json`, `alineacion_manual_praat` |

### B.4 Fase 4: PWA y condiciones C1–C4 (commit `c60140a`)

| Métrica | Valor | Estado | Fuente |
|---|---|---|---|
| Carga inicial transferida | 0,118 MB (meta < 3 MB) | Medido (Chromium) | `fase_4.json`, `criterios.carga_inicial_menor_3mb` |
| Shell inicial (gzip) / avatar diferido (gzip) / VRM | 31 883 B / 234 493 B / 2 525 972 B | Medido (build) | `fase_4.json`, `paquete` |
| Primer audio por lotes, p95 (sin límite / móvil simulado) | 13,3 / 73,5 ms | Medido (Chromium) | `fase_4.json`, `criterios.ttfa_p95_menor_2s_por_lotes` |
| Desfase del resaltado, \|p95\| | 15,91 ms (máx. 17,9) | Medido (Chromium) | `fase_4.json`, `criterios.desfase_resaltado_p95_le_80ms` |
| Hueco entre segmentos (peor mediana / peor p95) | 7,6 / 20,1 ms | Medido (Chromium) | `fase_4.json`, `criterios.hueco_entre_segmentos` |
| FPS en C4 con GPU (normal / CPU 4×) | 60 / 60 | Medido (RTX 3060 Ti) | `fase_4.json`, `criterios.fps_60_c4_con_gpu` |
| Degradación (sin WebGL / FPS bajos / normal) | imagen fija / imagen fija / avatar | Medido (Chromium) | `fase_4.json`, `criterios.degradacion_probada` |
| Sin conexión C1–C3 | 9 casos correctos (con la caché HTTP del navegador) | Medido (Chromium) | `fase_4.json`, `offline` |
| Sin conexión C1–C3, solo desde la caché del SW | 3 de 3 pasan; sin la corrección, fallan | Medido (E2E, 2026-12-13) | `frontend/e2e/offline-sw-estricto.spec.ts`; `docs/metrics.md` |
| Sin conexión C4 (avatar), con la caché HTTP y solo desde la caché del SW | 2 de 2 pasan; los controles negativos fallan como se espera | Medido (E2E, 2026-12-13) | `frontend/e2e/avatar-offline.spec.ts`; `docs/metrics.md`; limitación 84 (corregida) |
| Android de gama media real | — | **Pendiente (dispositivo)** | `fase_4.json`, `criterios.android_gama_media_real` |

### B.5 Fase 5: diseño experimental (commit `1052fef`)

| Métrica | Valor | Estado | Fuente |
|---|---|---|---|
| Cuadrado de Williams balanceado (16 / 32 / 48 participantes) | sí / sí / sí | Comprobado | `fase_5.json`, `criterios.balance_williams` |
| Recuperación de los efectos simulados (C2−C1, C3−C2, C4−C3) | dentro del IC 95 % | **Simulado** (32 participantes, semilla 20261012) | `fase_5.json`, `criterios.recuperacion_un_ajuste` |
| Cobertura del IC 95 % en 200 réplicas | 0,945 / 0,945 / 0,955 | **Simulado** | `fase_5.json`, `criterios.cobertura_replicas` |
| N mínimo para potencia ≥ 0,8 (d = 0,5, C3 frente a C1) | 64 | **Simulado** | `fase_5.json`, `criterios.potencia` |
| Privacidad de la exportación | 0 problemas; el control negativo detecta el dato personal inyectado | Comprobado | `fase_5.json`, `criterios.privacidad` |
| Criterios cumplidos | 13 de 18; los 5 restantes están pendientes | — | `fase_5.json`, `criterios` |
| Comprensión con hablantes, ética, ítems, P4 y piloto | — | **Pendiente (campo)** | `fase_5.json`, `criterios` (pendientes) |

### B.6 Fase 6: despliegue y verificación (commit `ab56e24`)

| Métrica | Valor | Estado | Fuente |
|---|---|---|---|
| Pruebas pytest / vitest / E2E | 400 de 403 (3 omitidas) / 99 de 99 / 40 de 40 | Medido | `fase_6.json`, `pruebas` |
| Criterios cumplidos | 14; 5 pendientes | — | `fase_6.json`, `criterios` |
| `docker compose config` y solo Caddy publica puertos | válido; 80 y 443 | Comprobado | `fase_6.json`, `criterios` |
| SHA-256 de los modelos | 12 de 12 | Comprobado | `fase_6.json`, `criterios.modelos_sha256` |
| Kit de escucha (recupera acierto y MOS) | sí | **Simulado** (oyentes sintéticos) | `fase_6.json`, `criterios.escucha_recupera_valores_simulados` |
| Build de Docker, HTTPS real, banco en servidor, README probado por otra persona, escucha real | — | **Pendiente (infraestructura o personas)** | `fase_6.json`, `criterios` |

`fase_6.json` se regeneró al cerrar la rama `feat/cierre-v1` (`scripts/verify.sh`, código 0, 2026-12-13).
Frente a la verificación anterior (`8639c4e`: 390/393, 95/95 y 35/35), la rama suma 10 pruebas pytest
(M2), 4 vitest (Service Worker) y 5 E2E sin conexión (2 de C4 y 3 de C1–C3), todas aprobadas.

### B.7 M2: bytes por minuto frente a video (`eval/results/bytes.json`)

Se midió el 2026-12-13 sobre el árbol de `810f9`, con el código de M2 sin confirmar todavía. El código y
el resultado se confirmaron juntos en `60517`.

| Condición | KB/min (capa 1, gzip) | KB/min (capa 2, Chromium con cabeceras) | Ahorro frente a 480p nominal | Ahorro frente a 480p codificado | Ahorro frente a 360p codificado |
|---|---|---|---|---|---|
| C1 texto | 3,30 | 8,95 | — | — | — |
| C2 voz | 196,55 | 213,69 | 97,4 % | 66,5 % | 61,3 % |
| C3 voz + resaltado | 236,26 | 262,48 | 96,9 % | 59,7 % | 53,4 % |
| C4 + avatar | 236,26, más 2,76 MB una sola vez | 262,48, más 2,77 MB una sola vez | 96,9 % | 59,7 % | 53,4 % |

| Métrica | Valor | Estado | Fuente (`bytes.json`) |
|---|---|---|---|
| Video codificado, 480p / 360p (libx264, CRF 23) | 586,18 / 507,42 KB/min (78,2 / 67,7 kbps) | Medido (desarrollo) | `video.codificado` |
| Referencias nominales, 480p / 360p | 7 500 / 4 215 KB/min | **Supuesto declarado** | `video.nominal_kb_min` |
| Minutos para amortizar el avatar (480p / 360p codificados) | 7,89 / 10,18 | Medido (desarrollo) | `minutos_para_amortizar_avatar_C4` |
| Descarga §3.8, C3 / C4 la primera vez | 44,3 s / 130,6 s | Calculado con lo medido | `descarga_3_8` |
| Opus / MP3 | 25,21 / 32,41 kbps | Medido (desarrollo) | `tasas_audio` |
| SHA-256 de las listas de video, 480p / 360p | `abf46775…6ae6` / `b2a5b413…1db6` | Reproducible: la doble codificación da el mismo hash | `video.codificado.*.sha256_lista` |
| Bytes con el despliegue real (Caddy, HTTP/2) y con D4 | — | **Pendiente** | `docs/metrics.md`, M2 (alcance) |

### B.8 Traducción y TV Perú

| Métrica | Valor | Estado | Fuente |
|---|---|---|---|
| chrF++ es→cni de BiTAM (dev, n = 200) | 26,37 en bf16 y 26,39 en fp16 (la tesis de BiTAM: 24,50 en test) | Medido (desarrollo, GPU) | `traductor_fidelidad_bfloat16.json`, `traductor_fidelidad_float16.json`; `docs/translation.md` |
| Latencia del servicio de traducción por oración (p50 / p95) | 5,29 / 12,97 s | Medido (desarrollo) | `traductor.json`, `latencia.s_por_oracion` |
| Ciclo real de TV Perú (2026-11-02) | 15 notas nuevas: 3 publicadas y 12 pendientes; 17 segmentos, 9 de ellos bloqueados para la voz | Medido (antes de la opción B) | `tvperu.json`, `ciclo` |
| Calidad de la traducción juzgada por hablantes | — | **Pendiente (hablantes)** | `docs/translation.md` |

### B.9 Lo que el artículo no debe presentar como resultado

- La comprensión con hablantes; la inteligibilidad o el MOS percibidos; la PER del G2P; la sincronía y
  los FPS en teléfonos; el despliegue con Docker y HTTPS; los bytes con Caddy y HTTP/2.
- Las cifras de las Fases 5 y 6 marcadas como **Simulado** solo muestran que el análisis funciona.

### B.10 Figuras propuestas

1. **Consumo por minuto:** barras con escala logarítmica para C1–C4 (capa 1) frente a 360p y 480p, nominal
   y codificado (`bytes.json`). Marcar aparte el coste único del avatar.
2. **Amortización del avatar:** bytes acumulados según los minutos de noticias, para C4 (con el
   escalón inicial de 2,76 MB) y para el video codificado de 480p y 360p. Las curvas se cruzan en
   7,9 y 10,2 min.
3. **Latencia hasta el primer audio:** p95 por lotes (13,3 y 73,5 ms) frente a en vivo con 1, 4 y 8
   clientes (`fase_4.json`, `fase_2.json`), con la línea de la meta de 2 s.
4. **Sincronía:** desfase sistemático con su IC, en régimen y al arrancar, frente a las cotas de 33 ms y
   80 ms (`fase_3.json`).

---

## Bloque C · Lista de correcciones editoriales

- [ ] **Encabezado:** borrar «Dec 11, 2026 · @marc» (A18).
- [ ] **Referencia [27]:** falta en la lista del corpus (salta del [26] al [28]). Recuperarla o
  renumerar; el propio artículo pide renumerar por orden de aparición.
- [ ] **Gorman (2016), Pynini:** no se cita y el sistema no usa Pynini. Retirarla, salvo que se cite como
  alternativa para las reglas de normalización (§3.3).
- [ ] **Mohri (1997), transductores:** no se cita y el sistema no usa transductores. Retirarla o citarla
  junto a Gorman como marco formal de las reglas (§3.3).
- [ ] **Wu et al. (2016), GNMT:** no se cita. Retirarla o citarla en §2.2 o §3.2 como antecedente de la
  traducción neuronal.
- [ ] **Pratap et al. (2024):** verificar lo del preentrenamiento sobre más de mil lenguas antes de
  enviar el artículo (A17).
- [ ] **§3.9, algoritmo, paso 3:** corregir «…y se aplican a las expresiones de la boca y se aplican los
  gestos programados», que repite el verbo.
- [ ] **Secciones que faltan:** Resumen, Introducción, Resultados (Bloque B), Discusión y Conclusiones
  (A18).
- [ ] **Estados de las cifras:** en Resultados, separar lo medido en desarrollo, lo simulado y lo
  pendiente en campo, como en el Bloque B.
- [ ] **Formato numérico:** unificar la coma decimal y el separador de miles (por ejemplo, «2.500
  caracteres» en §3.1 y «1 000» en las tablas).
- [ ] **Tabla 1:** aplicar A4 en la fila «Propuesta».
- [ ] **Tabla de limitaciones (§3.10):** añadir la fila «7. Servicio web» y completar «8. Caché» (A10).
