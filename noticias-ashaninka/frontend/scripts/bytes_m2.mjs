// M2 (cierre del artefacto v1.0): capas 2 (red) y 3 (video) de `eval/fase6/bytes.py`.
// Protocolo en docs/metrics.md («M2: bytes reales por minuto frente a video», 2026-12-13).
// No se usa solo: lo llama `uv run python -m eval.fase6.bytes red|video`, que arranca y detiene el
// servidor de la Fase 4.
//
//   node scripts/bytes_m2.mjs red   <base> <C1..C4> <salida.jsonl> <ids> <presupuesto_s>
//   node scripts/bytes_m2.mjs video <base> <carpeta> <ffmpeg> <ids> <presupuesto_s>
//
// Ambos modos se reanudan: saltan las noticias ya registradas y se detienen entre noticias al
// agotar el presupuesto de tiempo.
import { spawn } from "node:child_process";
import {
  appendFileSync,
  existsSync,
  readFileSync,
  writeFileSync,
} from "node:fs";
import { join } from "node:path";
import { chromium } from "playwright";

const [modo, base, ...resto] = process.argv.slice(2);
const t0 = Date.now();
const agotado = (presupuesto) => (Date.now() - t0) / 1000 > presupuesto;

// ------------------------------------------------------------------ capa 2: red
async function red(cond, salida, ids, presupuesto) {
  const hechos = new Set(
    existsSync(salida)
      ? readFileSync(salida, "utf8")
          .split("\n")
          .filter(Boolean)
          .map((l) => JSON.parse(l))
          .filter((r) => r.tipo === "noticia")
          .map((r) => r.news_id)
      : [],
  );
  const pendientes = ids.filter((i) => !hechos.has(i));
  if (!pendientes.length) return console.log(`[M2 red ${cond}] nada pendiente`);
  const run = new Date().toISOString();
  const browser = await chromium.launch({
    args: ["--use-angle=d3d11", "--ignore-gpu-blocklist"],
  });
  const ctx = await browser.newContext({
    viewport: { width: 420, height: 900 },
  });
  const page = await ctx.newPage();
  page.on("pageerror", (e) => console.log("[error]", e.message));
  const cdp = await ctx.newCDPSession(page);
  await cdp.send("Network.enable");
  await cdp.send("Network.setCacheDisabled", { cacheDisabled: false });

  // Contabilidad por petición: loadingFinished trae el total (cabeceras incluidas); si la petición
  // se cancela, se suma lo recibido hasta entonces (dataReceived).
  let lote = [];
  const vivas = new Map();
  cdp.on("Network.requestWillBeSent", (e) => {
    vivas.set(e.requestId, {
      url: e.request.url,
      method: e.request.method,
      recibido: 0,
    });
  });
  cdp.on("Network.dataReceived", (e) => {
    const r = vivas.get(e.requestId);
    if (r) r.recibido += e.encodedDataLength;
  });
  const cerrar = (id, bytes, estado) => {
    const r = vivas.get(id);
    if (!r) return;
    vivas.delete(id);
    const u = new URL(r.url);
    if (!u.protocol.startsWith("http")) return;
    lote.push({ path: u.pathname, method: r.method, bytes, estado });
  };
  cdp.on("Network.loadingFinished", (e) =>
    cerrar(e.requestId, e.encodedDataLength, "ok"),
  );
  cdp.on("Network.loadingFailed", (e) =>
    cerrar(
      e.requestId,
      vivas.get(e.requestId)?.recibido ?? 0,
      e.canceled ? "cancelada" : "fallida",
    ),
  );
  const calma = async () => {
    // espera a que no quede ninguna petición en vuelo durante 1 s (máx. 15 s)
    const fin = Date.now() + 15000;
    let quieto = 0;
    while (Date.now() < fin && quieto < 4) {
      await page.waitForTimeout(250);
      quieto = vivas.size === 0 ? quieto + 1 : 0;
    }
  };
  const volcar = (fila) =>
    appendFileSync(salida, JSON.stringify({ run, cond, ...fila }) + "\n");

  await page.goto(`${base}/?nosw=1#/noticias`);
  await page.waitForSelector("a.news-link", { timeout: 60000 });
  await calma();
  volcar({ tipo: "arranque", peticiones: lote });

  for (const id of pendientes) {
    if (agotado(presupuesto)) {
      console.log(
        `[M2 red ${cond}] presupuesto agotado; se reanuda en la próxima ejecución`,
      );
      break;
    }
    lote = [];
    await page.evaluate(
      (h) => (location.hash = h),
      `#/noticia/${id}?c=${cond}`,
    );
    let modoAvatar = null;
    if (cond === "C1") {
      await page.waitForSelector("[data-testid=body]", { timeout: 60000 });
    } else {
      if (cond === "C4") {
        await page.waitForFunction(
          () =>
            !["cargando", undefined].includes(
              document.querySelector("[data-avatar-mode]")?.dataset.avatarMode,
            ),
          null,
          { timeout: 120000 },
        );
        modoAvatar = await page.evaluate(
          () =>
            document.querySelector("[data-avatar-mode]")?.dataset.avatarMode,
        );
      }
      const play = page.getByTestId("play");
      await play.waitFor({ state: "visible", timeout: 60000 });
      await page.waitForFunction(
        () => !document.querySelector("[data-testid=play]")?.disabled,
        null,
        {
          timeout: 60000,
        },
      );
      await play.click();
      await page.waitForFunction(
        () =>
          document
            .querySelector("[data-testid=status]")
            ?.textContent?.trim() === "Fin de la noticia",
        null,
        { timeout: 180000 },
      );
    }
    await calma();
    volcar({
      tipo: "noticia",
      news_id: id,
      modo_avatar: modoAvatar,
      peticiones: lote,
    });
    console.log(
      `[M2 red ${cond}] noticia ${id}: ${lote.reduce((s, p) => s + p.bytes, 0)} B (${((Date.now() - t0) / 1000).toFixed(0)} s)`,
    );
    lote = [];
    await page.evaluate(() => (location.hash = "#/noticias"));
    await page.waitForTimeout(300);
  }
  await browser.close();
}

