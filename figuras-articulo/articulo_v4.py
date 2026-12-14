# Contenido condensado de las secciones 2–4 para el formato de dos columnas (referencia: Articulo27.pdf).
# Bloques: title, h2, h3, p, ul, ol, eq (LaTeX, numerada), tbl (ancho relativo, cabecera, filas, completo),
# fig (rId, ancho_cm, alto_cm, leyenda, completo), code.
B = []
title = lambda t: B.append(("title", t))
h2 = lambda t: B.append(("h2", t))
h3 = lambda t: B.append(("h3", t))
p = lambda t: B.append(("p", t))
ul = lambda *i: B.append(("ul", list(i)))
ol = lambda *i: B.append(("ol", list(i)))
eq = lambda t: B.append(("eq", t))
tbl = lambda cap, w, h, r, completo=False: B.append(("tbl", cap, w, h, r, completo))
fig = lambda rid, ancho, alto, cap, completo=False: B.append(("fig", rid, ancho, alto, cap, completo))

title("Servicio web de noticias en lengua asháninka para mejorar el acceso a la información mediante síntesis "
      "de voz, texto y avatar: un presentador virtual para la comunicación de noticias")

# =====================================================================================================  2
h2("2 Trabajos relacionados")
p("Ningún trabajo previo reúne en un mismo sistema la lengua asháninka, el dominio de las noticias y la "
  "presentación mediante voz, texto y avatar. Esta sección revisa la literatura que aporta a cada etapa del "
  "sistema propuesto, al problema de acceso y a la dimensión ética, y concluye con las brechas que motivan el "
  "trabajo.")

h3("2.1 Acceso a la información y brecha digital")
p("Los estudios con pueblos indígenas coinciden en que la información llega mejor por canales orales y en la "
  "lengua propia. En comunidades del noroeste de Canadá, la radio, internet y la televisión por cable fueron "
  "los principales medios durante la pandemia de COVID-19, y parte de los participantes no contaba con "
  "internet [5]. En la Amazonía peruana, la comunicación sanitaria en Loreto y Junín enfrentó barreras "
  "lingüísticas, videos poco claros y demoras en la contratación de radios locales [7]. La brecha digital "
  "agrava el panorama: las intervenciones digitales en América Latina consideran poco las particularidades "
  "culturales indígenas [41], y en una comunidad aborigen remota de Australia el uso de internet está "
  "condicionado por una conectividad limitada [42]. Estos trabajos caracterizan el problema, pero no proponen "
  "servicios informativos adaptados a esas condiciones.")

h3("2.2 Traducción y procesamiento previo a la síntesis")
p("AmericasNLI [17] construyó un conjunto paralelo en diez lenguas indígenas de América, entre ellas el "
  "asháninka, y mostró que la traducción automática para estas lenguas tiene todavía una calidad limitada. "
  "Los modelos masivamente multilingües amplían la cobertura a 200 lenguas en texto [50] y a cerca de 100 en "
  "traducción conjunta de voz y texto [49], y otras propuestas abordan la traducción de texto a voz [21] y de "
  "voz a voz [47] con pocos datos. En el periodismo, la Unión Europea de Radiodifusión usa traducción "
  "automática para intercambiar noticias entre emisoras públicas [38]. La síntesis requiere además texto "
  "normalizado y su transcripción fonética: Mlphon [45] modela con transductores de estados finitos la "
  "conversión grafema-fonema del malayalam con una precisión cercana al 99 %, y Ramos-Aguilar et al. [46] "
  "segmentan fonéticamente el yuhmu a partir de espectrogramas Mel. En reconocimiento del habla de lenguas "
  "indígenas de América, la complejidad de cada lengua pesa más que el volumen de datos [48]. Ningún trabajo "
  "lleva la traducción hasta una presentación multimodal para una lengua amazónica, y la evidencia sobre "
  "normalización ortográfica en estas lenguas es escasa.")

h3("2.3 Síntesis de voz para lenguas de bajos recursos")
p("La síntesis neuronal depende de grandes corpus de texto y audio emparejados, de los que carecen las lenguas "
  "de bajos recursos [13]; el proyecto SGILE desarrolló con comunidades indígenas de Canadá la herramienta "
  "EveryVoice para este escenario [15]. La estrategia predominante es la transferencia desde lenguas con "
  "abundantes datos: datos solo de texto antes del ajuste supervisado [1], transferencia por etapas para "
  "síntesis multilocutor [22], síntesis translingüe con 10 a 20 minutos de datos [25] y preentrenamiento "
  "multilingüe con selección informada de lenguas fuente [26]; los modelos zero-shot llegan a lenguas no "
  "vistas [2], [24]. Para el despliegue se han propuesto el ajuste eficiente en parámetros [29] y "
  "arquitecturas no autorregresivas [30], aunque la instalación y el costo computacional dificultan la "
  "adopción de herramientas abiertas [28], y la latencia y los riesgos de la voz sintética son criterios de "
  "diseño [23]. En todos los casos el modelo de voz se evalúa aislado, no como parte de un servicio.")

