// Calentamiento del visor antes del sondeo de FPS (revisión del 2026-12-12 en docs/metrics.md).
//
// La 1.ª carga de C4 en un navegador paga una sola vez la compilación de shaders y la subida de
// texturas. Si ese coste cae dentro de la ventana de 2 s del sondeo, un equipo capaz parece lento y el
// avatar degrada sin motivo. No cambia el umbral (FPS_MIN) ni la ventana (PROBE_MS). Sin three.js: el
// módulo solo lo importa el visor, que se carga de forma diferida.

/** Cuadros de calentamiento: número fijo, decidido antes de medir (docs/metrics.md). */
export const WARMUP_FRAMES = 3;

/** Lo que el calentamiento usa de `THREE.WebGLRenderer` (así se prueba sin GPU). */
export interface Compilador<S, C> {
  compile(scene: S, camera: C): unknown;
  compileAsync?(scene: S, camera: C): Promise<unknown>;
}

/** Compila los shaders de la escena: `compileAsync` si existe; si no, `compile`. Los errores se propagan. */
export async function precompilar<S, C>(renderer: Compilador<S, C>, scene: S, camera: C): Promise<void> {
  if (typeof renderer.compileAsync === "function") await renderer.compileAsync(scene, camera);
  else renderer.compile(scene, camera);
}

/** Dibuja `n` cuadros, cada uno en su propio requestAnimationFrame. Un error al dibujar rechaza. */
export async function calentar(
  dibujar: () => void,
  n = WARMUP_FRAMES,
  raf: (cb: FrameRequestCallback) => number = requestAnimationFrame,
): Promise<void> {
  for (let i = 0; i < n; i++) {
    await new Promise<void>((ok, ko) =>
      raf(() => {
        try {
          dibujar();
          ok();
        } catch (e) {
          ko(e);
        }
      }),
    );
  }
}
