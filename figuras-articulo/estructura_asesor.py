# Reorganiza la variante sin pendientes con la estructura del artículo de sistema del asesor (ApaltAI: Moreano,
# Sosa, Mauricio, Rivera y Santisteban, Frontiers in Plant Science, 2026): 1 Introducción con dos objetivos,
# contribuciones y organización; 2 Antecedentes y trabajos relacionados; 3 Materiales y métodos (arquitectura
# propuesta, componentes, aplicación web y estrategia de validación); 4 Resultados; 5 Discusión, que cierra con
# limitaciones y trabajo futuro; 6 Conclusiones. Sin hipótesis, sin declaraciones y sin agradecimientos.
# Se aplica después de sin_pendientes.py y de insertar la introducción. No añade ningún dato: mueve párrafos,
# renombra secciones, renumera las referencias cruzadas y redacta como objetivos lo que eran preguntas.
import re
import sys

from lxml import etree
from marcado import par, tabla
from recortes import _fragmento, _texto, _unico, w

# referencias cruzadas «X.Y» del orden anterior al nuevo (se aplican antes de mover nada, también a encabezados)
MAPA = {f"3.{k}": f"3.2.{k}" for k in range(1, 10)}
MAPA.update({"4.1": "3.3.1", "4.2": "3.3.3", "4.3": "3.3.2", "4.4": "3.3.3", "5.1": "3.4.2", "5.2": "4.1",
             "5.3": "3.4.3", "5.4": "3.4.4"})
MAPA.update({f"6.{k}": f"5.{k}" for k in range(1, 7)})
REF = re.compile(r"(?<![\d,.])([3-6]\.[1-9])(?![\d])")

RESUMEN = (
    "Resumen Las comunidades asháninka de la Amazonía peruana, de tradición oral y con conectividad limitada, "
    "apenas acceden a noticias en su lengua. Este estudio tiene dos objetivos: diseñar y validar técnicamente el "
    "Presentador Virtual de Noticias en Asháninka (PVNA), un servicio web que traduce noticias del castellano al "
    "asháninka y las presenta en el teléfono con voz sintética, texto resaltado y una presentadora virtual, y "
    "dejar verificado el protocolo de su evaluación con hablantes nativos. El núcleo del PVNA es una única línea "
    "de tiempo, derivada de las duraciones del propio sintetizador, que sincroniza voz, texto y labios sin video y "
    "sin GPU, y que una aplicación web progresiva reproduce sin conexión. La evaluación técnica, con metas "
    "registradas de antemano, mostró un desfase entre boca y sonido de 26 ms (meta: 80 ms), una carga inicial de "
    "31,9 KB y la reproducción completa sin conexión; la adaptación ortográfica redujo el error de caracteres de "
    "la voz a 0,052, frente a 0,229 de la línea base. Los instrumentos de una evaluación perceptiva y de un "
    "experimento de comprensión intra-sujeto con cuatro condiciones se verificaron con datos simulados. Los "
    "resultados muestran que es técnicamente viable llevar noticias multimodales en una lengua amazónica de bajos "
    "recursos a teléfonos con conectividad limitada.")

ABSTRACT_EN = (
    "Asháninka communities in the Peruvian Amazon, with an oral tradition and limited connectivity, have little "
    "access to news in their language. This study has two objectives: to design and technically validate the "
    "Asháninka Virtual News Presenter (PVNA), a web service that translates news from Spanish into Asháninka and "
    "presents it on the phone with synthetic speech, highlighted text and a virtual presenter, and to verify the "
    "protocol for its evaluation with native speakers. The core of the PVNA is a single timeline, derived from the "
    "durations produced by the synthesizer itself, that synchronizes speech, text and lips without video or a "
    "GPU, and that a progressive web application plays offline. The technical evaluation, with targets registered "
    "in advance, showed a mouth-to-sound offset of 26 ms (target: 80 ms), an initial load of 31.9 KB and complete "
    "offline playback; orthographic adaptation reduced the character error rate of the voice to 0.052, versus "
    "0.229 for the baseline. The instruments of a perceptual evaluation and a within-subject comprehension "
    "experiment with four conditions were verified on simulated data. The results show that it is technically "
    "feasible to bring multimodal news in a low-resource Amazonian language to phones with limited connectivity.")

