import { describe, expect, it } from "vitest";
import cni from "../src/app/i18n/cni.json";
import es from "../src/app/i18n/es.json";

// La interfaz en asháninka está PENDIENTE de un hablante: `cni.json` debe tener exactamente las mismas
// claves que `es.json` y todas en null (se muestra el castellano). Nunca se inventa texto en asháninka.
// Cuando un hablante entregue una traducción, su clave se añade aquí con la fuente (persona y fecha)
// en el mismo cambio que el texto; mientras tanto la lista está vacía a propósito.
const TRADUCCIONES_VALIDADAS: Record<string, string> = {};

type Tabla = { [clave: string]: unknown };

/** Aplana recursivamente: {"a": {"b": 1}} -> {"a.b": 1}. Las claves que empiezan por "_" son metadatos. */
function aplanar(tabla: Tabla, prefijo = ""): Map<string, unknown> {
  const out = new Map<string, unknown>();
  for (const [k, v] of Object.entries(tabla)) {
    if (k.startsWith("_")) continue;
    const clave = prefijo ? `${prefijo}.${k}` : k;
    if (v !== null && typeof v === "object" && !Array.isArray(v)) {
      for (const [k2, v2] of aplanar(v as Tabla, clave)) out.set(k2, v2);
    } else {
      out.set(clave, v);
    }
  }
  return out;
}

const ES = aplanar(es as Tabla);
const CNI = aplanar(cni as Tabla);

describe("paridad de claves i18n (es ↔ cni)", () => {
  it("cni.json tiene exactamente las mismas claves que es.json", () => {
    const faltan = [...ES.keys()].filter((k) => !CNI.has(k)).sort();
    const sobran = [...CNI.keys()].filter((k) => !ES.has(k)).sort();
    expect({ faltan, sobran }).toEqual({ faltan: [], sobran: [] });
  });

  it("cni.json no trae traducciones sin validar: todo valor es null salvo las validadas", () => {
    const conTexto = [...CNI.entries()]
      .filter(([k, v]) => v !== null && !(k in TRADUCCIONES_VALIDADAS))
      .map(([k]) => k);
    expect(conTexto).toEqual([]);
  });

  it("cni.json declara su estado pendiente y es.json no deja textos vacíos", () => {
    expect(String((cni as Tabla)._estado)).toMatch(/^PENDIENTE-TRADUCCION/);
    const vacios = [...ES.entries()].filter(([, v]) => typeof v !== "string" || v.trim() === "").map(([k]) => k);
    expect(vacios).toEqual([]);
  });
});
