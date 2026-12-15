# Construye el artículo en formato de dos columnas (referencia: Articulo27.pdf, EURASIP/Springer).
# Uso: python construir_v4.py <dir_desempaquetado_de_v3> <articulo_v4.py> <MML2OMML.XSL>
# Reescribe document.xml (cuerpo nuevo + referencias del v3) y styles.xml.
import re
import runpy
import struct
import sys
from xml.sax.saxutils import escape

from latex2mathml.converter import convert as latex2mml
from lxml import etree

base, contenido, xsl_path = sys.argv[1:4]
doc_p, sty_p, num_p = (f"{base}/word/{n}" for n in ("document.xml", "styles.xml", "numbering.xml"))
viejo = open(doc_p, encoding="utf-8").read()
B = runpy.run_path(contenido)["B"]

# ---------------------------------------------------------------- geometría (dxa) A4, dos columnas
PG_W, PG_H = 11906, 16838
MAR_LR, MAR_T, MAR_B = 1077, 1247, 1134
ANCHO = PG_W - 2 * MAR_LR  # 9752 ≈ 17,2 cm
SEP = 397  # 0,7 cm entre columnas
COL = (ANCHO - SEP) // 2  # 4677 ≈ 8,25 cm
EMU_CM = 360000

# ---------------------------------------------------------------- estilos
SERIF = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
SANS = '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:eastAsia="Arial" w:cs="Arial"/>'
MONO = '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:eastAsia="Consolas" w:cs="Consolas"/>'


def sz(n):
    return f'<w:sz w:val="{n}"/><w:szCs w:val="{n}"/>'


def estilo_p(sid, nombre, ppr, rpr, basado="Normal", extra=""):
    return (f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name w:val="{nombre}"/>'
            f'<w:basedOn w:val="{basado}"/>{extra}<w:qFormat/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')


ESTILOS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    f'<w:docDefaults><w:rPrDefault><w:rPr>{SERIF}{sz(20)}<w:lang w:val="es-PE"/></w:rPr></w:rPrDefault>'
    '<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>'
    '<w:pPr><w:spacing w:after="80"/><w:jc w:val="both"/></w:pPr></w:style>'
    + estilo_p("Title", "Title", '<w:spacing w:before="120" w:after="360" w:line="252" w:lineRule="auto"/><w:jc w:val="left"/>',
               SANS + sz(40))
    + estilo_p("Heading2", "heading 2", '<w:keepNext/><w:spacing w:before="240" w:after="80"/><w:jc w:val="left"/><w:outlineLvl w:val="1"/>',
               SANS + "<w:b/><w:bCs/>" + sz(21), extra='<w:next w:val="Normal"/>')
    + estilo_p("Heading3", "heading 3", '<w:keepNext/><w:spacing w:before="160" w:after="60"/><w:jc w:val="left"/><w:outlineLvl w:val="2"/>',
               SANS + "<w:b/><w:bCs/>" + sz(19), extra='<w:next w:val="Normal"/>')
    + estilo_p("ListParagraph", "List Paragraph", '<w:spacing w:after="40"/><w:ind w:left="284" w:hanging="227"/>', "")
    + estilo_p("Leyenda", "Leyenda", '<w:keepNext/><w:spacing w:before="80" w:after="160"/><w:jc w:val="left"/>', SANS + sz(16))
    + estilo_p("TablaTexto", "Tabla texto", '<w:keepNext/><w:spacing w:before="20" w:after="20"/><w:jc w:val="left"/>', SANS + sz(15))
    + estilo_p("Referencia", "Referencia", '<w:spacing w:after="30"/><w:ind w:left="340" w:hanging="340"/>', sz(15))
    + estilo_p("Ecuacion", "Ecuacion", f'<w:tabs><w:tab w:val="center" w:pos="{COL // 2}"/><w:tab w:val="right" w:pos="{COL}"/></w:tabs>'
               '<w:spacing w:before="80" w:after="100"/><w:jc w:val="left"/>', "")
    + estilo_p("Figura", "Figura", '<w:keepNext/><w:spacing w:before="120" w:after="0"/><w:jc w:val="center"/>', "")
    + estilo_p("Code", "Code", '<w:spacing w:after="0"/><w:jc w:val="left"/>', MONO + sz(15), extra='<w:link w:val="CodeChar"/>')
    + f'<w:style w:type="character" w:styleId="CodeChar"><w:name w:val="Code Char"/><w:link w:val="Code"/><w:rPr>{MONO}<w:noProof/>{sz(17)}</w:rPr></w:style>'
    + '<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/><w:tblPr><w:tblInd w:w="0" w:type="dxa"/>'
      '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="57" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="57" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>'
    + '<w:style w:type="table" w:styleId="TablaSpringer"><w:name w:val="Tabla Springer"/><w:basedOn w:val="TableNormal"/><w:tblPr>'
      '<w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/><w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/></w:tblBorders>'
      '<w:tblCellMar><w:left w:w="57" w:type="dxa"/><w:right w:w="57" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>'
    + "</w:styles>"
)

