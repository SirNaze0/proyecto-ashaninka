# Recortes de redundancia sobre el cuerpo del v10, antes de pasarlo al formato de la revista.
# Cada cambio localiza un párrafo por el comienzo de su texto (debe ser único) y lo sustituye o lo borra. Las
# citas usan la numeración del v10 y la forma autor-año: construir_formato.py las renumera con el resto.
# No se quita ningún resultado ni ninguna referencia: solo repeticiones de ideas y de cifras entre secciones.
import re
import sys

from lxml import etree

from marcado import par, tabla

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
w = lambda tag: f"{{{W}}}{tag}"

# (comienzo del texto del párrafo en el v10, texto nuevo con marcado o None para borrarlo, estilo)
PARRAFOS = [
    # 2 y 2.1: lo que ya dice la introducción
    ("Ningún trabajo previo reúne",
     "Esta sección revisa la literatura que aporta a cada etapa del sistema propuesto, al problema de acceso y a la "
     "dimensión ética, y concluye con las brechas que motivan el trabajo.", None),
    ("Los estudios con pueblos indígenas coinciden",
     "En comunidades del noroeste de Canadá, la radio, internet y la televisión por cable fueron los principales "
     "medios durante la pandemia de COVID-19, y parte de los participantes no contaba con internet [5]. En la "
     "Amazonía peruana, la comunicación sanitaria en Loreto y Junín enfrentó barreras lingüísticas, videos poco "
     "claros y demoras en la contratación de radios locales [7]. La brecha digital agrava el panorama: las "
     "intervenciones digitales en América Latina consideran poco las particularidades culturales indígenas [41], y "
     "en una comunidad aborigen remota de Australia el uso de internet está condicionado por una conectividad "
     "limitada [42]. Estos trabajos caracterizan el problema, pero no proponen servicios informativos adaptados a "
     "esas condiciones.", None),
    # 2.2–2.5: redacción condensada, con todas las citas
    ("La síntesis neuronal depende",
     "La síntesis neuronal requiere grandes corpus de texto y audio emparejados, de los que carecen las lenguas de "
     "bajos recursos [13]; para ese escenario, el proyecto SGILE desarrolló con comunidades indígenas de Canadá la "
     "herramienta EveryVoice [15]. La estrategia predominante es la transferencia desde lenguas con abundantes "
     "datos, mediante datos solo de texto [1], transferencia por etapas [22], síntesis translingüe con 10 a 20 "
     "minutos de datos [25] o preentrenamiento multilingüe [26], y los modelos zero-shot llegan a lenguas no "
     "vistas [2], [24]. Para el despliegue se proponen el ajuste eficiente en parámetros [29] y arquitecturas no "
     "autorregresivas [30], aunque la instalación y el costo computacional dificultan adoptar herramientas "
     "abiertas [28] y la latencia y los riesgos de la voz sintética son criterios de diseño [23].", None),
    ("AmericasNLI [17] construyó",
     "AmericasNLI [17] construyó un conjunto paralelo en diez lenguas indígenas de América, entre ellas el "
     "asháninka, y mostró que su traducción automática tiene todavía una calidad limitada; otras propuestas "
     "traducen de texto a voz [21] y de voz a voz [47] con pocos datos, y la Unión Europea de Radiodifusión ya usa "
     "traducción automática para intercambiar noticias [38]. La síntesis requiere además texto normalizado y su "
     "transcripción fonética, resuelta con transductores de estados finitos para el malayalam [45] y con "
     "espectrogramas Mel para el yuhmu [46]; en el reconocimiento del habla de lenguas indígenas de América, la "
     "complejidad de cada lengua pesa más que el volumen de datos [48]. Ningún trabajo lleva la traducción hasta "
     "una presentación multimodal para una lengua amazónica, y la evidencia sobre normalización ortográfica en "
     "estas lenguas es escasa.", None),
    ("Las revisiones sobre animación facial",
     "Las revisiones sobre animación facial guiada por audio [3], [9], [14], [16] señalan como retos la sincronía "
     "labial, la generalización, el tiempo real en dispositivos pequeños y la falta de directrices éticas, y Meng "
     "et al. [14] observan que la sincronía en tiempo real y la incompatibilidad de interfaces aparecen al integrar "
     "los componentes. Los métodos 2D [31], [34], [35] y 3D, basados en NeRF o Gaussian Splatting [32], [33], [36], "
     "se entrenan sobre todo en inglés y chino [19], requieren GPU y producen video, lo que limita su uso con "
     "conectividad reducida.", None),
    ("Los presentadores de noticias con IA",
     "Los presentadores de noticias con IA se han estudiado desde la aceptación: atractivo percibido [4], "
     "credibilidad [11], actividad cognitiva ante la voz sintética [12] y percepción de la audiencia [18]; RTVE "
     "experimenta con IA multimodal para el servicio público [39]. La evidencia sobre comprensión viene de otros "
     "dominios: un rostro sintético mejoró la comprensión del habla en ruido [6], la imagen y la voz de los agentes "
     "pedagógicos influyen en la retención [10] con efectos variables sobre la carga cognitiva [40], y materiales "
     "en quechua en audio y video mejoraron el conocimiento de escolares [8], aunque sin voz sintética ni avatar.",
     None),
    ("La IA puede promover",
     "La IA puede promover los sistemas de conocimiento indígena, pero también erosionarlos y apropiarse de datos "
     "sin respetar su soberanía [20]; se ha propuesto repensarla desde los marcos de conocimiento indígena [44], "
     "la tecnología lingüística es también un proceso político [43] y la voz sintética exige gobernanza previa a "
     "su despliegue [23]. Estos aportes son sobre todo conceptuales y rara vez se aplican en un sistema "
     "desplegado.", None),
    # 3: la definición del PVNA ya está en la introducción
    ("Se propone el Presentador Virtual", None, None),
    ("El servidor trabaja por lotes:",
     "La Fig. 1 muestra los nueve componentes del PVNA y los datos que intercambian. El servidor trabaja por "
     "lotes: adquiere las notas de TV Perú, las traduce al asháninka con BiTAM (traductor desarrollado por E. M. F. "
     "Bayes Enriquez y C. A. Torres Tineo en una tesis paralela del grupo), normaliza el texto y lo sintetiza. Las duraciones que produce el sintetizador se "
     "convierten en una línea de tiempo que gobierna, con un mismo reloj, la boca del avatar y el resaltado del "
     "texto; el audio se comprime en Opus y se publica como archivos estáticos. En el "
     "cliente, una aplicación web progresiva guarda las noticias mientras hay señal y las reproduce después sin "
     "conexión.", None),
    # 3: las seis viñetas de fundamentos, en un párrafo con las mismas citas
    ("Fundamentos. El diseño se apoya",
     "**Fundamentos.** El diseño se apoya en la transferencia para la síntesis en lenguas de bajos recursos [1], "
     "[2], [22], [25], [26], que justifica usar un modelo preentrenado sobre más de mil lenguas (Pratap et al., "
     "2024); en la correspondencia fonema-visema [3], [9]; en el aprendizaje multimedia [6], [10], [40], que "
     "anticipa tanto el beneficio de combinar canales como el riesgo de redundancia; en la comunicación en lengua "
     "materna [5], [7], [8], [18]; en la arquitectura offline-first [37], [41], [42]; y en reglas auditables [45] y "
     "la gobernanza de datos indígenas (Carroll et al., 2020) [20], [23], [43], [44].", None),
    ("Transferencia para la síntesis en lenguas", None, "ListParagraph"),
    ("Correspondencia fonema-visema", None, "ListParagraph"),
    ("Aprendizaje multimedia y agencia social", None, "ListParagraph"),
    ("Comunicación en lengua materna", None, "ListParagraph"),
    ("Arquitectura offline-first", None, "ListParagraph"),
    ("Reglas explícitas y gobernanza", None, "ListParagraph"),
    # 3: «Novedad» repetía las brechas; queda la novedad y las tres propiedades
    ("Novedad. Una sola línea",
     "**Novedad.** Una sola línea de tiempo, obtenida de las duraciones que produce el propio sintetizador, "
     "sincroniza a la vez la voz, el texto y el avatar, y se entrega sin video, sin datos audiovisuales en "
     "asháninka y sin inferencia en el dispositivo a un cliente que la reproduce con o sin conexión. De su diseño "
     "se infieren tres propiedades que se verifican en la sección 5: un error de dibujo de la boca acotado por un "
     "cuadro de animación, ≤ 33 ms a 30 fps (P1), al que el desfase total suma el reloj del audio y el sesgo de los "
     "tiempos; un consumo de datos cerca de 97 % menor que un video de 480p, unos 190 KB "
     "previstos frente a 7,5 MB por minuto (P2); y la reproducción en teléfonos sin GPU dedicada (P3).", None),
    # 3.2, 3.8, 4.1, 4.2 y 5.4: detalle menor condensado
    ("Corre como servicio aparte",
     "Corre como servicio aparte, porque sus dependencias son incompatibles con las del sintetizador, y recibe las "
     "oraciones en lotes de cuatro, que reducen a la mitad el tiempo de traducción sin pérdida apreciable de "
     "calidad (sección 5.2). La tesis de BiTAM reporta un chrF++ (Popović, 2015) de 24,50 en el conjunto de prueba "
     "oficial de AmericasNLP; la sección 5.2 lo mide sobre el de desarrollo, por lo que ambas cifras no son "
     "comparables. Como la salida está en minúsculas, un paso determinista restituye las mayúsculas copiando de "
     "la oración de origen los nombres propios, las siglas y la mayúscula inicial, sin inventar formas. Toda "
     "traducción se guarda como automática sin revisar, y solo un hablante puede marcarla como revisada.", None),
    ("Un service worker",
     "Un *service worker* (W3C, 2022) escrito a mano precarga la interfaz, pide el catálogo a la red primero y "
     "sirve manifiestos, tiempos, audio y modelo del avatar desde la caché. Como el reproductor pide el audio por "
     "rangos y la caché guarda archivos completos, el propio *service worker* construye la respuesta 206, de modo "
     "que la reproducción y los saltos funcionan igual sin red. Las bibliotecas del avatar y su modelo solo se "
     "descargan en la condición con avatar.", None),
    ("La aplicación se empaqueta",
     "La aplicación se empaqueta en una imagen de varias etapas (PWA compilada; Python 3.11, eSpeak NG y FFmpeg "
     "con un usuario sin privilegios) que Docker Compose orquesta junto con el proxy Caddy (Fig. 2). Solo el proxy "
     "publica puertos; la base de datos, el audio, los modelos y los certificados viven en volúmenes; y los pesos "
     "de la voz los descarga y verifica un servicio que se ejecuta una vez. El paso a una máquina virtual o a la "
     "nube solo requiere variables de entorno y un dominio, aunque hasta ahora solo se verificó el despliegue "
     "local en amd64, con el traductor ejecutado en el anfitrión.", None),
    ("La base de datos sostiene",
     "La base de datos sostiene dos propiedades del aporte: la trazabilidad de la procedencia y la integridad de "
     "los datos del experimento. El esquema, declarado con SQLModel sobre SQLite en modo WAL, separa contenido "
     "(noticia, procedencia, segmento, versión de recursos), síntesis (activo, ejecución), adquisición (ítem y "
     "configuración del canal) e instrumentación (evento, sesión, respuesta, material). Un disparador rechaza toda "
     "noticia sin procedencia válida; los identificadores únicos de ítems, eventos y respuestas hacen seguros los "
     "reintentos; y cada segmento guarda la huella de los recursos lingüísticos con que se generó. Los datos se "
     "conservan hasta su exportación o borrado, y el plazo debe fijarlo el comité de ética.", None),
    ("Procedimiento y medidas.",
     "**Procedimiento y medidas.** Tras cada noticia, el participante responde cuatro ítems de comprensión de "
     "opción múltiple, en modalidad oral y redactados por un hablante, la escala de esfuerzo mental de Paas (1–9) "
     "y tres ítems de aceptabilidad (1–5). La aplicación registra además los tiempos, las repeticiones, las pausas "
     "y la degradación del avatar, y al final se recogen la variante, la edad, la alfabetización y la familiaridad "
     "con la tecnología, sin ningún dato personal.", None),
    # 3.1 y 3.3: detalle operativo condensado
    ("Un planificador comprueba cada 30 s",
     "Un planificador lanza cada cierto intervalo (de 15 min a 6 h) un ciclo que lee el canal RSS o la portada de "
     "TV Perú, extrae el titular, la fecha y los párrafos del cuerpo de las *n* notas más recientes y descarta las "
     "vacías y las duplicadas. El cuerpo se segmenta en oraciones y se recorta al prefijo más largo de oraciones "
     "completas que respeta dos límites:", None),
    ("Las oraciones cortas reducen",
     "Las oraciones cortas reducen los errores de traducción en lenguas de bajos recursos [17] y se escuchan como "
     "unidades de sentido. Si el traductor no responde, la nota queda pendiente y nunca se publica en castellano; "
     "tras tres fallos se descarta.", None),
    ("En lugar de transductores de estados finitos",
     "En lugar de transductores de estados finitos [45] (Mohri, 1997), el componente aplica reglas declarativas con "
     "un estado cada una (validada, candidata del corpus o supuesto pendiente de un lingüista), y cada oración "
     "guarda la huella SHA-256 de los recursos con que se procesó. La unificación lleva las grafías alternativas a "
     "la mayoritaria del corpus AmericasNLP (tz → ts, qu ante e/i → k, c → k, v → b); las cifras, fechas, siglas y "
     "palabras castellanas se resuelven con tablas que esperan la validación de un lingüista y, mientras tanto, se "
     "leen en castellano o quedan sin resolver, sin que ningún *token* se descarte (para las notas automáticas sin "
     "revisar se usa una tabla provisional de 18 reglas, nunca aplicada al experimento). Un mapa de alineación "
     "registra qué fragmento original produjo cada fragmento canónico. Después, cada palabra *w* se segmenta en "
     "grafemas del inventario 𝒢 (20 grafemas del corpus) eligiendo en cada posición *i* el más largo que coincide, "
     "de modo que ⟨ch⟩, ⟨sh⟩, ⟨ts⟩ y ⟨ty⟩ forman una unidad:", None),
    # 3.5: la primera y la última frase repetían «Novedad»
    ("Este componente concentra la novedad.",
     "El inicio *sᵢ* de cada carácter adaptado es la suma de las duraciones de los caracteres anteriores, y su fin "
     "es *eᵢ* = *sᵢ* + *τᵢ*. Con el mapa canónico–sintetizador, cada fragmento canónico recibe el intervalo de los "
     "caracteres que produjo (repartido en partes iguales si produjo varios, o de duración nula si no produjo "
     "audio), y con el mapa original–canónico cada fragmento del texto original recibe el suyo; así «MINSA» o "
     "«2026» se resaltan mientras suena su forma expandida. Cada palabra hereda el inicio de su primer grafema y el "
     "fin del último; la sección 5.2 contrasta estos tiempos con el alineador forzado por CTC (Graves et al., "
     "2006) de MMS.", None),
    ("El resultado es una curva lineal",
     "El resultado es una curva lineal por tramos, descrita por fotogramas clave, que el cliente solo interpola. "
     "Cada oración produce un JSON de unos 17 KB (8 KB de pista de visemas) con los fragmentos, las palabras y la "
     "pista.", None),
    # 4 y 4.1: sin la frase de plantilla y sin la lista de patrones, que repetía la sección 3 y la Tabla 3
    ("Esta sección describe cómo se organizó",
     "Esta sección describe cómo se organizó, construyó y verifica el software que operacionaliza el PVNA. El "
     "diseño responde a diez requisitos: adquisición con procedencia (R1), nunca publicar castellano como asháninka "
     "ni inventar datos lingüísticos (R2), voz con tiempos por carácter (R3), desfase menor de 80 ms (R4), carga "
     "inicial menor de 3 MB (R5), tiempo hasta el primer audio menor de 2 s en el p95 (R6), funcionamiento sin "
     "conexión (R7), experimento intra-sujeto C1–C4 contrabalanceado y sin datos personales (R8), "
     "reproducibilidad (R9) y protección del servicio público (R10).", None),
    ("El servidor es un monolito modular",
     "El servidor es un monolito modular organizado como una tubería de filtros (componentes 1–6) que se pueden "
     "probar por separado; el traductor es un servicio satélite, separado por la incompatibilidad de sus "
     "dependencias; y el cliente ejecuta la sincronía, de modo que el servidor solo entrega archivos estáticos. Una "
     "interfaz `TTSEngine` permite cambiar de motor, y las cabeceras de seguridad, el límite de tasa y el modo "
     "público son middlewares ASGI puros, porque la variante que acumula la respuesta rompería el NDJSON y las "
     "respuestas 206. La Tabla 3 resume las decisiones de mayor efecto: la especificación inicial preveía colas "
     "Celery/Redis, PostgreSQL, React y un servidor con GPU, y las mediciones llevaron a simplificarla.", None),
    # 4.4: la tabla de módulos se resume en un párrafo
    ("La Tabla 4 relaciona los módulos",
     "El código se organiza en once módulos: uno por cada componente de la sección 3 (adquisición, traducción, "
     "normalización, síntesis, visemas, empaquetado, API, caché sin conexión y reproductor), más la "
     "instrumentación del experimento y la persistencia. La gestión de noticias se hace por la línea de comandos; "
     "en modo público, una lista blanca deja abiertas solo la salud, el catálogo, la síntesis en lectura, el envío "
     "de eventos y el estado del canal.", None),
    # 4.3: el registro previo de métricas se explica en 5.1; las versiones exactas están en el repositorio
    ("El desarrollo fue incremental",
     "El desarrollo fue incremental, en seis fases con criterios de aceptación medibles y puertas de aprobación "
     "(texto, síntesis, alineación y avatar, interfaz, experimento y despliegue) y cuatro iteraciones posteriores; "
     "cada fase dejó sus resultados en un JSON versionado, del que se regeneran los documentos. El código, las "
     "pruebas y la documentación técnica se escribieron con Claude Code (Anthropic), un agente de programación "
     "basado en modelos de lenguaje, a partir de especificaciones por fase y con instrucciones que prohíben "
     "inventar datos lingüísticos; el responsable del proyecto revisó cada entrega y tomó las decisiones de diseño, "
     "y ninguna cifra ni recurso validado fue generado por el agente.", None),
    ("El entorno fue Windows 11",
     "El entorno fue Windows 11 en un AMD Ryzen 7 5700X (16 hilos, 24 GB, con una GTX 1060 solo para el "
     "traductor) y un Intel de 12 hilos para repetir mediciones. El servidor usa Python 3.11, FastAPI, SQLModel y "
     "PyTorch; el traductor, un entorno propio con PEFT; y la PWA, TypeScript, Preact y three.js. Las versiones "
     "quedan fijadas en archivos de bloqueo y los modelos, por revisión y SHA-256. Un gancho de pre-commit ejecuta "
     "el análisis estático y las pruebas rápidas, y un script de un comando ejecuta todas las pruebas, compila la "
     "PWA, lanza las pruebas de extremo a extremo y construye y arranca la imagen. El repositorio es privado y "
     "está disponible a solicitud de los autores.", None),
    # 4.4: el diseño del experimento se describe en 5.4
    ("M10 asigna las condiciones",
     "El módulo del experimento implementa el diseño descrito en la sección 5.4. La Fig. 3 muestra la PWA en el "
     "viewport de un teléfono Android de gama media.", None),
    ("Para una oración de n caracteres",
     "Para una oración de *n* caracteres, el procesamiento propio es lineal: segmentación grafémica "
     "O(*n*(*R*+*L*)), proyección de tiempos O(*n*+*m*), pista de visemas O(*g*) y clave de caché O(*n*). Sobre las "
     "883 oraciones de desarrollo, el canal de texto tarda 0,78 ms por oración (p95 1,68 ms), frente a unos 190 ms "
     "de síntesis por segundo de audio: la inferencia domina por más de dos órdenes de magnitud. En el cliente, cada "
     "cuadro cuesta O(log *K* + *C*) por búsqueda binaria y O(*W*) para el reloj (*C* = 6, *W* = 24), un costo "
     "prácticamente constante; el análisis espectral continuo que exigen los métodos que estiman visemas desde el "
     "audio se sustituye por una única pasada en el servidor.", None),
    # 5
    ("La validación comprende tres niveles",
     "La validación tiene tres niveles (Tabla 5): una evaluación técnica, ya completa (5.2), y dos con personas, "
     "una evaluación perceptiva (5.3) y un experimento de comprensión (5.4), de los que se presentan el protocolo "
     "y la verificación de sus instrumentos; sus resultados se reportarán en 5.5.", None),
    ("Cada pregunta de validación",
     "Cada pregunta de validación se deriva de las propiedades P1–P3 de la sección 3, de los requisitos R1–R10 de "
     "la sección 4 o del objetivo de acceso a la información. Las métricas, las metas y las reglas de decisión se "
     "registraron con fecha antes de cada medición, ninguna meta se ajustó tras ver los datos y cada resultado se "
     "guarda en un JSON versionado con el *commit*, el equipo y las semillas.", None),
    ("El escenario de uso previsto",
     "Las mediciones del servidor se hicieron en CPU (Intel de 12 hilos y AMD de 16 hilos), sobre el despliegue "
     "local de la Fig. 2; las del cliente, en Chromium con aceleración por GPU, con y sin un perfil móvil simulado "
     "(CPU cuatro veces más lenta y red 4G de 9 Mbps y 150 ms de latencia). El material procede del corpus "
     "AmericasNLP, cuya partición de prueba se reservó para la inteligibilidad y nunca se usó para ajustar, de 30 "
     "pseudo-noticias de tres oraciones del corpus y de notas reales de TV Perú.", None),
    ("Integridad. Pasaron 464",
     "**Integridad.** Pasaron 464 de 467 pruebas del servidor (3 omitidas por diseño), 95 de 95 del cliente y 36 "
     "de 36 de extremo a extremo, entre ellas 36 de seguridad y la auditoría de accesibilidad con axe-core "
     "(0 violaciones críticas o graves). La imagen Docker se construyó y arrancó sin privilegios de administrador, "
     "y los pesos descargados coincidieron con su SHA-256. En la exportación del experimento, el verificador de "
     "privacidad no halló datos identificables y detectó un dato personal inyectado como control negativo. La "
     "Tabla 5 resume el cumplimiento.", None),
    ("Diseño. Intra-sujeto",
     "**Diseño.** Intra-sujeto, con cuatro condiciones: C1 solo texto (referencia), C2 solo voz, C3 voz y texto "
     "resaltado, y C4 voz, texto y presentadora virtual. Cada participante recibe cuatro noticias revisadas por un "
     "hablante, una por condición, en el orden que fija un cuadrado latino de Williams 4 × 4 (Williams, 1949) a "
     "partir de su código anónimo, y la noticia rota entre posiciones. Así cada participante actúa como su propio "
     "control, y los contrastes entre condiciones consecutivas aíslan el aporte de la voz, del resaltado y del "
     "avatar.", None),
    # 5.4: artículo de sistema, como los de IEEE del corpus: sin hipótesis con nombre, con los contrastes
    # registrados de antemano que responden a la tercera pregunta
    ("Hipótesis. H1",
     "**Contrastes previstos.** La tercera pregunta se responde con los tres contrastes del análisis primario, "
     "fijados antes de recoger datos: la voz frente al texto (C2 − C1), el texto resaltado sumado a la voz "
     "(C3 − C2) y la presentadora sumada a la voz y el texto (C4 − C3). Cada uno se prueba de forma bilateral con "
     "la corrección de Holm; la previsión es que los tres sean positivos.", None),
    # 5.4: la potencia se calculó para C3 frente a C1, no para los contrastes consecutivos
    ("Participantes. Adultos hablantes",
     "**Participantes.** Adultos hablantes de asháninka de las comunidades participantes, con consentimiento "
     "informado oral en su lengua. Para un efecto de *d* = 0,5 de C3 frente a C1, una simulación con el mismo "
     "modelo de análisis y un 6 % de abandono estima 64 participantes para una potencia de 0,80 (α = 0,05). Ese "
     "cálculo toma como referencia el efecto acumulado de C3 frente a C1; los contrastes consecutivos son menores "
     "y pueden tener menos potencia, por lo que el tamaño final se recalcula con la varianza del piloto: "
     "[PENDIENTE: N ajustado tras el piloto]. Se excluye a quien complete menos de cuatro bloques.", None),
    # 6
    ("Esta sección interpreta los resultados",
     "Esta sección interpreta los resultados frente a las tres preguntas de la sección 1. Las subsecciones 6.3 y "
     "6.4 dependen del trabajo de campo y se presentan en dos versiones; con los datos se conservará solo la que "
     "corresponda.", None),
    ("Sobre la primera pregunta",
     "Sobre la primera pregunta, la evaluación técnica muestra que la integración es viable: la cadena completa "
     "funciona en CPU, reproduce sin conexión y cumple las metas técnicas en las condiciones en que se midieron "
     "(Tabla 5): en escritorio, con un perfil móvil simulado y en modo por lotes, ya que la síntesis en vivo no "
     "alcanza la meta de 2 s. Sobre la "
     "segunda, [PENDIENTE: acierto por palabra clave y MOS de MMS frente a eSpeak NG, y aceptabilidad media en "
     "C1–C4]. Sobre la tercera, [PENDIENTE: qué contrastes previstos (C2−C1, C3−C2 y C4−C3) resultaron "
     "significativos y con qué tamaño de efecto].", None),
    # 6.4: sin H1, con los contrastes previstos de 5.4
    ("La teoría cognitiva del aprendizaje multimedia predice",
     "La teoría cognitiva del aprendizaje multimedia predice que combinar los canales verbal y visual favorece la "
     "comprensión, pero también que la información redundante puede sobrecargar al receptor (Mayer, 2020); el "
     "metaanálisis de Li et al. [40] señala que la forma de combinar los medios modula la carga cognitiva. Los "
     "contrastes previstos (5.4) ponen a prueba ambas predicciones. [PENDIENTE: conservar solo la versión que "
     "corresponda.]", None),
    ("Versión A: se confirma H1.",
     "**Versión A: los contrastes son positivos.** Si la comprensión aumenta al añadir la voz y el texto resaltado "
     "[PENDIENTE: contrastes, tamaños de efecto e IC], el resultado extiende a hablantes de una lengua amazónica la "
     "mejora observada con un rostro sintético en el habla con ruido [6] y con materiales audiovisuales en quechua "
     "[8], y muestra que la voz sintética no anula ese beneficio, aunque en agentes pedagógicos la voz de máquina "
     "rindió peor que la humana [10]. Si C4 no mejora sobre C3, el avatar aportaría aceptabilidad pero no "
     "comprensión, coherente con los efectos variables de los agentes pedagógicos sobre la carga cognitiva [40].",
     None),
    ("Versión B: no se confirma H1.",
     "**Versión B: los contrastes no son positivos.** Si ningún contraste resulta significativo o la comprensión "
     "disminuye [PENDIENTE: resultados], el diseño permite separar tres explicaciones: la redundancia entre la voz "
     "y el texto resaltado (Mayer, 2020), que se reflejaría en un mayor esfuerzo mental en C3 y C4; una voz "
     "sintética menos eficaz que la humana [10], [12]; o una potencia insuficiente si el efecto real es menor que "
     "*d* = 0,5. El análisis de sensibilidad y la alfabetización como covariable ayudan a distinguirlas.", None),
    # 3.9 y 5.2: la cota de un cuadro (P1) es del dibujo, no del desfase total; los dos chrF++ no son comparables
    ("Por construcción, el desfase",
     "Por construcción, el error que añade el dibujo queda acotado por el periodo de refresco (16,7 ms a 60 fps, "
     "dentro de la cota de P1); el desfase total entre boca y sonido suma además el error del reloj del audio y el "
     "sesgo de los tiempos, y la sección 5.2 lo mide frente a la meta de 80 ms, dentro de los umbrales de "
     "detectabilidad (ITU-R, 1998). Una etiqueta visible indica que la voz y la presentadora son sintéticas [23], "
     "[44].", None),
    ("Canal lingüístico. Sobre 200",
     "**Canal lingüístico.** Sobre 200 oraciones de desarrollo, BiTAM obtuvo un chrF++ de 26,39, y de 26,32 con "
     "los lotes de cuatro que usa el sistema (el 24,50 de la sección 3.2 corresponde al conjunto de prueba "
     "oficial y no es comparable); los lotes redujeron el tiempo de traducción de tres notas reales de TV Perú de "
     "978 s a 494 s. Sin adaptador ortográfico, el 52,95 % de las palabras contenía caracteres que el tokenizador "
     "de MMS descarta; con él, el 3,77 %. En la prueba de ida y vuelta sobre 100 oraciones de desarrollo, el "
     "adaptador redujo el CER de 0,150 (IC 95 %: 0,138–0,162) a 0,059 (0,051–0,066), y el tokenizador propio lo "
     "llevó a 0,055 (diferencia pareada −0,0034; *p* = 0,046). Sobre 200 oraciones de prueba, el CER de MMS fue "
     "0,0516 (IC 95 %: 0,0459–0,0573), frente a 0,2291 (0,2203–0,2382) de eSpeak NG con voz castellana. Como el "
     "reconocedor y el sintetizador de MMS comparten datos de entrenamiento, esta medida estima la consistencia "
     "del canal y no sustituye a la evaluación con oyentes (5.3).", None),
    ("Sincronía. En 50 de 50",
     "**Sincronía.** En 50 de 50 oraciones, la suma de las duraciones reprodujo exactamente la longitud del audio. "
     "Frente a la alineación forzada por CTC en 40 oraciones (211 palabras), el error en el centro de palabra fue "
     "de 63,9 ms de media (IC 95 %: 57,4–71,1) y 34 ms de mediana, menor de 80 ms en el 74 % de las palabras. "
     "Sobre 40 clips renderizados, la correlación cruzada agregada entre la apertura de la boca y la envolvente "
     "del audio dio un desfase sistemático de −10,8 ms (IC 95 %: −18,5 a −2,1; la boca se adelanta); clip a clip "
     "las estimaciones no fueron concluyentes, y SyncNet no distinguió los clips de un control con el audio "
     "desplazado. Con el error del reloj del cliente (≤ 7,5 ms en régimen y 36,6 ms al arrancar el audio), el "
     "desfase total estimado es de 26 ms en régimen y 55 ms al arrancar, ambos por debajo de la meta de 80 ms; el "
     "segundo supera un cuadro porque incluye el reloj, que la cota de P1 no cubre. El resaltado del texto tuvo "
     "un desfase de 15,9 ms en el p95 y cubrió el 100 % de los fragmentos.", None),
    ("Los tiempos salen del propio modelo",
     "**Los tiempos salen del propio modelo, no de un alineador.** VITS predice una duración por símbolo para "
     "generar el audio (Kim et al., 2021), y el sistema la reutiliza en lugar de estimarla después. Frente al "
     "alineador forzado por CTC de MMS (Pratap et al., 2024), las discrepancias de 5.2 reflejan dos definiciones "
     "distintas de los límites, porque el CTC marca intervalos interiores a cada sonido, y no un error del "
     "sintetizador. La literatura del área mide la sincronía labial con SyncNet [14]; que no distinguiera el avatar sincronizado de "
     "un control desplazado sugiere que esa métrica, aprendida de rostros reales, no se transfiere a un avatar "
     "estilizado. La sincronía queda respaldada por construcción y por el desfase agregado, cuyo signo (la boca se "
     "adelanta) es el que el umbral de la radiodifusión tolera más (ITU-R, 1998), pero no por una métrica "
     "perceptual externa.", None),
    ("El servicio funciona sin conexión",
     "**El servicio funciona sin conexión y degrada de forma controlada.** Mientras los métodos de cabeza parlante "
     "producen video [14], el PVNA entrega audio comprimido, texto y una pista de visemas que caben en la caché del "
     "teléfono. Sin aceleración gráfica, la presentadora pasa a una imagen fija y la voz y el texto continúan, de "
     "modo que la función informativa no depende del avatar, que es la parte más costosa.", None),
    ("La ortografía pesó más que el modelo",
     "**La ortografía pesó más que el modelo, y la traducción es el eslabón más débil.** El mayor salto de calidad "
     "de la voz vino del adaptador ortográfico y no del tokenizador, en línea con que las particularidades de cada "
     "lengua pesan más que el volumen de datos [48]; al ser reglas explícitas [45], un lingüista puede corregirlas "
     "sin reentrenar. La traducción conserva la calidad limitada que señalaba AmericasNLI [17]; por eso se marca "
     "como automática sin revisar y el experimento solo admite noticias revisadas por un hablante.", None),
    # 6.3: la advertencia sobre el CER queda en 5.2 y 6.6
    ("El CER de ida y vuelta mostró",
     "El CER de ida y vuelta mostró que la cadena de texto entrega al sintetizador lo que este sabe pronunciar "
     "(0,052 frente a 0,229 de eSpeak NG), pero no equivale a inteligibilidad (5.2); la evaluación perceptiva "
     "decide si la mejora llega a los oyentes. [PENDIENTE: conservar solo la versión que corresponda.]", None),
    ("Prácticas. Un servicio",
     "**Prácticas.** Un servicio informativo en asháninka cabe en una máquina virtual modesta sin GPU, y la "
     "condición de voz y texto resaltado transfiere menos de una vigésima parte de los datos de la condición con "
     "avatar. La revisión por hablantes sigue siendo imprescindible mientras la traducción automática tenga la "
     "calidad actual.", None),
    ("Tecnológicas y metodológicas.",
     "**Tecnológicas y metodológicas.** Una línea de tiempo derivada de las duraciones del sintetizador sustituye a "
     "la inferencia de la boca a partir del audio y prescinde del video; el patrón se aplica a cualquier lengua con "
     "un modelo de voz que exponga sus duraciones. Fijar las metas antes de medir y verificar los instrumentos con "
     "datos simulados antes del trabajo de campo hace auditables tanto los resultados como su ausencia.", None),
    ("Éticas. El PVNA",
     "**Éticas.** El PVNA lleva a la práctica principios que la literatura discute sobre todo en lo conceptual "
     "[20], [44]: advierte que la voz y la presentadora son sintéticas [23], no presenta como validada ninguna "
     "regla sin validar y anonimiza por diseño los datos de uso y del experimento. Quedan decisiones que "
     "corresponden a la comunidad, conforme a los principios CARE (Carroll et al., 2020): quién controla los datos "
     "y las voces, cómo se la representa en el avatar y si adopta el servicio. La licencia no comercial del modelo "
     "de voz limita su uso a servicios sin fines de lucro.", None),
    ("Validez interna.",
     "**Validez interna.** La sincronía labial solo quedó validada en el agregado: los estimadores no fueron "
     "fiables clip a clip y SyncNet no distinguió el avatar de un control desplazado. El comportamiento móvil se "
     "emuló con una CPU ralentizada y una red 4G simulada sobre una GPU de escritorio.", None),
    ("Validez externa.",
     "**Validez externa.** Las pruebas del cliente usaron pseudo-noticias del corpus de una a seis oraciones, más "
     "cortas que una noticia real; el corpus AmericasNLP no representa por igual las variantes del asháninka; y el "
     "servicio solo se desplegó y midió en local, sin teléfonos de gama media ni nube.", None),
    ("Del artefacto.",
     "**Del artefacto.** El código se escribió con un agente de programación; las pruebas automáticas, las "
     "métricas registradas de antemano y la revisión de cada entrega por el responsable reducen, sin eliminarlo, "
     "el riesgo de errores no detectados, y el código está disponible a solicitud para auditarlo. Otras limitaciones "
     "dependen de recursos aún no disponibles: los recursos lingüísticos sin validar (alfabeto, inventario "
     "fonológico, numerales, siglas, reescritura del castellano y visemas), por lo que cifras y siglas se leen en "
     "castellano; la calidad limitada de la traducción automática; una única voz de MMS sin ajustar y con licencia "
     "no comercial; y una presentadora provisional, no diseñada con la comunidad. Las acciones previstas se "
     "recogen en la sección 7.", None),
    # 6.2, 6.6 y 7: lo que ya dicen 5.2 y 5.4, y el trabajo futuro más compacto
    ("Preparar cada noticia una sola vez",
     "**Preparar cada noticia una sola vez evita el problema del tiempo real.** En la síntesis de cabezas "
     "parlantes, encadenar etapas con costos y latencias distintos provoca caídas de cuadros que rompen las "
     "restricciones de tiempo real [14]. El PVNA elude el problema en lugar de resolverlo: como una noticia no "
     "exige inmediatez de segundos, la traducción, la síntesis y la línea de tiempo se calculan una sola vez en el "
     "servidor, y el cliente solo interpola. El costo es un retraso acotado por el intervalo del ciclo de "
     "adquisición, aceptable para noticias pero no para una conversación.", None),
    ("Validez de la conclusión estadística.",
     "**Validez de la conclusión estadística.** El tamaño de 64 participantes se basa en un efecto supuesto de "
     "*d* = 0,5 y en una varianza simulada; si el efecto real es menor o la varianza mayor, la potencia será menor, "
     "riesgo que mitiga el recálculo con el piloto (5.4).", None),
    ("Como trabajo futuro",
     "Como trabajo futuro, el paso más significativo y a la vez inmediato es ejecutar la evaluación perceptiva y el "
     "experimento de comprensión, que solo requieren la aprobación del comité de ética, cuatro noticias revisadas "
     "por un hablante y unos 64 participantes, pues el software y el análisis ya están listos. Son también viables "
     "a corto plazo la medición en teléfonos Android de gama media, el despliegue en una máquina virtual en la nube "
     "y la validación por lingüistas y hablantes de los recursos marcados como supuestos, que al ser declarativos "
     "se incorporan sin modificar el código. A mediano plazo, un corpus de voz grabado con consentimiento "
     "permitiría ajustar una voz propia y la presentadora podría rediseñarse con la comunidad; finalmente, un "
     "estudio longitudinal mediría si el servicio mejora el acceso sostenido a la información, y la arquitectura "
     "podría extenderse a otras lenguas amazónicas que dispongan de un modelo de voz.", None),
    ("Este trabajo presentó el PVNA",
     "Este trabajo presentó el PVNA, un servicio web que comunica noticias en asháninka mediante voz sintética, "
     "texto resaltado y una presentadora virtual, consumible desde el teléfono con conectividad limitada. Su "
     "aporte central es una única línea de tiempo, obtenida de las duraciones del propio sintetizador, que "
     "sincroniza voz, texto y avatar sin video, sin datos audiovisuales en asháninka y sin GPU. La evaluación "
     "técnica confirma que la integración es viable en las condiciones medidas (escritorio, perfil móvil simulado "
     "y modo por lotes), con un desfase entre boca y sonido de 26 ms frente a una meta de 80 ms y reproducción sin "
     "conexión, y muestra que la adaptación "
     "ortográfica, más que el modelo de voz, fue decisiva para la pronunciación (CER de 0,052 frente a 0,229 de la "
     "línea base). Es, por tanto, técnicamente factible llevar noticias multimodales en una lengua amazónica de "
     "bajos recursos a teléfonos con una infraestructura modesta, aunque falta confirmarlo en teléfonos Android "
     "de gama media reales. Queda por establecer con los "
     "hablantes si la voz es inteligible y aceptable y si la presentación multimodal mejora la comprensión, para "
     "lo cual el protocolo y sus instrumentos ya están verificados.", None),
]

