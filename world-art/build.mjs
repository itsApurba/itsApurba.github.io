// Puts page/, baked/ and the public project data into one self-contained file: public/world/index.html.
// Run from the repo root: node world-art/build.mjs
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { createServer } from "vite";

const here = new URL(".", import.meta.url), out = new URL("../public/world/", here);
const read = (p, enc = "utf8") => readFile(new URL(p, here), enc);

// The names, lines and links come from the same file the portfolio renders.
const vite = await createServer({ root: new URL("..", here).pathname, server: { middlewareMode: true, hmr: false, ws: false }, appType: "custom", logLevel: "error" });
const { projects } = await vite.ssrLoadModule("/src/data/projects.js");
await vite.close();
const list = projects.map(({ id, name, tagline, live }) => ({ id, name, tagline, live }));
const world = JSON.parse(await read("baked/world.json"));
for (const p of list) if (!p.live) throw new Error(`no live link for ${p.id}`);
const housed = list.filter((p) => world.doors[p.id]);
for (const p of list) if (!housed.includes(p)) console.warn(`${p.name} has no house on the island yet; it is only in the list`);
for (const id of Object.keys(world.doors)) if (!list.some((p) => p.id === id)) throw new Error(`house without a project: ${id}`);

const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const js = (v) => JSON.stringify(v).replace(/</g, "\\u003c");
const png = async (f) => `data:image/png;base64,${await read(`baked/${f}`, "base64")}`;
const script = `const PROJECTS=${js(housed)};\nconst WORLD=${js(world)};\nconst GROUND="${await png("ground.png")}";\nconst ATLAS="${await png("atlas.png")}";\n${await read("page/game.js")}`;
const items = list.map((p) => `          <li><a href="${esc(p.live)}" target="_blank" rel="noopener noreferrer">${esc(p.name)}</a><p>${esc(p.tagline)}</p></li>`).join("\n");
const style = await read("page/style.css");
const done = (await read("page/template.html"))
  .replace("/*STYLE*/", () => style).replace("<!--LIST-->", () => items).replace("/*SCRIPT*/", () => script);
await mkdir(out, { recursive: true });
await writeFile(new URL("index.html", out), done);
console.log(`public/world/index.html ${(done.length / 1024).toFixed(0)} KB, ${list.length} projects`);
