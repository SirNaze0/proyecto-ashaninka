# Construye el v5 del artículo a partir del document.xml del v4 desempaquetado.
# Uso: python construir_v5.py <dir_desempaquetado_de_v4>
# No regenera el documento: sustituye párrafos concretos de las secciones 3 y 4 (cifras de resultados que
# pasan a la sección 5, la 3.10 que pasa a la sección 6) e inserta la sección 5 antes de las referencias.
# Las ecuaciones, figuras y tablas 1–4 quedan intactas. Cada párrafo viejo debe aparecer exactamente una vez.
import sys

from marcado import par, par_v4, tabla

base = sys.argv[1]
doc_p = f"{base}/word/document.xml"
doc = open(doc_p, encoding="utf-8").read()

# ---------------------------------------------------------------- 1. cambios en las secciones 3 y 4
# (texto del v4, texto nuevo o None para borrar, estilo)
CAMBIOS = [
    # Novedad: la comprensión todavía no se ha evaluado
    ("**Novedad.** Una sola línea de tiempo, obtenida de las duraciones que produce el propio sintetizador, "
     "sincroniza a la vez la voz, el texto y el avatar, y se entrega sin video a un cliente que la reproduce con o "
     "sin conexión. Los trabajos de síntesis evalúan el modelo aislado [1], [2], [13], [22], [26]; los avatares "
     "recientes infieren la boca a partir del audio con modelos entrenados en inglés que exigen GPU y producen "
     "video [31]–[36]; y los presentadores con IA operan en lenguas mayoritarias y se evalúan por aceptación [4], "
     "[11], [12], [18]. El PVNA no necesita datos audiovisuales en asháninka ni inferencia en el dispositivo, y se "
     "evalúa por la comprensión. De su diseño se infieren tres propiedades que deberán verificarse: un error de "
     "sincronía acotado por el cuadro de animación (≤ 33 ms a 30 fps), un consumo de datos cerca de 97 % menor "
     "que un video de 480p (190 KB frente a 7,5 MB por minuto) y la reproducción en teléfonos sin GPU dedicada.",
     "**Novedad.** Una sola línea de tiempo, obtenida de las duraciones que produce el propio sintetizador, "
     "sincroniza a la vez la voz, el texto y el avatar, y se entrega sin video a un cliente que la reproduce con o "
     "sin conexión. Los trabajos de síntesis evalúan el modelo aislado [1], [2], [13], [22], [26]; los avatares "
     "recientes infieren la boca a partir del audio con modelos entrenados en inglés que exigen GPU y producen "
     "video [31]–[36]; y los presentadores con IA operan en lenguas mayoritarias y se evalúan por aceptación [4], "
     "[11], [12], [18]. El PVNA no necesita datos audiovisuales en asháninka ni inferencia en el dispositivo, y su "
     "evaluación final se orienta a la comprensión de las noticias. De su diseño se infieren tres propiedades que "
     "deberán verificarse (sección 5): un error de sincronía acotado por el cuadro de animación (≤ 33 ms a "
     "30 fps), un consumo de datos cerca de 97 % menor que un video de 480p (190 KB frente a 7,5 MB por minuto) y "
     "la reproducción en teléfonos sin GPU dedicada.", None),
    # 3.2: la medición de los lotes pasa a 5.2
    ("Corre como servicio aparte, porque sus dependencias son incompatibles con las del sintetizador, y recibe "
     "las oraciones en lotes de cuatro: con tres notas reales, el tiempo bajó de 978 s a 494 s sin cambio "
     "apreciable de calidad (chrF++ 26,32 frente a 26,39 sobre 200 oraciones de desarrollo; Popović, 2015). La "
     "tesis de BiTAM reporta 24,50 en el conjunto de prueba de AmericasNLP. Como la salida está en minúsculas, un "
     "paso determinista restituye las mayúsculas copiando la forma exacta de los nombres propios y las siglas de "
     "la oración de origen («peru» → «Perú», «onu» → «ONU») y la mayúscula inicial, sin inventar formas. Toda "
     "traducción se guarda como automática sin revisar, y solo un hablante puede marcarla como revisada.",
     "Corre como servicio aparte, porque sus dependencias son incompatibles con las del sintetizador, y recibe "
     "las oraciones en lotes de cuatro, que reducen a la mitad el tiempo de traducción sin pérdida apreciable de "
     "calidad (sección 5.2). La tesis de BiTAM reporta un chrF++ (Popović, 2015) de 24,50 en el conjunto de "
     "prueba de AmericasNLP. Como la salida está en minúsculas, un paso determinista restituye las mayúsculas "
     "copiando la forma exacta de los nombres propios y las siglas de la oración de origen («peru» → «Perú», "
     "«onu» → «ONU») y la mayúscula inicial, sin inventar formas. Toda traducción se guarda como automática sin "
     "revisar, y solo un hablante puede marcarla como revisada.", None),
    # 3.3: el CER del adaptador pasa a 5.2
    ("El modelo de voz se entrenó con otra ortografía y su tokenizador descarta en silencio k, b, ñ y z; un "
     "adaptador convierte el texto con seis reglas (k → qu ante e/i, k → c, b → v, ñ → ny, tz → ts, z → s), quita "
     "tildes y puntuación y registra la correspondencia carácter a carácter. La hipótesis se eligió midiendo: en "
     "una prueba de ida y vuelta, que transcribe el audio sintetizado con el reconocedor de MMS, la tasa de error "
     "de caracteres (CER) bajó de 0,150 a 0,059 sobre 100 oraciones de desarrollo. Una validación estricta "
     "bloquea para la voz toda oración con caracteres fuera del vocabulario del modelo, que se entrega solo como "
     "texto.",
     "El modelo de voz se entrenó con otra ortografía y su tokenizador descarta en silencio k, b, ñ y z; un "
     "adaptador convierte el texto con seis reglas (k → qu ante e/i, k → c, b → v, ñ → ny, tz → ts, z → s), quita "
     "tildes y puntuación y registra la correspondencia carácter a carácter. La hipótesis se eligió con una regla "
     "fijada de antemano sobre una prueba de ida y vuelta, que transcribe el audio sintetizado con el reconocedor "
     "de MMS y mide la tasa de error de caracteres (CER; sección 5.2). Una validación estricta bloquea para la voz "
     "toda oración con caracteres fuera del vocabulario del modelo, que se entrega solo como texto.", None),
    # 3.4
    ("Se usa facebook/mms-tts-cni (Pratap et al., 2024), un modelo VITS (Kim et al., 2021) con predictor "
     "estocástico de duraciones, en su revisión fijada y con licencia CC BY-NC 4.0. El requisito de diseño es que "
     "exponga las duraciones. VITS intercala un blanco entre los *n* caracteres; en este modelo el blanco coincide "
     "con la letra «a», lo que rompe el tokenizador de referencia en 48 de 100 oraciones, por lo que el sistema "
     "construye la secuencia directamente (CER 0,0586 → 0,0553, *p* = 0,046). Un gancho captura en cada síntesis "
     "las log-duraciones ℓⱼ y verifica que reproducen exactamente la longitud del audio (*h* = 256 muestras por "
     "trama); los blancos se reparten por mitades entre los caracteres vecinos:",
     "Se usa facebook/mms-tts-cni (Pratap et al., 2024), un modelo VITS (Kim et al., 2021) con predictor "
     "estocástico de duraciones, en su revisión fijada y con licencia CC BY-NC 4.0. El requisito de diseño es que "
     "exponga las duraciones. VITS intercala un blanco entre los *n* caracteres; en este modelo el blanco coincide "
     "con la letra «a», lo que rompe el tokenizador de referencia en 48 de 100 oraciones, por lo que el sistema "
     "construye la secuencia directamente (sección 5.2). Un gancho captura en cada síntesis las log-duraciones ℓⱼ "
     "y verifica que reproducen exactamente la longitud del audio (*h* = 256 muestras por trama); los blancos se "
     "reparten por mitades entre los caracteres vecinos:", None),
    ("La verificación se cumplió en 50 de 50 oraciones. La semilla de cada oración se deriva del SHA-256 del "
     "texto, el motor, la revisión y el adaptador, de modo que el mismo texto produce siempre el mismo audio. En "
     "CPU, sin GPU, el factor de tiempo real fue 0,25 (p95 0,30; Intel de 12 hilos) y 0,19 (AMD de 16 hilos), con "
     "1,06 GB de memoria. Sobre 200 oraciones de prueba, el CER de ida y vuelta fue 0,0516 (IC 95 %: "
     "0,0459–0,0573), frente a 0,2291 de eSpeak NG con voz castellana; esta medida no reemplaza la evaluación con "
     "oyentes.",
     "La semilla de cada oración se deriva del SHA-256 del texto, el motor, la revisión y el adaptador, de modo "
     "que el mismo texto produce siempre el mismo audio. La síntesis se ejecuta en CPU, sin GPU; su calidad y su "
     "costo se miden en la sección 5.2.", None),
    # 3.5
    ("Este componente concentra la novedad. El inicio *sᵢ* de cada carácter adaptado es la suma de las "
     "duraciones de los caracteres anteriores, y su fin es *eᵢ* = *sᵢ* + *τᵢ*. Con el mapa canónico–sintetizador, cada fragmento "
     "canónico recibe el intervalo de los caracteres que produjo (repartido en partes iguales si produjo varios, "
     "o de duración nula si no produjo audio), y con el mapa original–canónico cada fragmento del texto original "
     "recibe el suyo; así «MINSA» o «2026» se resaltan mientras suena su forma expandida. Cada palabra hereda el "
     "inicio de su primer grafema y el fin del último: frente al alineador forzado por CTC (Graves et al., 2006) "
     "de MMS, el error en el centro de 211 palabras fue de 63,9 ms de media (IC 95 %: 57,4–71,1), 34 ms de "
     "mediana y menor de 80 ms en el 74 %.",
     "Este componente concentra la novedad. El inicio *sᵢ* de cada carácter adaptado es la suma de las "
     "duraciones de los caracteres anteriores, y su fin es *eᵢ* = *sᵢ* + *τᵢ*. Con el mapa canónico–sintetizador, cada fragmento "
     "canónico recibe el intervalo de los caracteres que produjo (repartido en partes iguales si produjo varios, "
     "o de duración nula si no produjo audio), y con el mapa original–canónico cada fragmento del texto original "
     "recibe el suyo; así «MINSA» o «2026» se resaltan mientras suena su forma expandida. Cada palabra hereda el "
     "inicio de su primer grafema y el fin del último; la sección 5.2 contrasta estos tiempos con el alineador "
     "forzado por CTC (Graves et al., 2006) de MMS.", None),
    # 3.6
    ("El audio de cada oración se codifica en Opus (Valin et al., 2012) a 24 kbps (25,8 kbps medidos, unos "
     "3,2 KB/s) y en MP3 de respaldo, y se nombra con el resumen de todo lo que lo determina:",
     "El audio de cada oración se codifica en Opus (Valin et al., 2012) a 24 kbps y en MP3 de respaldo, y se "
     "nombra con el resumen de todo lo que lo determina:", None),
    # 3.7
    ("Una API mínima publica el catálogo y sirve los archivos detrás de un proxy que solo comprime texto. Los "
     "audios, direccionados por contenido, se marcan como inmutables (Fielding et al., 2022a), los manifiestos se "
     "revalidan con ETag y el audio admite solicitudes de rango (Fielding et al., 2022b). En el modo por lotes el "
     "tiempo hasta el primer audio fue de 44 ms en el p95 con un cliente y 66 ms con ocho; la síntesis en vivo, "
     "que entrega un evento NDJSON por oración, tardó 2,4 s, por lo que el modo por lotes es el principal. Los "
     "eventos de uso se guardan con un identificador de sesión anónimo y campos de una lista cerrada [20].",
     "Una API mínima publica el catálogo y sirve los archivos detrás de un proxy que solo comprime texto. Los "
     "audios, direccionados por contenido, se marcan como inmutables (Fielding et al., 2022a), los manifiestos se "
     "revalidan con ETag y el audio admite solicitudes de rango (Fielding et al., 2022b). El modo por lotes es el "
     "principal; la síntesis en vivo, que entrega un evento NDJSON por oración, queda como respaldo para las "
     "noticias aún no empaquetadas (sección 5.2). Los eventos de uso se guardan con un identificador de sesión "
     "anónimo y campos de una lista cerrada [20].", None),
    # 3.8
    ("Un *service worker* (W3C, 2022) escrito a mano precarga la interfaz, pide el catálogo a la red primero y "
     "sirve manifiestos, tiempos, audio y modelo del avatar desde la caché. Como el reproductor pide el audio por "
     "rangos y la caché guarda archivos completos, el propio *service worker* construye la respuesta 206, de modo "
     "que la reproducción y los saltos funcionan igual sin red. Tres noticias de dos minutos ocupan unos 1,14 MB y "
     "se descargan en unos 36 s a 256 kbps. La interfaz inicial pesa 31,9 KB comprimida; las bibliotecas del "
     "avatar (224,5 KB) y su modelo (2,41 MB) solo se descargan en la condición con avatar.",
     "Un *service worker* (W3C, 2022) escrito a mano precarga la interfaz, pide el catálogo a la red primero y "
     "sirve manifiestos, tiempos, audio y modelo del avatar desde la caché. Como el reproductor pide el audio por "
     "rangos y la caché guarda archivos completos, el propio *service worker* construye la respuesta 206, de modo "
     "que la reproducción y los saltos funcionan igual sin red. Tres noticias de dos minutos ocupan unos 1,14 MB y "
     "se descargan en unos 36 s a 256 kbps. Las bibliotecas del avatar y su modelo solo se descargan en la "
     "condición con avatar.", None),
    # 3.9: los resultados de sincronía pasan a 5.2
    ("El desfase entre boca y sonido queda acotado por el periodo de refresco (16,7 ms a 60 fps), dentro de los "
     "umbrales de detectabilidad (ITU-R, 1998). Sobre 40 clips, el desfase sistemático fue de −10,8 ms (IC 95 %: "
     "−18,5 a −2,1; la boca se adelanta); con el error del reloj del cliente (≤ 3,4 ms en régimen y 36,6 ms al "
     "arrancar), el desfase total estimado es de 26 ms y 55 ms. El resaltado tuvo un desfase de 15,7 ms en el "
     "p95, y el avatar se dibujó a 60 fps con GPU. Una etiqueta visible indica que la voz y la presentadora son "
     "sintéticas [23], [44].",
     "Por construcción, el desfase entre boca y sonido queda acotado por el periodo de refresco (16,7 ms a "
     "60 fps), dentro de los umbrales de detectabilidad (ITU-R, 1998); la sección 5.2 lo mide. Una etiqueta "
     "visible indica que la voz y la presentadora son sintéticas [23], [44].", None),
    # 3.10 pasa a la sección 6 (Discusión)
    ("3.10 Limitaciones", None, "Heading3"),
    ("Quedan pendientes, por falta de hablantes y lingüistas: la validación del alfabeto, del inventario "
     "fonológico, de los numerales, de las glosas de siglas, de la reescritura del castellano y del mapa de "
     "visemas; el ajuste de la voz con un corpus grabado con consentimiento; la evaluación con oyentes; el diseño "
     "del avatar con la comunidad; y el experimento de comprensión, que requiere la aprobación del comité de ética "
     "y cuatro noticias revisadas por un hablante. También falta medir la sincronía en teléfonos.", None, None),
    # 4.3: el recuento de pruebas pasa a 5.2
    ("El entorno fue Windows 11 en un AMD Ryzen 7 5700X (8 núcleos, 16 hilos, 24 GB, GPU GTX 1060 de 6 GB para el "
     "traductor, en fp16 por carecer de bf16 nativo) y un Intel de 12 hilos para repetir mediciones. El servidor "
     "usa Python 3.11 con FastAPI 0.142, SQLModel 0.0.47, PyTorch 2.14 y Transformers 5.18; el traductor, un "
     "entorno propio con PyTorch 2.6 (CUDA 12.4), Transformers 4.57 y PEFT 0.17; y la PWA, TypeScript, Preact 11, "
     "Vite 8, three.js 0.186 y three-vrm 3.5. Las versiones quedan fijadas en archivos de bloqueo y los modelos "
     "por revisión y SHA-256. A falta de integración continua remota, un gancho de pre-commit ejecuta el análisis "
     "estático y las pruebas rápidas, y un script de un comando ejecuta todas las pruebas, compila la PWA, lanza "
     "las pruebas de extremo a extremo en un navegador real y construye y arranca la imagen; en la última "
     "verificación pasaron 464 pruebas del servidor, 95 del cliente y 36 de extremo a extremo. El código está en "
     "https://github.com/SirNaze0/proyecto-ashaninka (rama `mejora`).",
     "El entorno fue Windows 11 en un AMD Ryzen 7 5700X (8 núcleos, 16 hilos, 24 GB, GPU GTX 1060 de 6 GB para el "
     "traductor, en fp16 por carecer de bf16 nativo) y un Intel de 12 hilos para repetir mediciones. El servidor "
     "usa Python 3.11 con FastAPI 0.142, SQLModel 0.0.47, PyTorch 2.14 y Transformers 5.18; el traductor, un "
     "entorno propio con PyTorch 2.6 (CUDA 12.4), Transformers 4.57 y PEFT 0.17; y la PWA, TypeScript, Preact 11, "
     "Vite 8, three.js 0.186 y three-vrm 3.5. Las versiones quedan fijadas en archivos de bloqueo y los modelos "
     "por revisión y SHA-256. A falta de integración continua remota, un gancho de pre-commit ejecuta el análisis "
     "estático y las pruebas rápidas, y un script de un comando ejecuta todas las pruebas, compila la PWA, lanza "
     "las pruebas de extremo a extremo en un navegador real y construye y arranca la imagen (resultados en la "
     "sección 5.2). El código está en https://github.com/SirNaze0/proyecto-ashaninka (rama `mejora`).", None),
]

