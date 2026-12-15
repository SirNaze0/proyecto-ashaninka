# Pasa el contenido del v10 al formato de Formato.docx (a una columna, Times New Roman, encabezados «1   Título»,
# leyendas «Tabla N:» y «Figura N:», tablas de tres líneas y referencias IEEE numeradas por orden de aparición).
# De Formato.docx solo se toman el paquete (estilos, numeración, pie de página, página) y el bloque de autores,
# universidad y correos; su contenido no se usa.
# Uso: python construir_formato.py <v10_desempaquetado> <formato_desempaquetado> <salida_desempaquetada>
import os
import re
import shutil
import struct
import sys
from xml.sax.saxutils import escape

from lxml import etree

from referencias_ieee import AUTOR_ANIO, REFS

v10_dir, fmt_dir, out_dir = sys.argv[1:4]
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
w = lambda tag: f"{{{W}}}{tag}"

v10 = etree.parse(f"{v10_dir}/word/document.xml").getroot().find(w("body"))
fmt_root = etree.parse(f"{fmt_dir}/word/document.xml").getroot()
fmt_body = fmt_root.find(w("body"))
fmt_els = list(fmt_body)


def xml(el):
    return re.sub(r' xmlns:\w+="[^"]+"', "", etree.tostring(el, encoding="unicode"))


def texto(el):
    return "".join(t.text or "" for t in el.iter(w("t")))


def estilo(p):
    s = p.find(f"{w('pPr')}/{w('pStyle')}")
    return s.get(w("val")) if s is not None else None


# ---------------------------------------------------------------- citas: IEEE por orden de aparición
numero = {}  # clave → número nuevo
AY = "|".join(re.escape(s) for s, _ in AUTOR_ANIO)
CLAVE_AY = dict(AUTOR_ANIO)
CITA = re.compile(rf"\[(\d+)\]\s*–\s*\[(\d+)\]|\[(\d+)\]|\(({AY})\)|;\s*({AY})\)")
TOK = re.compile("([^]+)")  # marcadores de uso privado: lxml no admite caracteres de control
GRUPO = re.compile("[^]+(?:(?:,\\s*|\\s+)[^]+)*")


def tok(clave):
    if clave not in REFS:
        sys.exit(f"cita sin referencia: {clave}")
    numero.setdefault(clave, len(numero) + 1)
    return f"{clave}"


def marcar(t):
    def f(m):
        if m.group(1):
            return ", ".join(tok(n) for n in range(int(m.group(1)), int(m.group(2)) + 1))
        if m.group(3):
            return tok(int(m.group(3)))
        if m.group(4):
            return tok(CLAVE_AY[m.group(4)])
        return ")" + tok(CLAVE_AY[m.group(5)])
    return CITA.sub(f, t)


def numerar(t):
    return GRUPO.sub(lambda m: "[" + ", ".join(str(n) for n in sorted({numero[k if not k.isdigit() else int(k)]
                                                                       for k in TOK.findall(m.group())})) + "]", t)


# ---------------------------------------------------------------- runs
def run(t, b=False, i=False, code=False, hl=False, sz=None):
    rpr = ""
    if code:
        rpr += '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>'
    if b:
        rpr += "<w:b/><w:bCs/>"
    if i:
        rpr += "<w:i/><w:iCs/>"
    if hl:
        rpr += '<w:highlight w:val="yellow"/>'
    if sz:
        rpr += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
    return f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def runs_de(p, sz=None, sin_negrita=False):
    """Runs del v10 con su negrita, cursiva, código y resaltado; las citas ya renumeradas; «Fig.» → «Figura»."""
    out = []
    for hijo in p:
        if hijo.tag == w("r"):
            t = texto(hijo)
            if hijo.find(w("tab")) is not None:  # tabulador de las ecuaciones, antes del texto si lo hay
                out.append("<w:r><w:tab/></w:r>")
            if not t:
                continue
            rpr = hijo.find(w("rPr"))
            tiene = lambda tag: rpr is not None and rpr.find(w(tag)) is not None
            code = rpr is not None and rpr.find(w("rStyle")) is not None
            t = re.sub(r"\bFig\. (\d)", r"Figura \1", numerar(t))
            out.append(run(t, b=tiene("b") and not sin_negrita, i=tiene("i"), code=code, hl=tiene("highlight"), sz=sz))
        elif hijo.tag == f"{{{M}}}oMath":
            out.append(etree.tostring(hijo, encoding="unicode"))
    return "".join(out)


