# Solo referencias de 2021 en adelante. Las anteriores se quitan del texto, salvo dos que se sustituyen por
# fuentes recientes de los mismos autores (en referencias_ieee.py): el manual de aprendizaje multimedia de Mayer y
# Fiorella (2022) y la puesta en práctica de los principios CARE de Carroll et al. (2021). Se aplica a todas las
# variantes, antes de numerar las citas.
import re

from recortes import w

# claves de referencias anteriores a 2021 que ya no se citan; construir_formato.py comprueba que no queden
RETIRADAS = {"vaswani", "houlsby", "popovic", "mohri", "graves", "fisher", "valin", "itu_1998", "williams"}

SUSTITUCIONES = [
    (r" \(Vaswani et al\., 2017\)", ""),
    (r" \(Houlsby et al\., 2019\)", ""),
    (r" \(Popović, 2015\)", ""),
    (r" \(Mohri, 1997\)", ""),
    (r" \(Graves et al\., 2006\)", ""),
    (r" \(Valin et al\., 2012\)", ""),
    (r" \(Williams, 1949\)", ""),
    (r"inspirado en las clases de visemas de Fisher \(1968\)",
     "inspirado en la correspondencia fonema-visema que describen las revisiones [3], [9],"),
    (r", dentro de los umbrales de detectabilidad \(ITU-R, 1998\)", ""),
    (r", cuyo signo \(la boca se adelanta\) es el que el umbral de la radiodifusión tolera más \(ITU-R, 1998\)",
     " (la boca se adelanta 10,8 ms)"),
]


def aplicar(body):
    hechas = 0
    for t in body.iter(w("t")):
        for patron, nuevo in SUSTITUCIONES:
            if t.text and re.search(patron, t.text):
                t.text, n = re.subn(patron, nuevo, t.text)
                hechas += n
    return hechas