for c in CAMBIOS:
    viejo, nuevo = c[0], c[1]
    estilo = c[2] if len(c) > 2 else None
    xml_viejo = par_v4(viejo, estilo)
    n = doc.count(xml_viejo)
    if n != 1:
        sys.exit(f"el párrafo aparece {n} veces (se esperaba 1): {viejo[:70]}…")
    doc = doc.replace(xml_viejo, "" if nuevo is None else par(nuevo, estilo))

# ---------------------------------------------------------------- 2. sección 5
S = []
h2 = lambda t: S.append(par(t, "Heading2"))
h3 = lambda t: S.append(par(t, "Heading3"))
p = lambda t: S.append(par(t))
tbl = lambda *a: S.append(tabla(*a))

h2("5 Validación")
p("La validación comprende tres niveles: una evaluación técnica del artefacto, que contrasta cada propiedad y "
  "requisito con una meta fijada antes de medir; una evaluación perceptiva con hablantes nativos, que mide la "
  "inteligibilidad y la naturalidad de la voz; y un experimento de comprensión intra-sujeto que compara las "
  "cuatro condiciones de presentación. La evaluación técnica está completa (5.2). Para los dos niveles con "
  "personas se describen el protocolo y la verificación de sus instrumentos (5.3 y 5.4); sus resultados se "
  "reportan en 5.5 tras la aprobación del comité de ética y el trabajo de campo.")