# ---------------------------------------------------------------- bloques del formato
PRIMERO = '<w:pPr><w:spacing w:after="0" w:line="264"/><w:jc w:val="both"/></w:pPr>'
SIGUIENTE = '<w:pPr><w:spacing w:after="0" w:line="264"/><w:ind w:firstLine="360"/><w:jc w:val="both"/></w:pPr>'
LISTA = ('<w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="2"/></w:numPr>'
         '<w:spacing w:after="60" w:before="80" w:line="264"/><w:jc w:val="both"/></w:pPr>')
LEY_TABLA = '<w:pPr><w:keepNext/><w:spacing w:after="120" w:before="200" w:line="252"/><w:jc w:val="both"/></w:pPr>'
LEY_FIG = '<w:pPr><w:spacing w:after="280" w:before="160" w:line="252"/><w:jc w:val="both"/></w:pPr>'
IMAGEN = '<w:pPr><w:keepNext/><w:spacing w:after="0" w:before="200"/><w:jc w:val="center"/></w:pPr>'
ECUACION = ('<w:pPr><w:tabs><w:tab w:val="center" w:pos="4190"/><w:tab w:val="right" w:pos="8380"/></w:tabs>'
            '<w:spacing w:after="160" w:before="160"/></w:pPr>')
TRAS_TABLA = '<w:p><w:pPr><w:spacing w:after="200"/></w:pPr></w:p>'
REFERENCIA = ('<w:pPr><w:tabs><w:tab w:val="left" w:pos="500"/></w:tabs><w:spacing w:after="80" w:line="240"/>'
              '<w:ind w:left="500" w:hanging="500"/><w:jc w:val="left"/></w:pPr>')
ANCHO = 8380  # ancho del texto en dxa
EMU_MAX = int(14.5 * 360000)


def parrafo_formato(i, texto_nuevo=None, runs_nuevos=None):
    """Copia el párrafo i del formato, con su pPr, cambiando solo el texto."""
    el = fmt_els[i]
    ppr = el.find(w("pPr"))
    r0 = el.find(w("r"))
    rpr = xml(r0.find(w("rPr"))) if r0 is not None and r0.find(w("rPr")) is not None else ""
    cuerpo = runs_nuevos if runs_nuevos is not None else f'<w:r>{rpr}<w:t xml:space="preserve">{escape(texto_nuevo)}</w:t></w:r>'
    return f"<w:p>{xml(ppr)}{cuerpo}</w:p>"


def encabezado(t, nivel):
    t = re.sub(r"^(\d+(?:\.\d+)*) ", r"\1   ", t)
    return f'<w:p><w:pPr><w:pStyle w:val="Heading{nivel}"/></w:pPr><w:r><w:t xml:space="preserve">{escape(t)}</w:t></w:r></w:p>'


def leyenda(p):
    """«**Tabla 1** texto» → «Tabla 1: texto»; «**Fig. 1** texto» → «Figura 1: texto»."""
    rs = [r for r in p.findall(w("r")) if texto(r)]
    cab = texto(rs[0]).strip().replace("Fig.", "Figura")
    resto = etree.Element(w("p"))
    for r in rs[1:]:
        resto.append(r)
    cuerpo = runs_de(resto, sz=20)
    cuerpo = re.sub(r'(<w:t xml:space="preserve">)\s+', r"\1", cuerpo, count=1)
    es_tabla = cab.startswith("Tabla")
    return f"<w:p>{LEY_TABLA if es_tabla else LEY_FIG}{run(cab + ': ', b=True, sz=20)}{cuerpo}</w:p>"


RID = {"rId3": "rIdF1", "rIdS4img1": "rIdF2", "rIdS4img2": "rIdF3"}