h3("2.4 Avatares con sincronía labial y presentadores virtuales")
p("Las revisiones sobre animación facial guiada por audio [3], [9], [14], [16] señalan como retos la "
  "sincronía labial, la generalización, el tiempo real en dispositivos pequeños y la falta de directrices "
  "éticas, y Meng et al. [14] observan que la sincronía en tiempo real y la incompatibilidad de interfaces "
  "solo aparecen al integrar los componentes. Los métodos 2D generan video desde una imagen y el audio [31], "
  "[34], [35], y los 3D, basados en NeRF o Gaussian Splatting, buscan realismo y velocidad [32], [33], [36]; "
  "se entrenan sobre todo en inglés y chino [19], requieren GPU y producen video, lo que limita su uso con "
  "conectividad reducida.")
p("Los presentadores de noticias con IA se han estudiado desde la aceptación: atractivo percibido [4], "
  "credibilidad [11], actividad cognitiva ante la voz sintética [12] y percepción de la audiencia, que objetó "
  "la falta de emoción y el acento de una presentadora virtual en Zimbabue [18]; RTVE experimenta con IA "
  "multimodal para el servicio público [39]. La evidencia sobre comprensión viene de otros dominios: un rostro "
  "sintético mejoró la comprensión del habla en ruido [6], la imagen y la voz de los agentes pedagógicos "
  "influyen en la retención [10] con efectos variables sobre la carga cognitiva [40], y materiales en quechua "
  "difundidos por audio y video mejoraron el conocimiento de escolares [8], aunque sin voz sintética ni "
  "avatar.")

h3("2.5 Consideraciones éticas")
p("La IA puede promover los sistemas de conocimiento indígena, pero también erosionarlos y apropiarse de datos "
  "sin respetar su soberanía [20]; Lewis et al. [44] proponen repensarla desde los marcos de conocimiento "
  "indígena, y Pradhan y Dey [43] muestran que la tecnología lingüística es también un proceso político. La voz "
  "sintética exige mecanismos de gobernanza previos a su despliegue [23]. Estos aportes son sobre todo "
  "conceptuales y rara vez se aplican en un sistema desplegado.")

h3("2.6 Brechas de investigación")
p("La Tabla 1 compara los trabajos más cercanos según los elementos que integra el sistema propuesto. De ella "
  "se desprenden tres brechas:")
tbl("Tabla 1 Comparación de trabajos relacionados (✓ = lo aborda; — = no lo aborda)",
    [7, 15, 13, 6, 6, 6, 7, 8, 11],
    ["Trabajo", "Lengua", "Dominio", "Trad.", "Voz", "Texto", "Avatar", "Baja conect.", "Evaluación con hablantes"],
    [["[17]", "Asháninka y otras 9", "Inferencia de lenguaje", "✓", "—", "—", "—", "—", "—"],
     ["[21]", "Galés, mongol y otras", "General", "✓", "✓", "—", "—", "—", "—"],
     ["[49]", "~100 lenguas", "General", "✓", "✓", "✓", "—", "—", "—"],
     ["[15]", "Indígenas de Canadá", "Educación", "—", "✓", "—", "—", "—", "—"],
     ["[19]", "Turco", "General", "—", "—", "—", "✓", "—", "—"],
     ["[37]", "Gallego", "Domótica", "—", "—", "—", "—", "✓", "—"],
     ["[4]", "Chino", "Noticias", "—", "✓", "—", "✓", "—", "Aceptación"],
     ["[18]", "Inglés (Zimbabue)", "Noticias", "—", "✓", "—", "✓", "—", "Percepción"],
     ["[6]", "Inglés", "Habla en ruido", "—", "—", "—", "✓", "—", "Comprensión"],
     ["[8]", "Quechua", "Educación en salud", "—", "—", "—", "—", "—", "Comprensión"],
     ["Propuesta", "Asháninka", "Noticias", "✓", "✓", "✓", "✓", "✓", "Comprensión"]], completo=True)
ul("**Brecha 1.** No existe una arquitectura completa para una lengua amazónica de bajos recursos: traducción, "
   "síntesis y avatares se han estudiado por separado y en lenguas mayoritarias [1], [17], [19].",
   "**Brecha 2.** No hay evidencia de que la combinación de voz, texto y avatar mejore la comprensión de "
   "hablantes de lenguas indígenas: los presentadores virtuales se evalúan por aceptación o credibilidad [4], "
   "[11], [18], y los estudios de comprensión no usan esta población ni este formato [6], [8].",
   "**Brecha 3.** Falta entregar noticias multimedia con conectividad limitada: el acceso indígena a internet "
   "es intermitente [5], [42], y los avatares del estado del arte producen video y requieren GPU [33], [36].")