h3("5.1 Diseño de la validación")
p("Cada pregunta de validación se deriva de las tres propiedades enunciadas en la sección 3 (P1: error de "
  "sincronía acotado por el cuadro de animación; P2: consumo de datos cercano a un 97 % menor que el de un video "
  "de 480p; P3: reproducción en teléfonos sin GPU dedicada), de los requisitos R1–R10 de la sección 4 o del "
  "objetivo de acceso a la información (Tabla 5). Las métricas, las metas y las reglas de decisión se "
  "registraron por escrito y con fecha antes de cada medición; cuando una definición cambió se añadió una "
  "revisión fechada sin borrar la anterior, y ninguna meta se ajustó tras ver los datos. Cada resultado se "
  "guarda en un JSON versionado con el *commit*, el equipo y las semillas.")
p("El escenario de uso previsto es un servicio en la nube al que el teléfono accede desde el navegador: el "
  "servidor traduce, sintetiza y empaqueta por lotes, y el teléfono descarga los archivos estáticos, los guarda "
  "y los reproduce, dibujando el avatar con su propia GPU. En este trabajo el servicio se desplegó en local con "
  "Docker Compose (Fig. 2), con la misma imagen que se usaría en la nube. Las mediciones del servidor se "
  "hicieron en CPU (Intel de 12 hilos y AMD de 16 hilos); las del cliente, en Chromium controlado por "
  "Playwright con aceleración por GPU, con y sin un perfil móvil simulado (CPU cuatro veces más lenta y red 4G "
  "de 9 Mbps y 150 ms de latencia). El material procede del corpus AmericasNLP, cuya partición de prueba se "
  "reservó para la inteligibilidad y nunca se usó para ajustar, de 30 pseudo-noticias de tres oraciones del "
  "corpus y de notas reales de TV Perú.")
