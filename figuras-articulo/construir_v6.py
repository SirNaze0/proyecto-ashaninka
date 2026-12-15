# Construye el v6 del artículo a partir del document.xml del v5 desempaquetado.
# Uso: python construir_v6.py <dir_desempaquetado_de_v5>
# Inserta la sección 6 (Discusión) antes de las referencias y corrige la fila «Propuesta» de la Tabla 1, que
# daba por hecha la evaluación de la comprensión. Lo demás queda intacto.
import re
import sys

from marcado import par, tabla

base = sys.argv[1]
doc_p = f"{base}/word/document.xml"
doc = open(doc_p, encoding="utf-8").read()

# ---------------------------------------------------------------- 1. Tabla 1: la comprensión aún es un protocolo
filas = [m for m in re.finditer(r"<w:tr>.*?</w:tr>", doc, re.S) if ">Propuesta<" in m.group()]
if len(filas) != 1 or filas[0].group().count(">Comprensión<") != 1:
    sys.exit("no se encontró una única fila «Propuesta» con «Comprensión» en la Tabla 1")
fila = filas[0].group()
doc = doc.replace(fila, fila.replace(">Comprensión<", ">Comprensión (protocolo)<"))

# ---------------------------------------------------------------- 2. sección 6
S = []
h2 = lambda t: S.append(par(t, "Heading2"))
h3 = lambda t: S.append(par(t, "Heading3"))
p = lambda t: S.append(par(t))
tbl = lambda *a: S.append(tabla(*a))

h2("6 Discusión")
p("Esta sección interpreta los resultados de la sección 5, los sitúa frente a los trabajos relacionados, "
  "examina las amenazas a su validez y las limitaciones del trabajo, y deriva sus implicaciones éticas y las "
  "líneas de trabajo futuro. Como la evaluación con personas está pendiente, la discusión se limita a lo que "
  "sostienen las mediciones técnicas.")

h3("6.1 Interpretación de los resultados")
p("**Una línea de tiempo basta para sincronizar sin video.** Voz, labios y texto pueden sincronizarse sin "
  "estimar la boca a partir del audio: como los tres derivan de las mismas duraciones, el error que queda "
  "proviene del reloj del navegador y del renderizado, no de la alineación. El desfase total estimado (26 ms en "
  "régimen y 55 ms al arrancar) es menor que la meta de 80 ms, y su componente sistemático tiene el signo menos "
  "perceptible: la boca se adelanta al sonido, una situación que el umbral de detectabilidad de la "
  "radiodifusión tolera más que la contraria (ITU-R, 1998). El resaltado del texto, con 15,9 ms en el p95, queda "
  "dentro del mismo margen. Esto confirma la propiedad P1 en escritorio y respalda la decisión de llevar la "
  "sincronía al cliente.")
p("Que la sincronía se cumpla en el agregado y no clip a clip admite dos lecturas. Los estimadores basados en "
  "la envolvente del audio y la apertura de la boca no fueron fiables en clips de 2 a 11 s, ni siquiera con "
  "desplazamientos conocidos; y SyncNet, entrenado con rostros humanos, no distinguió el avatar sincronizado de "
  "un control desplazado, lo que sugiere que su representación no se transfiere a un avatar estilizado. "
  "Ninguna de las dos lecturas indica un desfase en la línea de tiempo, que es exacta por construcción, pero "
  "ambas impiden afirmar que la articulación del avatar resulte natural: eso depende del mapa de visemas, que "
  "es provisional, y solo puede juzgarlo un hablante.")
p("**La ortografía pesó más que el modelo.** En la voz, el mayor salto de calidad no provino del modelo sino de "
  "adaptar la ortografía: el adaptador bajó el CER de ida y vuelta de 0,150 a 0,059, mientras que el cambio de "
  "tokenizador aportó 0,003. En una lengua con varias ortografías en uso, el cuello de botella de la síntesis "
  "puede estar antes del modelo, en línea con la observación de que las particularidades de cada lengua pesan "
  "más que el volumen de datos [48]. Las reglas explícitas, frente a un modelo opaco [45], permiten además que "
  "un lingüista corrija el sistema sin volver a entrenarlo. El CER de 0,052 frente a 0,229 de eSpeak NG indica "
  "que el modelo de MMS es una base utilizable; como el reconocedor y el sintetizador comparten datos, la cifra "
  "no establece por sí sola la inteligibilidad.")