# =====================================================================================================  3
h2("3 Presentador Virtual de Noticias en Asháninka (PVNA)")
p("Se propone el Presentador Virtual de Noticias en Asháninka (PVNA), un servicio web que comunica noticias de "
  "actualidad en asháninka mediante un avatar que las narra con voz sintética, sincroniza sus labios con esa "
  "voz y muestra en paralelo el texto en la misma lengua, en un formato acorde con una comunidad de tradición "
  "oral y consumible con conectividad limitada. La Figura 1 muestra sus nueve componentes y los datos que "
  "intercambian.")
p("El servidor trabaja por lotes: adquiere las notas de TV Perú, las traduce al asháninka con BiTAM "
  "(traductor desarrollado en una tesis paralela del grupo), normaliza el texto y lo sintetiza. Las duraciones "
  "que produce el sintetizador se convierten en una línea de tiempo que gobierna, con un mismo reloj, la boca "
  "del avatar y el resaltado del texto; el audio se comprime en Opus (unos 190 KB por minuto) y se publica "
  "como archivos estáticos. En el cliente, una aplicación web progresiva guarda las noticias mientras hay señal "
  "y las reproduce después sin conexión.")
p("**Fundamentos.** El diseño se apoya en seis bases:")
ul("**Transferencia para la síntesis en lenguas de bajos recursos** [1], [2], [22], [25], [26]: sustenta el uso "
   "de un modelo preentrenado sobre más de mil lenguas (Pratap et al., 2024) (brecha 1).",
   "**Correspondencia fonema-visema** [3], [9], [46]: la sincronía natural exige que el visema coincida con el "
   "sonido (brechas 1 y 2).",
   "**Aprendizaje multimedia y agencia social** [6], [10], [40]: los canales verbal y visual combinados favorecen "
   "la comprensión; como también existe un efecto de redundancia, el aporte del texto se verifica "
   "empíricamente (brecha 2).",
   "**Comunicación en lengua materna** [5], [7], [8], [18]: sustenta el uso del asháninka en voz y texto y la "
   "validación comunitaria del avatar (brechas 2 y 3).",
   "**Arquitectura offline-first y compresión de voz** [37], [41], [42]: sustenta la caché y el formato del "
   "paquete (brecha 3).",
   "**Reglas explícitas y gobernanza de datos indígenas** [45]; CARE (Carroll et al., 2020) [20], [23], [43], "
   "[44]: reglas auditables por un lingüista, consentimiento y aviso de presentador sintético.")
p("**Novedad.** Una sola línea de tiempo, obtenida de las duraciones que produce el propio sintetizador, "
  "sincroniza a la vez la voz, el texto y el avatar, y se entrega sin video a un cliente que la reproduce con o "
  "sin conexión. Los trabajos de síntesis evalúan el modelo aislado [1], [2], [13], [22], [26]; los avatares "
  "recientes infieren la boca a partir del audio con modelos entrenados en inglés que exigen GPU y producen "
  "video [31]–[36]; y los presentadores con IA operan en lenguas mayoritarias y se evalúan por aceptación [4], "
  "[11], [12], [18]. El PVNA no necesita datos audiovisuales en asháninka ni inferencia en el dispositivo, y se "
  "evalúa por la comprensión. De su diseño se infieren tres propiedades que deberán verificarse: un error de "
  "sincronía acotado por el cuadro de animación (≤ 33 ms a 30 fps), un consumo de datos cerca de 97 % menor "
  "que un video de 480p (190 KB frente a 7,5 MB por minuto) y la reproducción en teléfonos sin GPU dedicada.")

fig("rId3", 13.0, 11.2, "**Fig. 1** Arquitectura general del PVNA: actores, componentes y datos que se "
    "intercambian. El recuadro resaltado, la línea de tiempo, concentra la novedad del sistema", completo=True)

h3("3.1 Adquisición de noticias")
p("Un planificador comprueba cada 30 s si venció el intervalo configurado (de 15 min a 6 h) y lanza un ciclo, "
  "protegido por un candado, que atiende las *n* notas más recientes (1 a 5). Lee una sección del portal de TV "
  "Perú, el canal RSS o, si este llega vacío, la portada, con una pausa de 10 s entre solicitudes. Extrae el "
  "titular y la fecha de los metadatos de la página y solo los párrafos del cuerpo, descarta las notas sin "
  "texto y elimina duplicados por identificador o URL. El cuerpo se segmenta en oraciones con una lista "
  "cerrada de abreviaturas y conservando su posición en el original, y se recorta al prefijo más largo de "
  "oraciones completas que respeta dos límites:")
eq(r"k^{*}=\mathrm{max}\left\{k\le 12:\ \sum_{j=1}^{k}|o_j|+(k-1)\le 2500\right\}")
p("Las oraciones cortas reducen los errores de traducción en lenguas de bajos recursos [17] y se escuchan como "
  "unidades de sentido. Cada nota pasa por los estados *pendiente*, *publicada*, *error* y *descartada*: si el "
  "traductor no responde queda pendiente y nunca se publica en castellano, y tras tres fallos se descarta.")

