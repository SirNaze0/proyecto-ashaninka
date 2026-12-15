# Construye el v10 del artículo a partir del document.xml del v9 desempaquetado.
# Uso: python construir_v10.py <dir_desempaquetado_de_v9>
# Inserta el resumen y las palabras clave bajo el título, a una columna (como en el formato EURASIP/Springer).
# Todas las cifras proceden de las secciones 3 a 5; lo demás queda intacto.
import sys

from marcado import par

base = sys.argv[1]
doc_p = f"{base}/word/document.xml"
doc = open(doc_p, encoding="utf-8").read()

RESUMEN = (
    "**Resumen** Las comunidades asháninka de la Amazonía peruana, de tradición oral y con conectividad limitada, "
    "apenas acceden a noticias en su lengua. Este artículo presenta el Presentador Virtual de Noticias en "
    "Asháninka (PVNA), un servicio web que adquiere noticias en castellano, las traduce al asháninka, normaliza "
    "su ortografía y las sintetiza, y las presenta en el teléfono con voz sintética, texto resaltado y una "
    "presentadora virtual. Su aporte central es una única línea de tiempo, derivada de las duraciones que produce "
    "el propio sintetizador, que sincroniza la voz, el texto y los labios sin generar video, sin datos "
    "audiovisuales en la lengua y sin GPU, y una aplicación web progresiva las reproduce sin conexión. La "
    "evaluación técnica, con metas registradas de antemano, mostró un desfase estimado "
    "entre la boca y el sonido de 26 ms (meta: 80 ms), una carga inicial de 31,9 KB, un tiempo hasta el primer "
    "audio de 73,5 ms con un perfil móvil simulado y la reproducción completa sin conexión. La adaptación "
    "ortográfica redujo el error de caracteres de ida y vuelta de 0,150 a 0,059, y en la partición de prueba la "
    "voz obtuvo 0,052 frente a 0,229 de la línea base. Se describe además el protocolo, con instrumentos "
    "verificados mediante datos simulados, de una evaluación perceptiva con hablantes nativos y de un "
    "experimento de comprensión intra-sujeto con cuatro condiciones. Los resultados muestran "
    "que es técnicamente viable llevar noticias multimodales en una lengua amazónica de bajos recursos a "
    "teléfonos con conectividad limitada con una infraestructura modesta."
)
# Problema (accesibilidad), aporte (avatar), técnica (sincronización, visemas), escenario (noticias, asháninka)
CLAVES = "**Palabras clave** Accesibilidad · Avatar · Sincronización · Visemas · Noticias · Asháninka"

titulo_fin = doc.find("</w:p>", doc.find('<w:pStyle w:val="Title"/>')) + len("</w:p>")
if titulo_fin < len("</w:p>") or "**Resumen**" in doc or ">Resumen<" in doc:
    sys.exit("no se encontró el título o el resumen ya existe")
bloque = (par(RESUMEN, extra_ppr='<w:spacing w:before="120" w:after="120"/>')
          + par(CLAVES, extra_ppr='<w:spacing w:after="240"/><w:jc w:val="left"/>'))
doc = doc[:titulo_fin] + bloque + doc[titulo_fin:]
open(doc_p, "w", encoding="utf-8", newline="").write(doc)
print(f"resumen insertado ({len(RESUMEN.split()) - 1} palabras)")
