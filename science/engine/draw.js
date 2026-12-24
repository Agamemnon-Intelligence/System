'use strict';
/* Drawing helpers and shared canvas state (W, H, g, p, t). Used by every simulation and by the landing scene. */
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
