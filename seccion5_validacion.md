# 5 Validación

La validación comprende tres niveles: una evaluación técnica del artefacto, que contrasta cada propiedad y requisito con una meta fijada antes de medir; una evaluación perceptiva con hablantes nativos, que mide la inteligibilidad y la naturalidad de la voz; y un experimento de comprensión intra-sujeto que compara las cuatro condiciones de presentación. La evaluación técnica está completa y se reporta en las subsecciones 5.2 a 5.6. Los dos niveles con personas requieren la aprobación del comité de ética y la participación de hablantes; para ellos se reportan el protocolo y la verificación de sus instrumentos (5.7), no resultados.

## 5.1 Diseño de la validación

Cada pregunta de validación se deriva de las tres propiedades enunciadas en la sección 3 (P1: error de sincronía acotado por el cuadro de animación; P2: consumo de datos cercano a un 97 % menor que el de un video de 480p; P3: reproducción en teléfonos sin GPU dedicada) o de los requisitos R1–R10 de la sección 4 (Tabla 5). Las métricas, las metas y las reglas de decisión se registraron por escrito, con fecha, antes de cada medición; cuando una definición cambió, se añadió una revisión fechada sin borrar la anterior, y ninguna meta se ajustó después de ver los datos. Cada resultado se guarda en un JSON versionado junto con el commit, el equipo y las semillas.

El material procede de tres fuentes: el corpus AmericasNLP (las particiones de desarrollo y de prueba; la de prueba se reservó para la inteligibilidad y nunca se usó para ajustar), 30 pseudo-noticias de tres oraciones consecutivas del corpus para las pruebas del cliente, y notas reales de TV Perú para la traducción. El escenario de uso previsto es un servicio desplegado en la nube al que el teléfono accede desde el navegador; en este trabajo el servicio se desplegó en local con Docker Compose (Fig. 2), con la misma imagen que se usaría en la nube. En ese escenario, el servidor traduce, sintetiza y empaqueta las noticias por lotes y las publica como archivos estáticos, y el teléfono solo los descarga, los guarda para usarlos sin conexión y los reproduce, dibujando el avatar con su propia GPU. La validación mide cada lado por separado. Las mediciones del servidor se hicieron en local, en CPU (Intel de 12 hilos y AMD de 16 hilos), porque la síntesis por lotes no requiere GPU. Las del cliente se hicieron en Chromium 156 controlado por Playwright, con aceleración por GPU, con y sin un perfil móvil simulado (CPU cuatro veces más lenta y red 4G de 9 Mbps de bajada y 150 ms de latencia), que representa al teléfono que accede al servicio en la nube a través de la red móvil.

**Tabla 5** Preguntas de validación, métrica y meta

| Pregunta | Métrica | Meta | Material |
|---|---|---|---|
| ¿Comprende el sintetizador lo que el sistema le entrega? (R2, R3) | CER de ida y vuelta con el reconocedor MMS | menor que la línea base eSpeak NG | 200 oraciones de prueba |
| ¿Son exactas las duraciones? (R3) | Diferencia entre la suma de duraciones y la longitud del audio | 0 tramas | 50 oraciones |
| ¿Coinciden los tiempos con el habla? (P1, R4) | Error en el centro de palabra frente a un alineador forzado CTC | informativa | 211 palabras |
| ¿Está sincronizada la boca? (P1, R4) | Desfase sistemático boca–audio y error del reloj del cliente | total < 80 ms | 40 clips |
| ¿Está sincronizado el texto? (R4) | Desfase del resaltado, valor absoluto en el p95 | ≤ 80 ms | 30 noticias |
| ¿Es ligera la entrega? (P2, R5) | Bytes transferidos hasta el primer audio | < 3 MB | 30 noticias, C1–C4 |
| ¿Es rápida? (R6) | TTFA, clic → primer audio, en el p95 | < 2 s | 30 noticias × 3 |
| ¿Funciona sin red y con la GPU del dispositivo? (P3, R7) | Reproducción sin conexión, FPS con GPU y degradación | 100 %; ≥ 20 fps o imagen fija | 9 casos; 3 perfiles |
| ¿Es íntegro y reproducible? (R1, R2, R8–R10) | Pruebas automáticas, privacidad, idempotencia, imagen Docker | 0 fallos | suite completa |

## 5.2 Calidad del canal lingüístico