# ---------------------------------------------------------------- texto con marcado
MARCA = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*\s][^*]*\*)")


def runs(texto: str, rpr_base: str = "") -> str:
    out = []
    for parte in MARCA.split(texto):
        if not parte:
            continue
        if parte.startswith("**"):
            for k, trozo in enumerate(parte[2:-2].split("`")):
                if trozo:
                    est = '<w:rStyle w:val="CodeChar"/>' if k % 2 else ""
                    out.append(f'<w:r><w:rPr>{est}<w:b/><w:bCs/>{rpr_base}</w:rPr><w:t xml:space="preserve">{escape(trozo)}</w:t></w:r>')
            continue
        if parte.startswith("`"):
            rpr, t = '<w:rStyle w:val="CodeChar"/>' + rpr_base, parte[1:-1]
        elif parte.startswith("*"):
            rpr, t = "<w:i/><w:iCs/>" + rpr_base, parte[1:-1]
        else:
            rpr, t = rpr_base, parte
        out.append(f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>')
    return "".join(out)


def par(texto, estilo=None, extra_ppr="", rpr_base=""):
    ps = f'<w:pStyle w:val="{estilo}"/>' if estilo else ""
    return f"<w:p><w:pPr>{ps}{extra_ppr}</w:pPr>{runs(texto, rpr_base)}</w:p>"


# ---------------------------------------------------------------- ecuaciones (LaTeX → MathML → OMML)
xslt = etree.XSLT(etree.parse(xsl_path))
n_eq = 0


def ecuacion(latex: str) -> str:
    global n_eq
    n_eq += 1
    mml = etree.fromstring(latex2mml(latex).encode())
    omml = etree.tostring(xslt(mml), encoding="unicode")
    omml = re.sub(r"<\?xml[^>]*\?>", "", omml)
    omml = re.sub(r' xmlns:(m|w)="[^"]+"', "", omml)  # los declara el elemento raíz
    return (f'<w:p><w:pPr><w:pStyle w:val="Ecuacion"/></w:pPr><w:r><w:tab/></w:r>{omml}'
            f'<w:r><w:tab/><w:t xml:space="preserve">({n_eq})</w:t></w:r></w:p>')


# ---------------------------------------------------------------- listas
nuevos_num, sig_num = [], 299


def items(lista, num_id):
    return "".join(
        f'<w:p><w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num_id}"/></w:numPr>'
        f'<w:ind w:left="284" w:hanging="227"/><w:jc w:val="both"/></w:pPr>{runs(t)}</w:p>' for t in lista)


# ---------------------------------------------------------------- tablas
def tabla(cap, pesos, cab, filas, ancho):
    tot = sum(pesos)
    w = [int(ancho * x / tot) for x in pesos]
    w[-1] = ancho - sum(w[:-1])
    def celda(ww, t, cabecera):
        borde = '<w:tcBorders><w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/></w:tcBorders>' if cabecera else ""
        texto = f"**{t}**" if cabecera else t
        return f'<w:tc><w:tcPr><w:tcW w:w="{ww}" w:type="dxa"/>{borde}</w:tcPr>{par(texto, "TablaTexto", rpr_base=sz(14))}</w:tc>'
    xml = (f'<w:tbl><w:tblPr><w:tblStyle w:val="TablaSpringer"/><w:tblW w:w="{ancho}" w:type="dxa"/><w:tblLayout w:type="fixed"/>'
           '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:noHBand="1" w:noVBand="1"/></w:tblPr>'
           "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{x}"/>' for x in w) + "</w:tblGrid>"
           '<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' + "".join(celda(a, b, True) for a, b in zip(w, cab, strict=True)) + "</w:tr>")
    for f in filas:
        xml += '<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(celda(a, b, False) for a, b in zip(w, f, strict=True)) + "</w:tr>"
    xml += "</w:tbl>"
    num, resto = cap.split(" ", 2)[:2], cap.split(" ", 2)[2]
    return par(f"**{' '.join(num)}** {resto}", "Leyenda") + xml + par("", extra_ppr='<w:spacing w:after="60"/>')


# ---------------------------------------------------------------- figuras
rels = open(f"{base}/word/_rels/document.xml.rels", encoding="utf-8").read()
n_fig = 0


def dimensiones_png(rid):
    destino = re.search(rf'Id="{rid}"[^>]*Target="([^"]+)"', rels).group(1)
    with open(f"{base}/word/{destino}", "rb") as f:
        cab = f.read(24)
    return struct.unpack(">II", cab[16:24])


def figura(rid, ancho_cm, _alto, cap):
    global n_fig
    n_fig += 1
    pw, ph = dimensiones_png(rid)
    cx = int(ancho_cm * EMU_CM)
    cy = int(cx * ph / pw)
    if rid == "rId3":  # la Figura 1 conserva la proporción con que estaba en el documento
        cy = int(cx * 4727121 / 5486400)
    d = escape(re.sub(r"\*", "", cap), {'"': "&quot;"})
    dib = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
           f'<wp:docPr id="{200 + n_fig}" name="figura{n_fig}" descr="{d}"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
           '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           f'<pic:nvPicPr><pic:cNvPr id="{200 + n_fig}" name="figura{n_fig}" descr="{d}"/><pic:cNvPicPr/></pic:nvPicPr>'
           f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
           f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
           "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>")
    return f'<w:p><w:pPr><w:pStyle w:val="Figura"/></w:pPr>{dib}</w:p>' + par(cap, "Leyenda")