tbl("Tabla 5 Niveles de validación, preguntas y métricas",
    [21, 40, 39],
    ["Nivel", "Pregunta (propiedad o requisito)", "Métrica y meta"],
    [["Técnico", "¿Es consistente lo que se sintetiza? (R2, R3)", "CER de ida y vuelta; menor que eSpeak NG"],
     ["Técnico", "¿Están sincronizados boca y texto? (P1, R4)", "Desfase total y del resaltado; < 80 ms"],
     ["Técnico", "¿Es ligera y rápida la entrega? (P2, R5, R6)", "Carga inicial < 3 MB; TTFA p95 < 2 s"],
     ["Técnico", "¿Funciona sin red y en el móvil? (P3, R7)", "Reproducción sin red; ≥ 20 fps o imagen fija"],
     ["Técnico", "¿Es íntegro y reproducible? (R1, R2, R8–R10)", "Pruebas automáticas; 0 fallos"],
     ["Perceptivo", "¿Es inteligible y natural la voz?", "Acierto por palabra clave; MOS de 1 a 5"],
     ["Experimento", "¿Qué aporta cada canal a la comprensión?", "Proporción de aciertos por condición"]])

h3("5.2 Evaluación técnica del artefacto")
p("**Canal lingüístico.** Sobre 200 oraciones de desarrollo, BiTAM obtuvo un chrF++ de 26,39, y de 26,32 con "
  "los lotes de cuatro que usa el sistema, que redujeron el tiempo de traducción de tres notas reales de TV Perú "
  "de 978 s a 494 s. Sin adaptador ortográfico, el 52,95 % de las palabras contenía caracteres que el "
  "tokenizador de MMS descarta; con él, el 3,77 %. En la prueba de ida y vuelta sobre 100 oraciones de "
  "desarrollo, el adaptador redujo el CER de 0,150 (IC 95 %: 0,138–0,162) a 0,059 (0,051–0,066), y el "
  "tokenizador propio lo llevó a 0,055 (diferencia pareada −0,0034; *p* = 0,046). Sobre 200 oraciones de "
  "prueba, el CER de MMS fue 0,0516 (IC 95 %: 0,0459–0,0573), frente a 0,2291 (0,2203–0,2382) de eSpeak NG con "
  "voz castellana. Como el reconocedor y el sintetizador de MMS comparten datos de entrenamiento, esta medida "
  "estima la consistencia del canal y no sustituye a la evaluación con oyentes (5.3).")
