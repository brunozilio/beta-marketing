// Servidor local + Chromium na GPU + FFmpeg.
//   node filme/run.mjs stills 1.0,2.5 pasta [S]        -> PNGs com motion blur
//   node filme/run.mjs video saida.mp4 [q0] [q1] [S]   -> H.264 visualmente sem perdas (VideoToolbox no macOS, NVENC com NVIDIA, senão libx264)
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { spawn, spawnSync } from "node:child_process";
import { pathToFileURL } from "node:url";
async function achaPlaywright() {
  for (const m of [process.env.PLAYWRIGHT_MODULE, "playwright"]) { if (!m) continue; try { return (await import(/^[A-Za-z]:[\\/]/.test(m) ? pathToFileURL(m).href : m)).chromium; } catch {} }
  console.log("Playwright não encontrado. Na raiz do projeto: npm i playwright && npx playwright install chromium-headless-shell. Ou aponte PLAYWRIGHT_MODULE para o index.mjs dele."); process.exit(1);
}
const chromium = await achaPlaywright();

const RAIZ = path.resolve(path.dirname(decodeURIComponent(new URL(import.meta.url).pathname)).replace(/^\/([A-Za-z]:)/, "$1"), "..");
const W = 1920, H = 1080, FPS = 30;
const [modo = "stills", a1 = "", a2 = "", a3 = "", a4 = ""] = process.argv.slice(2);
const MIME = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".ttf": "font/ttf", ".woff2": "font/woff2" };
let sink = async () => {};
const srv = http.createServer((req, res) => {
  const u = new URL(req.url, "http://127.0.0.1");
  if (req.method === "POST") {
    const ch = []; req.on("data", c => ch.push(c));
    req.on("end", async () => { try { await sink(u, Buffer.concat(ch)); res.writeHead(200); res.end("ok"); } catch (e) { console.log("sink", e); res.writeHead(500); res.end(String(e)); } });
    return;
  }
  // a página que carrega filme/cenas.js não vem com a receita; o servidor a monta na raiz.
  if (u.pathname === "/") { res.writeHead(200, { "Content-Type": "text/html", "Cache-Control": "no-store" }); res.end('<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:#000;overflow:hidden}</style></head><body><script type="module" src="/filme/cenas.js"></script></body></html>'); return; }
  const f = path.join(RAIZ, decodeURIComponent(u.pathname));
  fs.readFile(f, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { "Content-Type": MIME[path.extname(f).toLowerCase()] || "application/octet-stream", "Cache-Control": "no-store" }); res.end(d); });
});
await new Promise(r => srv.listen(0, "127.0.0.1", r));
const PORT = srv.address().port;
const ANGLE = { win32: "d3d11", darwin: "metal" }[process.platform] ?? "vulkan";
const browser = await chromium.launch({ headless: true, args: [`--use-angle=${ANGLE}`, "--enable-gpu", "--ignore-gpu-blocklist", "--enable-gpu-rasterization", "--enable-zero-copy", "--disable-software-rasterizer", "--js-flags=--max-old-space-size=12000", "--disable-background-timer-throttling", "--disable-renderer-backgrounding"] });
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
page.on("console", m => console.log("[page]", m.text()));
page.on("pageerror", e => console.log("[ERRO]", e.message, e.stack || ""));
await page.goto(`http://127.0.0.1:${PORT}/`);
await page.waitForFunction("window.READY===true||window.FAIL", null, { timeout: 300000 });
if (await page.evaluate("window.FAIL")) { console.log("FALHOU:", await page.evaluate("window.FAIL")); process.exit(1); }
const gpu = await page.evaluate("window.GPU"); console.log("GPU:", gpu);
if (/SwiftShader|llvmpipe/i.test(gpu)) console.log("AVISO: render na CPU, cerca de 10 vezes mais lento. Conserte antes do render final.");
const prov = await page.evaluate("window.PROVISORIAS");
if (prov.length) { console.log(`Placas provisórias (${prov.length}): ${[...new Set(prov.map(n => n.replace(/\d+$/, "")))].join(", ")}`); if (modo !== "stills" && !process.env.RASCUNHO) { console.log("Render final parado: ainda faltam imagens. Use RASCUNHO=1 só para testar o movimento."); await browser.close(); srv.close(); process.exit(1); } }
const t0 = Date.now();
function png(file, buf) { return new Promise((ok, ko) => { const p = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-i", "-", "-vf", "vflip", "-frames:v", "1", file]); p.on("close", c => c === 0 ? ok() : ko(new Error("ff " + c))); p.stdin.end(buf); }); }
if (modo === "stills") {
  const dir = a2 || path.join(RAIZ, "qa/stills"); fs.mkdirSync(dir, { recursive: true });
  const S = +a3 || 12;
  sink = async (u, b) => png(path.join(dir, u.searchParams.get("n") + ".png"), b);
  for (const s of a1.split(",").filter(Boolean)) { await page.evaluate(([t, S]) => window.still(t, S), [+s, S]); }
  console.log("stills", ((Date.now() - t0) / 1000).toFixed(1) + "s");
} else {
  const n = await page.evaluate("window.NFRAMES"); const q0 = a2 ? +a2 : 0, q1 = a3 ? +a3 : n, S = +a4 || 16;
  const nvenc = spawnSync("ffmpeg", ["-hide_banner", "-encoders"], { encoding: "utf8" }).stdout.includes("h264_nvenc") && spawnSync("nvidia-smi", ["-L"]).status === 0;
  const cod = process.platform === "darwin" ? ["-c:v", "h264_videotoolbox", "-b:v", "40M"]
    : nvenc ? ["-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "constqp", "-qp", "14"] : ["-c:v", "libx264", "-preset", "medium", "-crf", "13"];
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", String(FPS), "-i", "-", "-vf", "vflip,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p", ...cod, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", a1], { stdio: ["pipe", "inherit", "inherit"] });
  const fim = new Promise(r => ff.on("close", r));
  sink = (u, b) => new Promise(ok => { if (!ff.stdin.write(b)) ff.stdin.once("drain", ok); else ok(); });
  for (let i = q0; i < q1; i++) {
    await page.evaluate(([i, S]) => window.frame(i, S), [i, S]);
    if (i % 30 === 0 || i === q1 - 1) { const d = (Date.now() - t0) / 1000, k = i - q0 + 1; console.log(`q ${i}/${q1 - 1} ${d.toFixed(0)}s ${(d / k).toFixed(2)} s/q faltam ${((q1 - 1 - i) * d / k / 60).toFixed(1)} min`); }
  }
  ff.stdin.end(); await fim;
}
console.log("FIM", ((Date.now() - t0) / 1000).toFixed(1) + "s");
await browser.close(); srv.close(); process.exit(0);