h3("3.2 Traducción del español al asháninka")
p("BiTAM adapta la versión de 1.300 millones de parámetros de NLLB-200 [50], un Transformer (Vaswani et al., "
  "2017) multilingüe, con adaptadores de rango bajo (Hu et al., 2022) y de cuello de botella (Houlsby et al., "
  "2019); LoRA congela cada matriz preentrenada y aprende una corrección de rango *r* pequeño:")
eq(r"\mathbf{W}=\mathbf{W}_0+\frac{\alpha}{r}\mathbf{B}\mathbf{A},\quad r\ll \mathrm{min}(d,k)")
p("Corre como servicio aparte, porque sus dependencias son incompatibles con las del sintetizador, y recibe "
  "las oraciones en lotes de cuatro: con tres notas reales, el tiempo bajó de 978 s a 494 s sin cambio "
  "apreciable de calidad (chrF++ 26,32 frente a 26,39 sobre 200 oraciones de desarrollo; Popović, 2015). La "
  "tesis de BiTAM reporta 24,50 en el conjunto de prueba de AmericasNLP. Como la salida está en minúsculas, un "
  "paso determinista restituye las mayúsculas copiando la forma exacta de los nombres propios y las siglas de "
  "la oración de origen («peru» → «Perú», «onu» → «ONU») y la mayúscula inicial, sin inventar formas. Toda "
  "traducción se guarda como automática sin revisar, y solo un hablante puede marcarla como revisada.")

h3("3.3 Normalización ortográfica y conversión grafema-fonema")
p("En lugar de transductores de estados finitos [45] (Mohri, 1997), el componente aplica reglas declarativas "
  "con un estado cada una (*validada*, *candidata* del corpus o *supuesto* pendiente de un lingüista); cada "
  "oración guarda la huella SHA-256 de los recursos con que se procesó. Cada *token* se clasifica y pasa por "
  "su etapa: la unificación ortográfica lleva las grafías alternativas a la mayoritaria del corpus "
  "AmericasNLP (tz → ts, qu ante e/i → k, c → k, v → b); la verbalización expande cifras y fechas, hoy en "
  "castellano porque la tabla de numerales asháninka espera validación, y no adivina separadores ambiguos "
  "como el de «1.500»; las siglas quedan sin resolver mientras su tabla de glosas esté vacía; y las palabras "
  "castellanas se reescriben con una tabla fonética que también espera a un lingüista (para las notas "
  "automáticas sin revisar se usa una tabla provisional de 18 reglas, nunca aplicada al experimento). Ningún "
  "*token* se descarta, y un mapa de alineación registra qué fragmento original produjo cada fragmento "
  "canónico. Después, cada palabra *w* se segmenta en grafemas del inventario 𝒢 (20 grafemas del corpus) "
  "eligiendo en cada posición *i* el más largo que coincide, de modo que ⟨ch⟩, ⟨sh⟩, ⟨ts⟩ y ⟨ty⟩ forman una "
  "unidad:")
eq(r"g^{*}(i)=\underset{g\in\mathcal{G}:\ w_{i:i+|g|}=g}{\mathrm{arg\,max}}\ |g|")
p("El modelo de voz se entrenó con otra ortografía y su tokenizador descarta en silencio k, b, ñ y z; un "
  "adaptador convierte el texto con seis reglas (k → qu ante e/i, k → c, b → v, ñ → ny, tz → ts, z → s), quita "
  "tildes y puntuación y registra la correspondencia carácter a carácter. La hipótesis se eligió midiendo: en "
  "una prueba de ida y vuelta, que transcribe el audio sintetizado con el reconocedor de MMS, la tasa de error "
  "de caracteres (CER) bajó de 0,150 a 0,059 sobre 100 oraciones de desarrollo. Una validación estricta "
  "bloquea para la voz toda oración con caracteres fuera del vocabulario del modelo, que se entrega solo como "
  "texto.")

h3("3.4 Síntesis de voz")
p("Se usa facebook/mms-tts-cni (Pratap et al., 2024), un modelo VITS (Kim et al., 2021) con predictor "
  "estocástico de duraciones, en su revisión fijada y con licencia CC BY-NC 4.0. El requisito de diseño es que "
  "exponga las duraciones. VITS intercala un blanco entre los *n* caracteres; en este modelo el blanco coincide "
  "con la letra «a», lo que rompe el tokenizador de referencia en 48 de 100 oraciones, por lo que el sistema "
  "construye la secuencia directamente (CER 0,0586 → 0,0553, *p* = 0,046). Un gancho captura en cada síntesis "
  "las log-duraciones ℓⱼ y verifica que reproducen exactamente la longitud del audio (*h* = 256 muestras por "
  "trama); los blancos se reparten por mitades entre los caracteres vecinos:")