INTRO_BRECHAS = (
    "De este panorama se desprenden las tres brechas que se detallan en la sección 2.6: no existe una "
    "arquitectura completa para una lengua amazónica de bajos recursos, no hay evidencia de que la combinación de "
    "voz, texto y avatar mejore la comprensión de sus hablantes y falta un modo de entregar noticias multimedia "
    "con conectividad limitada.")
INTRO_OBJETIVOS = (
    "Para cerrar estas brechas, este trabajo persigue dos objetivos relacionados: (1) diseñar y validar "
    "técnicamente el Presentador Virtual de Noticias en Asháninka (PVNA), un servicio web que adquiere noticias "
    "en castellano, las traduce al asháninka, normaliza su ortografía y las sintetiza, y las presenta en el "
    "teléfono con voz sintética, texto resaltado y una presentadora virtual, de modo que funcione con "
    "conectividad limitada y sin GPU; y (2) diseñar y verificar el protocolo de su evaluación con hablantes "
    "nativos, que medirá si la voz es inteligible y aceptable y qué aporta cada canal a la comprensión de las "
    "noticias. Las contribuciones son las siguientes:")
INTRO_CIERRE = [
    "La evaluación técnica muestra que la integración es viable: el desfase estimado entre la boca y el sonido "
    "fue de 26 ms frente a una meta de 80 ms, la noticia se reprodujo completa sin conexión y la adaptación "
    "ortográfica llevó el error de caracteres de ida y vuelta de la voz a 0,052, frente a 0,229 de la línea base. "
    "La evaluación con hablantes depende del trabajo de campo con la comunidad, cuyo protocolo queda listo para "
    "aplicarse.",
    "Este artículo tiene seis secciones. La sección 2 revisa los antecedentes y los trabajos relacionados. La "
    "sección 3 describe los materiales y métodos: la arquitectura del PVNA, sus componentes, la aplicación web y "
    "la estrategia de validación. La sección 4 presenta los resultados, y la sección 5 los discute junto con sus "
    "limitaciones y el trabajo futuro. La sección 6 resume las conclusiones.",
]


# Tabla 5: comparación con las líneas base. Todas las cifras están en eval/results/: fase_2_inteligibilidad.json
# (CER y precisión por palabra en prueba), fase_1.json (CER en desarrollo y palabras fuera de vocabulario),
# fase_2_rendimiento.json (TTFA p95 por lotes y bajo demanda; kbps de Opus), tvperu_lotes.json (tiempo de
# traducción) y traductor_fidelidad_float16*.json (chrF++). La diferencia es aritmética sobre esas cifras.
TABLA_LINEAS_BASE = (
    "Tabla 5 Comparación del PVNA con sus líneas base (mediciones de la sección 4.1)",
    [30, 24, 24, 22],
    ["Medida", "Línea base", "PVNA", "Diferencia"],
    [["CER de ida y vuelta, prueba (n = 200)", "eSpeak NG, voz castellana: 0,229", "MMS con adaptador: 0,052",
      "−77 %"],
     ["Precisión por palabra de ida y vuelta, prueba (n = 200)", "eSpeak NG: 5,1 %", "MMS con adaptador: 64,7 %",
      "+59,6 pp"],
     ["CER de ida y vuelta, desarrollo (n = 100)", "MMS sin adaptador: 0,150", "MMS con adaptador: 0,059",
      "−61 %"],
     ["Palabras con caracteres que el modelo de voz descarta", "Sin adaptador: 52,95 %", "Con adaptador: 3,77 %",
      "−49,2 pp"],
     ["Tiempo hasta el primer audio, p95, 1 cliente", "Síntesis en vivo: 2357 ms", "Por lotes: 44 ms",
      "54 veces menor"],
     ["Tiempo hasta el primer audio, p95, 8 clientes", "Síntesis en vivo: 8559 ms", "Por lotes: 66 ms",
      "130 veces menor"],
     ["Datos por minuto de noticia", "Video de 480p: 7,5 MB (calculado)", "Audio Opus: 194 KB", "−97 %"],
     ["Traducción de 3 notas de TV Perú", "Todo junto: 978 s (chrF++ 26,39)", "Lotes de 4: 494 s (chrF++ 26,32)",
      "−50 %"]],
)


def _el(texto, estilo=None):
    return _fragmento(par(texto, estilo))[0]


