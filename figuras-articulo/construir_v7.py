# Construye el v7 del artículo a partir del document.xml del v6 desempaquetado.
# Uso: python construir_v7.py <dir_desempaquetado_de_v6>
# Reemplaza la sección 6 por la estructura orientada a las preguntas del trabajo (6.1–6.7), formula H1 en la
# 5.4 como la forma direccional de los contrastes ya registrados y añade Mayer (2020) a las referencias
# técnicas complementarias. Las afirmaciones sobre trabajos citados se limitan a lo que dicen sus PDF o a lo
# que el propio artículo ya resume en la sección 2; lo que depende del trabajo de campo queda en [PENDIENTE].
import sys

from marcado import par, tabla

base = sys.argv[1]
doc_p = f"{base}/word/document.xml"
doc = open(doc_p, encoding="utf-8").read()


def uno(xml, que):
    n = doc.count(xml)
    if n != 1:
        sys.exit(f"{que}: aparece {n} veces (se esperaba 1)")


# ---------------------------------------------------------------- 1. H1 en la 5.4, tras «Diseño»
diseno = par("**Diseño.** Intra-sujeto, con cuatro condiciones: C1 solo texto (referencia), C2 solo voz, C3 voz y "
             "texto resaltado, y C4 voz, texto y presentadora virtual. Cada participante recibe cuatro noticias "
             "revisadas por un hablante, una por condición, en el orden que fija un cuadrado latino de Williams "
             "4 × 4 a partir de su código anónimo, y la noticia rota entre posiciones. Así cada participante actúa "
             "como su propio control, y los contrastes entre condiciones consecutivas aíslan el aporte de la voz, "
             "del resaltado y del avatar.")
uno(diseno, "párrafo «Diseño» de la 5.4")
hipotesis = par("**Hipótesis.** H1: la comprensión aumenta al añadir canales. Se descompone en los tres contrastes "
                "del análisis primario: la voz frente al texto (C2 > C1), el texto resaltado sumado a la voz "
                "(C3 > C2) y la presentadora sumada a la voz y el texto (C4 > C3). Cada contraste se prueba de forma "
                "bilateral con la corrección de Holm, y H1 se confirma en la medida en que resulten significativos "
                "en el sentido previsto.")
doc = doc.replace(diseno, diseno + hipotesis)

# ---------------------------------------------------------------- 2. Mayer (2020), en orden alfabético
mohri = '<w:p><w:pPr><w:pStyle w:val="Referencia"/></w:pPr><w:r><w:t xml:space="preserve">Mohri, M. (1997).'
uno(mohri, "referencia de Mohri")
mayer = ('<w:p><w:pPr><w:pStyle w:val="Referencia"/></w:pPr><w:r><w:t xml:space="preserve">Mayer, R. E. (2020). </w:t></w:r>'
         '<w:r><w:rPr><w:i/><w:iCs/></w:rPr><w:t xml:space="preserve">Multimedia learning</w:t></w:r>'
         '<w:r><w:t xml:space="preserve"> (3.ª ed.). Cambridge University Press.</w:t></w:r></w:p>')
doc = doc.replace(mohri, mayer + mohri)

# ---------------------------------------------------------------- 3. nueva sección 6
S = []
h2 = lambda t: S.append(par(t, "Heading2"))
h3 = lambda t: S.append(par(t, "Heading3"))
p = lambda t: S.append(par(t))
tbl = lambda *a: S.append(tabla(*a))

h2("6 Discusión")
p("Esta sección interpreta los resultados de la sección 5 frente a las tres preguntas del trabajo: si los "
  "componentes pueden integrarse en un servicio que funcione con conectividad limitada, si la voz y la "
  "presentadora resultan inteligibles y aceptables para los hablantes, y si la presentación multimodal mejora la "
  "comprensión. Después los contrasta con los trabajos relacionados y deriva sus implicaciones, limitaciones y "
  "líneas futuras. Las subsecciones 6.3 y 6.4 dependen del trabajo de campo y se presentan en dos versiones según "
  "el resultado; cuando se disponga de los datos se conservará solo la que corresponda.")

