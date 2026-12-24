'use strict';
/* Shared simulation engine: canvas sizing, controls, pointer input, play loop, drawing helpers. */
const C = {n:'#12204a',b:'#2f6bff',r:'#f0573a',y:'#f2b233',g:'#23a565',t:'#12a3b4',k:'#8b97b5',l:'#d5deee',w:'#ffffff'};
let W = 900, H = 500, g, p = {}, t = 0;
const TAU = Math.PI * 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), rnd = (a, b) => a + Math.random() * (b - a);
const isTr = () => document.documentElement.lang !== 'en', T = (a, b) => isTr() ? a : b;
const nf = (v, d = 1) => { if (!isFinite(v)) return '∞'; if (Math.abs(v) < .5 * 10 ** -d) v = 0; return v.toLocaleString(isTr() ? 'tr-TR' : 'en-GB', {minimumFractionDigits: d, maximumFractionDigits: d}).replace('-', '−'); };
const cir = (x, y, r, f, s, w = 2) => { g.beginPath(); g.arc(x, y, Math.max(0, r), 0, TAU); if (f) { g.fillStyle = f; g.fill(); } if (s) { g.strokeStyle = s; g.lineWidth = w; g.stroke(); } };
const ln = (pts, c, w = 2, dash) => { g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.strokeStyle = c; g.lineWidth = w; g.lineJoin = g.lineCap = 'round'; g.setLineDash(dash || []); g.stroke(); g.setLineDash([]); };
const poly = (pts, f) => { g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = f; g.fill(); };
const box = (x, y, w, h, f, r = 0, s, lw = 2) => { g.beginPath(); g.roundRect(x, y, w, h, r); if (f) { g.fillStyle = f; g.fill(); } if (s) { g.strokeStyle = s; g.lineWidth = lw; g.stroke(); } };
const txt = (s, x, y, z = 16, c = C.n, a = 'left', w = 600) => { g.font = `${w} ${z}px "Red Hat Text",system-ui,sans-serif`; g.textAlign = a; g.textBaseline = 'middle'; g.fillStyle = c; g.fillText(s, x, y); };
const tag = (s, x, y, c = C.n, f = 'rgba(255,255,255,.9)', z = 15) => { g.font = `600 ${z}px "Red Hat Text",system-ui,sans-serif`; const w = g.measureText(s).width + 16; x = clamp(x, w / 2 + 4, W - w / 2 - 4); box(x - w / 2, y - z * .85, w, z * 1.7, f, 7); txt(s, x, y + 1, z, c, 'center'); };
const arr = (x, y, u, v, c, w = 5, s) => { const L = Math.hypot(u, v); if (L < 3) return; const h = Math.min(w * 3, L), a = u / L, b = v / L, ex = x + u, ey = y + v; ln([[x, y], [ex - a * h * .8, ey - b * h * .8]], c, w); poly([[ex, ey], [ex - a * h - b * h * .55, ey - b * h + a * h * .55], [ex - a * h + b * h * .55, ey - b * h - a * h * .55]], c); if (s) { g.font = '600 15px "Red Hat Text",system-ui,sans-serif'; tag(s, ex + a * (g.measureText(s).width / 2 + 14), ey + b * 20, c); } };
const mix = (a, b, k) => { const h = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)), A = h(a), B = h(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * clamp(k, 0, 1)).toString(16).padStart(2, '0')).join(''); };
const heat = k => k < .5 ? mix('#2f6bff', '#8fc3e8', k * 2) : mix('#f2b233', '#e4502f', k * 2 - 1);
const ball = (x, y, r, c) => { cir(x, y, r, c); g.save(); g.beginPath(); g.arc(x, y, r, 0, TAU); g.clip(); cir(x - r * .18, y - r * .22, r * .98, mix(c.length === 7 ? c : '#888888', '#ffffff', .22)); cir(x - r * .36, y - r * .4, r * .24, 'rgba(255,255,255,.65)'); g.restore(); };
const bar = (x, y, w, h, k, c, s) => { box(x, y, w, h, 'rgba(255,255,255,.75)', 6); const q = clamp(k, 0, 1) * h; box(x, y + h - q, w, q, c, 6); if (s) txt(s, x + w / 2, y + h + 14, 13, C.n, 'center'); };
/* series: [{d:[y…] or [[x,y]…], c}] ; o:{min,max,x0,x1,t} */
const plot = (x, y, w, h, ser, o = {}) => {
  box(x, y, w, h, 'rgba(255,255,255,.93)', 10); const a = o.min ?? 0, b = o.max ?? 1, X0 = o.x0 ?? 0;
  if (a < 0 && b > 0) ln([[x + 8, y + h - 8 - (0 - a) / (b - a) * (h - 16)], [x + w - 8, y + h - 8 - (0 - a) / (b - a) * (h - 16)]], C.l, 1.5);
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
  ser.forEach(s => { const n = o.n || s.d.length, q = s.d.map((v, i) => { const xx = v.length ? (v[0] - X0) / (o.x1 - X0) : i / Math.max(1, n - 1), yy = v.length ? v[1] : v; return [x + 8 + xx * (w - 16), y + h - 8 - (yy - a) / (b - a) * (h - 16)]; }); if (q.length > 1) ln(q, s.c, 2.5); if (s.dot) cir(...q[q.length - 1], 6, s.c); });
  g.restore(); if (o.t) txt(o.t, x + 12, y + 15, 13, '#51608a');
};
const dist = (a, b, c, d) => Math.hypot(a - c, b - d);