**Traducción.** Sobre 200 oraciones de desarrollo, BiTAM obtuvo un chrF++ de 26,39 (chrF 32,68). Al enviarle lotes de cuatro oraciones, como hace el sistema, obtuvo 26,32, y el tiempo de traducción de tres notas reales de TV Perú (37 fragmentos) bajó de 978,2 s a 493,7 s (−49,5 %). En 100 traducciones de desarrollo ninguna salida quedó vacía, el 0,3 % de las palabras contenía letras ajenas al alfabeto y el 3,9 % de los segmentos quedó bloqueado para la voz por caracteres fuera del vocabulario del sintetizador, por lo que se entregó solo como texto.

**Adaptación ortográfica y tokenización.** Sin adaptador, el 52,95 % de las palabras de desarrollo contenía caracteres que el tokenizador de MMS descarta; con el adaptador, el 3,77 %. En la prueba de ida y vuelta, el adaptador elegido (H1) redujo el CER de 0,1499 (IC 95 %: 0,1381–0,1621) a 0,0586 (0,0509–0,0664), y la recuperación de *k* pasó de 0,048 a 0,980. Dos variantes alternativas de *ñ* no difirieron de H1 (p = 0,61 y p = 0,27), por lo que se conservó la hipótesis activa según la regla fijada de antemano. El tokenizador propio redujo el CER de 0,0586 a 0,0553 frente al de referencia (diferencia pareada −0,0034; IC 95 %: −0,0065 a −0,0001; p = 0,046). En total, el 83,4 % de los segmentos de desarrollo quedó apto para la voz.

**Voz.** Sobre 200 oraciones de la partición de prueba, el CER de ida y vuelta de MMS fue 0,0516 (IC 95 %: 0,0459–0,0573), con una precisión por palabra de 0,647, frente a 0,2291 (0,2203–0,2382) y 0,051 de eSpeak NG con voz castellana; la diferencia pareada fue −0,178 (IC 95 %: −0,189 a −0,167). Como el reconocedor y el sintetizador de MMS comparten datos de entrenamiento, esta medida estima la consistencia del canal y no sustituye a la evaluación con oyentes (5.7).

## 5.3 Sincronía multimodal

**Duraciones.** En 50 de 50 oraciones, la suma de las duraciones capturadas reprodujo exactamente la longitud del audio (diferencia máxima de 0 tramas).

**Tiempos frente al habla.** Frente a la alineación forzada CTC del reconocedor MMS en 40 oraciones de desarrollo (211 palabras), el error absoluto en el centro de palabra fue 63,9 ms de media (IC 95 %: 57,4–71,1), 34 ms de mediana y 180 ms en el p90; el 73,9 % de las palabras quedó por debajo de 80 ms. En el centro de carácter (2197 caracteres) el error fue 28,4 ms de media y el 93,1 % quedó por debajo de 80 ms. Los inicios y finales de palabra muestran sesgos opuestos (+109 ms y −93 ms), atribuibles a que el CTC marca intervalos interiores a cada sonido; por ello se tomó el centro como medida principal.

**Boca frente a audio.** Sobre 40 clips renderizados, la correlación cruzada agregada entre la apertura de la boca y la envolvente del audio dio un desfase sistemático de −10,8 ms (IC 95 %: −18,5 a −2,1; la boca se adelanta) con el estimador de plantilla y de −3,3 ms (−7,5 a 0,9) con el de energía; ambos estimadores, calibrados con desplazamientos conocidos de ±40 y ±80 ms, los recuperaron con un error menor de 3 ms en el agregado. Clip a clip, en cambio, las estimaciones no fueron concluyentes (error de calibración de 30–60 ms y 19–27 clips por encima de 80 ms), y SyncNet no distinguió los clips de un control con el audio desplazado (LSE-D 11,78 frente a 11,77). El error del reloj del cliente fue como máximo 3,4 ms en régimen (7,5 ms con la CPU cuatro veces más lenta) y 36,6 ms al arrancar. Sumando la peor cota del desfase sistemático y el error del reloj, el desfase total estimado es de 26 ms en régimen y 55 ms al arrancar, por debajo de la meta de 80 ms.

**Texto frente a audio.** En C3 y C4, el valor absoluto del desfase del resaltado fue 15,9 ms en el p95 y 17,9 ms como máximo, con y sin el perfil móvil simulado; el 100 % de los fragmentos con duración se resaltó (383 de 383 en C3 y 127 de 127 en C4).

## 5.4 Entrega con conectividad limitada

**Datos.** El audio Opus se midió a 25,8 kbps, unos 194 KB por minuto; frente a los 7,5 MB por minuto de un video de 480p, ello supone una reducción de alrededor del 97 %, cifra calculada a partir de las tasas y no medida de punta a punta con un video equivalente. La interfaz inicial pesa 31,9 KB comprimida y el service worker precarga 33,6 KB. Hasta el primer audio se transfirieron como máximo 0,038 MB en C1, 0,056 MB en C2 y 0,118 MB en C3; en C4, las bibliotecas y el modelo del avatar suman 2,77 MB diferidos, para un total de 2,83 MB, dentro de la meta de 3 MB.