p("**El modo por lotes es una necesidad, no una optimización.** En CPU, la síntesis en vivo no alcanzó la meta "
  "de 2 s con más de un cliente, mientras que servir archivos empaquetados la cumplió con holgura incluso con el "
  "perfil móvil (73,5 ms). Como las noticias no exigen inmediatez de segundos, el retraso de empaquetar por "
  "lotes, acotado por el intervalo del ciclo de adquisición, es un costo aceptable a cambio de prescindir de GPU "
  "en el servidor y de que el teléfono solo descargue archivos estáticos. Con unos 194 KB por minuto de audio y "
  "una interfaz inicial de 31,9 KB, el diseño es compatible con la conectividad intermitente que describen los "
  "estudios de acceso indígena [5], [41], [42], y la caché permite escuchar sin señal lo descargado antes. Solo "
  "la condición con avatar se acerca al presupuesto de 3 MB, por el modelo VRM; en un teléfono con pocos datos, "
  "C3 ofrece voz y texto sincronizados por menos de una vigésima parte de ese costo.")
p("**La traducción es el eslabón más débil.** Con un chrF++ de 26, la traducción automática al asháninka "
  "conserva una calidad limitada, como ya señalaba AmericasNLI [17]. El sistema no lo oculta: toda traducción se "
  "marca como automática sin revisar, ningún texto en castellano se publica como asháninka y el experimento solo "
  "admite noticias revisadas por un hablante. La revisión humana deja así de ser un paso externo y pasa a formar "
  "parte del flujo, en coherencia con mantener a las comunidades en el control de la tecnología lingüística "
  "[20], [43].")

h3("6.2 Comparación con los trabajos relacionados")
p("Frente a la Tabla 1, el PVNA es, hasta donde alcanza la revisión, el primer sistema que reúne traducción, "
  "voz, texto y avatar para una lengua amazónica en un servicio operativo, lo que atiende la brecha 1. A "
  "diferencia de los avatares guiados por audio [31]–[36], que generan video con modelos entrenados en lenguas "
  "mayoritarias y exigen GPU, el PVNA no necesita datos audiovisuales en asháninka y desplaza el costo a una "
  "única pasada en el servidor; el precio es una expresividad menor, limitada a seis canales de boca y gestos "
  "pseudoaleatorios. A diferencia de los presentadores virtuales evaluados por aceptación o credibilidad [4], "
  "[11], [18], su diseño experimental mide la comprensión y separa el aporte de cada canal, lo que permite "
  "contrastar el efecto de redundancia [40] en lugar de suponerlo. En la brecha 3, el formato sin video y la "
  "caché sin conexión responden a la conectividad limitada con una solución más ligera que la de los sistemas "
  "que llevan el cómputo al dispositivo [37].")
p("La brecha 2 queda abierta. El artefacto y el protocolo están listos, pero la evidencia de que la "
  "combinación de voz, texto y avatar mejore la comprensión de hablantes de asháninka depende del experimento "
  "pendiente; por eso la Tabla 1 registra la evaluación de la propuesta como protocolo y no como resultado. Los "
  "antecedentes de otros dominios, como la mejora de la comprensión con un rostro sintético [6] o con materiales "
  "audiovisuales en quechua [8], motivan la hipótesis, pero no permiten anticipar su resultado en esta "
  "población.")

h3("6.3 Amenazas a la validez")
p("**Validez interna.** La consistencia de la voz se midió con un reconocedor que comparte datos de "
  "entrenamiento con el sintetizador, lo que favorece a MMS frente a eSpeak NG; la sincronía labial se infirió "
  "de estimadores que no fueron fiables clip a clip; y el comportamiento móvil se emuló con una CPU ralentizada y "
  "una red 4G simulada sobre una GPU de escritorio. Fijar las métricas y las metas antes de medir reduce el "
  "sesgo del investigador, pero no corrige estos sesgos de instrumento.")
