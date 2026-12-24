'use strict';
/* Lab notebook: stores the settings and readouts of a simulation as rows, then shows them as a table and a graph.
   Rows stay in this browser. A cell is [Turkish text, English text]; numbers are read from the English one. */
labModules.push(({d, panel, onStep}) => {
  const root = document.documentElement, host = document.getElementById('book'), id = document.body.dataset.id;
  if (!d.read || !host || !d.read().length) return;
  const KEY = 'athene-book-' + id, MAX = 200, EVERY = .5, timed = !d.still;
  let rows = [], auto = false, wait = 0, clock = 0, ax = null, ay = null;
  try { const r = JSON.parse(localStorage.getItem(KEY)); if (Array.isArray(r)) rows = r.slice(0, MAX); } catch (e) {}
  const save = () => { try { rows.length ? localStorage.setItem(KEY, JSON.stringify(rows)) : localStorage.removeItem(KEY); } catch (e) {} };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
  const plain = s => String(s).replace(/<[^>]*>/g, '');
  const both = f => { const l = root.lang; try { return ['tr', 'en'].map(x => { root.lang = x; return f(); }); } finally { root.lang = l; } };
  const SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹';
  /* "5.0 × 10⁻³ M" -> {n: 0.005, u: 'M'}, "fast" -> null, "1.7 ; 2" -> null */
  const num = s => {
    const m = /^([+−-]?)((?:\d[\d,]*)(?:\.\d+)?)(?:\s*×\s*10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+))?\s*(.*)$/.exec(s.trim()); if (!m || /^[;+(]/.test(m[4])) return null;
    const ex = m[3] ? +[...m[3]].map(c => c === '⁻' ? '-' : SUP.indexOf(c)).join('') : 0;
    return {n: (/[−-]/.test(m[1]) ? -1 : 1) * m[2].replace(/,/g, '') * 10 ** ex, u: m[4]};
  };
  const take = () => {
    const cells = {}, add = (k, tr, en, v) => { cells[k] = [tr, en, ...v]; };
    if (timed) add('time', 'Geçen süre', 'Elapsed time', both(() => nf(clock, 1) + ' s'));
    for (const k in d.c) { const c = d.c[k]; if (c[0] === 'b' || d.hide && d.hide(k)) continue;
      add('c-' + k, c[1], c[2], c[0] === 'r' ? both(() => { const u = c[7] || ''; return nf(p[k], (String(c[6]).split('.')[1] || '').length) + (Array.isArray(u) ? ' ' + T(...u) : u && (u === '°' || u === '%' ? u : ' ' + u)); })
        : c[0] === 't' ? (p[k] ? ['açık', 'on'] : ['kapalı', 'off']) : (o => o ? [plain(o[0]), plain(o[1] ?? o[0])] : ['', ''])(c[3].find(o => optValue(o) === p[k]))); }
    const [a, b] = both(() => d.read()); a.forEach((r, i) => add('r-' + r[1], r[0], r[1], [plain(r[2]), plain(b[i][2])]));
    return cells;
  };
  const record = () => { if (rows.length >= MAX) { auto = false; render(); return; } rows.push(take()); save(); render(); };
  /* columns in order of first appearance; plottable when every row holds a number in the same unit */
  const columns = () => {
    const cs = []; rows.forEach(r => { for (const k in r) if (!cs.some(c => c.k === k)) cs.push({k, tr: plain(r[k][0]), en: plain(r[k][1])}); });
    cs.forEach(c => { const v = rows.map(r => r[c.k] && num(r[c.k][3])); c.v = v; c.ok = v.every(x => x && x.u === v[0].u); c.varies = c.ok && v.some(x => x.n !== v[0].n);
      const u = c.ok ? rows.map(r => r[c.k])[0] : null; c.u = u ? unit(T(u[2], u[3])) : ''; c.name = T(c.tr, c.en); }); return cs;
  };
  const unit = s => { const u = s.replace(/^[+−-]?[\d.,]+(\s*×\s*10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)?\s*/, ''); return u.startsWith('/') ? '' : u; };
  const label = c => c.name + (c.u ? ` (${c.u})` : '');
  // ---- interface
  const row = document.getElementById('extra') || panel.appendChild(Object.assign(document.createElement('div'), {className: 'extra', id: 'extra'}));
  row.insertAdjacentHTML('afterbegin', `<button id="rec" type="button"></button>`); const rec = row.firstChild;
  rec.onclick = record;
  host.innerHTML = `<div class="bookhead"><h2>${two('Deney defteri', 'Lab notebook')}</h2><div class="chips">
${timed ? `<button type="button" id="auto" aria-pressed="false">${two('Otomatik kaydet', 'Record automatically')}</button>` : ''}
<button type="button" id="csv">${two('CSV indir', 'Download CSV')}</button><button type="button" id="undo">${two('Son satırı sil', 'Delete last row')}</button><button type="button" id="wipe">${two('Defteri temizle', 'Clear notebook')}</button></div></div>
<p id="bookmsg" role="status"></p><div class="bookbody"><div class="bookplot"><div class="axes"><label>${two('Yatay eksen', 'Horizontal axis')}<select id="ax"></select></label><label>${two('Düşey eksen', 'Vertical axis')}<select id="ay"></select></label></div><div id="graph"></div></div><div class="booktable" tabindex="0" id="table"></div></div>`;
  const q = s => host.querySelector(s);
  q('#undo').onclick = () => { rows.pop(); save(); render(); };
  q('#wipe').onclick = () => { if (!confirm(T('Bu defterdeki bütün ölçümler silinsin mi?', 'Delete every measurement in this notebook?'))) return; rows = []; auto = false; ax = ay = null; save(); render(); };
  if (timed) q('#auto').onclick = () => { auto = !auto; wait = 0; if (auto) { clock = 0; playing(true); } render(); };
  q('#ax').onchange = e => { ax = e.target.value; render(); }; q('#ay').onchange = e => { ay = e.target.value; render(); };
  q('#csv').onclick = () => {
    const tr = isTr(), sep = tr ? ';' : ',', cs = columns(), cell = s => (s.includes(sep) || /["\n]/.test(s)) ? `"${s.replace(/"/g, '""')}"` : s;
    const val = (c, i) => { const r = rows[i][c.k]; if (!r) return ''; if (!c.ok) return T(r[2], r[3]); const n = String(+c.v[i].n.toPrecision(12)); return tr ? n.replace('.', ',') : n; };
    const text = '\ufeff' + [cs.map(c => cell(label(c))), ...rows.map((_, i) => cs.map(c => cell(val(c, i))))].map(r => r.join(sep)).join('\r\n');
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], {type: 'text/csv'})); a.download = id + '.csv'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };
  const ticks = (a, b) => { const s0 = (b - a) / 3.5, e = 10 ** Math.floor(Math.log10(s0)), st = [1, 2, 5, 10].map(x => x * e).find(x => x >= s0 * .999), o = []; for (let v = Math.ceil(a / st - 1e-9) * st; v <= b + st * 1e-6; v += st) o.push(v); return [o, Math.max(0, -Math.floor(Math.log10(st) + 1e-9))]; };
  const show = (v, dg) => Math.abs(v) >= 1e6 || v && Math.abs(v) < 1e-3 ? v.toExponential(1).replace('.', isTr() ? ',' : '.').replace('-', '−') : nf(v, Math.min(dg, 6));
  function graph(cx, cy) {
    const G = q('#graph'), w = Math.round(clamp(G.clientWidth || 560, 280, 640)), h = Math.round(clamp(w * .62, 250, 360)), L = 66, R = 18, tp = 18, bt = 50, pts = rows.map((_, i) => [cx.v[i].n, cy.v[i].n]);
    const span = i => { let a = Math.min(...pts.map(x => x[i])), b = Math.max(...pts.map(x => x[i])); const m = (b - a || Math.abs(a) || 1) * .08; if (a >= 0 && a < (b - a) * .5) a = 0; else a -= m; return [a, b + m]; };
    const [x0, x1] = span(0), [y0, y1] = span(1), X = v => L + (v - x0) / (x1 - x0) * (w - L - R), Y = v => h - bt - (v - y0) / (y1 - y0) * (h - tp - bt);
    const [tx, dx] = ticks(x0, x1), [ty, dy] = ticks(y0, y1);
    let fit = '', note = ''; const n = pts.length, mx = pts.reduce((s, a) => s + a[0], 0) / n, my = pts.reduce((s, a) => s + a[1], 0) / n;
    const sx = pts.reduce((s, a) => s + (a[0] - mx) ** 2, 0), sy = pts.reduce((s, a) => s + (a[1] - my) ** 2, 0), xy = pts.reduce((s, a) => s + (a[0] - mx) * (a[1] - my), 0);
    if (n > 2 && sx > 0 && sy > 0) { const m = xy / sx, k = my - m * mx, r2 = xy * xy / sx / sy, sg = v => { const a = Math.abs(v), dg = a ? clamp(2 - Math.floor(Math.log10(a)), 0, 6) : 0; return show(v, dg); };
      const xa = Math.min(...pts.map(a => a[0])), xb = Math.max(...pts.map(a => a[0]));
      fit = `<line class="fit" clip-path="url(#gclip)" x1="${X(xa)}" y1="${Y(m * xa + k)}" x2="${X(xb)}" y2="${Y(m * xb + k)}"/>`;
      note = T('Kesikli çizgi en uygun doğrudur', 'The dashed line is the best straight-line fit') + `: y = ${sg(m)}x ${k < 0 ? '−' : '+'} ${sg(Math.abs(k))}, R² = ${nf(r2, 3)}. ` + (r2 > .999 ? T('Noktalar bir doğruya çok yakın.', 'The points lie very close to a line.') : T('Noktalar bir doğruya tam uymuyor; ilişki eğri olabilir.', 'The points do not follow a line closely; the relationship may be a curve.')); }
    G.innerHTML = `<div class="plot"><svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(cy.name)} – ${esc(cx.name)}"><clipPath id="gclip"><rect x="${L}" y="${tp}" width="${w - L - R}" height="${h - tp - bt}"/></clipPath>
${ty.map(v => `<line class="grid1" x1="${L}" x2="${w - R}" y1="${Y(v)}" y2="${Y(v)}"/><text x="${L - 8}" y="${Y(v) + 4}" text-anchor="end">${show(v, dy)}</text>`).join('')}
${tx.map(v => `<text x="${X(v)}" y="${h - bt + 19}" text-anchor="middle">${show(v, dx)}</text>`).join('')}<line class="axis" x1="${L}" x2="${w - R}" y1="${h - bt}" y2="${h - bt}"/>
<text class="name" x="${(L + w - R) / 2}" y="${h - 8}" text-anchor="middle">${esc(label(cx))}</text>${fit}
${pts.map((a, i) => `<circle cx="${X(a[0])}" cy="${Y(a[1])}" r="${n > 60 ? 4 : 5.5}" data-i="${i}"/>`).join('')}</svg><div class="tip" hidden></div></div><p class="note">${note}</p>`;
    G.insertAdjacentHTML('afterbegin', `<p class="yname">${esc(label(cy))}</p>`);
    const svg = G.querySelector('svg'), tip = G.querySelector('.tip');
    svg.onpointermove = svg.onpointerdown = e => { const r = svg.getBoundingClientRect(), k = w / r.width, mxx = (e.clientX - r.left) * k, myy = (e.clientY - r.top) * k; let best = -1, bd = 30 * Math.max(1, k); pts.forEach((a, i) => { const z = Math.hypot(X(a[0]) - mxx, Y(a[1]) - myy); if (z < bd) { bd = z; best = i; } });
      svg.querySelectorAll('.hot').forEach(c => c.classList.remove('hot')); tip.hidden = best < 0; if (best < 0) return; svg.querySelector(`[data-i="${best}"]`).classList.add('hot');
      const f = c => T(rows[best][c.k][2], rows[best][c.k][3]); tip.innerHTML = `<b>${best + 1}.</b> ${esc(cx.name)}: <b>${esc(f(cx))}</b><br>${esc(cy.name)}: <b>${esc(f(cy))}</b>`; const px = X(pts[best][0]) / k, half = tip.offsetWidth / 2; tip.style.left = clamp(px, half, Math.max(half, r.width - half)) + 'px'; tip.style.top = Y(pts[best][1]) / k + 'px'; };
    svg.onpointerleave = () => { tip.hidden = true; svg.querySelectorAll('.hot').forEach(c => c.classList.remove('hot')); };
  }
  /* strength of the straight-line link between two columns, 0 to 1 */
  const link = (a, b) => { const n = a.v.length, m = v => v.reduce((s, x) => s + x.n, 0) / n, ma = m(a.v), mb = m(b.v); let xy = 0, xx = 0, yy = 0; a.v.forEach((x, i) => { const u = x.n - ma, w = b.v[i].n - mb; xy += u * w; xx += u * u; yy += w * w; }); return xx && yy ? Math.round(xy * xy / xx / yy * 1e6) / 1e6 : 0; };
  function render() {
    const n = rows.length; host.hidden = !n && !auto;
    rec.innerHTML = two('Deftere yaz', 'Save reading') + (n ? ` <b>${n}</b>` : ''); rec.disabled = n >= MAX;
    if (timed) q('#auto').setAttribute('aria-pressed', auto); if (host.hidden) return;
    const cs = columns(), ok = cs.filter(c => c.ok), vary = ok.filter(c => c.varies);
    // first choice: a setting the student changed (or time) against a readout that responded
    const has = k => ok.some(c => c.k === k), X = has(ax) ? ax : (vary.find(c => c.k.startsWith('c-')) || vary.find(c => c.k === 'time') || vary[0] || ok[0] || {}).k, cX = cs.find(c => c.k === X), Y = has(ay) ? ay : (vary.filter(c => c.k.startsWith('r-') && c.k !== X && c.en !== cX.en && c.tr !== cX.tr).sort((a, b) => link(cX, b) - link(cX, a))[0] || vary.find(c => c.k !== X) || ok.find(c => c.k !== X) || {}).k;
    [['#ax', X], ['#ay', Y]].forEach(([s, v]) => { q(s).innerHTML = ok.map(c => `<option value="${esc(c.k)}"${c.k === v ? ' selected' : ''}>${esc(label(c))}</option>`).join(''); });
    const cx = cX, cy = cs.find(c => c.k === Y), can = n > 1 && cx && cy && (cx.varies || cy.varies); q('.bookplot').hidden = !can; if (can) graph(cx, cy);
    q('#bookmsg').textContent = n >= MAX ? T(`Defter doldu (${MAX} satır). Yeni ölçüm için satır sil ya da defteri temizle.`, `The notebook is full (${MAX} rows). Delete rows or clear it to record more.`) : auto ? T('Simülasyon çalışırken yarım saniyede bir ölçüm alınıyor.', 'Taking a reading every half second while the simulation runs.') : can ? T('Bir ayarı değiştir, yeni ölçüm al ve grafiğin nasıl büyüdüğünü izle.', 'Change a setting, take another reading and watch the graph grow.') : T('Bir ayarı değiştirip yeniden ölçüm al. Değerler farklılaşınca grafik çizilir.', 'Change a setting and take another reading. A graph appears once the values differ.');
    q('#table').innerHTML = `<table><thead><tr><th>#</th>${cs.map(c => `<th>${esc(c.name)}</th>`).join('')}</tr></thead><tbody>${rows.map((r, i) => `<tr><th>${i + 1}</th>${cs.map(c => `<td>${r[c.k] ? esc(T(r[c.k][2], r[c.k][3])) : ''}</td>`).join('')}</tr>`).reverse().join('')}</tbody></table>`;
  }
  if (timed) { onStep(dt => { clock += dt; if (!auto) return; wait -= dt; if (wait <= 0) { wait += EVERY; record(); } }); document.getElementById('reset').addEventListener('click', () => { clock = 0; wait = 0; }); }
  document.addEventListener('lang', render); render();
  let wide = innerWidth; addEventListener('resize', () => { if (innerWidth !== wide) { wide = innerWidth; render(); } });
});
