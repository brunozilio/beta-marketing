// Chamada direta à API de imagens da OpenAI, para o que o MCP do estúdio ainda não expõe (SVG, GIF, marcação).
//   OPENAI_API_KEY_FILE=<arquivo> node openai_imagem.mjs <lista.json> [pasta de saída]
// lista.json: [["id", { "model": "...", "prompt": "...", "output_format": "gif", "imagem": "foto.jpg", "marcacao": "riscos.png", "referencias": ["logo.png"], ... }], ...]
// `imagem`, `referencias` e `marcacao` são arquivos locais; com qualquer um deles a chamada vai para /images/edits.
// Roda em paralelo, tenta de novo em erro 5xx e anota tempo e custo em testes/resultados.jsonl.
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { extname, join } from "node:path";

const [lista, pasta = "assets/testes"] = process.argv.slice(2);
const chave = readFileSync(process.env.OPENAI_API_KEY_FILE, "utf8").trim();
const MIME = { ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg" };
const du = f => `data:${MIME[extname(f).toLowerCase()]};base64,${readFileSync(f).toString("base64")}`;
mkdirSync(pasta, { recursive: true }); mkdirSync("testes", { recursive: true });

function corpo(c) {
  const { imagem, referencias = [], marcacao, ...resto } = c;
  const fotos = [imagem, ...referencias].filter(Boolean);
  if (fotos.length) resto.images = fotos.map(f => ({ image_url: du(f) }));
  if (marcacao) resto.markup = { image_url: du(marcacao) };
  return resto;
}
async function pede(id, c) {
  const b = corpo(c), url = `https://api.openai.com/v1/images/${b.images || b.markup ? "edits" : "generations"}`;
  for (let tent = 0; tent < 2; tent++) {
    const i = Date.now();
    const r = await fetch(url, { method: "POST", headers: { Authorization: `Bearer ${chave}`, "Content-Type": "application/json" }, body: JSON.stringify(b), signal: AbortSignal.timeout(280000) });
    const t = await r.text(), ms = Date.now() - i;
    if (!r.ok) {
      console.log(id, r.status, ms, t.slice(0, 300).replace(/\s+/g, " "));
      appendFileSync("testes/resultados.jsonl", JSON.stringify({ id, http: r.status, ms, modelo: b.model, formato: b.output_format }) + "\n");
      if (r.status >= 500) continue;
      return;
    }
    const d = JSON.parse(t), ext = (d.output_format ?? b.output_format ?? "png").replace("jpeg", "jpg");
    writeFileSync(join(pasta, `${id}.${ext}`), Buffer.from(d.data[0].b64_json, "base64"));
    const u = d.usage ?? {}, custo = ((u.input_tokens_details?.text_tokens ?? 0) * 5 + (u.input_tokens_details?.image_tokens ?? 0) * 8 + (u.output_tokens ?? 0) * 30) / 1e6;
    appendFileSync("testes/resultados.jsonl", JSON.stringify({ id, http: 200, ms, modelo: b.model, formato: b.output_format, uso: u, custoEstimadoUsd: +custo.toFixed(4) }) + "\n");
    console.log(id, 200, ms, custo.toFixed(3));
    return;
  }
}
await Promise.all(JSON.parse(readFileSync(lista, "utf8")).map(([id, c]) => pede(id, c)));
