# Variante del artículo sin marcadores [PENDIENTE]: un artículo de sistema y protocolo, enviable sin el trabajo
# de campo. Se aplica después de recortes.py. No añade ningún dato: quita la 5.5 de resultados, redacta 5.3 y
# 5.4 como protocolo por aplicar y funde las versiones A y B de 6.3 y 6.4 en una discusión de lo que el
# protocolo permitirá establecer, con las mismas citas.
import sys

from recortes import _fragmento, _sustituir_tabla, _texto, _unico, par, w

PARRAFOS = [
    ("La validación tiene tres niveles",
     "La validación tiene tres niveles (Tabla 4): una evaluación técnica, ya completa (5.2), y dos con personas, "
     "una evaluación perceptiva (5.3) y un experimento de comprensión (5.4), de los que se presentan el protocolo "
     "y la verificación de sus instrumentos; su aplicación requiere la aprobación de un comité de ética y queda "
     "para un trabajo posterior.", None),
    ("Participan [PENDIENTE",
     "El protocolo prevé hablantes nativos de asháninka, mayores de edad, que declaren su variante y den su "
     "consentimiento informado tras la aprobación del comité de ética. Cada oyente escucha, en orden aleatorio y "
     "sin saber qué motor lo produjo, oraciones de la partición de prueba sintetizadas con MMS y con eSpeak NG; "
     "escribe lo que entiende y puntúa la naturalidad de 1 a 5 (MOS). El 10 % de los audios se repite para medir "
     "la fiabilidad del propio oyente.", None),
    ("Participantes. Adultos hablantes",
     "**Participantes.** Adultos hablantes de asháninka de las comunidades participantes, con consentimiento "
     "informado oral en su lengua. Para un efecto de *d* = 0,5 de C3 frente a C1, una simulación con el mismo "
     "modelo de análisis y un 6 % de abandono estima 64 participantes para una potencia de 0,80 (α = 0,05). Ese "
     "cálculo toma como referencia el efecto acumulado de C3 frente a C1; los contrastes consecutivos son menores "
     "y pueden tener menos potencia, por lo que el tamaño final se recalculará con la varianza de un piloto. Se "
     "excluye a quien complete menos de cuatro bloques.", None),
    # 5.5: sin resultados con personas, la subsección desaparece
    ("5.5 Resultados de la evaluación con personas", None, "Heading3"),
    ("Las sesiones se realizaron en", None, None),
    ("[PENDIENTE: párrafo que describa", None, None),
    # 6
    ("Esta sección interpreta los resultados",
     "Esta sección interpreta los resultados frente a las tres preguntas de la sección 1; para la segunda y la "
     "tercera, discute lo que el protocolo permitirá establecer.", None),
    ("Sobre la primera pregunta",
     "Sobre la primera pregunta, la evaluación técnica muestra que la integración es viable: la cadena completa "
     "funciona en CPU, reproduce sin conexión y cumple las metas técnicas en las condiciones en que se midieron "
     "(Tabla 4): en escritorio, con un perfil móvil simulado y en modo por lotes, ya que la síntesis en vivo no "
     "alcanza la meta de 2 s. Sobre la "
     "segunda y la tercera, el artículo aporta el protocolo y sus instrumentos verificados; responderlas requiere "
     "el trabajo de campo con la comunidad.", None),
    ("El CER de ida y vuelta mostró",
     "El CER de ida y vuelta mostró que la cadena de texto entrega al sintetizador lo que este sabe pronunciar "
     "(0,052 frente a 0,229 de eSpeak NG), pero no equivale a inteligibilidad (5.2). Si la evaluación perceptiva "
     "confirma esa ventaja, un modelo multilingüe sin ajuste, con la adaptación del texto, bastaría como base "
     "mientras no existan corpus de voz propios como los que desarrollan los proyectos con comunidades indígenas "
     "[15]; si no la confirma, el cuello de botella pasaría a la voz y haría falta un corpus grabado con "
     "consentimiento. La literatura anticipa además dos riesgos para la presentadora: la audiencia de una "
     "presentadora con IA en Zimbabue objetó su falta de emoción y su acento [18], y en noticias en chino la voz "
     "sintética tuvo un efecto menor que la humana, sobre todo con contenido emotivo [12]. La presentadora "
     "provisional, no diseñada con la comunidad, es la primera variable que esa evaluación deberá examinar.", None),
    ("Versión A: la cadena de texto", None, None),
    ("Versión B: la inteligibilidad", None, None),
    ("Naturalidad, sincronía y recepción", None, None),
    ("La teoría cognitiva del aprendizaje multimedia predice",
     "La teoría cognitiva del aprendizaje multimedia predice que combinar los canales verbal y visual favorece la "
     "comprensión, pero también que la información redundante puede sobrecargar al receptor (Mayer, 2020); el "
     "metaanálisis de Li et al. [40] señala que la forma de combinar los medios modula la carga cognitiva. Los "
     "contrastes previstos (5.4) ponen a prueba ambas predicciones. Un resultado positivo extendería a hablantes "
     "de una lengua amazónica la mejora observada con un rostro sintético en el habla con ruido [6] y con "
     "materiales audiovisuales en quechua [8]. Uno nulo o negativo podría deberse a la redundancia entre la voz y "
     "el texto resaltado, a una voz sintética menos eficaz que la humana [10], [12] o a una potencia insuficiente; "
     "el diseño permite separar estas explicaciones mediante el esfuerzo mental registrado, el análisis de "
     "sensibilidad y la alfabetización como covariable.", None),
    ("Versión A: los contrastes", None, None),
    ("Versión B: los contrastes", None, None),
]


def aplicar(body):
    for comienzo, nuevo, estilo in PARRAFOS:
        p = _unico(body, comienzo, estilo)
        if nuevo is not None:
            p.addprevious(_fragmento(par(nuevo))[0])
        body.remove(p)
    _sustituir_tabla(body, "Tabla 5 Resultados de la evaluación", None)
    # en la tabla de validación, las dos filas con personas remiten a su protocolo
    tabla = _unico(body, "Tabla 4 Preguntas de validación").getnext()
    for fila, seccion in zip(tabla.findall(w("tr"))[-2:], ("5.3", "5.4"), strict=True):
        celdas = fila.findall(w("tc"))
        celdas[2].find(f".//{w('t')}").text = f"Protocolo ({seccion})"
        celdas[3].find(f".//{w('t')}").text = "Por aplicar"
    restos = [_texto(p) for p in body.iter(w("p")) if "[PENDIENTE" in _texto(p)]
    if restos:
        sys.exit(f"sin_pendientes: quedan marcadores: {restos[0][:120]}")
    return len(PARRAFOS)
