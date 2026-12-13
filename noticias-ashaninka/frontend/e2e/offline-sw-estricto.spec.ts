// C1–C3 sin conexión solo desde la Cache Storage del Service Worker, sin la caché HTTP del navegador.
// Cierra la limitación 84 junto con la 2.ª prueba de avatar-offline.spec.ts (C4). offline-a11y.spec.ts
// (Fase 4) prueba C3 sin red, pero con la caché HTTP, que también serviría el shell sin el SW.
// Protocolo y control negativo: docs/metrics.md, «C4 sin conexión tras la primera carga» (2026-12-13).
import { expect, test } from "@playwright/test";
import { clickPlay, emittedTypes, openNews, waitFinished } from "./helpers";

for (const c of ["C1", "C2", "C3"] as const) {
  test(`${c} sin conexión solo desde la Cache Storage del SW, sin la caché HTTP del navegador`, async ({ page, context }) => {
    // con red: SW al mando y noticia guardada («Guardar para escuchar sin conexión»)
    await openNews(page, 1, c, true);
    await page.evaluate(() => navigator.serviceWorker.ready);
    await expect.poll(() => page.evaluate(() => !!navigator.serviceWorker.controller), { timeout: 20_000 }).toBe(true);
    await page.getByTestId("save-offline").click();
    await expect(page.getByTestId("save-status")).toContainText("Guardada", { timeout: 30_000 });

    // la caché HTTP del navegador también serviría el shell sin red; se borra (no toca la Cache Storage)
    const cdp = await context.newCDPSession(page);
    await cdp.send("Network.clearBrowserCache");
    await cdp.detach();

    await context.setOffline(true);
    try {
      const control = await page.evaluate(async () => {
        try {
          const r = await fetch(`/assets/__control_sin_red_${Date.now()}.js`);
          return `respondió ${r.status}`;
        } catch {
          return "sin red";
        }
      });
      expect(control, "la emulación sin red debe cortar también las peticiones del Service Worker").toBe("sin red");

      const fallidas: string[] = [];
      page.on("requestfailed", (r) => fallidas.push(`${r.method()} ${new URL(r.url()).pathname}`));
      await page.reload();

      if (c === "C2") {
        await expect(page.getByTestId("body")).toHaveCount(0);
      } else {
        await expect(page.getByTestId("body")).toContainText("Tee otimimotena");
      }
      if (c === "C1") {
        await expect(page.getByTestId("play")).toHaveCount(0);
      } else {
        await clickPlay(page);
        await waitFinished(page);
        expect((await emittedTypes(page)).filter((t) => t === "segment-end")).toHaveLength(3);
      }
      // la única petición que puede fallar sin red es el envío de eventos (va a la cola de IndexedDB)
      expect(fallidas.filter((f) => f !== "POST /api/events")).toEqual([]);
    } finally {
      await context.setOffline(false);
    }
  });
}