function sim(d) {
  const $ = s => document.querySelector(s), cv = $('#cv'), panel = $('#panel'), say = $('#say'), read = $('#read'), lab = $('#lab');
  g = cv.getContext('2d'); let on = !d.still && !d.paused, slow = false, seen = true, dirty = true, grab = false, last = 0, tick = 9, sayOld = '', readOld = ''; const upd = [];
  const two = (a, b) => `<span data-l="tr">${a}</span><span data-l="en">${b}</span>`;
  const show = () => { upd.forEach(f => f()); dirty = true; tick = 9; };
  const set = (k, v) => { p[k] = v; if (d.ch) d.ch(k); show(); };
  window.setP = (k, v) => { p[k] = v; show(); }; window.playing = v => { if (v !== undefined) { on = v; pb(); } return on; };
  const defs = () => { for (const k in d.c) { const c = d.c[k]; if (c[0] === 'r') p[k] = c[5]; if (c[0] === 't') p[k] = c[3]; if (c[0] === 's') p[k] = c[4]; } };
  defs();
  for (const k in d.c) {
    const c = d.c[k], e = document.createElement('div'); e.className = 'ctl';
    if (c[0] === 'r') { const [, a, b, lo, hi, , st, u = ''] = c, dg = (String(st).split('.')[1] || '').length;
      e.innerHTML = `<label for="c-${k}">${two(a, b)}<output></output></label><input id="c-${k}" type="range" min="${lo}" max="${hi}" step="${st}">`;
      const i = e.querySelector('input'), o = e.querySelector('output'); i.oninput = () => set(k, +i.value);
      upd.push(() => { i.value = p[k]; o.textContent = nf(p[k], dg) + (Array.isArray(u) ? ' ' + T(...u) : u && ((u === '°' || u === '%') ? u : ' ' + u)); });
    } else if (c[0] === 't') { e.innerHTML = `<button class="tog" role="switch">${two(c[1], c[2])}<i></i></button>`; const b = e.firstChild; b.onclick = () => set(k, !p[k]); upd.push(() => b.setAttribute('aria-checked', p[k])); }
    else if (c[0] === 's') { e.innerHTML = `<div class="lb">${two(c[1], c[2])}</div><div class="seg" role="group"></div>`; c[3].forEach(o => { const b = document.createElement('button'); b.innerHTML = o[1] === undefined ? o[0] : two(o[0], o[1]); const v = o[2] ?? o[0]; b.onclick = () => set(k, v); upd.push(() => b.setAttribute('aria-pressed', p[k] === v)); e.lastChild.append(b); }); }
    else { e.innerHTML = `<button class="btn act">${two(c[1], c[2])}</button>`; e.firstChild.onclick = () => { c[3](); show(); }; }
    if (d.hide) upd.push(() => { e.hidden = !!d.hide(k); });
    panel.insertBefore(e, read);
  }
  const PB = $('#play'), SL = $('#slow'), ST = $('#stepb');
  function pb() { PB.innerHTML = on ? two('Durdur', 'Pause') : two('Oynat', 'Play'); }
  if (d.still) [PB, SL, ST].forEach(b => b.hidden = true);
  pb(); PB.onclick = () => { on = !on; pb(); }; SL.onclick = () => { slow = !slow; SL.setAttribute('aria-pressed', slow); };
  ST.onclick = () => { on = false; pb(); for (let i = 0; i < 6; i++) run(1 / 60); dirty = true; };
  $('#reset').onclick = () => { defs(); t = 0; if (d.init) d.init(); show(); };
  $('#full').onclick = () => { const f = lab.classList.toggle('fill'); document.body.style.overflow = f ? 'hidden' : ''; $('#full').innerHTML = f ? two('Kapat', 'Close') : two('Tam ekran', 'Full screen'); size(); };
  addEventListener('keydown', e => { if (e.key === 'Escape' && lab.classList.contains('fill')) $('#full').click(); });
  function size() {
    const r = cv.parentNode.getBoundingClientRect(), dp = Math.min(2, devicePixelRatio || 1); if (r.width < 10 || r.height < 10) return; const oW = W, oH = H;
    if (r.width / r.height > 1.25) { H = 500; W = 500 * r.width / r.height; } else { W = 480; H = 480 * r.height / r.width; }
    cv.width = r.width * dp; cv.height = r.height * dp; g.setTransform(cv.width / W, 0, 0, cv.height / H, 0, 0);
    if (Math.abs(oW - W) + Math.abs(oH - H) > 2 && d.size) d.size(oW, oH); dirty = true; if (window.LAB) draw();
  }
  const run = dt => { t += dt; if (d.step) d.step(dt); };
  function draw() {
    g.clearRect(0, 0, W, H); if (d.bg) { g.fillStyle = d.bg; g.fillRect(0, 0, W, H); } d.draw();
    if (++tick > 7) { tick = 0; if (d.read) { const h = d.read().map(r => `<dt>${T(r[0], r[1])}</dt><dd>${r[2]}</dd>`).join(''); if (h !== readOld) read.innerHTML = readOld = h; } if (d.say) { const s = d.say(); if (s !== sayOld) say.textContent = sayOld = s; } }
  }
  function loop(n) { requestAnimationFrame(loop); const dt = Math.min(.034, (n - last) / 1000 || 0); last = n; if (!seen || document.hidden) return; if (on) run(dt * (slow ? .25 : 1)); if (on || dirty || grab) { if (!on) tick = 9; dirty = false; draw(); } }
  const pos = e => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * W, (e.clientY - r.top) / r.height * H]; };
  if (d.down) {
    cv.addEventListener('pointerdown', e => { grab = d.down(...pos(e)) !== false; if (grab) { cv.setPointerCapture(e.pointerId); show(); } });
    cv.addEventListener('touchstart', e => { if (grab) e.preventDefault(); }, {passive: false});
    cv.addEventListener('pointermove', e => { const q = pos(e); if (grab) { if (d.move) d.move(...q); show(); } else if (d.over) cv.style.cursor = d.over(...q) ? 'grab' : ''; });
    const up = () => { if (grab && d.up) d.up(); grab = false; dirty = true; }; cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  }
  new ResizeObserver(size).observe(cv.parentNode); new IntersectionObserver(e => { seen = e[0].isIntersecting; }).observe(cv);
  document.addEventListener('lang', show); if (document.fonts) document.fonts.ready.then(() => dirty = true);
  size(); if (d.init) d.init(); show(); draw(); requestAnimationFrame(loop);
  window.LAB = {run, draw, d};
}