p("**Sincronía.** En 50 de 50 oraciones, la suma de las duraciones reprodujo exactamente la longitud del "
  "audio. Frente a la alineación forzada por CTC en 40 oraciones (211 palabras), el error en el centro de "
  "palabra fue de 63,9 ms de media (IC 95 %: 57,4–71,1) y 34 ms de mediana, menor de 80 ms en el 74 % de las "
  "palabras. Sobre 40 clips renderizados, la correlación cruzada agregada entre la apertura de la boca y la "
  "envolvente del audio dio un desfase sistemático de −10,8 ms (IC 95 %: −18,5 a −2,1; la boca se adelanta); "
  "clip a clip las estimaciones no fueron concluyentes, y SyncNet no distinguió los clips de un control con el "
  "audio desplazado. Con el error del reloj del cliente (≤ 7,5 ms en régimen y 36,6 ms al arrancar), el "
  "desfase total estimado es de 26 ms y 55 ms. El resaltado del texto tuvo un desfase de 15,9 ms en el p95 y "
  "cubrió el 100 % de los fragmentos.")
p("**Entrega.** El audio Opus se midió a 25,8 kbps, unos 194 KB por minuto: alrededor de un 97 % menos que los "
  "7,5 MB de un minuto de video de 480p, cifra calculada y no medida de punta a punta. La interfaz inicial "
  "pesa 31,9 KB comprimida; hasta el primer audio se transfirieron como máximo 0,12 MB en C1–C3 y 2,83 MB en "
  "C4, que incluye el avatar diferido. Con el perfil móvil y caché fría, el tiempo hasta el primer audio "
  "(TTFA) fue de 73,5 ms en el p95 (13,3 ms sin limitación), y el hueco entre oraciones, de 20,1 ms. Sin "
  "conexión, la aplicación abrió y reprodujo la noticia completa en los nueve casos probados, y los 25 eventos "
  "generados sin red llegaron al servidor sin duplicados. Con GPU, el avatar se dibujó a 60 fps, también con "
  "la CPU cuatro veces más lenta; la GPU fue de escritorio, por lo que falta medir una GPU móvil integrada. Sin "
  "aceleración gráfica, el cliente pasó a la imagen fija y conservó el audio y el texto, como se diseñó.")