eq(r"d_j=\left\lceil e^{\ell_j}/\rho\right\rceil,\qquad \sum_{j} d_j\,h=|\mathbf{y}|")
eq(r"\tau_i=\frac{h}{f_s}\left(d_{2i-1}+\frac{d_{2i-2}+d_{2i}}{2}\right)")
p("La verificación se cumplió en 50 de 50 oraciones. La semilla de cada oración se deriva del SHA-256 del "
  "texto, el motor, la revisión y el adaptador, de modo que el mismo texto produce siempre el mismo audio. En "
  "CPU, sin GPU, el factor de tiempo real fue 0,25 (p95 0,30; Intel de 12 hilos) y 0,19 (AMD de 16 hilos), con "
  "1,06 GB de memoria. Sobre 200 oraciones de prueba, el CER de ida y vuelta fue 0,0516 (IC 95 %: "
  "0,0459–0,0573), frente a 0,2291 de eSpeak NG con voz castellana; esta medida no reemplaza la evaluación con "
  "oyentes.")

h3("3.5 Generación de la línea de tiempo multimodal")
p("Este componente concentra la novedad. El inicio *sᵢ* de cada carácter adaptado es la suma de las "
  "duraciones de los caracteres anteriores, y su fin es *eᵢ* = *sᵢ* + *τᵢ*. Con el mapa canónico–sintetizador, cada fragmento "
  "canónico recibe el intervalo de los caracteres que produjo (repartido en partes iguales si produjo varios, "
  "o de duración nula si no produjo audio), y con el mapa original–canónico cada fragmento del texto original "
  "recibe el suyo; así «MINSA» o «2026» se resaltan mientras suena su forma expandida. Cada palabra hereda el "
  "inicio de su primer grafema y el fin del último: frente al alineador forzado por CTC (Graves et al., 2006) "
  "de MMS, el error en el centro de 211 palabras fue de 63,9 ms de media (IC 95 %: 57,4–71,1), 34 ms de "
  "mediana y menor de 80 ms en el 74 %.")
p("Cada grafema se asigna a un vector de pesos **w** sobre seis canales de boca (Tabla 2), un mapa provisional "
  "inspirado en las clases de visemas de Fisher (1968) cuya huella viaja en cada pista. Una consonante sin "
  "forma labial propia adopta una fracción κ de la vocal siguiente dentro de la palabra (κ = 0,35), los "
  "eventos iguales contiguos se fusionan y entre eventos de duraciones *d*₁ y *d*₂ se inserta una transición "
  "lineal de ancho δ = min(50 ms, *d*₁, *d*₂):")
eq(r"\mathbf{w}_c\leftarrow\mathrm{min}\left(\mathbf{1},\ \mathbf{w}_c+\kappa\,\mathbf{w}_v\right)")
tbl("Tabla 2 Canales de visema (mapa provisional, pendiente de validación)",
    [14, 40, 46],
    ["Canal", "Forma de boca", "Grafemas"],
    [["A / E / I / O", "Vocales abierta, media anterior, cerrada anterior y media posterior", "a, e, i (y con peso 0,5), o"],
     ["U", "Vocal cerrada redondeada", "reservado"],
     ["C", "Cierre labial", "p, m, b"],
     ["Reposo", "Pesos en cero", "pausas, t, ts, ty, ch, sh, s, n, ñ, r, k, h, j"]])
p("El resultado es una curva lineal por tramos, descrita por fotogramas clave, que el cliente solo interpola. "
  "Cada oración produce un JSON de unos 17 KB (8 KB de pista de visemas) con los fragmentos, las palabras y la "
  "pista. Como voz, labios y texto derivan de las mismas duraciones, no hay estimaciones independientes que "
  "puedan desfasarse.")

h3("3.6 Empaquetado")
p("El audio de cada oración se codifica en Opus (Valin et al., 2012) a 24 kbps (25,8 kbps medidos, unos "
  "3,2 KB/s) y en MP3 de respaldo, y se nombra con el resumen de todo lo que lo determina:")
eq(r"k=\mathrm{SHA256}\left(\mathrm{JSON}(t,m,v,a,\theta,b)\right)")
p("donde *t* es el texto, *m* el motor, *v* su revisión, *a* el adaptador, θ los parámetros y *b* la tasa de "
  "bits. El empaquetado es así idempotente: un mismo contenido nunca se sintetiza ni se descarga dos veces, y "
  "un cambio produce un archivo nuevo sin invalidar los anteriores. Un manifiesto por noticia, validado contra "
  "un esquema JSON, reúne los avisos de voz sintética y licencia y, por oración, las URL del audio y de los "
  "tiempos o la indicación de que solo hay texto.")

h3("3.7 Servicio web")
p("Una API mínima publica el catálogo y sirve los archivos detrás de un proxy que solo comprime texto. Los "
  "audios, direccionados por contenido, se marcan como inmutables (Fielding et al., 2022a), los manifiestos se "
  "revalidan con ETag y el audio admite solicitudes de rango (Fielding et al., 2022b). En el modo por lotes el "
  "tiempo hasta el primer audio fue de 44 ms en el p95 con un cliente y 66 ms con ocho; la síntesis en vivo, "
  "que entrega un evento NDJSON por oración, tardó 2,4 s, por lo que el modo por lotes es el principal. Los "
  "eventos de uso se guardan con un identificador de sesión anónimo y campos de una lista cerrada [20].")

