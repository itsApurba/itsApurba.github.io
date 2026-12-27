// Real-Chrome checks: node world-art/check.mjs <url> <keys|touch|walls|a11y> [screenshot folder]
import { mkdir, writeFile } from "node:fs/promises";
import { open, sleep } from "./cdp.mjs";
const [url, mode, shots] = process.argv.slice(2);
const ok = (name, pass, more = "") => { console.log(`${pass ? "PASS" : "FAIL"} ${mode}: ${name} ${more}`); if (!pass) process.exitCode = 1; };
const HOUSES = ["taskflow", "barreplay", "sharewise", "timecamp"];
// shortest clear route on the game's own blocked cells, as straight segments
const PLAN = `(tx,ty)=>{const S=4,I=__island,W=240,H=160,b=new Uint8Array(W*H),c=new Uint8Array(W*H);
for(let y=0;y<H;y++)for(let x=0;x<W;x++)b[y*W+x]=I.blocked(x*S,y*S)?1:0;
for(let y=2;y<H-2;y++)for(let x=2;x<W-2;x++){let n=0;for(let j=-2;j<3;j++)for(let i=-2;i<3;i++)n|=b[(y+j)*W+x+i];c[y*W+x]=n}
const s=Math.round(I.hero.y/S)*W+Math.round(I.hero.x/S),g=Math.round(ty/S)*W+Math.round(tx/S),D=new Float64Array(W*H*4).fill(1e9),P=new Int32Array(W*H*4).fill(-1),q=[];
const push=(k,d)=>{let i=q.length;q.push([d,k]);while(i){const p=(i-1)>>1;if(q[p][0]<=q[i][0])break;[q[p],q[i]]=[q[i],q[p]];i=p}};
const pop=()=>{const r=q[0],l=q.pop();if(q.length){q[0]=l;let i=0;for(;;){let m=i*2+1;if(m>=q.length)break;if(m+1<q.length&&q[m+1][0]<q[m][0])m++;if(q[i][0]<=q[m][0])break;[q[i],q[m]]=[q[m],q[i]];i=m}}return r};
const V=[1,-1,W,-W];for(let k=0;k<4;k++){D[s*4+k]=0;push(s*4+k,0)}let e=-1;
while(q.length){const[d,k]=pop();if(d>D[k])continue;const n=k>>2,o=k&3;if(n===g){e=k;break}for(let v=0;v<4;v++){const m=n+V[v];if(b[m])continue;const z=d+1+(c[m]?6:0)+(v!==o?8:0),t=m*4+v;if(z<D[t]){D[t]=z;P[t]=k;push(t,z)}}}
if(e<0)return null;const r=[];for(let k=e;k>=0;k=P[k])r.push(k);r.reverse();const out=[];for(const k of r){const n=k>>2,o=k&3,p=[n%W*S,(n/W|0)*S];const l=out.at(-1);if(l&&l.o===o){l.p=p}else out.push({o,p})}return out.map(z=>[z.o,...z.p])}`;
const o = { keys: { w: 1440, h: 900 }, touch: { w: 390, h: 844, dpr: 3, touch: true }, walls: { w: 1280, h: 720 }, a11y: { w: 1280, h: 720, reduced: true } }[mode];
const p = await open(url + "#check", o);
const limit = setTimeout(() => { ok("finished in time", false); p.close(); process.exit(1); }, 100000);
try {
  await p.ready();
  const pos = () => p.js("[__island.hero.x,__island.hero.y,__island.near()]");
  if (shots) await mkdir(shots, { recursive: true });
  const save = async (n, clip) => shots && writeFile(`${shots}/${n}.png`, await p.shot(clip));
  // watch every drawn frame: the hero must never stand in a blocked cell
  await p.js("window.bad=0;(function w(){if(__island.blocked(__island.hero.x,__island.hero.y))bad++;requestAnimationFrame(w)})()");

  if (mode === "keys" || mode === "touch") {
    const T = { x: 195, y: 560 };
    const touch = (type, x, y) => p.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x, y, id: 1 }] });
    const CODE = ["ArrowRight", "ArrowLeft", "KeyS", "KeyW"], DIR = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    for (const h of HOUSES) {
      const [x, y] = await p.js(`__island.doors.${h}`), plan = await p.js(`(${PLAN})(${x},${y})`);
      if (!plan) { ok(`${h} reachable`, false); continue; }
      if (mode === "touch") await touch("touchStart", T.x, T.y);
      for (const [d, tx, ty] of plan) {
        const i = d < 2 ? 0 : 1, goal = d < 2 ? tx : ty, s = d % 2 ? -1 : 1;
        if (mode === "keys") await p.key("keyDown", CODE[d]); else await touch("touchMove", T.x + DIR[d][0] * 40, T.y + DIR[d][1] * 40);
        for (let n = 0; n < 700; n++) { const q = await pos(); if ((goal - q[i]) * s <= 1) break; await sleep(8); }
        if (mode === "keys") await p.key("keyUp", CODE[d]);
      }
      if (mode === "touch") await touch("touchEnd");
      await sleep(500);
      const q = await pos(), c = await p.js("(()=>{const c=document.getElementById('card'),r=c.getBoundingClientRect(),t=c.querySelector('a').getBoundingClientRect(),s=document.getElementById('stage').getBoundingClientRect();return{open:!c.hidden,id:c.dataset.project,title:c.querySelector('h2').textContent,line:c.querySelector('p').textContent,href:c.querySelector('a').href,inside:r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=s.bottom,hit:document.elementFromPoint(t.x+t.width/2,t.y+t.height/2)?.closest('a')===c.querySelector('a')}})()");
      ok(`${h} walked to, card opens and its link is clickable`, q[2] === h && c.open && c.id === h && c.inside && c.hit, JSON.stringify([c.title, c.line, c.href]));
      await save(`${mode}-${h}`);
    }
  }
  if (mode === "walls") {
    // 1) from every free cell, push in 8 directions; 2) long random walks. All through the game's own step().
    const r = await p.js(`(()=>{const I=__island,K=[['r'],['l'],['d'],['u'],['r','d'],['l','d'],['r','u'],['l','u']];I.pause(true);let n=0,bad=0,seen=new Set,near={};
      const flood=[[I.hero.x,I.hero.y]],has=new Set;const S=8;const start=[Math.round(I.hero.x/S),Math.round(I.hero.y/S)];const q=[start];has.add(start+'');
      while(q.length){const[x,y]=q.pop();for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const k=[x+a,y+b];if(has.has(k+'')||I.blocked(k[0]*S,k[1]*S))continue;has.add(k+'');q.push(k)}}
      const tick=(c,keys)=>{I.hold(keys);for(let i=0;i<c;i++){I.step();n++;if(I.blocked(I.hero.x,I.hero.y))bad++}};
      const cells=[...has].map(k=>k.split(',').map(Number));
      for(let i=0;i<cells.length;i+=9){const[x,y]=cells[i];for(const k of K){I.hero.x=x*S;I.hero.y=y*S;tick(10,k)}}
      const d=I.doors;for(const h in d){for(let a=0;a<24;a++)for(const k of K){const x=d[h][0]+Math.cos(a/24*6.283)*70,y=d[h][1]-32+Math.sin(a/24*6.283)*46;if(I.blocked(x,y))continue;I.hero.x=x;I.hero.y=y;tick(60,k)}}
      I.hold([]);I.pause(false);return{cells:cells.length,steps:n,bad}})()`);
    ok("never inside a house, prop or water while pushing", r.bad === 0 && r.steps > 20000, JSON.stringify(r));
    // independent of the grid: compare feet with what is painted (transparent ground = water) and with house walls
    const w = await p.js(`(async()=>{const I=__island;const im=new Image;im.src=GROUND;await im.decode();const c=document.createElement('canvas');c.width=960;c.height=640;const g=c.getContext('2d');g.drawImage(im,0,0);const d=g.getImageData(0,0,960,640).data;
      const deck=(x,y)=>WORLD.objects.some(([n,ox,oy])=>{if(!/^(bridge|pier)/.test(n))return 0;const f=WORLD.frames[n+'-a'];return x>=ox-f[4]&&x<=ox-f[4]+f[2]&&y>=oy-f[5]&&y<=oy-f[5]+f[3]});
      let wet=0,wall=0,free=0;for(let y=2;y<638;y+=2)for(let x=2;x<958;x+=2){if(I.blocked(x,y))continue;free++;if(!d[(y*960+x)*4+3]&&!deck(x,y))wet++;for(const h in I.doors){const[X,Y]=[I.doors[h][0],I.doors[h][1]-13],o=WORLD.objects.find(q=>q[0]===h);if(Math.abs(x-X)<o[5]/2&&y<Y&&y>Y-28)wall++}}return{free,wet,wall}})()`);
    ok("no walkable spot over open water or in a house wall", w.wet === 0 && w.wall === 0, JSON.stringify(w));
    // enough of a full-island picture for the report
    if (shots) { await p.js("__island.pause(false)"); }
  }
  if (mode === "a11y") {
    ok("reduced motion: one still water frame", await p.js("__island.water()") === 1);
    const snap = () => p.js("document.getElementById('world').toDataURL()");
    await p.js("__island.hero.x=664;__island.hero.y=246;0"); await sleep(600);
    const a = await snap(); await sleep(900); ok("reduced motion: nothing moves while standing still", a === await snap());
    await p.js("document.getElementById('world').focus()");
    await p.key("keyDown", "Enter"); await p.key("keyUp", "Enter");
    ok("Enter moves focus to the card link", await p.js("document.activeElement.getAttribute('aria-label')") === "Open Sharewise, new tab");
    await p.key("keyDown", "Escape"); await p.key("keyUp", "Escape");
    ok("Escape closes the card and returns focus", await p.js("document.getElementById('card').hidden && document.activeElement.id") === "world");
    await p.js("__island.hero.x=456;__island.hero.y=372;0"); await sleep(200);
    await p.js("document.getElementById('projects').scrollIntoView()"); await sleep(200);
    const y0 = await p.js("[scrollY,__island.hero.y]"); await p.js("document.querySelector('#projects li a').focus()");
    await p.key("keyDown", "ArrowUp"); await sleep(400); await p.key("keyUp", "ArrowUp");
    const y1 = await p.js("[scrollY,__island.hero.y]"); ok("arrow keys leave the hero alone in the list", y0[1] === y1[1], JSON.stringify([y0, y1]));
    const list = await p.js("[...document.querySelectorAll('#projects li')].map(l=>[l.querySelector('a').textContent,l.querySelector('p').textContent,l.querySelector('a').href])");
    ok("list has the four projects", list.length === 4, JSON.stringify(list));
    await save("list");
  }
  ok("hero never seen inside a blocked cell", await p.js("bad") === 0);
  ok("no console errors", p.log.errors.length === 0, p.log.errors.join(" | "));
  ok("only the page itself is requested", p.log.requests.length === 1, p.log.requests.slice(1).join(" "));
} catch (e) { ok("ran", false, e.stack); } finally { clearTimeout(limit); p.close(); }
