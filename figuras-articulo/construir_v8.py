# Construye el v8 del artículo a partir del document.xml del v7 desempaquetado.
# Uso: python construir_v8.py <dir_desempaquetado_de_v7>
# Inserta la sección 7 (Conclusiones), en dos párrafos, antes de las referencias. Lo demás queda intacto.
import sys

from marcado import par

base = sys.argv[1]
doc_p = f"{base}/word/document.xml"
doc = open(doc_p, encoding="utf-8").read()

S = [
    par("7 Conclusiones", "Heading2"),
    par("Este trabajo presentó el PVNA, un servicio web que comunica noticias de actualidad en asháninka mediante "
        "voz sintética, texto resaltado y una presentadora virtual, y que se consume desde el teléfono con "
        "conectividad limitada. Su aporte central es una única línea de tiempo, obtenida de las duraciones que "
        "produce el propio sintetizador, que sincroniza la voz, el texto y el avatar sin video, sin datos "
        "audiovisuales en asháninka y sin GPU. La evaluación técnica confirma que la integración es viable: el "
        "desfase estimado entre la boca y el sonido fue de 26 ms, por debajo de la meta de 80 ms; la interfaz "
        "inicial pesa 31,9 KB; el primer audio llega en 73,5 ms con un perfil móvil simulado; las noticias se "
        "reproducen sin conexión; y la adaptación ortográfica, más que el modelo de voz, fue decisiva para que el "
        "sintetizador pronuncie el texto canónico (CER de ida y vuelta de 0,052 frente a 0,229 de la línea base). "
        "Se concluye que es técnicamente factible llevar noticias multimodales en una lengua amazónica de bajos "
        "recursos a teléfonos de la comunidad con una infraestructura modesta. Queda por establecer, con los "
        "propios hablantes, si la voz es inteligible y aceptable y si la presentación multimodal mejora la "
        "comprensión; para ello el protocolo y sus instrumentos ya están construidos y verificados."),
    par("Como trabajo futuro, el paso más significativo y a la vez inmediato es ejecutar la evaluación perceptiva "
        "y el experimento de comprensión, que solo requieren la aprobación del comité de ética, cuatro noticias "
        "revisadas por un hablante y unos 64 participantes, pues el software, el análisis y la exportación de los "
        "datos ya están listos. De bajo costo y alto valor son también la medición en teléfonos Android de gama "
        "media y el despliegue en una máquina virtual en la nube, que según lo medido basta con 2 vCPU y 2 GB sin "
        "GPU, así como la validación por lingüistas y hablantes de los recursos marcados como supuestos (numerales, "
        "glosas de siglas, reescritura del castellano y mapa de visemas), que al ser declarativos se incorporan sin "
        "modificar el código ni reentrenar modelos. A mediano plazo, un corpus de voz grabado con consentimiento "
        "permitiría ajustar una voz propia, y la presentadora podría rediseñarse con la comunidad; finalmente, un "
        "estudio longitudinal mediría si el servicio se adopta y mejora el acceso sostenido a la información, y la "
        "arquitectura podría extenderse a otras lenguas amazónicas que dispongan de un modelo de voz."),
]

marca = '<w:t xml:space="preserve">Referencias</w:t>'
if doc.count(marca) != 1 or doc.count(S[0]) != 0:
    sys.exit("no se encontró un único encabezado «Referencias» o la sección 7 ya existe")
ini = doc.rfind("<w:p>", 0, doc.find(marca))
doc = doc[:ini] + "".join(S) + doc[ini:]
open(doc_p, "w", encoding="utf-8", newline="").write(doc)
print("sección 7 insertada")