h3("3.8 Caché sin conexión")
p("Un *service worker* (W3C, 2022) escrito a mano precarga la interfaz, pide el catálogo a la red primero y "
  "sirve manifiestos, tiempos, audio y modelo del avatar desde la caché. Como el reproductor pide el audio por "
  "rangos y la caché guarda archivos completos, el propio *service worker* construye la respuesta 206, de modo "
  "que la reproducción y los saltos funcionan igual sin red. Tres noticias de dos minutos ocupan unos 1,14 MB y "
  "se descargan en unos 36 s a 256 kbps. La interfaz inicial pesa 31,9 KB comprimida; las bibliotecas del "
  "avatar (224,5 KB) y su modelo (2,41 MB) solo se descargan en la condición con avatar.")

h3("3.9 Reproductor con avatar y texto sincronizado")
p("Un único componente presenta la noticia en cuatro condiciones: texto (C1), voz (C2), voz y texto resaltado "
  "(C3) y voz, texto y avatar (C4). Dos reproductores de audio se alternan para no dejar silencios entre "
  "oraciones. La presentadora es un modelo VRM provisional dibujado con three.js, cuyos canales vocálicos se "
  "aplican a las cinco expresiones de boca del estándar, con parpadeos y gestos pseudoaleatorios con semilla; "
  "si tras precompilar sus sombreadores no alcanza 20 cuadros por segundo, o no hay WebGL, pasa a una imagen "
  "fija. El tiempo del audio es el reloj maestro, pero el navegador lo actualiza a saltos y con retraso; por "
  "eso se estima el desfase con un filtro de máximo sobre las últimas 24 observaciones de la posición del "
  "audio *aₖ* y del reloj monotónico *mₖ*, y en cada cuadro se interpola el fotograma clave vigente, "
  "localizado por búsqueda binaria:")
eq(r"\hat{t}=m+\underset{k\in W}{\mathrm{max}}\,(a_k-m_k)")
eq(r"\mathbf{w}(\hat{t})=\mathbf{w}_k+\frac{\hat{t}-t_k}{t_{k+1}-t_k}(\mathbf{w}_{k+1}-\mathbf{w}_k)")
p("El desfase entre boca y sonido queda acotado por el periodo de refresco (16,7 ms a 60 fps), dentro de los "
  "umbrales de detectabilidad (ITU-R, 1998). Sobre 40 clips, el desfase sistemático fue de −10,8 ms (IC 95 %: "
  "−18,5 a −2,1; la boca se adelanta); con el error del reloj del cliente (≤ 3,4 ms en régimen y 36,6 ms al "
  "arrancar), el desfase total estimado es de 26 ms y 55 ms. El resaltado tuvo un desfase de 15,7 ms en el "
  "p95, y el avatar se dibujó a 60 fps con GPU. Una etiqueta visible indica que la voz y la presentadora son "
  "sintéticas [23], [44].")

h3("3.10 Limitaciones")
p("Quedan pendientes, por falta de hablantes y lingüistas: la validación del alfabeto, del inventario "
  "fonológico, de los numerales, de las glosas de siglas, de la reescritura del castellano y del mapa de "
  "visemas; el ajuste de la voz con un corpus grabado con consentimiento; la evaluación con oyentes; el diseño "
  "del avatar con la comunidad; y el experimento de comprensión, que requiere la aprobación del comité de ética "
  "y cuatro noticias revisadas por un hablante. También falta medir la sincronía en teléfonos.")

# =====================================================================================================  4
h2("4 Artefacto de software")
p("Esta sección describe cómo se organizó, construyó y verifica el software que operacionaliza el PVNA; los "
  "algoritmos ya se definieron en la sección 3. El diseño responde a diez requisitos: adquisición con "
  "procedencia (R1), nunca publicar castellano como asháninka ni inventar datos lingüísticos (R2), voz con "
  "tiempos por carácter (R3), desfase menor de 80 ms (R4), carga inicial menor de 3 MB (R5), tiempo hasta el "
  "primer audio menor de 2 s en el p95 (R6), funcionamiento sin conexión (R7), experimento intra-sujeto C1–C4 "
  "contrabalanceado y sin datos personales (R8), reproducibilidad (R9) y protección del servicio público "
  "(R10). Se omite el análisis de convergencia porque el aporte no contiene procedimientos iterativos de "
  "optimización.")

h3("4.1 Arquitectura")
p("El servidor es un monolito modular organizado como una tubería de filtros (componentes 1–6) que se pueden "
  "probar por separado; el traductor es un servicio satélite, separado por la incompatibilidad de sus "
  "dependencias; y el cliente es grueso: ejecuta la sincronía, de modo que el servidor solo entrega archivos "
  "estáticos. Los patrones aplicados responden a problemas concretos: una interfaz `TTSEngine` con registro "
  "permite cambiar de motor; un grupo de instancias evita recargar el modelo; el adaptador ortográfico separa "
  "el texto canónico del de la voz; el almacenamiento por contenido da idempotencia; los eventos llevan un "
  "identificador generado en el cliente que hace seguros los reenvíos desde una cola persistente; y las "
  "cabeceras de seguridad, el límite de tasa y el modo público son middlewares ASGI puros, porque la variante "
  "que acumula la respuesta rompería el NDJSON y las respuestas 206. La Tabla 3 resume las decisiones de mayor "
  "efecto: la especificación inicial preveía colas Celery/Redis, PostgreSQL, React y un servidor con GPU, y "
  "las mediciones llevaron a simplificarla.")