# Tablas 5 y 6 del v10 se funden en una; la 8 conserva solo lo que la prosa de 6.6 no cubre
TABLA_5 = ("Tabla 5 Preguntas de validación, meta, resultado y estado",
           [33, 20, 27, 20],
           ["Pregunta (propiedad o requisito)", "Meta", "Resultado", "Estado"],
           [["¿Es consistente lo que se sintetiza? (R2, R3)", "CER menor que eSpeak NG", "0,052 frente a 0,229",
             "Cumplido"],
            ["¿Son exactas las duraciones? (R3)", "0 tramas de diferencia", "50/50 oraciones", "Cumplido"],
            ["¿Están sincronizados boca y texto? (P1, R4)", "< 80 ms", "26 ms (55 ms al arrancar); resaltado 15,9 ms",
             "Cumplido en escritorio"],
            ["¿Es ligera la entrega? (P2, R5)", "< 3 MB", "31,9 KB; C4 2,83 MB", "Cumplido"],
            ["¿Es rápida? (R6)", "TTFA p95 < 2 s", "73,5 ms con perfil móvil", "Cumplido por lotes"],
            ["¿Funciona sin red y en el móvil? (P3, R7)", "Sin red; ≥ 20 fps o imagen fija",
             "9/9 casos; 60 fps con GPU", "Simulado; falta un Android real"],
            ["¿Es íntegro y reproducible? (R1, R2, R8–R10)", "0 fallos", "595 pruebas", "Cumplido en local"],
            ["¿Es inteligible y natural la voz?", "Acierto por palabra clave; MOS de 1 a 5", "Sección 5.5",
             "Pendiente"],
            ["¿Qué aporta cada canal a la comprensión?", "Aciertos por condición", "Sección 5.5", "Pendiente"]])
