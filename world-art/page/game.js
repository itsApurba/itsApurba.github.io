/* Walk-around island: plain JS and one canvas. WORLD, GROUND, ATLAS and PROJECTS are filled in by build.mjs. */
(() => {
  const W = WORLD.w, H = WORLD.h, F = WORLD.frames;
  const stage = document.getElementById("stage"), canvas = document.getElementById("world");
  const card = document.getElementById("card"), live = document.getElementById("live"), hint = document.getElementById("hint"), stick = document.getElementById("stick");
  const ctx = canvas.getContext("2d");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const calm = () => motion.matches;
  const make = (w, h) => Object.assign(document.createElement("canvas"), { width: w, height: h });
  const load = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });

  // ---------------------------------------------------------------- collision (the kit's blocked cells)
  const bits = Uint8Array.from(atob(WORLD.grid), (c) => c.charCodeAt(0));
  const C = WORLD.cell, GW = W / C;
  const blockedAt = (x, y) => {
    if (x < 0 || y < 0 || x >= W || y >= H) return true;
    const i = Math.floor(y / C) * GW + Math.floor(x / C);
    return (bits[i >> 3] >> (7 - (i & 7))) & 1;
  };
  const R = WORLD.actor.r, RY = R * WORLD.actor.sq;
  const ring = [[0, 0], ...Array.from({ length: 8 }, (_, i) => [Math.cos(i * Math.PI / 4) * R, Math.sin(i * Math.PI / 4) * RY])];
  const blocked = (x, y) => ring.some(([a, b]) => blockedAt(x + a, y + b));

  // ---------------------------------------------------------------- state
  const hero = { x: WORLD.spawn[0], y: WORLD.spawn[1], dir: "down", dist: 0, walking: false, idle: 0 };
  const SPEED = 74;
  const stride = () => (hero.dir === "left" || hero.dir === "right" ? 3 : 2.5);   // px of ground per walk frame, close to how far the planted foot is drawn moving
  let time = 0, near = null, dismissed = null, moved = false;
  const fx = [], cam = { x: 0, y: 0, ready: false };
  let vw = 480, vh = 300;

  const input = { keys: new Set(), stick: null };
  const KEYS = { ArrowUp: "u", KeyW: "u", ArrowDown: "d", KeyS: "d", ArrowLeft: "l", KeyA: "l", ArrowRight: "r", KeyD: "r" };
  function wish() {
    if (input.stick) {
      const { dx, dy } = input.stick, n = Math.hypot(dx, dy);
      return n < 10 ? [0, 0] : [dx / n, dy / n];
    }
    const k = input.keys, x = k.has("r") - k.has("l"), y = k.has("d") - k.has("u"), n = Math.hypot(x, y) || 1;
    return [x / n, y / n];
  }

  function move(dx, dy) {                                     // one axis at a time, nudging round corners
    let gone = 0;
    if (dx) {
      if (!blocked(hero.x + dx, hero.y)) { hero.x += dx; gone += Math.abs(dx); }
      else if (!dy) for (const s of [1, -1]) if (!blocked(hero.x + dx, hero.y + s * 5) && !blocked(hero.x, hero.y + s * .6)) { hero.y += s * .6; gone += .6; break; }
    }
    if (dy) {
      if (!blocked(hero.x, hero.y + dy)) { hero.y += dy; gone = Math.hypot(gone, dy); }
      else if (!dx) for (const s of [1, -1]) if (!blocked(hero.x + s * 6, hero.y + dy) && !blocked(hero.x + s * .6, hero.y)) { hero.x += s * .6; gone += .6; break; }
    }
    return gone;
  }

  function step(dt) {
    time += dt;
    const [ix, iy] = wish();
    let gone = 0;
    if (ix || iy) {
      if (Math.abs(ix) > Math.abs(iy) * 1.05) hero.dir = ix > 0 ? "right" : "left";
      else if (Math.abs(iy) > Math.abs(ix) * 1.05 || !((hero.dir === "left" || hero.dir === "right") ? ix : iy)) hero.dir = iy > 0 ? "down" : "up";
      gone = move(ix * SPEED * dt, iy * SPEED * dt);
    }
    hero.walking = gone > .05;
    if (hero.walking) {
      const before = Math.floor(hero.dist / 4);                // dist counts walk frames
      hero.dist += gone / stride(); hero.idle = 0;
      if (!calm() && Math.floor(hero.dist / 4) !== before) fx.push({ kind: "step", x: hero.x, y: hero.y, t: 0, back: true });
      if (!moved) { moved = true; hint.classList.add("gone"); }
    } else { hero.idle += dt; if (hero.idle > .1) hero.dist = 0; }
    for (const e of fx) e.t += dt;
    for (let i = fx.length - 1; i >= 0; i--) if (fx[i].t >= FX[fx[i].kind].n * FX[fx[i].kind].ms / 1000) fx.splice(i, 1);

    let best = null, bd = 1e9;
    for (const [id, [x, y, reach]] of Object.entries(WORLD.doors)) {
      const d = Math.hypot(hero.x - x, hero.y - y);
      if (d < reach + (near === id ? 8 : 0) && d < bd) { best = id; bd = d; }
    }
    if (best !== near) { near = best; dismissed = null; showCard(); if (near && !calm()) fx.push({ kind: "open", x: hero.x, y: hero.y, t: 0, back: true }); }
  }
  const FX = { step: { n: Object.keys(F).filter((k) => k.startsWith("step-")).length, ms: 60 }, open: { n: Object.keys(F).filter((k) => k.startsWith("open-")).length, ms: 60 } };

  // ---------------------------------------------------------------- card (real HTML, real links)
  const byId = Object.fromEntries(PROJECTS.map((p) => [p.id, p]));
  function showCard() {
    const p = near && near !== dismissed ? byId[near] : null;
    if (!p) { if (card.contains(document.activeElement)) canvas.focus({ preventScroll: true }); card.hidden = true; live.textContent = ""; return; }
    card.querySelector("h2").textContent = p.name;
    card.querySelector("p").textContent = p.tagline;
    const a = card.querySelector("a"); a.href = p.live; a.setAttribute("aria-label", `Open ${p.name}, new tab`);
    card.dataset.project = p.id; card.hidden = false;
    card.classList.remove("pop"); void card.offsetWidth; card.classList.add("pop");
    live.textContent = `${p.name}: ${p.tagline}. Press Enter to reach its link.`;
  }
  function dismiss() { dismissed = near; showCard(); }
  card.querySelector("button").addEventListener("click", dismiss);

  // ---------------------------------------------------------------- input
  const inList = () => { const a = document.activeElement; return a && a !== document.body && !stage.contains(a); };
  const onScreen = () => { const r = stage.getBoundingClientRect(); return Math.min(r.bottom, innerHeight) - Math.max(r.top, 0) > r.height * .5; };
  addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey || inList() || !onScreen()) return;
    const k = KEYS[e.code];
    if (k) { input.keys.add(k); e.preventDefault(); return; }
    if (e.key === "Enter" && !card.hidden && !card.contains(document.activeElement)) { card.querySelector("a").focus(); e.preventDefault(); }
    if (e.key === "Escape" && !card.hidden) dismiss();
  });
  addEventListener("keyup", (e) => { const k = KEYS[e.code]; if (k) input.keys.delete(k); });
  const letGo = () => { input.keys.clear(); input.stick = null; stick.hidden = true; };
  addEventListener("blur", letGo);
  document.addEventListener("visibilitychange", letGo);
  canvas.addEventListener("pointerdown", (e) => {             // drag anywhere: a stick appears under the finger
    if (input.stick || e.button) return;
    canvas.setPointerCapture(e.pointerId); canvas.focus({ preventScroll: true });
    input.stick = { id: e.pointerId, x: e.clientX, y: e.clientY, dx: 0, dy: 0 };
    const r = stage.getBoundingClientRect();
    stick.style.left = `${e.clientX - r.left}px`; stick.style.top = `${e.clientY - r.top}px`; stick.firstElementChild.style.transform = ""; stick.hidden = false;
  });
  canvas.addEventListener("pointermove", (e) => {
    const s = input.stick; if (!s || s.id !== e.pointerId) return;
    s.dx = e.clientX - s.x; s.dy = e.clientY - s.y;
    const n = Math.hypot(s.dx, s.dy), k = n > 34 ? 34 / n : 1;
    stick.firstElementChild.style.transform = `translate(${s.dx * k}px,${s.dy * k}px)`;
  });
  for (const t of ["pointerup", "pointercancel", "lostpointercapture"]) canvas.addEventListener(t, (e) => { if (input.stick?.id === e.pointerId) { input.stick = null; stick.hidden = true; } });

  // ---------------------------------------------------------------- size: whole device pixels only
  function resize() {
    const r = stage.getBoundingClientRect(), dpr = devicePixelRatio || 1, dw = Math.round(r.width * dpr), dh = Math.round(r.height * dpr);
    let k = Math.max(1, Math.round(Math.sqrt(dw * dh / (480 * 300))));
    while (Math.ceil(dw / k) > W || Math.ceil(dh / k) > H) k++;
    vw = Math.ceil(dw / k); vh = Math.ceil(dh / k);
    canvas.width = vw; canvas.height = vh;
    canvas.style.width = `${vw * k / dpr}px`; canvas.style.height = `${vh * k / dpr}px`;
    ctx.imageSmoothingEnabled = false; cam.ready = false;
    if (base) render(0);                                      // setting the size clears the canvas; do not flash
  }

  // ---------------------------------------------------------------- pictures
  let atlas, base, water = [];
  function put(c, key, x, y, flip) {
    const f = F[key]; if (!f) throw new Error(`no frame ${key}`);
    const [sx, sy, w, h, ax, ay] = f;
    if (!flip) return c.drawImage(atlas, sx, sy, w, h, x - ax, y - ay, w, h);
    c.save(); c.translate(x, 0); c.scale(-1, 1); c.drawImage(atlas, sx, sy, w, h, -ax, y - ay, w, h); c.restore();
  }
  const ANIM = { campfire: [4, 120], fountain: [4, 130], cat: [3, 260] };
  const still = (n) => (`${n}-a` in F ? `${n}-a` : `${n}-0`);
  function anim(n) {
    const a = ANIM[n]; if (!a || calm()) return still(n);
    const t = Math.floor(time * 1000 / a[1]);
    if (n === "cat") return `cat-${[0, 0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 1, 2, 1][t % 14]}`;
    return `${n}-${t % a[0]}`;
  }

  /** Sea: distance to shore gives shallow bands and foam; a few frames give the shimmer. */
  function makeWater(ground) {
    const px = ground.getContext("2d").getImageData(0, 0, W, H).data, N = W * H, d = new Float32Array(N);
    for (let i = 0; i < N; i++) d[i] = px[i * 4 + 3] ? 0 : 999;
    const at = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? 999 : d[y * W + x]);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x; if (d[i]) d[i] = Math.min(d[i], at(x - 1, y) + 1, at(x, y - 1) + 1, at(x - 1, y - 1) + 1.41, at(x + 1, y - 1) + 1.41); }
    for (let y = H - 1; y >= 0; y--) for (let x = W - 1; x >= 0; x--) { const i = y * W + x; if (d[i]) d[i] = Math.min(d[i], at(x + 1, y) + 1, at(x, y + 1) + 1, at(x + 1, y + 1) + 1.41, at(x - 1, y + 1) + 1.41); }
    const rgb = (h) => 0xff000000 | parseInt(h.slice(5, 7) + h.slice(3, 5) + h.slice(1, 3), 16);
    const [deep, mid, light, pale, foam, glint] = ["#2a6cab", "#3380ba", "#45a0cb", "#6cc4d8", "#e4f8f2", "#5aaed6"].map(rgb);
    const hash = (x, y) => { let n = Math.imul(x, 374761393) ^ Math.imul(y, 668265263); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; };
    const frames = calm() ? 1 : 8, out = [];
    const paint = (f) => {
      const c = make(W, H), g = c.getContext("2d"), im = g.createImageData(W, H), p = new Uint32Array(im.data.buffer), ph = f / 8 * Math.PI * 2;
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
        const i = y * W + x, q = d[i]; if (!q) continue;
        const w = Math.sin(x / 9 + 1.7 * Math.sin(y / 13)) + Math.sin(y / 7 + x / 21), e = q + w * 1.6;
        let c0 = e < 6 ? pale : e < 15 ? light : e < 34 ? mid : deep;
        const wave = 5.5 + 1.6 * Math.sin(ph + x / 40 + y / 33);
        if (q <= 1.9 + .8 * Math.sin(ph + x / 11 + y / 9)) c0 = foam;
        else if (Math.abs(q - wave) < .55 && Math.sin(x / 6 + y / 5.3 + ph * .0) > -.1) c0 = foam;
        p[i] = c0;
      }
      for (let cy = 0; cy < H; cy += 14) for (let cx = 0; cx < W; cx += 22) {   // little wave dashes that come and go
        const r = hash(cx, cy); if (r > .62) continue;
        const t = (f / 8 + r * 7.3) % 1, len = Math.round(7 * Math.sin(Math.PI * t)), x0 = cx + Math.floor(hash(cy, cx) * 13), y0 = cy + Math.floor(r * 17);
        for (let k = 0; k < len; k++) { const x = x0 + k - (len >> 1) + 4, i = y0 * W + x; if (x >= 0 && x < W && y0 < H && d[i] > 9) { p[i] = d[i] < 30 ? pale : glint; if (k > 1 && k < len - 2 && y0) p[i - W] = d[i] < 30 ? pale : glint; } }
      }
      g.putImageData(im, 0, 0); return c;
    };
    out.push(paint(0));
    const more = (f) => { if (f >= frames) return; out[f] = paint(f); setTimeout(() => more(f + 1), 0); };
    setTimeout(() => more(1), 60);
    return out;
  }

  const flat = WORLD.objects.filter((o) => o[4] === 2), tall = WORLD.objects.filter((o) => o[4] !== 2).sort((a, b) => a[2] - b[2]);
  const NOSHADOW = new Set(["tuft", "tuftlet", "fpink", "fgold", "fblue", "reeds"]);
  function shadow(c, x, y, rx, ry) { for (let j = -ry; j <= ry; j++) { const h = Math.round(rx * Math.sqrt(1 - (j / (ry + .5)) ** 2)); c.fillRect(Math.round(x) - h, Math.round(y) + j, h * 2, 1); } }
  function makeBase(ground) {
    base = make(W, H); const c = base.getContext("2d"); c.drawImage(ground, 0, 0);
    c.fillStyle = "#163a5a55";
    for (const [n, x, y] of flat) if (n.startsWith("bridge") || n === "pier") { const f = F[still(n)]; c.fillRect(x - f[4] + 3, y - f[5] + 6, f[2], f[3] - 2); }
    for (const [n, x, y, fl] of flat) put(c, still(n), x, y, fl);
    c.fillStyle = "#1b2a4a44";
    for (const [n, x, y, , , w] of tall) {
      if (NOSHADOW.has(n)) continue;
      if (n === "boat") continue;
      if (byId[n]) { c.beginPath(); c.moveTo(x + w / 2, y - 40); c.lineTo(x + w / 2 + 16, y - 26); c.lineTo(x + w / 2 + 16, y + 4); c.lineTo(x - w / 2 + 8, y + 4); c.lineTo(x - w / 2, y); c.lineTo(x + w / 2, y); c.fill(); continue; }
      const f = F[still(n)], big = f[2] > 24 && f[3] > 36;
      shadow(c, x + (big ? 5 : 2), y - (big ? 1 : 2), Math.round(big ? f[2] * .36 : Math.max(5, w * .6)), big ? 5 : 3);
    }
  }

  // ---------------------------------------------------------------- moving details on the houses
  const series = (() => { let s = 5, v = 18; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; return Array.from({ length: 46 }, () => { const o = v, c = Math.max(6, Math.min(29, o + (r() - .47) * 11)); v = c; return [o, c, Math.min(33, Math.max(o, c) + r() * 4), Math.max(2, Math.min(o, c) - r() * 4)]; }); })();
  const DECOR = {
    barreplay(x, y) {                                          // made-up candles replaying one by one
      const n = calm() ? 30 : 8 + Math.floor(time * 2.4) % 40, shown = Math.min(n, 11), from = Math.max(0, n - 11);
      // screen area is 60 x 34 px, 28..87 across and 20..53 down in the drawing
      const ox = x - 58 + 28, oy = y - 107 + 20;
      for (let i = 0; i < shown; i++) {
        const [o, c, hi, lo] = series[(from + i) % series.length], up = c >= o, cx = ox + 1 + i * 5;
        ctx.fillStyle = up ? "#6fdc96" : "#e2604d";
        ctx.fillRect(cx + 1, Math.round(oy + 34 - hi), 1, Math.max(1, Math.round(hi - lo)));
        ctx.fillRect(cx, Math.round(oy + 34 - Math.max(o, c)), 3, Math.max(1, Math.round(Math.abs(c - o))));
      }
      ctx.fillStyle = "#fbd864"; for (let j = 0; j < 34; j += 3) ctx.fillRect(ox + 1 + shown * 5, oy + j, 1, 2);
    },
    sharewise(x, y) { smoke(x + 35, y - 94, 1, "#fbf0d2", "#ecd6ac"); },
    taskflow(x, y) { for (const [dx, o] of [[-33, 0], [29, 2]]) put(ctx, `flag-${calm() ? 0 : (Math.floor(time * 1000 / 140) + o) % 4}`, x + dx, y - 93); },
    timecamp(x, y) {                                           // real local time
      const d = new Date(), m = d.getMinutes() / 60, h = (d.getHours() % 12 + m) / 12, cx = x, cy = y - 66;
      const hand = (t, len, col, w) => { ctx.fillStyle = col; const a = t * Math.PI * 2; for (let k = -1; k <= len; k += .5) ctx.fillRect(Math.round(cx - .5 + Math.sin(a) * k), Math.round(cy - .5 - Math.cos(a) * k), w, w); };
      hand(m, 10, "#5f6080", 1); hand(h, 6, "#231b33", 2); ctx.fillStyle = "#b83b48"; ctx.fillRect(cx - 1, cy - 1, 2, 2);
    },
    campfire(x, y) { smoke(x, y - 20, 2, "#b6bac9", "#8a8da6"); },
    fountain(x, y) { put(ctx, `jet-${calm() ? 0 : Math.floor(time * 1000 / 130) % 4}`, x, y); },
  };
  function smoke(x, y, seed, a, b) {
    for (let i = 0; i < 4; i++) {
      const t = calm() ? (i + .5) / 4 : ((time * .24 + i / 4 + seed * .13) % 1), r = 1.6 + t * 3.4 * (1 - Math.max(0, t - .7) * 3), px = x + Math.sin(t * 5 + seed + i) * 2 + t * 13;
      if (r < .8) continue;
      ctx.fillStyle = t < .5 ? a : b; shadow(ctx, px, y - t * 40, Math.round(r), Math.max(1, Math.round(r * .8)));
    }
  }

  // name plates: a tiny hand-drawn alphabet, only the letters the names need
  const GL = { B: "####.|#...#|####.|#...#|#...#|####.", R: "####.|#...#|#...#|####.|#..#.|#...#", S: ".####|#....|.###.|....#|....#|####.", T: "#####|..#..|..#..|..#..|..#..|..#..", F: "#####|#....|####.|#....|#....|#....", C: ".####|#....|#....|#....|#....|.####",
    a: "....|.##.|...#|.###|#..#|.###", c: "....|....|.##.|#...|#...|.##.", e: "....|.##.|#..#|####|#...|.###", h: "#...|#...|###.|#..#|#..#|#..#", i: "#|.|#|#|#|#", k: "#...|#..#|#.#.|##..|#.#.|#..#", l: "#|#|#|#|#|#", m: ".....|.....|####.|#.#.#|#.#.#|#.#.#",
    n: "....|....|###.|#..#|#..#|#..#", o: "....|....|.##.|#..#|#..#|.##.", p: "....|....|###.|#..#|#..#|###.|#...|#...", r: "...|...|#.#|##.|#..|#..", s: "...|...|.##|##.|..#|##.", w: ".....|.....|#.#.#|#.#.#|#.#.#|.#.#.", y: "....|....|#..#|#..#|#..#|.###|...#|.##.", " ": "..|..|..|..|..|.." };
  const plates = {};
  function plate(id) {
    if (plates[id]) return plates[id];
    const g = [...byId[id].name].map((ch) => (GL[ch] || GL.o).split("|")), w = g.reduce((n, r) => n + r[0].length + 1, -1) + 10, c = make(w, 15), k = c.getContext("2d");
    k.fillStyle = "#231b33"; k.fillRect(1, 0, w - 2, 15); k.fillRect(0, 1, w, 13); k.fillStyle = "#fbf0d2"; k.fillRect(1, 1, w - 2, 12); k.fillStyle = "#ecd6ac"; k.fillRect(1, 12, w - 2, 2);
    let x = 5; k.fillStyle = "#3d2a5c";
    for (const r of g) { r.forEach((row, j) => [...row].forEach((b, i) => b === "#" && k.fillRect(x + i, 3 + j, 1, 1))); x += r[0].length + 1; }
    return (plates[id] = c);
  }

  // ---------------------------------------------------------------- draw
  function heroFrame() {
    const d = hero.dir === "left" ? "right" : hero.dir;
    if (hero.walking || hero.idle < .06 && hero.dist) return `hero-${d}-${Math.floor(hero.dist) % 8}`;
    if (calm()) return `hero-${d}-idle0`;
    const t = hero.idle % 3.4;
    if (t > 3.25 && d !== "up") return `hero-${d}-blink`;
    return `hero-${d}-idle${Math.floor(hero.idle / .55) % 2}`;
  }
  function drawFx(back) { for (const e of fx) if (e.back === back) put(ctx, `${e.kind}-${Math.min(FX[e.kind].n - 1, Math.floor(e.t * 1000 / FX[e.kind].ms))}`, Math.round(e.x), Math.round(e.y)); }
  const seen = (n, x, y) => { const f = F[still(n)]; return x + 60 > cam.x && x - 80 < cam.x + vw && y + 30 > cam.y && y - f[5] - 50 < cam.y + vh; };

  function render(dt) {
    const tx = Math.max(0, Math.min(W - vw, hero.x - vw / 2)), ty = Math.max(0, Math.min(H - vh, hero.y - 14 - vh / 2));
    const k = cam.ready && !calm() ? 1 - Math.exp(-dt * 9) : 1;
    cam.fx = cam.ready ? cam.fx + (tx - cam.fx) * k : tx; cam.fy = cam.ready ? cam.fy + (ty - cam.fy) * k : ty; cam.ready = true;
    cam.x = Math.round(cam.fx); cam.y = Math.round(cam.fy);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    const wf = water[calm() ? 0 : Math.floor(time * 5) % water.length] || water[0];
    ctx.drawImage(wf, cam.x, cam.y, vw, vh, 0, 0, vw, vh);
    ctx.drawImage(base, cam.x, cam.y, vw, vh, 0, 0, vw, vh);
    ctx.setTransform(1, 0, 0, 1, -cam.x, -cam.y);
    // duck paddling round the pond
    const a = calm() ? .8 : time * .22, dx = 598 + Math.cos(a) * 27, dy = 340 + Math.sin(a) * 11;
    ctx.fillStyle = "#b8ebee"; ctx.fillRect(Math.round(dx) - 8, Math.round(dy), 16, 1); if (!calm()) ctx.fillRect(Math.round(dx + Math.sin(a) * 13) - 3, Math.round(dy) + 2, 6, 1);
    put(ctx, `duck-${calm() ? 0 : Math.floor(time * 2.4) % 2}`, Math.round(dx), Math.round(dy), Math.sin(a) > 0);
    drawFx(true);
    ctx.fillStyle = "#1b2a4a55"; shadow(ctx, hero.x, hero.y, 7, 2);
    let done = false; const hx = Math.round(hero.x), hy = Math.round(hero.y);
    const me = () => { put(ctx, heroFrame(), hx, hy + 1, hero.dir === "left"); done = true; };
    for (const [n, x, y, fl, t] of tall) {
      if (!done && y > hero.y) me();
      if (!seen(n, x, y)) continue;
      const f = F[still(n)], hides = t === 1 && y > hero.y && hy - 20 > y - f[5] && Math.abs(hx - x) < f[2] / 2 + 2 && hy - 24 < y - 6 && y - hy > 5;
      if (hides) ctx.globalAlpha = .55;
      const by = n === "boat" && !calm() ? Math.round(Math.sin(time * 1.6)) : 0;
      put(ctx, anim(n), x, y + by, fl); DECOR[n]?.(x, y);
      ctx.globalAlpha = 1;
    }
    if (!done) me();
    drawFx(false);
    if (!calm()) {
      for (let i = 0; i < 5; i++) {                            // butterflies over the flowers
        const [bx, by] = [[404, 372], [505, 256], [330, 240], [700, 270], [640, 484]][i], t = time * .5 + i * 9;
        put(ctx, `butterfly-${i % 2 ? "y" : "w"}${Math.floor(time * 8 + i) % 2}`, Math.round(bx + Math.sin(t) * 22 + Math.sin(t * 2.3) * 8), Math.round(by + Math.cos(t * 1.4) * 12 - 8));
      }
      for (let i = 0; i < 2; i++) {                            // gulls crossing
        const t = (time * 26 + i * 640) % (W + 200) - 100, gy = 70 + i * 420 + Math.sin(time * .7 + i) * 12, x = i ? W - t : t;
        ctx.fillStyle = "#1b2a4a33"; ctx.fillRect(Math.round(x) - 5, Math.round(gy) + 46, 10, 2);
        put(ctx, `gull-${Math.sin(time * 1.1 + i * 2) > .2 ? Math.floor(time * 5) % 2 : 0}`, Math.round(x), Math.round(gy));
      }
    }
    for (const id of Object.keys(WORLD.doors)) {
      const o = tall.find((q) => q[0] === id), p = plate(id), f = F[`${id}-a`], bob = near === id && !calm() ? Math.round(Math.sin(time * 5)) : 0;
      ctx.drawImage(p, Math.round(o[1] - p.width / 2), o[2] - f[5] - 19 + bob - (id === "taskflow" ? 21 : 0));
    }
  }

  // ---------------------------------------------------------------- run
  let last = 0, acc = 0, paused = false;
  function loop(now) {
    const dt = Math.min(.1, (now - last) / 1000 || 0); last = now;
    if (!paused) { acc += dt; while (acc >= 1 / 60) { step(1 / 60); acc -= 1 / 60; } render(dt); }
    requestAnimationFrame(loop);
  }
  Promise.all([load(GROUND), load(ATLAS)]).then(([g, a]) => {
    atlas = a; const ground = make(W, H); ground.getContext("2d", { willReadFrequently: true }).drawImage(g, 0, 0);
    makeBase(ground); water = makeWater(ground);
    motion.addEventListener("change", () => { water = makeWater(ground); });
    new ResizeObserver(resize).observe(stage); resize();
    if (matchMedia("(pointer: coarse)").matches) hint.textContent = "Drag anywhere to walk";
    stage.classList.add("ready");
    requestAnimationFrame(loop);
    // for check.mjs only (open the page with #check): read the state, or run the clock faster than real time
    if (location.hash === "#check") window.__island = { hero, cam, view: () => [vw, vh], blocked, doors: WORLD.doors, near: () => near, water: () => water.length, pause: (v) => { paused = v; }, hold: (keys) => { input.keys.clear(); for (const k of keys) input.keys.add(k); }, step: () => step(1 / 60), draw: () => render(1 / 60) };
  });
})();