// ------------------------------------------------------------------ capa 3: video
const LADO = 480;
const FPS = 25;
const LOTE = 25;

async function video(carpeta, ffmpeg, ids, presupuesto) {
  const browser = await chromium.launch({
    args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
  });
  const page = await browser.newPage({ viewport: { width: 640, height: 760 } });
  page.on("pageerror", (e) => console.log("[error]", e.message));
  for (const id of ids) {
    const meta = join(carpeta, `video_${id}.json`);
    if (existsSync(meta)) continue;
    if (agotado(presupuesto)) {
      console.log(
        "[M2 video] presupuesto agotado; se reanuda en la próxima ejecución",
      );
      break;
    }
    await page.goto(
      `${base}/visor.html?news=${id}&deterministic=1&size=${LADO}`,
    );
    await page.waitForFunction(
      () => window.__visor?.ready && window.__visor.manifest,
      null,
      { timeout: 120000 },
    );
    const info = await page.evaluate(() => {
      const c = document.querySelector("canvas");
      return {
        canvas: [c.width, c.height],
        modo: window.__visor.mode,
        segs: window.__visor.manifest.segments
          .filter((s) => s.tts_ready && s.audio)
          .map((s) => ({ idx: s.idx, dur: s.duration_s })),
      };
    });
    if (
      info.canvas[0] !== LADO ||
      info.canvas[1] !== LADO ||
      info.modo !== "avatar"
    ) {
      throw new Error(
        `visor inesperado en la noticia ${id}: ${JSON.stringify(info)}`,
      );
    }
    const mkv = join(carpeta, `video_${id}.mkv`);
    const ff = spawn(
      ffmpeg,
      [
        "-y",
        "-loglevel",
        "error",
        "-f",
        "image2pipe",
        "-framerate",
        String(FPS),
        "-c:v",
        "png",
        "-i",
        "-",
        "-c:v",
        "ffv1",
        "-level",
        "3",
        "-g",
        "1",
        mkv,
      ],
      { stdio: ["pipe", "inherit", "inherit"] },
    );
    const salida = new Promise((ok, mal) =>
      ff.on("exit", (code) =>
        code === 0 ? ok() : mal(new Error(`ffmpeg salió con ${code}`)),
      ),
    );
    const escribir = (buf) =>
      new Promise((ok) =>
        ff.stdin.write(buf) ? ok() : ff.stdin.once("drain", ok),
      );
    let fotogramas = 0;
    for (const s of info.segs) {
      const cargado = await page.evaluate(
        (i) => window.__visor.loadSegment(i),
        s.idx,
      );
      if (!cargado)
        throw new Error(
          `no se pudo cargar el segmento ${s.idx} de la noticia ${id}`,
        );
      const n = Math.floor(s.dur * FPS);
      for (let k0 = 0; k0 < n; k0 += LOTE) {
        const times = Array.from(
          { length: Math.min(LOTE, n - k0) },
          (_, i) => (k0 + i) / FPS,
        );
        const pngs = await page.evaluate((times) => {
          const v = window.__visor;
          const c = document.querySelector("canvas");
          return times.map((t) => {
            v.viewer.renderAt(t);
            return c.toDataURL("image/png").split(",")[1];
          });
        }, times);
        for (const b64 of pngs) await escribir(Buffer.from(b64, "base64"));
        fotogramas += pngs.length;
      }
    }
    ff.stdin.end();
    await salida;
    writeFileSync(
      meta,
      JSON.stringify({
        news_id: id,
        frames: fotogramas,
        fps: FPS,
        lado_px: LADO,
        segmentos: info.segs.length,
        canvas: info.canvas,
      }),
    );
    console.log(
      `[M2 video] noticia ${id}: ${fotogramas} fotogramas (${((Date.now() - t0) / 1000).toFixed(0)} s)`,
    );
  }
  await browser.close();
}

if (modo === "red") {
  const [cond, salida, ids, presupuesto] = resto;
  await red(cond, salida, ids.split(",").map(Number), Number(presupuesto));
} else if (modo === "video") {
  const [carpeta, ffmpeg, ids, presupuesto] = resto;
  await video(carpeta, ffmpeg, ids.split(",").map(Number), Number(presupuesto));
} else {
  console.error("uso: node scripts/bytes_m2.mjs red|video ...");
  process.exit(2);
}
