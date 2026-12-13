// Calentamiento del visor antes del sondeo de FPS (revisión del 2026-12-12 en docs/metrics.md).
import { describe, expect, it, vi } from "vitest";
import { WARMUP_FRAMES, calentar, precompilar } from "../src/avatar/warmup";

const ESCENA = { id: "escena" };
const CAMARA = { id: "camara" };

describe("precompilar", () => {
  it("usa compileAsync si existe y espera a que termine", async () => {
    let terminado = false;
    const r = {
      compile: vi.fn(),
      compileAsync: vi.fn(() => new Promise<void>((ok) => setTimeout(() => ((terminado = true), ok()), 5))),
    };
    await precompilar(r, ESCENA, CAMARA);
    expect(r.compileAsync).toHaveBeenCalledWith(ESCENA, CAMARA);
    expect(terminado).toBe(true);
    expect(r.compile).not.toHaveBeenCalled();
  });

  it("sin compileAsync usa compile", async () => {
    const r = { compile: vi.fn() };
    await precompilar(r, ESCENA, CAMARA);
    expect(r.compile).toHaveBeenCalledWith(ESCENA, CAMARA);
  });

  it("un rechazo de compileAsync se propaga (no se traga)", async () => {
    const r = { compile: vi.fn(), compileAsync: () => Promise.reject(new Error("programa sin enlazar")) };
    await expect(precompilar(r, ESCENA, CAMARA)).rejects.toThrow("programa sin enlazar");
    expect(r.compile).not.toHaveBeenCalled();
  });
});

describe("calentar", () => {
  const rafInmediato = () => {
    const llamadas: number[] = [];
    const raf = (cb: FrameRequestCallback) => {
      llamadas.push(llamadas.length);
      setTimeout(() => cb(performance.now()), 0);
      return llamadas.length;
    };
    return { raf, llamadas };
  };

  it("dibuja exactamente 3 cuadros, cada uno en su propio requestAnimationFrame", async () => {
    expect(WARMUP_FRAMES).toBe(3);
    const { raf, llamadas } = rafInmediato();
    const dibujos: number[] = [];
    await calentar(() => dibujos.push(llamadas.length), WARMUP_FRAMES, raf);
    expect(dibujos).toEqual([1, 2, 3]);
  });

  it("un error al dibujar rechaza la promesa en vez de colgarse", async () => {
    const { raf } = rafInmediato();
    await expect(
      calentar(() => {
        throw new Error("contexto WebGL perdido");
      }, WARMUP_FRAMES, raf),
    ).rejects.toThrow("contexto WebGL perdido");
  });
});