h3("6.1 Síntesis de los hallazgos")
p("Sobre la primera pregunta, la evaluación técnica muestra que la integración es viable: la cadena completa, de "
  "la nota en castellano a la presentación sincronizada en asháninka, funciona en CPU, cumple las metas de "
  "sincronía (26 ms), carga inicial (31,9 KB) y tiempo hasta el primer audio (73,5 ms con perfil móvil), y "
  "reproduce sin conexión. Sobre la segunda, [PENDIENTE: acierto por palabra clave y MOS de MMS frente a eSpeak "
  "NG, y aceptabilidad media en C1–C4]. Sobre la tercera, [PENDIENTE: resultado de H1, es decir, qué contrastes "
  "entre C2−C1, C3−C2 y C4−C3 resultaron significativos y con qué tamaño de efecto].")

h3("6.2 Integración técnica")
p("**Preparar cada noticia una sola vez evita el problema del tiempo real.** En la síntesis de cabezas "
  "parlantes, encadenar etapas con costos y latencias distintos provoca caídas de cuadros que rompen las "
  "restricciones de tiempo real [14]. El PVNA elude el problema en lugar de resolverlo: como una noticia no exige "
  "inmediatez de segundos, la traducción, la síntesis y la línea de tiempo se calculan una sola vez en el "
  "servidor, y el cliente solo interpola. En CPU, la síntesis en vivo no alcanzó la meta de 2 s con más de un "
  "cliente, mientras que servir archivos empaquetados la cumplió con holgura. El costo es un retraso acotado por "
  "el intervalo del ciclo de adquisición, aceptable para noticias pero no para una conversación.")
p("**Los tiempos salen del propio modelo, no de un alineador.** VITS predice una duración por símbolo para generar "
  "el audio (Kim et al., 2021), y el sistema la reutiliza en lugar de estimarla después: la suma de las "
  "duraciones reprodujo exactamente la longitud del audio en todas las oraciones verificadas. El alineador "
  "forzado por CTC del reconocedor de MMS (Pratap et al., 2024), usado como referencia, discrepó en 63,9 ms de "
  "media en el centro de palabra, con sesgos opuestos en inicios y finales porque el CTC marca intervalos "
  "interiores a cada sonido; la discrepancia refleja dos definiciones distintas de los límites, no un error del "
  "sintetizador. El área mide la sincronía labial con SyncNet [14]; en el PVNA, SyncNet no distinguió el avatar "
  "sincronizado de un control desplazado, lo que sugiere que esa métrica, aprendida de rostros reales, no se "
  "transfiere a un avatar estilizado. La sincronía queda respaldada por construcción y por el desfase agregado "
  "(−10,8 ms; la boca se adelanta, el sentido que el umbral de la radiodifusión tolera más; ITU-R, 1998), pero "
  "no por una métrica perceptual externa.")
p("**El servicio funciona sin conexión y degrada de forma controlada.** Mientras los métodos de cabeza parlante "
  "producen video [14], el PVNA entrega unos 194 KB de audio por minuto, una interfaz de 31,9 KB y una pista de "
  "visemas, lo que permite guardar las noticias con señal y escucharlas después. Si el dispositivo no ofrece "
  "aceleración gráfica, la presentadora pasa a una imagen fija y la voz y el texto continúan; con GPU se dibujó "
  "a 60 fps incluso con la CPU cuatro veces más lenta. Así, la función informativa no depende del avatar, que es "
  "la parte más costosa.")
p("**La ortografía pesó más que el modelo, y la traducción es el eslabón más débil.** El mayor salto de calidad "
  "de la voz vino del adaptador ortográfico (CER de 0,150 a 0,059) y no del tokenizador (0,003), en línea con la "
  "observación de que las particularidades de cada lengua pesan más que el volumen de datos [48]; al ser "
  "reglas explícitas [45], un lingüista puede corregirlas sin volver a entrenar. La traducción, con un chrF++ de "
  "26, conserva la calidad limitada que ya señalaba AmericasNLI [17]; por eso se marca como automática sin "
  "revisar y el experimento solo admite noticias revisadas por un hablante.")