def _reemplazar(p, viejo, nuevo):
    """Sustituye texto dentro de un único run del párrafo (o celda) p."""
    hallados = [t for t in p.iter(w("t")) if viejo in (t.text or "")]
    if len(hallados) != 1:
        sys.exit(f"estructura_asesor: «{viejo[:60]}» aparece en {len(hallados)} runs de «{_texto(p)[:50]}»")
    hallados[0].text = hallados[0].text.replace(viejo, nuevo)


def _sustituir(p, texto, estilo=None):
    p.addprevious(_el(texto, estilo))
    p.getparent().remove(p)


def _figura(body, rid):
    hallados = [el for el in body
                if el.tag == w("tbl") and f'r:embed="{rid}"' in etree.tostring(el, encoding="unicode")]
    if len(hallados) != 1:
        sys.exit(f"estructura_asesor: no se encontró la figura {rid}")
    return hallados[0]


def aplicar(body):
    u = lambda comienzo, estilo=None: _unico(body, comienzo, estilo)  # noqa: E731

    # 0. referencias cruzadas: las que no siguen el patrón X.Y, el mapa X.Y y las que ya usan la numeración nueva
    _reemplazar(u("Servidor. El factor"), "el costo del canal de texto se dio en 4.5.",
                "el costo del canal de texto se analiza a continuación.")
    cambios = 0
    for t in body.iter(w("t")):
        if t.text and REF.search(t.text):
            t.text, n = REF.subn(lambda m: MAPA.get(m.group(1), m.group(1)), t.text)
            cambios += n
    _reemplazar(u("Un artefacto de software reproducible", "ListParagraph"), "(sección 4)", "(sección 3.3)")
    _reemplazar(u("Una evaluación técnica con métricas", "ListParagraph"), "(sección 5)", "(secciones 3.4 y 4)")
    _reemplazar(u("Novedad. Una sola línea"), "que se verifican en la sección 5:", "que se verifican en la sección 4:")
    _reemplazar(u("Cada pregunta de validación"),
                "de las propiedades P1–P3 de la sección 3, de los requisitos R1–R10 de la sección 4 ",
                "de las propiedades P1–P3 de la sección 3.1, de los requisitos R1–R10 de la sección 3.3 ")
    _reemplazar(u("El código se organiza en once"), "de la sección 3 (", "de la sección 3.2 (")
    _reemplazar(u("Los tiempos salen del propio modelo"), "las discrepancias de 4.1", "las discrepancias de la sección 4.1")
    _reemplazar(u("El modelo de voz se entrenó con otra ortografía"), "La hipótesis se eligió",
                "La variante del adaptador se eligió")
    # sin mención a la herramienta con que se escribió el código (decisión de los autores)
    _reemplazar(u("El desarrollo fue incremental"),
                " El código, las pruebas y la documentación técnica se escribieron con Claude Code (Anthropic), un "
                "agente de programación basado en modelos de lenguaje, a partir de especificaciones por fase y con "
                "instrucciones que prohíben inventar datos lingüísticos; el responsable del proyecto revisó cada "
                "entrega y tomó las decisiones de diseño, y ninguna cifra ni recurso validado fue generado por el "
                "agente.", "")
    _reemplazar(u("Del artefacto."),
                "El código se escribió con un agente de programación; las pruebas automáticas, las métricas "
                "registradas de antemano y la revisión de cada entrega por el responsable reducen, sin eliminarlo, "
                "el riesgo de errores no detectados, y el código está disponible a solicitud para auditarlo. Otras "
                "limitaciones dependen", "Varias limitaciones dependen")
    _reemplazar(u("Del artefacto."), "Las acciones previstas se recogen en la sección 7.",
                "Las acciones previstas se recogen a continuación.")

    # 1. de preguntas de investigación a objetivos
    _reemplazar(u("Contrastes previstos."), "La tercera pregunta se responde con", "El aporte de cada canal se mide con")
    _reemplazar(u("Validez de constructo."), "el experimento no podrá responder a la tercera pregunta",
                "el experimento no podrá medir el aporte de cada canal")
    _reemplazar(u("Esta sección interpreta los resultados"),
                "frente a las tres preguntas de la sección 1; para la segunda y la tercera, discute lo que el "
                "protocolo permitirá establecer.",
                "frente a los dos objetivos de la sección 1; para la evaluación con hablantes, discute lo que el "
                "protocolo permitirá establecer.")
    _reemplazar(u("Sobre la primera pregunta"), "Sobre la primera pregunta,", "Sobre el primer objetivo,")
    _reemplazar(u("Sobre el primer objetivo"),
                "Sobre la segunda y la tercera, el artículo aporta el protocolo y sus instrumentos verificados; "
                "responderlas requiere",
                "Sobre el segundo, el artículo aporta el protocolo y sus instrumentos verificados; medir la "
                "inteligibilidad y la comprensión requiere")
    _reemplazar(u("Teóricas. El experimento lleva"), "El experimento lleva", "El experimento llevará")
    _reemplazar(u("Teóricas. El experimento"), "y separa el aporte", "y separará el aporte")

    # 2. resumen e introducción: objetivos, contribuciones, adelanto de resultados y organización
    _sustituir(u("Resumen "), RESUMEN)
    _sustituir(u("De este panorama se desprenden"), INTRO_BRECHAS)
    _sustituir(u("Para responderlas, este artículo propone"), INTRO_OBJETIVOS)
    cierre = u("La evaluación técnica responde a la primera pregunta")
    for texto in INTRO_CIERRE:
        cierre.addprevious(_el(texto))
    body.remove(cierre)
    _reemplazar(u("2 Trabajos relacionados", "Heading2"), "Trabajos relacionados",
                "Antecedentes y trabajos relacionados")

    # 3. sección 3: «Materiales y métodos», con 3.1 Arquitectura propuesta y 3.2 Componentes (3.2.1 a 3.2.9)
    _sustituir(u("3 Presentador Virtual de Noticias", "Heading2"), "3 Materiales y métodos", "Heading2")
    u("3 Materiales y métodos", "Heading2").addnext(_el("3.1 Arquitectura propuesta", "Heading3"))
    for k in range(1, 10):
        u(f"3.2.{k} ", "Heading3").find(f"{w('pPr')}/{w('pStyle')}").set(w("val"), "Heading4")
    primero = u("3.2.1 ", "Heading4")
    primero.addprevious(_el("3.2 Componentes del PVNA", "Heading3"))
    primero.addprevious(_el("Esta subsección describe los nueve componentes de la Figura 1, en el orden en que "
                            "procesan cada noticia."))

    # 4. piezas de las antiguas secciones 4, 5 y 7, tomadas antes de vaciarlas
    tabla3, tabla4 = u("Tabla 3 Decisiones"), u("Tabla 4 Preguntas de validación")
    p = {k: u(k) for k in (
        "Esta sección describe cómo se organizó", "El servidor es un monolito", "La aplicación se empaqueta",
        "La base de datos sostiene", "El desarrollo fue incremental", "El entorno fue Windows 11",
        "El código se organiza en once", "El módulo del experimento", "Para una oración de",
        "La validación tiene tres niveles", "Cada pregunta de validación", "Las mediciones del servidor",
        "Canal lingüístico.", "Sincronía. En 50", "Entrega. El audio", "Servidor. El factor",
        "Integridad. Pasaron", "El protocolo prevé", "El acierto se mide", "Diseño. Intra-sujeto",
        "Contrastes previstos.", "Participantes. Adultos", "Procedimiento y medidas.",
        "Análisis. El análisis primario", "Verificación del instrumento.", "Como trabajo futuro",
        "Este trabajo presentó el PVNA")}
    piezas = {"tabla3": [tabla3, tabla3.getnext()], "tabla4": [tabla4, tabla4.getnext()],
              "fig2": [_figura(body, "rIdS4img1")], "fig3": [_figura(body, "rIdS4img2")]}

    _reemplazar(p["Esta sección describe cómo se organizó"], "Esta sección describe cómo se organizó, construyó y "
                "verifica el software", "Esta subsección describe cómo se organizó, construyó y verifica la "
                "aplicación web")
    kit = (" El kit se verificó con 30 oyentes simulados de parámetros conocidos y recuperó el acierto y el MOS "
           "verdaderos de ambos motores dentro de su IC 95 %.")
    _reemplazar(p["El acierto se mide"], kit, "")
    _reemplazar(p["Verificación del instrumento."], "Verificación del instrumento.", "Experimento de comprensión.")
    # etiqueta en negrita, como los demás párrafos de resultados
    etiqueta = _fragmento('<w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t xml:space="preserve">Complejidad. </w:t></w:r>')[0]
    p["Para una oración de"].find(w("r")).addprevious(etiqueta)

    # 5. se vacía lo que va de la antigua sección 4 a la Discusión y de las Conclusiones a «Referencias»
    inicio, refs = u("4 Artefacto de software", "Heading2"), u("Referencias", "Heading2")
    disc, concl = u("6 Discusión", "Heading2"), u("7 Conclusiones", "Heading2")
    for desde, hasta in ((inicio, disc), (concl, refs)):
        el = desde
        while el is not hasta:
            sig = el.getnext()
            body.remove(el)
            el = sig

    kit_p = _el("**Evaluación perceptiva.** El kit de la evaluación perceptiva se verificó con 30 oyentes "
                "simulados de parámetros conocidos y recuperó el acierto y el MOS verdaderos de ambos motores "
                "dentro de su IC 95 %.")
    nuevo = [
        ("Heading3", "3.3 Aplicación web"),
        p["Esta sección describe cómo se organizó"],
        ("Heading4", "3.3.1 Arquitectura lógica"),
        p["El servidor es un monolito"], p["La aplicación se empaqueta"], *piezas["tabla3"], *piezas["fig2"],
        ("Heading4", "3.3.2 Tecnologías y reproducibilidad"),
        p["El desarrollo fue incremental"], p["El entorno fue Windows 11"],
        ("Heading4", "3.3.3 Persistencia y módulos"),
        p["La base de datos sostiene"], p["El código se organiza en once"], p["El módulo del experimento"],
        *piezas["fig3"],
        ("Heading3", "3.4 Estrategia de validación"),
        p["La validación tiene tres niveles"],
        ("Heading4", "3.4.1 Datos y entorno de medición"),
        p["Las mediciones del servidor"],
        ("Heading4", "3.4.2 Métricas y metas"),
        p["Cada pregunta de validación"],
        ("Heading4", "3.4.3 Evaluación perceptiva con hablantes nativos"),
        p["El protocolo prevé"], p["El acierto se mide"],
        ("Heading4", "3.4.4 Experimento de comprensión"),
        p["Diseño. Intra-sujeto"], p["Contrastes previstos."], p["Participantes. Adultos"],
        p["Procedimiento y medidas."], p["Análisis. El análisis primario"],
        ("Heading2", "4 Resultados"),
        (None, "Esta sección presenta los resultados de la evaluación técnica del PVNA y de la verificación de los "
               "instrumentos de su evaluación con hablantes."),
        ("Heading3", "4.1 Evaluación técnica del artefacto"),
        *piezas["tabla4"], p["Canal lingüístico."], p["Sincronía. En 50"], p["Entrega. El audio"],
        p["Servidor. El factor"], p["Para una oración de"], p["Integridad. Pasaron"],
        (None, "**Comparación con las líneas base.** La Tabla 5 reúne las mediciones anteriores que tienen una "
               "alternativa con la que comparar el PVNA: la voz de eSpeak NG, el texto sin adaptador ortográfico, "
               "la síntesis en vivo, el video y la traducción sin lotes."),
        *_fragmento(tabla(*TABLA_LINEAS_BASE)),
        ("Heading3", "4.2 Verificación de los instrumentos de evaluación con hablantes"),
        kit_p, p["Verificación del instrumento."],
    ]
    for pieza in nuevo:
        disc.addprevious(_el(pieza[1], pieza[0]) if isinstance(pieza, tuple) else pieza)

    # 6. Discusión (5), con limitaciones y trabajo futuro al final; Conclusiones (6)
    _sustituir(disc, "5 Discusión", "Heading2")
    _reemplazar(u("5.6 Limitaciones", "Heading3"), "Limitaciones", "Limitaciones y trabajo futuro")
    u("Del artefacto.").addnext(p["Como trabajo futuro"])
    refs.addprevious(_el("6 Conclusiones", "Heading2"))
    refs.addprevious(p["Este trabajo presentó el PVNA"])

    if any(x in _texto(el) for el in body.iter(w("p")) for x in ("Claude", "agente de programación")):
        sys.exit("estructura_asesor: quedó una mención a la herramienta de programación")
    if any("pregunta" in _texto(x) and "pregunta de validación" not in _texto(x)
           and "preguntas distintas" not in _texto(x) for x in body if x.tag == w("p")):
        sys.exit("estructura_asesor: quedó una mención a las preguntas de investigación")
    return cambios
