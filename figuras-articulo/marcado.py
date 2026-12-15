# Marcado compartido por construir_v5.py y construir_v6.py: el mismo que usa construir_v4.py, más el
# resaltado en amarillo de los marcadores [PENDIENTE: …].
import re
from xml.sax.saxutils import escape

MARCA = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*\s][^*]*\*)")
PEND = re.compile(r"(\[PENDIENTE[^\]]*\])")
RESALTE = '<w:highlight w:val="yellow"/>'


def sz(n):
    return f'<w:sz w:val="{n}"/><w:szCs w:val="{n}"/>'


def runs_v4(texto: str, rpr_base: str = "") -> str:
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


def runs(texto: str, rpr_base: str = "") -> str:
    """Como runs_v4, pero los marcadores [PENDIENTE: …] van resaltados en amarillo para encontrarlos."""
    out = []
    for parte in PEND.split(texto):
        if not parte:
            continue
        if PEND.fullmatch(parte):
            out.append(f'<w:r><w:rPr>{RESALTE}{rpr_base}</w:rPr><w:t xml:space="preserve">{escape(parte)}</w:t></w:r>')
        else:
            out.append(runs_v4(parte, rpr_base))
    return "".join(out)


def par_v4(texto, estilo=None, extra_ppr="", rpr_base=""):
    ps = f'<w:pStyle w:val="{estilo}"/>' if estilo else ""
    return f"<w:p><w:pPr>{ps}{extra_ppr}</w:pPr>{runs_v4(texto, rpr_base)}</w:p>"


def par(texto, estilo=None, extra_ppr="", rpr_base=""):
    ps = f'<w:pStyle w:val="{estilo}"/>' if estilo else ""
    return f"<w:p><w:pPr>{ps}{extra_ppr}</w:pPr>{runs(texto, rpr_base)}</w:p>"


# A4 a dos columnas, igual que el v4
COL = (11906 - 2 * 1077 - 397) // 2


def tabla(cap, pesos, cab, filas, ancho=COL):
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


