// Orden del sondeo de FPS en C4 (revisión del 2026-12-12 en docs/metrics.md): el sondeo de 2 s empieza
// después de compilar los shaders y calentar el visor, y el umbral de 20 FPS sigue degradando igual.
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createAvatar } from "../src/avatar/create-avatar";
import { FPS_MIN, PROBE_MS } from "../src/avatar/degradation";

const h = vi.hoisted(() => {
  const orden: string[] = [];
  const estado = { calentar: async () => {} };
  const visor = {
    load: async () => void orden.push("load"),
    warmUp: async () => {
      orden.push("warmUp:inicio");
      await estado.calentar();
      orden.push("warmUp:fin");
    },
    start: () => void orden.push("start"),
    dispose: () => void orden.push("dispose"),
  };
  return { orden, estado, visor };
});

vi.mock("../src/avatar/viewer", () => ({ AvatarViewer: { create: async () => h.visor } }));

/** requestAnimationFrame con reloj simulado a `fps` cuadros por segundo; marca el inicio del sondeo. */
function rafSimulado(fps: number) {
  let t = 0;
  return (cb: FrameRequestCallback) => {
    if (t === 0) h.orden.push("sondeo");
    t += 1000 / fps;
    queueMicrotask(() => cb(t));
    return 1;
  };
}

const contenedor = () => ({ replaceChildren: vi.fn(), append: vi.fn() }) as unknown as HTMLElement;
const OPCIONES = { vrmUrl: "/models/x.vrm", fallbackImage: "/x.png" };

beforeEach(() => {
  h.orden.length = 0;
  h.estado.calentar = () => new Promise((ok) => setTimeout(ok, 5));
  vi.stubGlobal("document", { createElement: () => ({ getContext: () => ({}) }) });
  vi.stubGlobal("window", {});
});
afterEach(() => vi.unstubAllGlobals());

describe("sondeo de FPS del avatar (C4)", () => {
  it("compila y calienta el visor antes de arrancar el bucle y el sondeo de 2 s", async () => {
    vi.stubGlobal("requestAnimationFrame", rafSimulado(60));
    const r = await createAvatar(contenedor(), OPCIONES);
    expect(h.orden).toEqual(["load", "warmUp:inicio", "warmUp:fin", "start", "sondeo"]);
    expect(r.mode).toBe("avatar");
    expect(r.events.map((e) => e.type)).toEqual(["avatar-ok"]);
    expect(r.events[0].fps).toBeGreaterThan(59);
    expect(PROBE_MS).toBe(2000);
  });

  it("si tras el calentamiento el sondeo da menos de 20 FPS, sigue degradando por fps-bajos", async () => {
    vi.stubGlobal("requestAnimationFrame", rafSimulado(10));
    const r = await createAvatar(contenedor(), OPCIONES);
    expect(h.orden).toEqual(["load", "warmUp:inicio", "warmUp:fin", "start", "sondeo", "dispose"]);
    expect(r.mode).toBe("fijo");
    expect(r.events.map((e) => [e.type, e.reason])).toEqual([["degradacion", "fps-bajos"]]);
    expect(r.events[0].fps).toBeLessThan(FPS_MIN);
    expect(FPS_MIN).toBe(20);
  });

  it("un fallo al compilar o calentar no se oculta: degrada con error-carga y no sondea", async () => {
    vi.stubGlobal("requestAnimationFrame", rafSimulado(60));
    h.estado.calentar = () => Promise.reject(new Error("shader sin compilar"));
    const r = await createAvatar(contenedor(), OPCIONES);
    expect(r.mode).toBe("fijo");
    expect(r.events.map((e) => [e.type, e.reason])).toEqual([["degradacion", "error-carga"]]);
    expect(h.orden).toEqual(["load", "warmUp:inicio"]);
  });

  it("en modo determinista no hay calentamiento ni sondeo (la captura de la Fase 3 no cambia)", async () => {
    vi.stubGlobal("requestAnimationFrame", rafSimulado(60));
    const r = await createAvatar(contenedor(), { ...OPCIONES, deterministic: true });
    expect(r.mode).toBe("avatar");
    expect(h.orden).toEqual(["load"]);
  });
});