TABLA_8 = ("Tabla 8 Limitaciones que dependen de recursos aún no disponibles",
           [36, 34, 30],
           ["Limitación", "Consecuencia", "Acción prevista"],
           [["Recursos lingüísticos sin validar: alfabeto, inventario fonológico, numerales, siglas, reescritura del "
             "castellano y visemas", "Cifras y siglas leídas en castellano; segmentos solo en texto; articulación "
             "aproximada", "Validación por lingüistas y hablantes"],
            ["Traducción automática de calidad limitada (chrF++ 26)", "Las noticias automáticas no entran al "
             "experimento sin revisión", "Revisión por hablantes; mejora de BiTAM"],
            ["Voz de MMS sin ajustar, con licencia CC BY-NC", "Una sola voz; solo uso no comercial",
             "Corpus grabado con consentimiento y ajuste de la voz"],
            ["Avatar provisional", "No representa a la comunidad", "Diseño participativo"]])


def _texto(el):
    return "".join(t.text or "" for t in el.iter(w("t")))


def _fragmento(xml):
    return list(etree.fromstring(f'<w:body xmlns:w="{W}">{xml}</w:body>'))


def _unico(body, comienzo, estilo=None):
    hallados = [p for p in body if p.tag == w("p") and _texto(p).startswith(comienzo)]
    if estilo:
        hallados = [p for p in hallados if p.find(f"{w('pPr')}/{w('pStyle')}") is not None
                    and p.find(f"{w('pPr')}/{w('pStyle')}").get(w("val")) == estilo]
    if len(hallados) != 1:
        sys.exit(f"recortes: «{comienzo}» aparece {len(hallados)} veces (se esperaba 1)")
    return hallados[0]


