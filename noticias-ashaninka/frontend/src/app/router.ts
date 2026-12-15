// Enrutador por hash (sin dependencias): #/ y #/noticias (lista) · #/noticia/{id}?c=C3 · #/ajustes ·
// #/experimento[/...]. La pantalla de traducción (#/) y la sala de redacción (#/redaccion) se quitaron de
// la PWA (2026-11-15); los enlaces antiguos a #/redaccion y cualquier ruta desconocida llevan a la lista.
import { CONDITIONS, type Condition } from "./types";

export type Route =
  | { name: "list" }
  | { name: "news"; id: number; condition: Condition }
  | { name: "settings" }
  | { name: "experiment"; step: ExperimentStep; k: number };

export type ExperimentStep = "inicio" | "bloque" | "cuestionario" | "final" | "fin";
const STEPS: ExperimentStep[] = ["bloque", "cuestionario", "final", "fin"];

export const DEFAULT_CONDITION: Condition = "C3";
/** Lista de noticias (también es la entrada principal, `#/`). */
export const NEWS_HREF = "#/noticias";

export function parseHash(hash: string): Route {
  const raw = hash.replace(/^#/, "");
  const [path, query = ""] = raw.split("?");
  const parts = path.split("/").filter(Boolean);
  if (parts[0] === "ajustes") return { name: "settings" };
  if (parts[0] === "experimento") {
    const step = STEPS.find((s) => s === parts[1]) ?? "inicio";
    const k = /^[0-3]$/.test(parts[2] ?? "") ? Number(parts[2]) : 0;
    return { name: "experiment", step, k };
  }
  if (parts[0] === "noticia" && /^\d+$/.test(parts[1] ?? "")) {
    const c = new URLSearchParams(query).get("c")?.toUpperCase();
    const condition = CONDITIONS.find((x) => x === c) ?? DEFAULT_CONDITION;
    return { name: "news", id: Number(parts[1]), condition };
  }
  return { name: "list" }; // #/, #/noticias, #/redaccion (antigua), id mal formado o ruta desconocida
}

export function newsHref(id: number, condition: Condition): string {
  return `#/noticia/${id}?c=${condition}`;
}
