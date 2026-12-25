'use strict';
/* Landing page sky: a giant planet rises from the bottom and five small ones above it are the subject menu.
   page.js fires "sub" when a subject is chosen. Surfaces come from planets.js, drawing helpers from sim.js. */
{
const cv = document.getElementById('hero'), space = cv.parentNode, arc = document.getElementById('arc'), subs = [...arc.querySelectorAll('.sub')], calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
// planet number in planets.js, glow colour, first longitude shown (1 = once round)
const LOOK = {fizik: [4, '255,205,150', .1], kimya: [1, '255,214,130', .3], dunya: [2, '96,170,255', .75], biyoloji: [3, '255,140,90', .2], matematik: [7, '90,140,255', .45]};
let u, R = 0, gx, gy, sky, scale, now = null, old = null, fade = 1, whirl = 0, rise = calm ? 1 : 0, sink = 0, seen = true, last = 0, time = 0, tick = 0, meteor = null, wait = 3, mx = 0, ox = 0, grab = null, dirty = true, width = 0, tall = 0;
const minis = subs.map(b => { const c = b.querySelector('canvas'), l = LOOK[b.dataset.sub]; c.width = c.height = 150; return {ctx: c.getContext('2d'), ball: Globe.make(l[0], 150), i: l[0], turn: l[2]}; });
const glint = [...Array(50)].map(() => [Math.random(), Math.random(), rnd(.7, 1.7), rnd(0, 6), rnd(.8, 2.4)]);
const giant = s => { const l = LOOK[s], n = Math.min(760, Math.ceil(R * 2 * scale)); return {s, i: l[0], glow: l[1], turn: l[2], ball: Globe.make(l[0], n, clamp((H - 60 - gy + R) / (2 * R), .2, 1), .6), done: false}; };
function size() {
  const box = space.getBoundingClientRect(), a = arc.getBoundingClientRect(), d = Math.min(1.5, devicePixelRatio || 1), w = box.width, small = w < 760; if (!w || w === width && tall === innerHeight) return; width = w; tall = innerHeight;
  const top = a.top - box.top, ah = space.classList.contains('seek') && arc.dataset.h ? +arc.dataset.h : a.height, mini = small ? 50 : 78; arc.dataset.h = ah; W = w; R = small ? W * .92 : Math.min(W * .43, 600); H = Math.round(top + ah + (small ? 190 : 330)); u = small ? .8 : 1;
  cv.style.height = H + 'px'; cv.width = W * d; cv.height = H * d; g = cv.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); scale = Math.min(d, small ? 1.3 : 1);
  // five small planets on an arc that follows the giant one
  const r = R + mini / 2 + (small ? 20 : 30), y0 = 30 + mini / 2, most = Math.min(.8, Math.asin((W / 2 - mini / 2 - (small ? 15 : 10)) / r)); gx = W / 2; gy = top + y0 + r;
  subs.forEach((b, i) => { const t = (i - 2) / 2 * most; b.style.left = W / 2 + Math.sin(t) * r + 'px'; b.style.top = y0 + r - Math.cos(t) * r + 'px'; });
  if (!sky) { sky = document.createElement('canvas'); sky.className = 'sky'; cv.before(sky); } sky.style.height = H + 'px'; sky.width = cv.width; sky.height = cv.height; const main = g; g = sky.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.fillStyle = '#070a1c'; g.fillRect(0, 0, W, H);
  [[.12, .1, .5, '24,70,150,.34'], [.9, .25, .45, '16,96,120,.24']].forEach(q => { const m = Math.max(W, H) * q[2], n = g.createRadialGradient(q[0] * W, q[1] * H, 0, q[0] * W, q[1] * H, m); n.addColorStop(0, `rgba(${q[3]})`); n.addColorStop(1, 'rgba(7,10,28,0)'); g.fillStyle = n; g.fillRect(0, 0, W, H); });
  let k = 7; const rn = () => (k = k * 16807 % 2147483647) / 2147483647; for (let i = 0; i < W * H / 2600; i++) { const m = rn() ** 5; cir(rn() * W, rn() * H, .45 + m * 1.5, `rgba(${rn() < .2 ? '255,222,180' : '215,228,255'},${.2 + rn() * .5 + m * .25})`); }
  g = main; if (now) { const t = now.turn; now = giant(now.s); now.turn = t; } old = null; fade = 1; draw(true);
}
function body(q, y, alpha, all) {
  const m = Globe.load(q.i, true) || Globe.load(q.i); if (!m) return; if (q.m !== m) { q.m = m; q.done = false; }
  if (all || !q.done || tick % (whirl > .04 || grab ? 2 : 4) === 0) { q.ball.paint(m, q.turn, .3, -.9, .32, true); q.done = true; }
  g.globalAlpha = alpha; const x = gx + ox, l = g.createRadialGradient(x, y, R * .97, x, y, R * 1.3); l.addColorStop(0, `rgba(${q.glow},.62)`); l.addColorStop(.12, `rgba(${q.glow},.26)`); l.addColorStop(.45, `rgba(${q.glow},.07)`); l.addColorStop(1, `rgba(${q.glow},0)`); cir(x, y, R * 1.3, l);
  g.drawImage(q.ball.cv, x - R, y - R, R * 2, R * 2 * q.ball.rows / q.ball.n); g.globalAlpha = 1;
}
function draw(all) {
  if (!sky) return; tick++; g.clearRect(0, 0, W, H);
  if (!calm) glint.forEach(q => cir(q[0] * W, q[1] * H, q[2], `rgba(225,235,255,${.75 * Math.max(0, Math.sin(time * q[4] + q[3])) ** 3})`));
  if (meteor) { const q = meteor, k = Math.sin(clamp(q[4] / .9, 0, 1) * Math.PI), tx = q[0] - q[2] * .2, ty = q[1] - q[3] * .2, l = g.createLinearGradient(q[0], q[1], tx, ty); l.addColorStop(0, `rgba(255,255,255,${k})`); l.addColorStop(1, 'rgba(160,200,255,0)'); ln([[q[0], q[1]], [tx, ty]], l, 2.2); }
  const y = gy + (1 - (1 - (1 - rise) ** 4)) * R * .7 + sink * R * .9; if (old) body(old, y, 1, all); if (now) body(now, y, old ? fade : 1, all);
  // the lower half melts into the page, so the simulations can sit on it
  const f = g.createLinearGradient(0, H - (W < 760 ? 270 : 470), 0, H); f.addColorStop(0, 'rgba(7,10,28,0)'); f.addColorStop(.38, 'rgba(7,10,28,.62)'); f.addColorStop(.72, 'rgba(7,10,28,.93)'); f.addColorStop(1, '#070a1c'); g.fillStyle = f; g.fillRect(0, 0, W, H);
  minis.forEach((q, i) => { if (!all && tick % 5 !== i) return; q.ball.paint(Globe.load(q.i) || Globe.plain(q.i, '#7c86a8'), q.turn + time * .03, .3, -.75, .6); q.ctx.clearRect(0, 0, 150, 150); q.ctx.drawImage(q.ball.cv, 0, 0); });
}
document.addEventListener('sub', e => { if (now && now.s === e.detail) return; if (!R) { return; } const first = !now; old = calm || first ? null : now; now = giant(e.detail); fade = old ? 0 : 1; whirl = first ? .25 : .55; if (calm) draw(true); });
document.addEventListener('seek', e => { sink = calm ? +e.detail : sink; grab = null; dirty = e.detail; if (calm) draw(true); }); dirty = false;
// drag the giant planet to turn it
space.addEventListener('pointerdown', e => { if (e.target !== cv || !now) return; grab = [e.clientX, now.turn]; cv.setPointerCapture(e.pointerId); whirl = 0; });
space.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') mx = .5 - e.clientX / W; if (grab) { now.turn = grab[1] + (e.clientX - grab[0]) / R * .16; if (calm) draw(true); } });
['pointerup', 'pointercancel'].forEach(n => space.addEventListener(n, () => { grab = null; }));
const loop = n => {
  requestAnimationFrame(loop); const d = Math.min(.09, (n - last) / 1000 || 0); last = n; if (!seen || document.hidden || calm) return; time += d; rise = Math.min(1, rise + d / 1.6); sink += ((dirty ? 1 : 0) - sink) * (1 - Math.exp(-d * 6)); ox += (mx * 26 - ox) * (1 - Math.exp(-d * 4));
  whirl *= Math.exp(-d * 2.6); if (now && !grab) now.turn += d * (.0035 + whirl * .55); if (old) { old.turn += d * whirl * .55; fade = Math.min(1, fade + d / .7); if (fade === 1) old = null; }
  if (meteor) { meteor[0] += meteor[2] * d; meteor[1] += meteor[3] * d; meteor[4] += d; if (meteor[4] > .9) meteor = null; } else if ((wait -= d) < 0) { wait = rnd(4, 9); meteor = [rnd(.05, .75) * W, rnd(.03, .25) * H, rnd(420, 620), rnd(150, 260), 0]; }
  draw(); };
if (calm) document.addEventListener('surface', () => draw(true));
size(); new ResizeObserver(size).observe(space); addEventListener('resize', size); new IntersectionObserver(e => { seen = e[0].isIntersecting; }).observe(cv); requestAnimationFrame(loop);
}