h3("6.3 Voz y presentadora ante los hablantes")
p("El CER de ida y vuelta mostró que la cadena de texto entrega al sintetizador lo que este sabe pronunciar "
  "(0,052 frente a 0,229 de eSpeak NG), pero esa medida usa un reconocedor que comparte datos con el propio "
  "modelo. La evaluación perceptiva decide si la mejora llega a los oyentes. [PENDIENTE: conservar solo la "
  "versión que corresponda.]")
p("**Versión A: la cadena de texto mejora la inteligibilidad.** Si el acierto por palabra clave de MMS supera al "
  "de eSpeak NG con un IC 95 % que excluye el cero [PENDIENTE: diferencia e IC], la adaptación ortográfica y la "
  "tokenización propia se confirman como el aporte decisivo de la cadena de texto, y un modelo multilingüe sin "
  "ajuste sirve como base para una lengua sin corpus de voz propio. Los proyectos de síntesis con comunidades "
  "indígenas desarrollan herramientas para crear esos corpus [15]; este resultado indicaría que, mientras no "
  "existan, la adaptación del texto ya produce una voz utilizable.")
p("**Versión B: la inteligibilidad no mejora o es baja.** Si la diferencia no excluye el cero o el acierto "
  "absoluto es bajo [PENDIENTE: valores], la consistencia medida con el reconocedor sobrestimó la calidad y el "
  "cuello de botella pasa a la voz misma: haría falta un corpus grabado con consentimiento para ajustarla, el "
  "camino que siguen los proyectos de síntesis con comunidades indígenas [15].")
p("**Naturalidad, sincronía y recepción de la presentadora.** [PENDIENTE: MOS medio de MMS con su IC y alfa de "
  "Krippendorff; aceptabilidad de C4 frente a C3]. La literatura anticipa dos riesgos. La audiencia de una "
  "presentadora con IA en Zimbabue objetó su falta de emoción y su acento, y la percibió como una amenaza para "
  "los periodistas [18]; y en noticias en chino, la voz sintética tuvo un efecto menor que la humana, sobre todo "
  "con contenido emotivo [12]. Si la aceptabilidad de C4 no supera a la de C3 [PENDIENTE], la presentadora "
  "provisional, no diseñada con la comunidad, sería la primera explicación que examinar. [PENDIENTE: sincronía "
  "percibida según los oyentes, si se recoge], que completaría la evidencia de 6.2, hoy solo instrumental.")

h3("6.4 Efecto sobre la comprensión")
p("La teoría cognitiva del aprendizaje multimedia predice que combinar los canales verbal y visual favorece la "
  "comprensión, pero también que la información redundante puede sobrecargar al receptor (Mayer, 2020); el "
  "metaanálisis de Li et al. [40] señala que la forma de combinar los medios modula la carga cognitiva. El "
  "experimento contrasta ambas predicciones mediante H1 (5.4). [PENDIENTE: conservar solo la versión que "
  "corresponda.]")
p("**Versión A: se confirma H1.** Si la comprensión aumenta al añadir la voz y el texto resaltado [PENDIENTE: "
  "contrastes, tamaños de efecto e IC], el resultado extiende a hablantes de una lengua amazónica la mejora "
  "observada con un rostro sintético en el habla con ruido [6] y con materiales audiovisuales en quechua [8], y "
  "muestra que la voz sintética no anula ese beneficio, aunque en agentes pedagógicos la voz de máquina rindió "
  "peor que la humana [10]. Si C4 no mejora sobre C3, el avatar aportaría aceptabilidad pero no comprensión, "
  "coherente con los efectos variables de los agentes pedagógicos sobre la carga cognitiva [40].")