**Latencia.** Con caché fría, el TTFA en el p95 fue 13,3 ms sin limitación y 73,5 ms con el perfil móvil (90 reproducciones cada uno); con la noticia ya guardada, 15,0 ms y 32,1 ms. Contando la carga completa de la aplicación, el arranque hasta el primer audio fue 347 ms y 1454 ms en el p95. Entre oraciones, el hueco de audio fue como máximo de 7,6 ms en la mediana y 20,1 ms en el p95, y las 30 noticias se reprodujeron completas en C3 y las 10 de C4 en ambos perfiles.

**Sin red.** En los nueve casos probados (C1–C3, con y sin segmentos bloqueados), la aplicación abrió sin conexión, listó las noticias guardadas y reprodujo todos los segmentos con audio. De 25 eventos generados sin red, todos llegaron al servidor al volver la conexión, y su reenvío no creó registros nuevos.

**Renderizado del avatar.** El avatar se dibuja en la GPU del dispositivo mediante WebGL; un teléfono sin GPU dedicada cuenta igualmente con la GPU integrada en su procesador, que es la que usa el navegador. Con aceleración por GPU, el avatar se dibujó a 60 fps de media en 5 s de reproducción, con un tiempo de dibujo de 1,3 ms por cuadro en el p95; con la CPU cuatro veces más lenta se mantuvo en 60 fps (7,8 ms por cuadro en el p95), muy por encima del umbral de 20 fps. La GPU de la medición fue de escritorio (NVIDIA RTX 3060 Ti), por lo que la cifra en una GPU móvil integrada queda por verificar. Si el navegador no ofrece aceleración, el cliente pasa a una imagen fija y conserva el audio y el texto: los tres casos de degradación (sin WebGL, FPS bajos con renderizado por software y normal con GPU) se resolvieron como se esperaba y registraron su evento. Las 35 pruebas de extremo a extremo, que incluyen la auditoría de accesibilidad con axe-core, pasaron con 0 violaciones críticas o graves.

## 5.5 Rendimiento del servidor

El factor de tiempo real de la síntesis fue 0,19 (DE 0,007) en el AMD de 16 hilos y 0,25 (p95 0,30) en el Intel de 12, frente a 0,011 de eSpeak NG; la carga del modelo tardó 4,35 s y el pico de memoria fue 1,06 GB con un trabajador. Sirviendo los archivos ya empaquetados, el TTFA del servidor en el p95 fue 44 ms con un cliente y 66 ms con ocho simultáneos. La síntesis en vivo tardó 2357 ms en el p95 con un cliente y no cumplió la meta de 2 s con cuatro u ocho clientes (5067 ms y 8559 ms); solo la cumplió con un cliente y una configuración orientada a la latencia (1875 ms). El canal de texto tardó 0,78 ms por oración (p95 1,68 ms; 883 oraciones, tres repeticiones), de modo que la síntesis domina el costo. Con estas cifras, empaquetar 50 noticias diarias (unos 23 minutos de audio) toma unos 2,4 minutos en el equipo de medición, lo que permite alojar el servicio en una máquina virtual en la nube de 2 vCPU y 2 GB de RAM sin GPU. Todas las mediciones se hicieron en local; el despliegue en la nube, con un dominio y HTTPS reales, y la repetición de las mediciones sobre él quedan pendientes.

## 5.6 Integridad, privacidad y reproducibilidad

En la última verificación pasaron 464 de 467 pruebas del servidor (3 omitidas por diseño, 0 fallos), 95 de 95 del cliente y 36 de 36 de extremo a extremo. Entre ellas, 36 pruebas de seguridad comprueban las cabeceras, la política de seguridad de contenido y el límite de tasa, y 31 de 32 validan los artefactos de despliegue. La imagen Docker se construyó y arrancó en local: contiene la aplicación, eSpeak NG, FFmpeg y la PWA compilada y se ejecuta sin privilegios de administrador; solo el proxy publica puertos, y los cinco pesos de modelos descargados coincidieron con su SHA-256 registrado. La semilla derivada del contenido hace que el mismo texto produzca el mismo audio. En la exportación del experimento, el verificador de privacidad no encontró columnas ni valores identificables y detectó un dato personal inyectado como control negativo; el diccionario de datos cubre las 53 columnas exportadas.

## 5.7 Protocolo y verificación de los instrumentos con personas

