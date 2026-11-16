// Diseño de noticiero (v0): sin roles (QuitarAdmin), sin traductor ni sala de redacción (quitados de la
// PWA el 2026-11-15), estudio C4 centrado y accesibilidad en claro y oscuro.
// Corre en su propio servidor (proyecto «noticiero»).
import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"];
async function serious(page: Page) {
  const r = await new AxeBuilder({ page }).withTags(TAGS).analyze();
  return r.violations.filter((v) => v.impact === "critical" || v.impact === "serious").map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`);
}

test("Navegación: sin traductor ni sala de redacción; #/ y los enlaces antiguos llevan a la lista", async ({ page }) => {
  await page.goto("/?nosw=1");
  const nav = page.getByRole("navigation", { name: "Principal" });
  await expect(nav.getByRole("link", { name: "Noticias" })).toBeVisible();
  await expect(nav.getByRole("link", { name: "Traductor" })).toHaveCount(0);
  await expect(nav.getByRole("link", { name: "Sala de redacción" })).toHaveCount(0);
  await expect(page.getByTestId("role-admin")).toHaveCount(0);
  await expect(page.getByTestId("token-input")).toHaveCount(0);
  // #/ es la lista (entrada principal)
  await expect(page.locator(".news-list li").first()).toBeVisible();
  // un enlace antiguo a la redacción no deja una página rota: muestra la lista
  await page.goto("/?nosw=1#/redaccion");
  await expect(page.locator(".news-list li").first()).toBeVisible();
  await expect(page.getByTestId("room-pending")).toHaveCount(0);
});

test("Estudio C4: alterna entre estudio centrado y lectura paralela", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto("/?nosw=1#/noticia/1?c=C4");
  await expect(page.locator("article.pres")).toHaveClass(/pres-centrado/);
  await expect(page.locator(".stage .lower-third")).toContainText("Noticia en asháninka");
  const stage = await page.locator(".stage").boundingBox();
  const body = await page.getByTestId("body").boundingBox();
  expect(stage && body && body.y >= stage.y + stage.height - 1).toBe(true); // teleprompter bajo el escenario
  await page.getByTestId("layout-paralela").click();
  await expect(page.locator("article.pres")).toHaveClass(/pres-paralela/);
  await expect(page.getByTestId("play")).toBeVisible();
});

test("accesibilidad (axe) del noticiero en claro y oscuro: portada, estudio y ajustes", async ({ page }) => {
  // sin transiciones: axe medía la opacidad de .btn a mitad de camino (deshabilitado → habilitado)
  await page.emulateMedia({ reducedMotion: "reduce" });
  for (const tema of ["light", "dark"] as const) {
    await page.goto("/?nosw=1#/ajustes");
    await page.getByTestId("theme-select").selectOption(tema);
    await expect(page.locator("html")).toHaveAttribute("data-theme", tema);
    await page.goto(`/?nosw=1#/noticias`);
    await expect(page.locator(".news-list li").first()).toBeVisible();
    expect(await serious(page), `portada ${tema}`).toEqual([]);
    await page.goto(`/?nosw=1#/noticia/1?c=C4`);
    await expect(page.locator(".pres .avatar-slot")).not.toHaveAttribute("data-avatar-mode", "cargando", { timeout: 60_000 });
    await expect(page.getByTestId("body")).toContainText("Tee otimimotena");
    expect(await serious(page), `estudio ${tema}`).toEqual([]);
    await page.goto(`/?nosw=1#/ajustes`);
    expect(await serious(page), `ajustes ${tema}`).toEqual([]);
  }
});