p("**Servidor.** El factor de tiempo real de la síntesis fue 0,19 (AMD) y 0,25 (Intel; p95 0,30), con un pico "
  "de 1,06 GB de memoria y sin GPU. Sirviendo archivos empaquetados, el TTFA del servidor fue de 44 ms en el p95 "
  "con un cliente y 66 ms con ocho; la síntesis en vivo tardó 2357 ms con un cliente y no cumple la meta de "
  "2 s, lo que justifica el modo por lotes. Empaquetar 50 noticias diarias toma unos 2,4 min, por lo que "
  "bastaría una máquina virtual de 2 vCPU y 2 GB sin GPU; el costo del canal de texto se dio en 4.5.")
p("**Integridad.** Pasaron 464 de 467 pruebas del servidor (3 omitidas por diseño), 95 de 95 del cliente y 36 "
  "de 36 de extremo a extremo, entre ellas 36 de seguridad y la auditoría de accesibilidad con axe-core "
  "(0 violaciones críticas o graves). La imagen Docker se construyó y arrancó sin privilegios de "
  "administrador, y los pesos descargados coincidieron con su SHA-256. En la exportación del experimento, el "
  "verificador de privacidad no halló datos identificables y detectó un dato personal inyectado como control "
  "negativo. La Tabla 6 resume el cumplimiento.")