**Evaluación perceptiva.** Oyentes nativos transcriben y puntúan, en orden aleatorio y sin conocer el motor, oraciones de la partición de prueba sintetizadas con MMS y con eSpeak NG; el 10 % de los audios se repite para medir la fiabilidad de cada oyente. Se calculan el acierto por palabra clave (las tres primeras palabras de cinco o más letras), el CER de palabra clave y el MOS de naturalidad, con IC 95 % por bootstrap sobre oyentes (B = 2000), el alfa de Krippendorff ordinal para el acuerdo y un desglose por la variante declarada por el oyente. Con 30 oyentes simulados de parámetros conocidos y 27 audios por oyente (acierto de 0,85 y 0,55; MOS de 3,6 y 2,2), el kit recuperó los cuatro valores dentro de su IC 95 % (por ejemplo, acierto de MMS 0,838, IC 95 %: 0,813–0,861).

**Experimento de comprensión.** Cada participante recibe cuatro noticias revisadas por un hablante, una por condición (C1 solo texto, C2 solo voz, C3 voz con texto resaltado y C4 voz, texto y presentadora virtual), en el orden que asigna un cuadrado latino de Williams 4 × 4 a partir de su código anónimo. Tras cada noticia responde cuatro ítems de comprensión, la escala de esfuerzo mental de Paas y tres ítems de aceptabilidad. El análisis primario es un modelo lineal mixto de la comprensión con la condición, la posición y la noticia como efectos fijos y un intercepto aleatorio por participante, con los contrastes C2−C1, C3−C2 y C4−C3 corregidos por Holm; como análisis secundarios se emplean las pruebas de Friedman y Wilcoxon y un bootstrap sobre participantes. Se verificó con participantes sintéticos que recorren la API real: la asignación quedó balanceada en ciclos de 16, 32 y 48 participantes; reenviar sesiones, eventos y respuestas no creó duplicados; y en 200 réplicas de 32 participantes el IC 95 % de los tres contrastes cubrió el efecto verdadero en el 94,5 %, 94,5 % y 95,5 % de los casos. Para un efecto de d = 0,5 de C3 frente a C1, la potencia de 0,80 se alcanza con 64 participantes (0,865; con 48, 0,69).

Estas verificaciones demuestran que los instrumentos miden lo que deben, no el efecto del sistema: la inteligibilidad percibida y la comprensión siguen pendientes de la aprobación del comité de ética, de las noticias y los ítems revisados por un hablante y de la participación de la comunidad.

## 5.8 Síntesis del cumplimiento

La Tabla 6 resume el estado de cada propiedad y requisito. *Cumplido* indica que la meta se verificó con el artefacto; *simulado*, que se verificó con condiciones o participantes simulados; y *pendiente*, que la verificación requiere un recurso que aún no está disponible.

**Tabla 6** Estado de las propiedades y los requisitos

| Propiedad o requisito | Evidencia principal | Estado |
|---|---|---|
| P1, R4 Sincronía < 80 ms | Desfase total 26 ms (55 ms al arrancar); resaltado p95 15,9 ms | Cumplido en escritorio; pendiente en teléfono |
| P2, R5 Datos y carga inicial | 194 KB/min de audio; 31,9 KB de interfaz; C4 2,83 MB | Cumplido (reducción frente a video, calculada) |
| P3, R7 Teléfono sin GPU dedicada y sin red | 60 fps con GPU (también con CPU 4×); 9/9 casos sin red; degradación correcta | Cumplido en escritorio con perfil móvil simulado; pendiente un Android real |
| R1 Procedencia | Disparador de procedencia; ciclo de TV Perú | Cumplido |
| R2 No publicar castellano ni inventar datos | Segmentos bloqueados entregados como texto; reglas con estado | Cumplido; validación lingüística pendiente |
| R3 Tiempos por carácter | 50/50 oraciones exactas | Cumplido |
| R6 TTFA p95 < 2 s | 73,5 ms por lotes con perfil móvil; en vivo 2357 ms | Cumplido en el modo principal |
| R8 Experimento sin datos personales | Balance, idempotencia, privacidad, cobertura 94,5–95,5 % | Simulado; ejecución pendiente |
| R9 Reproducibilidad y despliegue | Imagen construida; SHA-256 de modelos; 595 pruebas | Cumplido en local; pendiente medir en la nube |
| R10 Protección del servicio | 36/36 pruebas de seguridad | Cumplido; HTTPS con dominio pendiente |
| Inteligibilidad con oyentes | Kit verificado con oyentes simulados | Pendiente (hablantes) |
| Comprensión C1–C4 | Protocolo y análisis verificados; N = 64 | Pendiente (comité de ética y hablantes) |