p("La aplicación se empaqueta en una imagen de varias etapas (PWA compilada; Python 3.11, eSpeak NG y FFmpeg "
  "con un usuario sin privilegios) que Docker Compose orquesta junto con el proxy Caddy (Fig. 2). Solo el proxy "
  "publica puertos; la base de datos, el audio, los modelos y los certificados viven en volúmenes; y los pesos "
  "de la voz los descarga y verifica un servicio que se ejecuta una vez. El paso a una máquina virtual o a la "
  "nube solo requiere variables de entorno y un dominio, aunque hasta ahora solo se verificó el despliegue "
  "local en amd64. Las noticias del catálogo se tradujeron con la aplicación ejecutada en el anfitrión; la "
  "conexión del contenedor con el traductor aún no se ha probado.")
tbl("Tabla 3 Decisiones arquitectónicas, alternativa descartada, efecto y requisito",
    [30, 22, 33, 15],
    ["Decisión", "Descartada", "Efecto medido o buscado", "Req."],
    [["Monolito con hilos (máx. 8 síntesis)", "Celery/Redis", "Despliegue en un nodo; escalado solo vertical", "R9"],
     ["SQLite WAL, una transacción por segmento", "PostgreSQL", "Sin administración; un solo escritor", "R9"],
     ["Precomputación por lotes", "Síntesis por petición", "TTFA p95 de 44 ms frente a 2.357 ms", "R6"],
     ["Inferencia en CPU", "Servidor con GPU", "RTF 0,19–0,25 suficiente por lotes", "R9"],
     ["Preact; avatar en `import()` diferido", "React, Unity WebGL", "Carga inicial de 31,9 KB", "R5"],
     ["Sincronía en el cliente", "Video renderizado", "Desfase de −10,8 ms sin video", "R4"],
     ["Pesos fuera de la imagen, con SHA-256", "Pesos en la imagen", "Licencias CC BY-NC; integridad", "R9"],
     ["API pública con lista blanca", "Token o JWT", "Operación simple (decisión del responsable)", "R10"]])
fig("rIdS4img1", 15.5, 10.5, "**Fig. 2** Despliegue local del PVNA: servicios de Docker Compose, volúmenes "
    "persistentes, servicio de traducción en el anfitrión y fuentes externas", completo=True)

h3("4.2 Persistencia")
p("La base de datos sostiene dos propiedades del aporte: la trazabilidad de la procedencia y la integridad de "
  "los datos del experimento. El esquema, declarado con SQLModel sobre SQLite en modo WAL, separa contenido "
  "(noticia, procedencia, segmento, versión de recursos), síntesis (activo, ejecución), adquisición (ítem y "
  "configuración del canal) e instrumentación (evento, sesión, respuesta, material). Un disparador rechaza "
  "toda noticia sin procedencia válida; los identificadores únicos de ítems, eventos y respuestas hacen "
  "seguros los reintentos; y cada segmento guarda la huella de los recursos lingüísticos con que se generó. El "
  "audio no se guarda en la base, solo su ruta y su resumen. No hay particionado ni retención automática: los "
  "datos se conservan hasta su exportación o borrado, y el plazo debe fijarlo el comité de ética.")

h3("4.3 Desarrollo y reproducibilidad")
p("El desarrollo fue incremental, en seis fases con criterios de aceptación medibles y puertas de aprobación "
  "(texto, síntesis, alineación y avatar, interfaz, experimento y despliegue) y cuatro iteraciones "
  "posteriores. Las métricas se definieron antes de medir y cada fase dejó sus resultados en un JSON "
  "versionado, del que se regeneran los documentos. El código, las pruebas y la documentación técnica se "
  "escribieron con Claude Code (Anthropic), un agente de programación basado en modelos de lenguaje, a partir "
  "de especificaciones por fase y con instrucciones que prohíben inventar datos lingüísticos; el responsable "
  "del proyecto revisó cada entrega y tomó las decisiones de diseño, y ninguna cifra ni recurso validado fue "
  "generado por el agente.")