tbl("Tabla 6 Cumplimiento de las propiedades y los requisitos técnicos",
    [15, 24, 33, 28],
    ["Req.", "Meta", "Resultado", "Estado"],
    [["P1, R4", "< 80 ms", "26 ms (55 ms al arrancar); resaltado 15,9 ms", "Cumplido en escritorio"],
     ["P2, R5", "< 3 MB", "31,9 KB; C4 2,83 MB", "Cumplido"],
     ["R6", "TTFA p95 < 2 s", "73,5 ms con perfil móvil", "Cumplido por lotes"],
     ["P3, R7", "Sin red; ≥ 20 fps", "9/9 casos; 60 fps con GPU", "Simulado; falta un Android real"],
     ["R3", "Duraciones exactas", "50/50 oraciones", "Cumplido"],
     ["R2, R3", "CER < eSpeak NG", "0,052 frente a 0,229", "Cumplido"],
     ["R1, R2, R8–R10", "0 fallos", "595 pruebas", "Cumplido en local"]])

h3("5.3 Evaluación perceptiva con hablantes nativos")
p("Participan [PENDIENTE: número de oyentes y su distribución por variante] hablantes nativos de asháninka, "
  "mayores de edad, que declaran su variante y dan su consentimiento según el protocolo aprobado por el comité "
  "de ética [PENDIENTE: número y fecha de aprobación]. Cada oyente escucha, en orden aleatorio y sin saber qué "
  "motor lo produjo, oraciones de la partición de prueba sintetizadas con MMS y con eSpeak NG; escribe lo que "
  "entiende y puntúa la naturalidad de 1 a 5 (MOS). El 10 % de los audios se repite para medir la fiabilidad "
  "del propio oyente.")
p("El acierto se mide sobre tres palabras clave por oración (las tres primeras de cinco o más letras, una regla "
  "fija sin criterio lingüístico propio), junto con su CER. Se reportan la media de cada motor y la diferencia "
  "pareada MMS − eSpeak NG con IC 95 % por *bootstrap* sobre oyentes (B = 2000), el alfa de Krippendorff "
  "ordinal para el acuerdo en el MOS y un desglose por variante. El kit se verificó con 30 oyentes simulados de "
  "parámetros conocidos y recuperó el acierto y el MOS verdaderos de ambos motores dentro de su IC 95 %.")

h3("5.4 Experimento de comprensión")
p("**Diseño.** Intra-sujeto, con cuatro condiciones: C1 solo texto (referencia), C2 solo voz, C3 voz y texto "
  "resaltado, y C4 voz, texto y presentadora virtual. Cada participante recibe cuatro noticias revisadas por un "
  "hablante, una por condición, en el orden que fija un cuadrado latino de Williams 4 × 4 a partir de su código "
  "anónimo, y la noticia rota entre posiciones. Así cada participante actúa como su propio control, y los "
  "contrastes entre condiciones consecutivas aíslan el aporte de la voz, del resaltado y del avatar.")