p("**Versión B: no se confirma H1.** Si ningún contraste resulta significativo o la comprensión disminuye "
  "[PENDIENTE: resultados], el diseño permite separar tres explicaciones: la redundancia entre la voz y el texto "
  "resaltado (Mayer, 2020), que se reflejaría en un mayor esfuerzo mental en C3 y C4; una voz sintética menos "
  "eficaz que la humana [10], [12]; o una potencia insuficiente si el efecto real es menor que *d* = 0,5. El "
  "análisis de sensibilidad y la alfabetización como covariable ayudan a distinguirlas.")

h3("6.5 Implicaciones")
p("**Teóricas.** El experimento lleva la teoría del aprendizaje multimedia (Mayer, 2020) a la recepción de "
  "noticias en una lengua indígena de tradición oral, una población en la que no se ha puesto a prueba, y separa "
  "el aporte de cada canal en lugar de comparar solo el formato completo con el texto.")
p("**Prácticas.** Un servicio informativo en asháninka puede operar en una máquina virtual de 2 vCPU y 2 GB sin "
  "GPU y llegar a teléfonos con conectividad intermitente; la condición de voz y texto resaltado transfiere menos "
  "de una vigésima parte de los datos de la condición con avatar. La revisión por hablantes sigue siendo "
  "imprescindible mientras la traducción automática tenga la calidad actual.")
p("**Tecnológicas y metodológicas.** Una línea de tiempo derivada de las duraciones del sintetizador sustituye a "
  "la inferencia de la boca a partir del audio y prescinde del video; el patrón se aplica a cualquier lengua con "
  "un modelo de voz que exponga sus duraciones. En lo metodológico, registrar métricas y metas antes de medir, "
  "guardar los resultados en archivos versionados y verificar los instrumentos con datos simulados antes del "
  "trabajo de campo hacen auditables tanto los resultados como su ausencia.")
p("**Éticas.** El PVNA aplica de forma operativa principios que la literatura discute sobre todo en lo "
  "conceptual [20], [44]: una etiqueta visible advierte que la voz y la presentadora son sintéticas [23]; "
  "ninguna regla lingüística sin validar se presenta como validada; y los datos de uso y del experimento son "
  "anónimos por diseño. Quedan decisiones que no corresponde tomar al equipo técnico, conforme a los principios "
  "CARE (Carroll et al., 2020): quién controla los datos y las voces que se generen, cómo se representa a la "
  "comunidad en el avatar y si el servicio se adopta. La licencia no comercial del modelo de voz limita además su "
  "uso a servicios sin fines de lucro, como el propuesto.")
p("**Alcance de la conclusión.** El experimento mide la comprensión inmediata de noticias presentadas en una "
  "sesión controlada, no el acceso sostenido a la información. Que la comunidad adopte el servicio, lo use a lo "
  "largo del tiempo y que ello mejore su acceso a la información son preguntas distintas, que exigirían un "
  "estudio de campo longitudinal.")

h3("6.6 Limitaciones")
p("**Validez de constructo.** La consistencia de la voz se midió con un reconocedor que comparte datos de "
  "entrenamiento con el sintetizador, por lo que no equivale a inteligibilidad; el acierto por palabra clave "
  "sigue una regla fija sin criterio lingüístico; y los ítems de comprensión aún no existen: si no miden la "
  "comprensión de la noticia, el experimento no podrá responder a la tercera pregunta. Por eso deben redactarlos "
  "hablantes y probarse en el piloto.")
p("**Validez interna.** La sincronía labial solo quedó validada en el agregado: los estimadores no fueron fiables "
  "clip a clip y SyncNet no distinguió el avatar de un control desplazado. El comportamiento móvil se emuló con "
  "una CPU ralentizada y una red 4G simulada sobre una GPU de escritorio. Fijar las métricas y las metas antes de "
  "medir reduce el sesgo del investigador, pero no corrige estos sesgos de instrumento.")
