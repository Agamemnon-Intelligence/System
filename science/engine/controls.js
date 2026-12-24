'use strict';
/* Settings panel. A simulation declares its controls as c: {key: [type, …]}:
   r = range  ['r', tr, en, min, max, start, step, unit]
   s = choice ['s', tr, en, [[tr, en, value]…], start]
   t = switch ['t', tr, en, start]
   b = button ['b', tr, en, action] */
const two = (a, b) => `<span data-l="tr">${a}</span><span data-l="en">${b}</span>`;
const optValue = o => o[2] ?? o[0];
const defaults = d => { for (const k in d.c) { const c = d.c[k]; if (c[0] === 'r') p[k] = c[5]; if (c[0] === 't') p[k] = c[3]; if (c[0] === 's') p[k] = c[4]; } };
/* Builds the panel before the given element and returns the functions that bring it up to date with p. */
function buildControls(d, panel, before, set, show) {
  const upd = [];
  for (const k in d.c) {
    const c = d.c[k], e = document.createElement('div'); e.className = 'ctl';
    if (c[0] === 'r') { const [, a, b, lo, hi, , st, u = ''] = c, dg = (String(st).split('.')[1] || '').length;
      e.innerHTML = `<label for="c-${k}">${two(a, b)}<output></output></label><input id="c-${k}" type="range" min="${lo}" max="${hi}" step="${st}">`;
      const i = e.querySelector('input'), o = e.querySelector('output'); i.oninput = () => set(k, +i.value);
      upd.push(() => { i.value = p[k]; o.textContent = nf(p[k], dg) + (Array.isArray(u) ? ' ' + T(...u) : u && ((u === '°' || u === '%') ? u : ' ' + u)); });
    } else if (c[0] === 't') { e.innerHTML = `<button class="tog" role="switch">${two(c[1], c[2])}<i></i></button>`; const b = e.firstChild; b.onclick = () => set(k, !p[k]); upd.push(() => b.setAttribute('aria-checked', p[k])); }
    else if (c[0] === 's') { e.innerHTML = `<div class="lb">${two(c[1], c[2])}</div><div class="seg" role="group"></div>`; c[3].forEach(o => { const b = document.createElement('button'); b.innerHTML = o[1] === undefined ? o[0] : two(o[0], o[1]); const v = optValue(o); b.onclick = () => set(k, v); upd.push(() => b.setAttribute('aria-pressed', p[k] === v)); e.lastChild.append(b); }); }
    else { e.innerHTML = `<button class="btn act">${two(c[1], c[2])}</button>`; e.firstChild.onclick = () => { c[3](); show(); }; }
    if (d.hide) upd.push(() => { e.hidden = !!d.hide(k); });
    panel.insertBefore(e, before);
  }
  return upd;
}