def imagen(p):
    d = etree.tostring(p.find(f".//{w('drawing')}"), encoding="unicode")
    for viejo, nuevo in RID.items():
        d = d.replace(f'r:embed="{viejo}"', f'r:embed="{nuevo}"')
    cx = int(re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"', d).group(1))
    cy = int(re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"', d).group(2))
    # ancho máximo por figura, elegido para que cada una quepa sin dejar media página en blanco antes de ella
    tope = next((int(cm * 360000) for rid, cm in (("rIdF1", 10), ("rIdF2", 12), ("rIdF3", 9.5))
                 if f'r:embed="{rid}"' in d), EMU_MAX)
    if cx > tope:
        nx, ny = tope, int(cy * tope / cx)
        d = d.replace(f'cx="{cx}" cy="{cy}"', f'cx="{nx}" cy="{ny}"')
    return f"<w:p>{IMAGEN}<w:r>{d}</w:r></w:p>"


def anchos_columnas(tbl, grid, sz):
    """Reparte el ancho en proporción al v10, pero sin que ninguna columna quede más estrecha que su palabra más
    larga (estimada a sz medios puntos de Times New Roman, más los márgenes de celda)."""
    cols = list(zip(*[[texto(tc) for tc in tr.findall(w("tc"))] for tr in tbl.findall(w("tr"))], strict=True))
    minimo = [max(len(p) for c in col for p in (c.split() or [""])) * sz * 5 + 200 for col in cols]
    anchos = [ANCHO * g / sum(grid) for g in grid]
    for _ in range(10):
        bajos = [k for k, (a, m) in enumerate(zip(anchos, minimo, strict=True)) if a < m]
        if not bajos:
            break
        falta = sum(minimo[k] - anchos[k] for k in bajos)
        for k in bajos:
            anchos[k] = minimo[k]
        holgura = [k for k in range(len(anchos)) if k not in bajos and anchos[k] > minimo[k]]
        total = sum(anchos[k] - minimo[k] for k in holgura)
        for k in holgura:
            anchos[k] -= falta * (anchos[k] - minimo[k]) / total
    anchos = [round(a) for a in anchos]
    anchos[-1] = ANCHO - sum(anchos[:-1])
    return anchos


def tabla(tbl):
    filas = tbl.findall(w("tr"))
    grid = [int(g.get(w("w"))) for g in tbl.find(w("tblGrid"))]
    sz = 16 if len(grid) >= 8 else 20  # las tablas muy anchas, a 8 pt
    anchos = anchos_columnas(tbl, grid, sz)
    out = (f'<w:tbl><w:tblPr><w:tblW w:type="dxa" w:w="{ANCHO}"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/>'
           "</w:tblPr><w:tblGrid>" + "".join(f'<w:gridCol w:w="{a}"/>' for a in anchos) + "</w:tblGrid>")
    nada = '<w:{0} w:val="none" w:color="FFFFFF" w:sz="0"/>'
    for k, fila in enumerate(filas):
        cab, ultima = k == 0, k == len(filas) - 1
        top = '<w:top w:val="single" w:color="000000" w:sz="12"/>' if cab else nada.format("top")
        bottom = ('<w:bottom w:val="single" w:color="000000" w:sz="6"/>' if cab else
                  '<w:bottom w:val="single" w:color="000000" w:sz="12"/>' if ultima else nada.format("bottom"))
        out += "<w:tr>" + ("<w:trPr><w:tblHeader/></w:trPr>" if cab else "<w:trPr><w:cantSplit/></w:trPr>")
        for a, tc in zip(anchos, fila.findall(w("tc")), strict=True):
            parrafos = "".join(f'<w:p><w:pPr><w:spacing w:after="0"/><w:jc w:val="left"/></w:pPr>'
                               f"{runs_de(pp, sz=sz) if not cab else run(texto(pp), b=True, sz=sz)}</w:p>"
                               for pp in tc.findall(w("p")))
            out += (f'<w:tc><w:tcPr><w:tcW w:type="dxa" w:w="{a}"/><w:tcBorders>{top}{nada.format("left")}{bottom}'
                    f'{nada.format("right")}</w:tcBorders><w:tcMar><w:top w:type="dxa" w:w="50"/><w:left w:type="dxa" '
                    'w:w="80"/><w:bottom w:type="dxa" w:w="50"/><w:right w:type="dxa" w:w="80"/></w:tcMar>'
                    f'<w:vAlign w:val="center"/></w:tcPr>{parrafos}</w:tc>')
        out += "</w:tr>"
    return out + "</w:tbl>" + TRAS_TABLA


# ---------------------------------------------------------------- resumen en castellano e inglés
RESUMEN_ES = None
ABSTRACT_EN = (
    "Asháninka communities in the Peruvian Amazon, with an oral tradition and limited connectivity, have little "
    "access to news in their language. This article presents the Asháninka Virtual News Presenter (PVNA), a web "
    "service that acquires news in Spanish, translates it into Asháninka, normalizes its orthography and synthesizes "
    "it, and presents it on the phone with synthetic speech, highlighted text and a virtual presenter. Its central "
    "contribution is a single timeline, derived from the durations produced by the synthesizer itself, that "
    "synchronizes speech, text and lips without generating video, without audiovisual data in the language and "
    "without a GPU, and a progressive web application plays the news offline. The technical evaluation, with "
    "targets registered in advance, showed an estimated mouth-to-sound offset of 26 ms (target: 80 ms), an initial "
    "load of 31.9 KB, a time to first audio of 73.5 ms with a simulated mobile profile, and complete offline "
    "playback. Orthographic adaptation reduced the round-trip character error rate from 0.150 to 0.059, and on the "
    "test split the voice obtained 0.052 versus 0.229 for the baseline. The article also describes the protocol, "
    "with instruments verified on simulated data, of a perceptual evaluation with native speakers and a "
    "within-subject comprehension experiment with four conditions. The results show that it is technically "
    "feasible to bring multimodal news in a low-resource Amazonian language to phones with limited connectivity "
    "using modest infrastructure.")
CLAVES_ES = "accesibilidad; avatar; sincronización; visemas; noticias; asháninka."
CLAVES_EN = "accessibility; avatar; synchronization; visemes; news; Asháninka."
# Sección 1. Las citas usan la numeración del v10 y la forma autor-año de AUTOR_ANIO: se renumeran con el resto.
# Solo se afirma lo que el artículo ya sostiene en las secciones 2 a 5 o lo que dicen los PDF citados.
INTRODUCCION = [
    ("h", "1 Introducción"),
    ("p", "Las tecnologías del lenguaje se concentran en las lenguas con abundantes recursos digitales. Los sistemas "
          "de traducción automática de mayor cobertura alcanzan unas 200 lenguas en texto [50] y cerca de 100 en la "
          "traducción conjunta de voz y texto [49], y los modelos de síntesis de voz multilingües llegan a más de mil "
          "lenguas (Pratap et al., 2024). Para las lenguas indígenas de América, sin embargo, la traducción "
          "automática conserva una calidad limitada [17], y la síntesis de voz con pocos datos se ha estudiado sobre "
          "todo como un problema de modelado, evaluado de forma aislada y no como parte de un servicio [1], [2], "
          "[13], [22], [26]."),
    ("p", "El acceso a la información en estas lenguas es, además, un problema de formato y de conectividad: la "
          "información llega mejor por canales orales y en la lengua propia [5], [7], y la conectividad limitada "
          "condiciona el uso de internet en las comunidades [41], [42]. El asháninka, lengua amazónica hablada en el "
          "Perú, reúne estas condiciones: es una lengua de bajos recursos computacionales, con varias ortografías en "
          "uso y con una comunidad de tradición oral para la que un medio escrito resulta insuficiente."),
    ("p", "Los formatos audiovisuales que podrían responder a esa tradición oral no se han llevado a este contexto: "
          "los presentadores de noticias con inteligencia artificial operan en lenguas mayoritarias y se evalúan por "
          "su aceptación [4], [11], [18], y los avatares parlantes recientes exigen GPU y generan video [31]–[36], un "
          "formato costoso para una conexión intermitente. Además, la evidencia de que combinar voz, texto e imagen "
          "mejora la comprensión procede de otros dominios [6], [8], y la teoría del aprendizaje multimedia advierte "
          "que la redundancia puede sobrecargar al receptor (Mayer, 2020), con efectos variables sobre la carga "
          "cognitiva [40]."),
    ("p", "De este panorama se desprenden las tres brechas que se detallan en la sección 2.6 y que orientan tres "
          "preguntas de investigación. La primera es técnica: si es posible integrar la traducción, la síntesis de "
          "voz, el texto y un avatar con sincronía labial en un servicio web para una lengua amazónica de bajos "
          "recursos, que funcione con conectividad limitada y sin GPU. La segunda se refiere a los hablantes: si la "
          "voz sintética y la presentadora virtual resultan inteligibles y aceptables. La tercera se refiere al "
          "efecto: si la presentación con voz, texto resaltado y avatar mejora la comprensión de las noticias "
          "respecto del texto solo, y qué aporta cada canal."),
    ("p", "Para responderlas, este artículo propone el Presentador Virtual de Noticias en Asháninka (PVNA), un "
          "servicio web que adquiere noticias en castellano, las traduce al asháninka, normaliza su ortografía y las "
          "sintetiza, y las presenta en el teléfono con voz sintética, texto resaltado y una presentadora virtual. "
          "Sus contribuciones son las siguientes:"),
    ("ul", "Una línea de tiempo única, obtenida de las duraciones que produce el propio sintetizador, que sincroniza "
           "la voz, el texto y la boca del avatar sin generar video, sin datos audiovisuales en asháninka y sin GPU "
           "(secciones 3.4, 3.5 y 3.9)."),
    ("ul", "Una cadena de tratamiento del texto para una lengua con varias ortografías, basada en reglas "
           "explícitas con estado de validación y en un adaptador ortográfico que permite usar un modelo de voz "
           "multilingüe sin reentrenarlo (sección 3.3)."),
    ("ul", "Un artefacto de software reproducible, que prepara cada noticia una sola vez, la entrega como archivos "
           "estáticos a una aplicación web progresiva que funciona sin conexión e integra la instrumentación del "
           "experimento (sección 4)."),
    ("ul", "Una evaluación técnica con métricas y metas registradas antes de medir, y el protocolo, con sus "
           "instrumentos verificados, de una evaluación perceptiva con hablantes nativos y de un experimento de "
           "comprensión intra-sujeto con cuatro condiciones (sección 5)."),
    ("p", "La evaluación técnica responde a la primera pregunta; las otras dos dependen del trabajo de campo con la "
          "comunidad, cuyo protocolo queda listo para aplicarse. El resto del artículo se organiza como sigue. La "
          "sección 2 revisa los trabajos relacionados y delimita las brechas. La sección 3 describe el PVNA y sus "
          "componentes, y la sección 4, el artefacto de software. La sección 5 presenta la validación, la sección 6 "
          "discute los resultados, sus implicaciones y limitaciones, y la sección 7 resume las conclusiones y el "
          "trabajo futuro."),
]


AUTORES = "Gianmarco Lavado, Piero Huayta y David Santos Mauricio Sanchez"
CORREO_ASESOR = "dmauricios@unmsm.edu.pe"

# Declaraciones finales, con lo que indicaron los autores; lo que no consta queda en [PENDIENTE]
DECLARACIONES = [
    ("Contribución de los autores.",
     "G. Lavado y P. Huayta contribuyeron por igual a la concepción del sistema, el desarrollo del software, la "
     "validación y la redacción del manuscrito. D. S. Mauricio Sanchez supervisó el trabajo y revisó el "
     "manuscrito. [PENDIENTE: confirmar el rol del asesor y quién es el autor de correspondencia]"),
    ("Financiamiento.", "Esta investigación no recibió financiamiento externo."),
    ("Conflicto de intereses.", "Los autores declaran no tener conflictos de intereses."),
    ("Aprobación ética.",
     "Las evaluaciones reportadas usaron solo corpus públicos y datos simulados, sin participación de personas. "
     "El protocolo de la evaluación perceptiva y del experimento de comprensión (secciones 5.3 y 5.4) aún no se "
     "ha presentado a un comité de ética y se aplicará solo tras su aprobación y con el consentimiento informado "
     "de los participantes."),
    ("Disponibilidad de datos y código.",
     "El corpus AmericasNLP es público, y el modelo de voz facebook/mms-tts-cni se distribuye con licencia CC "
     "BY-NC 4.0. El código del PVNA y los archivos con los resultados de cada medición se encuentran en un "
     "repositorio privado y están disponibles a solicitud razonable a los autores."),
    ("Agradecimientos.",
     "Los autores agradecen a Eva Maria Florisa Bayes Enriquez y Cristhian Anthony Torres Tineo, que "
     "desarrollaron el traductor BiTAM empleado en este trabajo."),
]


def runs_con_pendientes(t, **kw):
    return "".join(run(x, hl=x.startswith("[PENDIENTE"), **kw)
                   for x in re.split(r"(\[PENDIENTE[^\]]*\])", t) if x)


def claves(i, etiqueta, valor):
    rpr = '<w:rPr><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr>'
    return parrafo_formato(i, runs_nuevos=f'<w:r><w:rPr><w:b/><w:bCs/><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr>'
                                           f'<w:t xml:space="preserve">{etiqueta} </w:t></w:r>'
                                           f'<w:r>{rpr}<w:t xml:space="preserve">{escape(valor)}</w:t></w:r>')


# ---------------------------------------------------------------- recorrido del v10
salida, tras_encabezado, en_refs = [], True, False


def bloque(el):
    """Convierte un elemento del cuerpo del v10 y lo añade a la salida."""
    global tras_encabezado, en_refs
    if el.tag == w("tbl"):
        if el.find(f"{w('tblPr')}/{w('tblpPr')}") is not None:  # figura flotante: se desenvuelve
            for pp in el.iter(w("p")):
                bloque(pp)
            return
        salida.append(tabla(el))
        tras_encabezado = True
        return
    if el.tag != w("p"):
        return
    ppr = el.find(w("pPr"))
    if ppr is not None and ppr.find(w("sectPr")) is not None:
        return
    st, t = estilo(el), texto(el)
    if st == "Title":
        salida.append(parrafo_formato(0, t))
        return
    if t.startswith("Resumen "):
        resumen = numerar(marcar(t[len("Resumen "):]))
        correos = runs_con_pendientes(f"{texto(fmt_els[3])}, {CORREO_ASESOR}", sz=20)
        salida.extend([parrafo_formato(1, AUTORES), parrafo_formato(2, texto(fmt_els[2])),
                       parrafo_formato(3, runs_nuevos=correos), parrafo_formato(4, "Resumen"),
                       parrafo_formato(5, resumen), claves(6, "Palabras clave:", CLAVES_ES),
                       parrafo_formato(7, "Abstract"), parrafo_formato(8, ABSTRACT_EN),
                       claves(9, "Keywords:", CLAVES_EN)])
        return
    if t.startswith("Palabras clave "):
        return
    if st in ("Heading2", "Heading3"):
        if t == "Referencias":
            en_refs = True
            salida.append(encabezado("Declaraciones", 1))
            for k, (etiqueta, cuerpo) in enumerate(DECLARACIONES):
                salida.append(f"<w:p>{PRIMERO if k == 0 else SIGUIENTE}{run(etiqueta + ' ', b=True)}"
                              f"{runs_con_pendientes(cuerpo)}</w:p>")
            salida.append(encabezado("Referencias", 1))
            for clave in sorted(numero, key=numero.get):
                cuerpo = "".join(run(x, i=k % 2 == 1, sz=20) for k, x in enumerate(REFS[clave].split("*")) if x)
                salida.append(f"<w:p>{REFERENCIA}{run(f'[{numero[clave]}]' + chr(9), sz=20)}{cuerpo}</w:p>")
            return
        if en_refs:
            return
        salida.append(encabezado(t, 1 if st == "Heading2" else 2))
        tras_encabezado = True
        return
    if en_refs:
        return
    if st == "Leyenda":
        salida.append(leyenda(el))
        return
    if st == "Figura":
        salida.append(imagen(el))
        return
    if st == "Ecuacion":
        salida.append(f"<w:p>{ECUACION}{runs_de(el)}</w:p>")
        return
    if st == "ListParagraph":
        salida.append(f"<w:p>{LISTA}{runs_de(el)}</w:p>")
        return
    if not t.strip():
        return
    salida.append(f"<w:p>{PRIMERO if tras_encabezado else SIGUIENTE}{runs_de(el)}</w:p>")
    tras_encabezado = False


# recortes de redundancia (recortes.py); después, la sección 1 entra en el árbol del v10 antes de la 2, para que
# sus citas se numeren primero
import recortes  # noqa: E402
from marcado import par  # noqa: E402

print(f"recortes aplicados: {recortes.aplicar(v10)}")

estilo_intro = {"h": "Heading2", "p": None, "ul": "ListParagraph"}
frag = "".join(par(t, estilo_intro[tipo]) for tipo, t in INTRODUCCION)
nuevos = etree.fromstring(f'<w:body xmlns:w="{W}">{frag}</w:body>')
seccion2 = next(p for p in v10 if p.tag == w("p") and estilo(p) == "Heading2")
for el in list(nuevos):
    seccion2.addprevious(el)

# primera pasada: numerar las citas en orden de aparición (texto, tablas y leyendas, sin las referencias)
for p in v10.iter(w("p")):
    if texto(p) == "Referencias":
        break
    for t in p.iter(w("t")):
        t.text = marcar(t.text or "")
for el in v10:
    bloque(el)

restos = [x for x in salida if "" in x or re.search(r"et al\., (19|20)\d\d|\((19|20)\d\d\)", x)]
if restos:
    sys.exit(f"quedaron citas sin convertir: {restos[0][:300]}")

# ---------------------------------------------------------------- paquete: el del formato con el cuerpo nuevo
shutil.rmtree(out_dir, ignore_errors=True)
shutil.copytree(fmt_dir, out_dir)
shutil.rmtree(f"{out_dir}/word/media")
os.makedirs(f"{out_dir}/word/media")
rels_v10 = open(f"{v10_dir}/word/_rels/document.xml.rels", encoding="utf-8").read()
nuevas = ""
for viejo, nuevo in RID.items():
    destino = re.search(rf'Id="{viejo}"[^>]*Target="([^"]+)"', rels_v10).group(1)
    shutil.copy(f"{v10_dir}/word/{destino}", f"{out_dir}/word/{destino}")
    nuevas += (f'<Relationship Id="{nuevo}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
               f'relationships/image" Target="{destino}"/>')
rels_p = f"{out_dir}/word/_rels/document.xml.rels"
rels = open(rels_p, encoding="utf-8").read()
rels = re.sub(r'<Relationship [^>]*relationships/image"[^>]*/>', "", rels)
rels = re.sub(r'<Relationship [^>]*relationships/comments"[^>]*/>', "", rels)
open(rels_p, "w", encoding="utf-8").write(rels.replace("</Relationships>", nuevas + "</Relationships>"))
os.remove(f"{out_dir}/word/comments.xml")
ct_p = f"{out_dir}/[Content_Types].xml"
ct = open(ct_p, encoding="utf-8").read()
open(ct_p, "w", encoding="utf-8").write(re.sub(r'<Override [^>]*PartName="/word/comments.xml"[^>]*/>', "", ct))

doc_fmt = open(f"{fmt_dir}/word/document.xml", encoding="utf-8").read()
ini = doc_fmt.find("<w:body>") + len("<w:body>")
sect = doc_fmt[doc_fmt.rfind("<w:sectPr"):doc_fmt.rfind("</w:body>")]
doc = doc_fmt[:ini] + "".join(salida) + sect + "</w:body></w:document>"
open(f"{out_dir}/word/document.xml", "w", encoding="utf-8").write(doc)

citadas = set(numero)
sin_citar = [k for k in REFS if k not in citadas]
print(f"párrafos y tablas: {len(salida)}; referencias citadas: {len(numero)}; sin citar (se omiten): {sin_citar}")
