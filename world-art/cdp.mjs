// Minimal Chrome DevTools driver for the checks (no dependency): real Chrome, real key and touch events.
import { spawn } from "node:child_process";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export async function open(url, { w = 1440, h = 900, dpr = 1, touch = false, reduced = false } = {}) {
  const dir = await mkdtemp(`${tmpdir()}/island-`);
  const proc = spawn("google-chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--no-first-run", "--disable-extensions", "--disable-background-networking", "--disable-component-update", "--disable-sync", "--force-color-profile=srgb", `--window-size=${w},${h}`, "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  const browser = await new Promise((ok, no) => { let s = ""; const t = setTimeout(() => no(new Error("Chrome did not start: " + s)), 20000); proc.stderr.on("data", (d) => { s += d; const m = /ws:\/\/\S+/.exec(s); if (m) { clearTimeout(t); ok(m[0]); } }); });
  const port = new URL(browser).port, tab = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === "page");
  const ws = new WebSocket(tab.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
  let id = 0; const waits = new Map(), log = { errors: [], requests: [] }, on = {};
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data);
    if (d.id) { const [ok, no] = waits.get(d.id); waits.delete(d.id); return d.error ? no(new Error(d.error.message)) : ok(d.result); }
    if (d.method === "Runtime.exceptionThrown") log.errors.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text);
    if (d.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(d.params.type)) log.errors.push(d.params.args.map((a) => a.value).join(" "));
    if (d.method === "Log.entryAdded" && ["error", "warning"].includes(d.params.entry.level)) log.errors.push(d.params.entry.text);
    if (d.method === "Network.requestWillBeSent" && !d.params.request.url.startsWith("data:")) log.requests.push(d.params.request.url);
    on[d.method]?.(d.params);
  };
  const send = (method, params = {}) => new Promise((ok, no) => { waits.set(++id, [ok, no]); ws.send(JSON.stringify({ id, method, params })); });
  for (const d of ["Page", "Runtime", "Log", "Network"]) await send(`${d}.enable`);
  await send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: dpr, mobile: touch });
  if (touch) await send("Emulation.setTouchEmulationEnabled", { enabled: true, maxTouchPoints: 2 });
  if (reduced) await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "reduce" }] });
  await send("Page.navigate", { url });
  const js = async (e) => { const r = await send("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
  const key = (type, code) => send("Input.dispatchKeyEvent", { type, code, key: { KeyW: "w", KeyA: "a", KeyS: "s", KeyD: "d" }[code] || code, windowsVirtualKeyCode: { ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40, Enter: 13, Escape: 27, Tab: 9 }[code] || code.charCodeAt(3), ...(code === "Enter" && type === "keyDown" ? { text: "\r" } : {}) });
  const shot = async (clip) => Buffer.from((await send("Page.captureScreenshot", { format: "png", ...(clip ? { clip: { scale: 1, ...clip }, captureBeyondViewport: true } : {}) })).data, "base64");
  const ready = async () => { for (let i = 0; i < 100; i++) { if (await js("!!window.__island && __island.water()>0").catch(() => 0)) return; await sleep(100); } throw new Error("page never became ready: " + log.errors.join("; ")); };
  return { send, js, key, shot, ready, log, on, close: () => { ws.close(); proc.kill("SIGKILL"); } };
}
