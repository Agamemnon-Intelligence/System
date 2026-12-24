'use strict';
/* Shareable settings: "Copy link" puts every control in the address (#s=v:20,a:45) and opening that link restores them. */
labModules.push(({d, panel, show}) => {
  const keys = Object.keys(d.c).filter(k => d.c[k][0] !== 'b'); if (!keys.length) return;
  const write = k => { const c = d.c[k]; return c[0] === 'r' ? +(+p[k]).toFixed(4) : c[0] === 't' ? +!!p[k] : c[3].findIndex(o => optValue(o) === p[k]); };
  const parse = (k, s) => { const c = d.c[k], n = +s; if (s === '' || !isFinite(n)) return; if (c[0] === 'r') return clamp(n, c[3], c[4]); if (c[0] === 't') return !!n; const o = c[3][n]; return o && optValue(o); };
  const load = () => {
    const m = /[#&]s=([^&]*)/.exec(location.hash); if (!m) return; const v = {};
    let s = m[1]; try { s = decodeURIComponent(s); } catch (e) { return; }
    s.split(',').forEach(x => { const [k, y = ''] = x.split(':'); if (keys.includes(k)) { const u = parse(k, y); if (u !== undefined) v[k] = u; } });
    // choices first: picking one may reset other settings, so all values are written again at the end
    const ks = Object.keys(v).sort((a, b) => (d.c[b][0] === 's') - (d.c[a][0] === 's'));
    ks.forEach(k => { p[k] = v[k]; if (d.ch) d.ch(k); }); Object.assign(p, v); if (d.init) d.init(); Object.assign(p, v); show();
  };
  const row = document.createElement('div'); row.className = 'extra'; row.id = 'extra';
  row.innerHTML = `<button id="share" type="button">${two('Bağlantıyı kopyala', 'Copy link')}</button>`; panel.append(row);
  const b = row.firstChild; let timer;
  b.onclick = async () => {
    const url = `${location.origin}${location.pathname}?lang=${isTr() ? 'tr' : 'en'}#s=${keys.map(k => k + ':' + write(k)).join(',')}`; let ok = true;
    try { await navigator.clipboard.writeText(url); } catch (e) { ok = false; prompt(T('Bu bağlantıyı kopyala:', 'Copy this link:'), url); }
    if (ok) { b.innerHTML = two('Kopyalandı', 'Copied'); clearTimeout(timer); timer = setTimeout(() => b.innerHTML = two('Bağlantıyı kopyala', 'Copy link'), 1800); }
  };
  load(); addEventListener('hashchange', load);
});