p("El entorno fue Windows 11 en un AMD Ryzen 7 5700X (8 núcleos, 16 hilos, 24 GB, GPU GTX 1060 de 6 GB para el "
  "traductor, en fp16 por carecer de bf16 nativo) y un Intel de 12 hilos para repetir mediciones. El servidor "
  "usa Python 3.11 con FastAPI 0.142, SQLModel 0.0.47, PyTorch 2.14 y Transformers 5.18; el traductor, un "
  "entorno propio con PyTorch 2.6 (CUDA 12.4), Transformers 4.57 y PEFT 0.17; y la PWA, TypeScript, Preact 11, "
  "Vite 8, three.js 0.186 y three-vrm 3.5. Las versiones quedan fijadas en archivos de bloqueo y los modelos "
  "por revisión y SHA-256. A falta de integración continua remota, un gancho de pre-commit ejecuta el análisis "
  "estático y las pruebas rápidas, y un script de un comando ejecuta todas las pruebas, compila la PWA, lanza "
  "las pruebas de extremo a extremo en un navegador real y construye y arranca la imagen; en la última "
  "verificación pasaron 464 pruebas del servidor, 95 del cliente y 36 de extremo a extremo. El código está en "
  "https://github.com/SirNaze0/proyecto-ashaninka (rama `mejora`).")

h3("4.4 Módulos")
p("La Tabla 4 relaciona los módulos con los componentes de la sección 3, sus interfaces principales y los "
  "requisitos que atienden. La interfaz de gestión (alta, procesamiento y empaquetado de noticias, "
  "configuración del canal) se usa por la línea de comandos; en modo público una lista blanca deja abiertas "
  "solo la salud, el catálogo, la síntesis en lectura, el envío de eventos y el estado del canal, y el resto "
  "responde 404.")
tbl("Tabla 4 Módulos del sistema, interfaces y requisitos",
    [30, 46, 24],
    ["Módulo (componente)", "Interfaz principal", "Req."],
    [["M1 `feed` (1)", "Hilo planificador; `GET /api/feed/status`", "R1, R2"],
     ["M2 `translation`, `traductor/` (2)", "`POST /traducir`; cliente HTTP", "R1, R2"],
     ["M3 `pipeline` (3)", "`app.cli process`; `POST /api/news/{id}/process`", "R2"],
     ["M4 `pipeline/tts` (4)", "`TTSEngine.synthesize` → audio y duraciones", "R3"],
     ["M5 `pipeline/viseme` (5)", "JSON de tiempos por oración", "R4"],
     ["M6 `batch` (6)", "`python -m app.batch build`", "R5, R6"],
     ["M7 `api`, `security` (7)", "`GET /api/catalog`; `/api/synthesize/{id}`; `/static`", "R6, R10"],
     ["M8 `sw.ts`, `offline.ts` (8)", "*Service worker* con respuestas 206", "R7"],
     ["M9 `player`, `highlight`, `avatar` (9)", "Rutas `#/noticias`, `#/noticia/{id}?c=C1..C4`", "R4, R5"],
     ["M10 `experiment`, `events`", "`POST /api/events`; `/api/experiment/*`", "R8"],
     ["M11 `db`", "Esquema y sesión WAL", "R1, R8"]])
p("M10 asigna las condiciones con un cuadrado latino de Williams 4 × 4 (Williams, 1949) derivado del código "
  "anónimo del participante, valida las respuestas contra un único cuestionario declarativo y exporta a "
  "CSV, JSON o Parquet; sin cuatro noticias revisadas por un hablante, el modo piloto marca los datos para "
  "excluirlos del análisis confirmatorio. El consentimiento y los ítems de comprensión son hoy marcadores a la "
  "espera del comité de ética y de un hablante, e incorporarlos no requiere cambiar código. La Figura 3 "
  "muestra la PWA en el viewport de un teléfono Android de gama media.")
fig("rIdS4img2", 13.0, 9.7, "**Fig. 3** Interfaz de la PWA durante la reproducción de una noticia de TV Perú "
    "traducida automáticamente: (a) lista de noticias, con la actualización automática apagada en esa "
    "ejecución; (b) condición C3, voz y texto resaltado; (c) condición C4, voz, texto y avatar", completo=True)

h3("4.5 Complejidad")
p("Para una oración de *n* caracteres, el procesamiento propio es lineal: la segmentación grafémica prueba en "
  "cada posición un número constante de reglas y longitudes, O(*n*(*R*+*L*)); la proyección de tiempos usa "
  "sumas acumuladas, O(*n*+*m*); la pista de visemas es O(*g*) en grafemas; y la clave de caché, O(*n*). "
  "Medido sobre las 883 oraciones de desarrollo (66 caracteres de media, tres repeticiones), el canal de texto "
  "tarda 0,78 ms por oración (p95 1,68 ms), mientras que con un RTF de 0,19 un segundo de audio cuesta unos "
  "190 ms de síntesis: la inferencia domina por más de dos órdenes de magnitud. En el cliente, cada cuadro "
  "busca el fotograma clave y el fragmento resaltado por búsqueda binaria, O(log *K* + *C*) con *C* = 6 "
  "canales, y actualiza el reloj en O(*W*) con *W* = 24, un costo prácticamente constante que deja el "
  "presupuesto del cuadro al renderizado. Los métodos que estiman visemas desde el audio requieren análisis "
  "espectral continuo en el dispositivo; este diseño lo sustituye por una única pasada en el servidor.")
