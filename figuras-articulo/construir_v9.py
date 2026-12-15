# Construye el v9 del artículo a partir del document.xml del v8 desempaquetado.
# Uso: python construir_v9.py <dir_desempaquetado_de_v8>
# Elimina la subsección 6.7 (Trabajo futuro), que el segundo párrafo de la sección 7 ya cubre, y ajusta la
# introducción de la sección 6 para que remita a la 7. Lo demás queda intacto.
import sys

from marcado import par

base = sys.argv[1]
doc_p = f"{base}/word/document.xml"
doc = open(doc_p, encoding="utf-8").read()

CAMBIOS = [
    (par("Esta sección interpreta los resultados de la sección 5 frente a las tres preguntas del trabajo: si los "
         "componentes pueden integrarse en un servicio que funcione con conectividad limitada, si la voz y la "
         "presentadora resultan inteligibles y aceptables para los hablantes, y si la presentación multimodal "
         "mejora la comprensión. Después los contrasta con los trabajos relacionados y deriva sus implicaciones, "
         "limitaciones y líneas futuras. Las subsecciones 6.3 y 6.4 dependen del trabajo de campo y se presentan "
         "en dos versiones según el resultado; cuando se disponga de los datos se conservará solo la que "
         "corresponda."),
     par("Esta sección interpreta los resultados de la sección 5 frente a las tres preguntas del trabajo: si los "
         "componentes pueden integrarse en un servicio que funcione con conectividad limitada, si la voz y la "
         "presentadora resultan inteligibles y aceptables para los hablantes, y si la presentación multimodal "
         "mejora la comprensión. Después los contrasta con los trabajos relacionados y deriva sus implicaciones y "
         "limitaciones; el trabajo futuro se recoge en la sección 7. Las subsecciones 6.3 y 6.4 dependen del "
         "trabajo de campo y se presentan en dos versiones según el resultado; cuando se disponga de los datos se "
         "conservará solo la que corresponda.")),
    (par("6.7 Trabajo futuro", "Heading3"), ""),
    (par("El paso inmediato es el trabajo de campo: la evaluación perceptiva y el experimento de comprensión, cuyos "
         "resultados completarán la subsección 5.5 y decidirán qué versión de 6.3 y 6.4 se conserva. En paralelo "
         "conviene medir el sistema en teléfonos Android de gama media y en un despliegue en la nube, y validar con "
         "lingüistas los recursos marcados como supuestos. A más largo plazo, un corpus grabado con consentimiento "
         "permitiría ajustar una voz propia; el avatar podría diseñarse con la comunidad; un estudio longitudinal "
         "mediría el uso sostenido y el acceso a la información; y, como los recursos lingüísticos son "
         "declarativos, la arquitectura podría extenderse a otras lenguas amazónicas que cuenten con un modelo de "
         "voz."), ""),
]

for viejo, nuevo in CAMBIOS:
    n = doc.count(viejo)
    if n != 1:
        sys.exit(f"el párrafo aparece {n} veces (se esperaba 1)")
    doc = doc.replace(viejo, nuevo)
open(doc_p, "w", encoding="utf-8", newline="").write(doc)
print(f"cambios aplicados: {len(CAMBIOS)}")