def _sustituir_tabla(body, comienzo, nueva):
    """Sustituye (o borra, si nueva es None) la leyenda, la tabla y el párrafo separador que la sigue."""
    ley = _unico(body, comienzo)
    tbl, sep = ley.getnext(), ley.getnext().getnext()
    if tbl.tag != w("tbl") or sep.tag != w("p") or _texto(sep).strip():
        sys.exit(f"recortes: estructura inesperada tras «{comienzo}»")
    if nueva is not None:
        for el in _fragmento(tabla(*nueva)):
            ley.addprevious(el)
    for el in (ley, tbl, sep):
        body.remove(el)


def aplicar(body):
    for comienzo, nuevo, estilo in PARRAFOS:
        p = _unico(body, comienzo, estilo)
        if nuevo is not None:
            p.addprevious(_fragmento(par(nuevo))[0])
        body.remove(p)
    _sustituir_tabla(body, "Tabla 4 Módulos", None)
    _sustituir_tabla(body, "Tabla 5 Niveles de validación", TABLA_5)
    _sustituir_tabla(body, "Tabla 6 Cumplimiento", None)
    _sustituir_tabla(body, "Tabla 8 Limitaciones", None)  # su contenido pasa a «Del artefacto» (6.6)
    # sin las Tablas 4 y 8, y con la 5 y la 6 fundidas: 5 → 4 y 7 → 5 (leyendas y menciones en el texto)
    nuevo_num = {"5": "4", "7": "5"}
    for t in body.iter(w("t")):
        if t.text and "Tabla" in t.text:
            t.text = re.sub(r"Tabla ([57])\b", lambda m: f"Tabla {nuevo_num[m.group(1)]}", t.text)
    if any(re.search(r"Tabla [68]\b", t.text or "") for t in body.iter(w("t"))):
        sys.exit("recortes: quedó una mención a una tabla eliminada")
    if any("Tabla 4" in (t.text or "") and "Módulos" in (t.text or "") for t in body.iter(w("t"))):
        sys.exit("recortes: quedó una mención a la tabla de módulos")
    # la Figura 3 no cabe al pie de la 4.4 y dejaba un tercio de página en blanco: pasa tras el párrafo de la 4.5
    fig3 = [el for el in body if el.tag == w("tbl") and 'r:embed="rIdS4img2"' in etree.tostring(el, encoding="unicode")]
    if len(fig3) != 1:
        sys.exit("recortes: no se encontró la Figura 3")
    _unico(body, "Para una oración de").addnext(fig3[0])
    return len(PARRAFOS)