p("**Validez externa.** No ha habido aún evaluación con personas, de modo que ningún resultado sobre "
  "inteligibilidad, aceptabilidad o comprensión puede generalizarse todavía. Las pruebas del cliente usaron "
  "pseudo-noticias del corpus de una a seis oraciones, más cortas que una noticia real; el corpus AmericasNLP no "
  "representa por igual las variantes del asháninka; y el servicio solo se desplegó y midió en local, sin "
  "teléfonos de gama media ni nube.")
p("**Validez de la conclusión estadística.** El tamaño de 64 participantes se derivó de un modelo simulado con un "
  "efecto supuesto de *d* = 0,5; si el efecto real es menor o la varianza mayor, el experimento tendrá menos "
  "potencia. El recálculo con la varianza del piloto, previsto en 5.4, mitiga este riesgo.")
p("**Del artefacto.** El código se escribió con un agente de programación; las pruebas automáticas, las métricas "
  "registradas de antemano y la revisión de cada entrega por el responsable reducen, sin eliminarlo, el riesgo "
  "de errores no detectados, y la publicación del código permite auditarlo. La Tabla 8 resume las limitaciones "
  "que dependen de recursos aún no disponibles.")
tbl("Tabla 8 Limitaciones, consecuencia y acción prevista",
    [36, 34, 30],
    ["Limitación", "Consecuencia", "Acción prevista"],
    [["Recursos lingüísticos sin validar: alfabeto, inventario fonológico, numerales, siglas, reescritura del "
      "castellano y visemas", "Cifras y siglas leídas en castellano; segmentos solo en texto; articulación "
      "aproximada", "Validación por lingüistas y hablantes"],
     ["Sin evaluación con oyentes ni experimento de comprensión", "Se desconocen la inteligibilidad percibida y "
      "el efecto en la comprensión", "Trabajo de campo tras el comité de ética (5.3–5.5)"],
     ["Traducción automática de calidad limitada (chrF++ 26)", "Las noticias automáticas no entran al "
      "experimento sin revisión", "Revisión por hablantes; mejora de BiTAM"],
     ["Voz de MMS sin ajustar, con licencia CC BY-NC", "Una sola voz; solo uso no comercial",
      "Corpus grabado con consentimiento y ajuste de la voz"],
     ["Avatar provisional", "No representa a la comunidad", "Diseño participativo"],
     ["Móvil y nube no medidos", "P3 y R9 verificadas solo en local", "Android de gama media; despliegue con "
      "dominio y HTTPS"],
     ["Sincronía labial validada solo en el agregado", "No se garantiza la naturalidad clip a clip",
      "Anotación manual y juicio perceptivo de hablantes"]])

h3("6.7 Trabajo futuro")
p("El paso inmediato es el trabajo de campo: la evaluación perceptiva y el experimento de comprensión, cuyos "
  "resultados completarán la subsección 5.5 y decidirán qué versión de 6.3 y 6.4 se conserva. En paralelo "
  "conviene medir el sistema en teléfonos Android de gama media y en un despliegue en la nube, y validar con "
  "lingüistas los recursos marcados como supuestos. A más largo plazo, un corpus grabado con consentimiento "
  "permitiría ajustar una voz propia; el avatar podría diseñarse con la comunidad; un estudio longitudinal "
  "mediría el uso sostenido y el acceso a la información; y, como los recursos lingüísticos son declarativos, la "
  "arquitectura podría extenderse a otras lenguas amazónicas que cuenten con un modelo de voz.")

# ---------------------------------------------------------------- 4. sustituir la sección 6 del v6
ini = doc.find(par("6 Discusión", "Heading2"))
marca = '<w:t xml:space="preserve">Referencias</w:t>'
if ini < 0 or doc.count(marca) != 1:
    sys.exit("no se encontró la sección 6 del v6 o el encabezado «Referencias»")
fin = doc.rfind("<w:p>", 0, doc.find(marca))
doc = doc[:ini] + "".join(S) + doc[fin:]
open(doc_p, "w", encoding="utf-8", newline="").write(doc)
print(f"H1 añadida; Mayer (2020) añadido; párrafos y tablas de la nueva sección 6: {len(S)}")
