// C4 sin conexión tras la primera carga. Protocolo y revisiones en docs/metrics.md («Cierre del artefacto
// v1.0», 2026-12-13). El precaché no incluye three ni el VRM: el Service Worker los guarda en
// na-runtime-v1 la primera vez que se piden con el SW ya al mando.
//
// 1.ª prueba: el uso real en Chromium, con la caché HTTP del navegador. Pasa, pero no atribuye el
//    resultado al SW: también pasa si se borra na-runtime-v1 (control negativo del 2026-12-13).
// 2.ª prueba: la versión estricta, sin caché HTTP. Hoy falla por un defecto conocido (limitación 84):
//    strategyFor() manda /assets/* a runtime-cache-first, que no mira el precaché (na-shell-*), así que
//    sin la caché HTTP el shell no arranca sin red. Queda en `fixme` (cuenta como omitida, no como
//    aprobada) y es la prueba de aceptación de la corrección de sw-logic.ts.
import { expect, test, type BrowserContext, type Page } from "@playwright/test";
import { clickPlay, emittedTypes, waitFinished } from "./helpers";

const VRM = "/models/presentadora_provisional.vrm";

async function requireVrm(page: Page) {
  const r = await page.request.get(VRM);
  test.skip(!r.ok(), "falta el modelo VRM provisional (ver frontend/README.md); no se versiona");
}

const modoAvatar = (page: Page) => page.locator("[data-avatar-mode]");

/** Pasos 1-3: SW al mando antes de C4, avatar cargado, noticia guardada y three/VRM en na-runtime-v1. */
async function primeraCargaConRed(page: Page) {
  await page.goto("/#/noticias");
  await page.evaluate(() => navigator.serviceWorker.ready);
  await expect.poll(() => page.evaluate(() => !!navigator.serviceWorker.controller), { timeout: 20_000 }).toBe(true);

  await page.evaluate(() => (location.hash = "#/noticia/1?c=C4"));
  await expect(modoAvatar(page)).toHaveAttribute("data-avatar-mode", "avatar", { timeout: 60_000 });
  await page.getByTestId("save-offline").click();
  await expect(page.getByTestId("save-status")).toContainText("Guardada", { timeout: 30_000 });

  const runtime: string[] = await page.evaluate(async () =>
    (await (await caches.open("na-runtime-v1")).keys()).map((r) => new URL(r.url).pathname),
  );
  expect(runtime).toContain(VRM);
  expect(runtime.some((p) => p.startsWith("/assets/") && p.includes("three"))).toBe(true);
}

/** Pasos 4-6: sin red (con control de que el SW tampoco llega al servidor), recarga y reproducción. */
async function c4SinRed(page: Page, context: BrowserContext) {
  await context.setOffline(true);
  try {
    const control = await page.evaluate(async () => {
      try {
        const r = await fetch(`/models/__control_sin_red_${Date.now()}.vrm`);
        return `respondió ${r.status}`;
      } catch {
        return "sin red";
      }
    });
    expect(control, "la emulación sin red debe cortar también las peticiones del Service Worker").toBe("sin red");

    const fallidas: string[] = [];
    page.on("requestfailed", (r) => fallidas.push(`${r.method()} ${new URL(r.url()).pathname}`));

    await page.reload();
    await expect(modoAvatar(page)).toHaveAttribute("data-avatar-mode", "avatar", { timeout: 60_000 });
    const avatar = (await emittedTypes(page)).filter((t) => t === "avatar-ok" || t === "degradacion");
    expect(avatar).toEqual(["avatar-ok"]);
    await clickPlay(page);
    await waitFinished(page);
    expect((await emittedTypes(page)).filter((t) => t === "segment-end")).toHaveLength(3);
    const t = await page.evaluate(() => (window as any).__app.R.handle.viewer.time);
    expect(t).toBeGreaterThan(0.5);

    // la única petición que puede fallar sin red es el envío de eventos (va a la cola de IndexedDB)
    expect(fallidas.filter((f) => f !== "POST /api/events")).toEqual([]);
  } finally {
    await context.setOffline(false);
  }
}

test("C4 sin conexión: tras abrirlo una vez con red, el avatar y el audio funcionan sin red (con la caché HTTP del navegador)", async ({ page, context }) => {
  await requireVrm(page);
  await primeraCargaConRed(page);
  await c4SinRed(page, context);
});

test("C4 sin conexión solo desde la Cache Storage del SW, sin la caché HTTP del navegador", async ({ page, context }) => {
  test.fixme(
    true,
    "defecto conocido (limitación 84): strategyFor() manda /assets/* a runtime-cache-first y el precaché del shell " +
      "vive en na-shell-*; sin la caché HTTP la PWA no arranca sin red. Quitar este fixme al corregir sw-logic.ts.",
  );
  await requireVrm(page);
  await primeraCargaConRed(page);
  // la caché HTTP del navegador también serviría C4 sin red; se borra (no toca la Cache Storage del SW)
  const cdp = await context.newCDPSession(page);
  await cdp.send("Network.clearBrowserCache");
  await cdp.detach();
  await c4SinRed(page, context);
});
