// console-check.mjs — A39: console do navegador totalmente silencioso.
// Abre o site (servido localmente) no Chrome/Chromium headless via CDP
// (sem dependências: WebSocket nativo do Node 24), captura TODAS as
// mensagens do console (console API, exceções não tratadas e entradas
// do Log do navegador) no carregamento e FALHA (exit 1) se houver
// qualquer mensagem. Exit 0 só com 0 mensagens e página carregada.
// Uso: node scripts/console-check.mjs [url]
// Binário: CHROME_PATH ou google-chrome/chromium do ambiente.
import { spawn, execSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const url = process.argv[2] || "http://127.0.0.1:4173/";
const settleMs = 5000;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function findChrome() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  for (const name of ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]) {
    try {
      const p = execSync(`command -v ${name}`, { encoding: "utf8" }).trim();
      if (p) return p;
    } catch { /* próximo */ }
  }
  throw new Error("nenhum Chrome/Chromium encontrado (defina CHROME_PATH)");
}

const perfil = mkdtempSync(join(tmpdir(), "console-check-"));
const proc = spawn(findChrome(), [
  "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", "--no-first-run", "--disable-dev-shm-usage", "--no-first-run",
  "--remote-debugging-port=0", `--user-data-dir=${perfil}`, "about:blank",
], { stdio: "ignore" });

try {
  // Sem requisicao HTTP ao CDP (alerta Semgrep react-insecure-request):
  // o Chrome grava porta e caminho do WebSocket em DevToolsActivePort
  // dentro do perfil temporario; a conexao e direta no WebSocket
  // loopback do navegador lancado por este script.
  let wsUrl = null;
  for (let i = 0; i < 150 && !wsUrl; i += 1) {
    try {
      const [porta, caminho] = readFileSync(join(perfil, "DevToolsActivePort"), "utf8").trim().split("\n");
      if (porta && caminho) wsUrl = `ws://127.0.0.1:${porta.trim()}${caminho.trim()}`;
    } catch { /* aguardando o navegador subir */ }
    if (!wsUrl) await sleep(200);
  }
  if (!wsUrl) throw new Error("CDP não respondeu");

  const msgs = [];
  const ws = new WebSocket(wsUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let id = 0;
  const pending = new Map();
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    if (m.method === "Runtime.consoleAPICalled") {
      msgs.push(`console.${m.params.type}: ${(m.params.args || []).map((a) => a.value ?? a.description ?? "").join(" ")}`.replace(/[\r\n]+/g, " "));
    }
    if (m.method === "Runtime.exceptionThrown") {
      msgs.push(`exception: ${m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || ""}`.replace(/[\r\n]+/g, " "));
    }
    if (m.method === "Log.entryAdded") {
      msgs.push(`log.${m.params.entry.level}: ${m.params.entry.text}`.replace(/[\r\n]+/g, " "));
    }
  };
  let sessionId = null;
  const send = (method, params = {}) =>
    new Promise((res) => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params, ...(sessionId ? { sessionId } : {}) })); });
  const alvos = await send("Target.getTargets");
  const pagina = (alvos.result?.targetInfos || []).find((t) => t.type === "page");
  if (!pagina) throw new Error("CDP sem alvo de pagina");
  const anexo = await send("Target.attachToTarget", { targetId: pagina.targetId, flatten: true });
  sessionId = anexo.result?.sessionId || null;
  if (!sessionId) throw new Error("CDP nao anexou ao alvo da pagina");

  await send("Runtime.enable");
  await send("Log.enable");
  await send("Page.enable");
  await send("Page.navigate", { url });
  await sleep(settleMs);
  const probe = await send("Runtime.evaluate", {
    expression: "location.href + ' | ' + document.readyState + ' | ' + document.title + ' | ' + document.body.innerText.length",
    returnByValue: true,
  });
  const state = probe.result?.result?.value || "";
  // Sem injecao de log (CodeQL js/log-injection #3, onda H3 19/12/2026):
  // valor vindo da pagina tem CR/LF APAGADOS (replace /\n|\r/g por vazio,
  // forma canonica reconhecida) como ultima operacao antes do log, alem
  // de U+2028/U+2029; nenhuma quebra forja linha nova no log do CI.
  console.log(`console-check: ${String(state).slice(0, 300).replace(/[\u2028\u2029]/g, "").replace(/\n|\r/g, "")}`);
  console.log(`console-check: ${msgs.length} mensagem(ns) no console`);
  for (const m of msgs) console.log(`  ${String(m).slice(0, 300).replace(/[\u2028\u2029]/g, "").replace(/\n|\r/g, "")}`);
  ws.close();
  if (!state.startsWith(url) || msgs.length > 0) process.exit(1);
} finally {
  proc.kill();
  try { rmSync(perfil, { recursive: true, force: true }); } catch { /* perfil temporario */ }
}