def figura_flotante(rid, ancho_cm, alto, cap):
    """Figura a todo el ancho en una tabla flotante anclada arriba de la página (sin saltos de sección)."""
    interior = figura(rid, ancho_cm, alto, cap)
    return (f'<w:tbl><w:tblPr><w:tblpPr w:leftFromText="0" w:rightFromText="0" w:topFromText="0" w:bottomFromText="240" '
            f'w:vertAnchor="margin" w:horzAnchor="margin" w:tblpXSpec="center" w:tblpYSpec="top"/>'
            f'<w:tblW w:w="{ANCHO}" w:type="dxa"/><w:tblLayout w:type="fixed"/>'
            '<w:tblCellMar><w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar></w:tblPr>'
            f'<w:tblGrid><w:gridCol w:w="{ANCHO}"/></w:tblGrid><w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:tcW w:w="{ANCHO}" w:type="dxa"/></w:tcPr>'
            f"{interior}</w:tc></w:tr></w:tbl>")


# ---------------------------------------------------------------- secciones (una o dos columnas)
def sect(cols, primera=False):
    tipo = "" if primera else '<w:type w:val="continuous"/>'
    col = f'<w:cols w:num="2" w:space="{SEP}"/>' if cols == 2 else '<w:cols w:space="708"/>'
    return (f"<w:sectPr>{tipo}<w:pgSz w:w=\"{PG_W}\" w:h=\"{PG_H}\"/>"
            f'<w:pgMar w:top="{MAR_T}" w:right="{MAR_LR}" w:bottom="{MAR_B}" w:left="{MAR_LR}" w:header="567" w:footer="567" w:gutter="0"/>'
            f"{col}</w:sectPr>")