p("**Validez externa.** Las pruebas del cliente usaron pseudo-noticias del corpus de una a seis oraciones, más "
  "cortas que una noticia real, y el corpus AmericasNLP no representa por igual las variantes del asháninka. "
  "Las mediciones del servidor se hicieron en dos equipos de escritorio y el despliegue solo se verificó en "
  "local, de modo que el comportamiento en la nube y en teléfonos de gama media no está medido.")
p("**Validez de constructo.** El acierto por palabra clave sigue una regla fija sin criterio lingüístico, y los "
  "ítems de comprensión aún no existen: si no miden la comprensión de la noticia, el experimento no podrá "
  "responder a la brecha 2. Por eso deben redactarlos hablantes y probarse en el piloto.")
p("**Validez de la conclusión estadística.** El tamaño de 64 participantes se derivó de un modelo simulado con "
  "un efecto supuesto de *d* = 0,5; si el efecto real es menor o la varianza mayor, el experimento tendrá menos "
  "potencia. El recálculo con la varianza del piloto, previsto en 5.4, mitiga este riesgo.")
p("**Desarrollo asistido por IA.** El código se escribió con un agente de programación. Las pruebas "
  "automáticas, las métricas registradas antes de medir y la revisión de cada entrega por el responsable "
  "reducen el riesgo de errores no detectados, pero no lo eliminan; la publicación del código permite su "
  "auditoría externa.")

h3("6.4 Limitaciones")
p("Además de las amenazas anteriores, el trabajo tiene limitaciones que no dependen del diseño sino de "
  "recursos aún no disponibles: hablantes, lingüistas, la aprobación del comité de ética e infraestructura. La "
  "Tabla 8 las resume con su consecuencia y la acción prevista.")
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

h3("6.5 Implicaciones éticas")
p("El PVNA aplica de forma operativa principios que la literatura discute sobre todo en lo conceptual [20], "
  "[44]: una etiqueta visible advierte que la voz y la presentadora son sintéticas [23]; ninguna regla "
  "lingüística sin validar se presenta como validada; los datos de uso son anónimos y de lista cerrada; y la "
  "exportación del experimento excluye por diseño la información personal. Quedan decisiones que no "
  "corresponde tomar al equipo técnico, conforme a los principios CARE (Carroll et al., 2020): quién controla "
  "los datos y las voces que se generen, cómo se representa a la comunidad en el avatar y si el servicio se "
  "adopta. La licencia no comercial del modelo de voz limita además su uso a servicios sin fines de lucro, como "
  "el que se propone.")

h3("6.6 Trabajo futuro")
p("El paso inmediato es el trabajo de campo: la evaluación perceptiva y el experimento de comprensión, cuyos "
  "resultados completarán la subsección 5.5 y permitirán responder a la brecha 2. En paralelo conviene medir el "
  "sistema en teléfonos Android de gama media y en un despliegue en la nube, y validar con lingüistas los "
  "recursos marcados como supuestos. A más largo plazo, un corpus grabado con consentimiento permitiría ajustar "
  "una voz propia, el avatar podría diseñarse con la comunidad y, como los recursos lingüísticos son "
  "declarativos, la arquitectura podría extenderse a otras lenguas amazónicas que cuenten con un modelo de voz.")

# ---------------------------------------------------------------- 3. insertar antes de «Referencias»
marca = '<w:t xml:space="preserve">Referencias</w:t>'
if doc.count(marca) != 1:
    sys.exit("no se encontró un único encabezado «Referencias»")
ini = doc.rfind("<w:p>", 0, doc.find(marca))
doc = doc[:ini] + "".join(S) + doc[ini:]
open(doc_p, "w", encoding="utf-8", newline="").write(doc)
print(f"Tabla 1 corregida; párrafos y tablas de la sección 6: {len(S)}")
