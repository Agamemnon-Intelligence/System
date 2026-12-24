'use strict';
/* Simulation runner: canvas size, play loop, pointer and keyboard input, readouts.
   Keys while the lab has focus: P or space = play, R = reset, F = full screen, N = write to notebook.
   Optional features (share.js, notebook.js) add themselves with labModules.push(api => …). */
const labModules = [];

function sim(d) {
  const $ = s => document.querySelector(s), cv = $('#cv'), panel = $('#panel'), say = $('#say'), read = $('#read'), lab = $('#lab');
  g = cv.getContext('2d'); let on = !d.still && !d.paused, slow = false, seen = true, dirty = true, grab = false, last = 0, tick = 9, sayOld = '', readOld = ''; const ticks = [];
  const show = () => { upd.forEach(f => f()); dirty = true; tick = 9; };
  const set = (k, v) => { p[k] = v; if (d.ch) d.ch(k); show(); };
  window.setP = (k, v) => { p[k] = v; show(); }; window.playing = v => { if (v !== undefined) { on = v; pb(); } return on; };
  defaults(d);
  const upd = buildControls(d, panel, read, set, show);
  const PB = $('#play'), SL = $('#slow'), ST = $('#stepb');
  function pb() { PB.innerHTML = on ? two('Durdur', 'Pause') : two('Oynat', 'Play'); }
  if (d.still) [PB, SL, ST].forEach(b => b.hidden = true);
  pb(); PB.onclick = () => { on = !on; pb(); }; SL.onclick = () => { slow = !slow; SL.setAttribute('aria-pressed', slow); };
  ST.onclick = () => { on = false; pb(); for (let i = 0; i < 6; i++) run(1 / 60); dirty = true; };
  $('#reset').onclick = () => { defaults(d); t = 0; if (d.init) d.init(); show(); };
  $('#full').onclick = () => { const f = lab.classList.toggle('fill'); document.body.style.overflow = f ? 'hidden' : ''; $('#full').innerHTML = f ? two('Kapat', 'Close') : two('Tam ekran', 'Full screen'); size(); };
  cv.tabIndex = 0;
  lab.addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; const b = {p: PB, r: $('#reset'), f: $('#full'), n: $('#rec')}[e.key.toLowerCase()] || (e.key === ' ' && e.target === cv && PB); if (b && !b.hidden) { e.preventDefault(); b.click(); } });
  addEventListener('keydown', e => { if (e.key === 'Escape' && lab.classList.contains('fill')) $('#full').click(); });
  function size() {
    const r = cv.parentNode.getBoundingClientRect(), dp = Math.min(2, devicePixelRatio || 1); if (r.width < 10 || r.height < 10) return; const oW = W, oH = H;
    if (r.width / r.height > 1.25) { H = 500; W = 500 * r.width / r.height; } else { W = 480; H = 480 * r.height / r.width; }
    cv.width = r.width * dp; cv.height = r.height * dp; g.setTransform(cv.width / W, 0, 0, cv.height / H, 0, 0);
    if (Math.abs(oW - W) + Math.abs(oH - H) > 2 && d.size) d.size(oW, oH); dirty = true; if (window.LAB) draw();
  }
  const run = dt => { t += dt; if (d.step) d.step(dt); ticks.forEach(f => f(dt)); };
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
  const api = {d, lab, panel, show, onStep: f => ticks.push(f)};
  labModules.forEach(f => f(api));
}