regiones = []  # lista de (cols, [xml])
actual = None


def region(cols):
    global actual
    if actual is None or actual[0] != cols:
        actual = (cols, [])
        regiones.append(actual)
    return actual[1]


lista_num = None
for b in B:
    t = b[0]
    if t != "ol":
        lista_num = None
    if t == "title":
        region(1).append(par(b[1], "Title"))
    elif t in ("h2", "h3"):
        region(2).append(par(b[1], "Heading2" if t == "h2" else "Heading3"))
    elif t == "p":
        region(2).append(par(b[1]))
    elif t == "ul":
        region(2).append(items(b[1], 14))
    elif t == "ol":
        if lista_num is None:
            sig_num += 1
            lista_num = sig_num
            nuevos_num.append(f'<w:num w:numId="{lista_num}"><w:abstractNumId w:val="1"/><w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>')
        region(2).append(items(b[1], lista_num))
    elif t == "eq":
        region(2).append(ecuacion(b[1]))
    elif t == "tbl":
        _, cap, pesos, cab, filas, completo = b
        region(1 if completo else 2).append(tabla(cap, pesos, cab, filas, ANCHO if completo else COL))
    elif t == "fig":
        _, rid, ancho, alto, cap, completo = b
        region(2).append(figura_flotante(rid, ancho, alto, cap) if completo else figura(rid, ancho, alto, cap))
    else:
        raise ValueError(t)

# ---------------------------------------------------------------- referencias del documento anterior
ini = viejo.rfind("<w:p>", 0, viejo.find('<w:t xml:space="preserve">Referencias</w:t>'))
fin = viejo.rfind("<w:sectPr")
refs = []
for m in re.finditer(r"<w:p>.*?</w:p>", viejo[ini:fin], re.S):
    pxml = m.group()
    cuerpo = re.sub(r"<w:pPr/>|<w:pPr>.*?</w:pPr>", "", pxml[5:-6], count=1, flags=re.S)
    texto = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", pxml))
    if 'w:val="Heading2"' in pxml:
        refs.append(par(texto, "Heading2"))
    elif 'w:val="Heading3"' in pxml:
        refs.append(par(texto, "Heading3"))
    elif texto.strip():
        refs.append(f'<w:p><w:pPr><w:pStyle w:val="Referencia"/></w:pPr>{cuerpo}</w:p>')
region(2).extend(refs)

# ---------------------------------------------------------------- ensamblar el cuerpo
cuerpo = []
for i, (cols, xs) in enumerate(regiones):
    ultimo = i == len(regiones) - 1
    cuerpo.extend(xs)
    if not ultimo:
        cuerpo.append(f'<w:p><w:pPr><w:spacing w:after="0" w:line="120" w:lineRule="exact"/>{sect(cols, i == 0)}</w:pPr></w:p>')
cuerpo.append(sect(regiones[-1][0]))

raiz = viejo[: viejo.find("<w:body>")]
if "xmlns:m=" not in raiz:
    raiz = raiz.replace("<w:document ", '<w:document xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" ', 1)
doc = raiz + "<w:body>" + "".join(cuerpo) + "</w:body></w:document>"
open(doc_p, "w", encoding="utf-8", newline="").write(doc)
open(sty_p, "w", encoding="utf-8", newline="").write(ESTILOS)
nx = open(num_p, encoding="utf-8").read()
open(num_p, "w", encoding="utf-8", newline="").write(nx.replace("</w:numbering>", "".join(nuevos_num) + "</w:numbering>"))
print(f"regiones: {[c for c, _ in regiones]}; ecuaciones: {n_eq}; figuras: {n_fig}; referencias: {len(refs)}")