p("**Participantes.** Adultos hablantes de asháninka de las comunidades participantes, con consentimiento "
  "informado oral en su lengua. Para un efecto de *d* = 0,5 de C3 frente a C1, una simulación con el mismo "
  "modelo de análisis y un 6 % de abandono estima 64 participantes para una potencia de 0,80 (α = 0,05). El "
  "tamaño final se recalcula con la varianza del piloto: [PENDIENTE: N ajustado tras el piloto]. Se excluye a "
  "quien complete menos de cuatro bloques.")
p("**Procedimiento y medidas.** Tras cada noticia, el participante responde cuatro ítems de comprensión de "
  "opción múltiple, en modalidad oral y redactados por un hablante, la escala de esfuerzo mental de Paas (1–9) "
  "y tres ítems de aceptabilidad (1–5). La aplicación registra además el tiempo en pantalla y de escucha, las "
  "repeticiones, las pausas y la degradación del avatar; al final se recogen la variante, el rango de edad, la "
  "alfabetización autodeclarada y la familiaridad con la tecnología. No se guarda ningún dato personal.")
p("**Análisis.** El análisis primario es un modelo lineal mixto de la proporción de aciertos, con la condición, "
  "la posición, la noticia y la alfabetización como efectos fijos y un intercepto aleatorio por participante; "
  "los contrastes C2−C1, C3−C2 y C4−C3 se corrigen por Holm. Como análisis secundarios se aplican las pruebas "
  "de Friedman y Wilcoxon con tamaño de efecto *r*, un *bootstrap* sobre participantes (B = 2000) y dos "
  "análisis de sensibilidad: sin los bloques con el avatar degradado y con la proporción de segmentos "
  "bloqueados como covariable. Los datos del piloto no entran en el análisis confirmatorio.")
p("**Verificación del instrumento.** Con participantes sintéticos que recorren la API real, la asignación quedó "
  "balanceada en ciclos de 16, 32 y 48 participantes, los reenvíos no crearon duplicados y, en 200 réplicas de "
  "32 participantes, el IC 95 % de los tres contrastes cubrió el efecto verdadero en el 94,5 %, 94,5 % y "
  "95,5 % de los casos. Estos valores validan el instrumento, no el efecto del sistema.")

h3("5.5 Resultados de la evaluación con personas")
p("Las sesiones se realizaron en [PENDIENTE: comunidades, fechas y modalidad de las sesiones]. Del total de "
  "participantes reclutados se analizaron [PENDIENTE: reclutados, excluidos con su motivo y analizados, en "
  "la evaluación perceptiva y en el experimento]. La Tabla 7 reúne los resultados.")
tbl("Tabla 7 Resultados de la evaluación con personas",
    [24, 38, 38],
    ["Medida", "Resultado", "Contraste o acuerdo (IC 95 %)"],
    [["Acierto por palabra clave", "[PENDIENTE: MMS y eSpeak NG]", "[PENDIENTE: MMS − eSpeak NG]"],
     ["MOS de naturalidad (1–5)", "[PENDIENTE: MMS y eSpeak NG]", "[PENDIENTE: diferencia y alfa de Krippendorff]"],
     ["Comprensión (0–1)", "[PENDIENTE: media en C1–C4]", "[PENDIENTE: C2−C1, C3−C2, C4−C3 con p de Holm]"],
     ["Esfuerzo (1–9)", "[PENDIENTE: media en C1–C4]", "[PENDIENTE: Friedman y Wilcoxon]"],
     ["Aceptabilidad (1–5)", "[PENDIENTE: media en C1–C4]", "[PENDIENTE: Friedman y Wilcoxon]"]])
p("[PENDIENTE: párrafo que describa los resultados de la Tabla 7 sin interpretarlos (la interpretación va en "
  "la sección 6), con el análisis de sensibilidad, el desglose por variante y la Fig. 4: comprensión media por "
  "condición con su IC 95 %.]")

# ---------------------------------------------------------------- 3. insertar antes de «Referencias»
marca = '<w:t xml:space="preserve">Referencias</w:t>'
if doc.count(marca) != 1:
    sys.exit("no se encontró un único encabezado «Referencias»")
ini = doc.rfind("<w:p>", 0, doc.find(marca))
doc = doc[:ini] + "".join(S) + doc[ini:]
open(doc_p, "w", encoding="utf-8", newline="").write(doc)
print(f"cambios aplicados: {len(CAMBIOS)}; párrafos y tablas de la sección 5: {len(S)}")
