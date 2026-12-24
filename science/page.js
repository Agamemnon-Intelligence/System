'use strict';
/* Page behaviour: language, search and filters, progress, quizzes. Progress stays in this browser. */
{
const root = document.documentElement, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
let P = {}; try { P = JSON.parse(localStorage.getItem('athene-science')) || {}; } catch (e) {}
const save = () => { try { localStorage.setItem('athene-science', JSON.stringify(P)); } catch (e) {} };
const lang = () => { const tr = root.lang !== 'en'; document.title = document.body.dataset[tr ? 'tTr' : 'tEn']; $$('[data-ph-tr]').forEach(i => { i.placeholder = i.dataset[tr ? 'phTr' : 'phEn']; i.setAttribute('aria-label', i.placeholder); }); document.dispatchEvent(new Event('lang')); };
$('#lang').onclick = () => { root.lang = root.lang === 'en' ? 'tr' : 'en'; try { localStorage.setItem('athene-lang', root.lang); } catch (e) {} lang(); };
const fold = s => s.toLocaleLowerCase('tr').replace(/[ıİ]/g, 'i').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
// catalogue
const cards = $$('.card[data-k]'); let sub = '', lv = '';
if ($('#q')) {
  const go = () => { const w = fold($('#q').value).split(/\s+/).filter(Boolean); let n = 0; cards.forEach(c => { const ok = (!sub || c.dataset.sub === sub) && (!lv || c.dataset.lv.includes(lv)) && w.every(x => c.dataset.k.includes(x)); c.hidden = !ok; n += ok; }); $('#none').hidden = n > 0; $$('.grp').forEach(x => { x.hidden = !x.querySelector('.card:not([hidden])'); }); };
  $('#ask').onsubmit = e => { e.preventDefault(); $('#q').value = $('#q0').value; go(); $('#sims').scrollIntoView({behavior: 'smooth'}); };
  { const D = $('#days').content.children, d = new Date(), a = document.importNode(D[Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5) * 17) % D.length], true), i = a.querySelector('img'); i.src = i.dataset.src; $('#day').append(a); $('#day').hidden = false; if (P._last) { const l = [...D].find(x => x.getAttribute('href') === P._last + '/'); if (l) { const r = $('#resume'); r.hidden = false; r.querySelector('a').href = P._last + '/'; r.querySelector('a').innerHTML = l.querySelector('h2').innerHTML; } } }
  $('#q').oninput = go;
  $$('.chips button').forEach(b => b.onclick = () => { const L = b.classList.contains('lv'), v = L ? b.dataset.v : b.dataset.sub || ''; if (L) lv = lv === v ? '' : v; else sub = v; $$('.chips button').forEach(o => o.setAttribute('aria-pressed', o.classList.contains('lv') ? o.dataset.v === lv : (o.dataset.sub || '') === sub)); go(); });
}
cards.forEach(c => { const r = P[c.dataset.id]; if (r && r.q !== undefined) c.insertAdjacentHTML('beforeend', `<span class="done">${r.q}/${r.n}</span>`); });
// progress inside modules: a simulation counts once its quiz is finished
const finished = i => !!P[i] && P[i].q !== undefined;
$$('i[data-id]').forEach(i => { if (finished(i.dataset.id)) i.className = 'ok'; });
$$('[data-progress]').forEach(el => { const a = el.dataset.progress.split(' '), n = a.filter(finished).length; el.innerHTML = `<span class="track"><b style="width:${n / a.length * 100}%"></b></span><span data-l="tr">${a.length} simülasyondan ${n} tanesi bitti</span><span data-l="en">${n} of ${a.length} simulations finished</span>`;
  const go = $('#next'), nx = a.find(i => !finished(i)); if (go && n) { go.href = nx ? '../../' + nx + '/' : '#test'; go.innerHTML = nx ? '<span data-l="tr">Devam et</span><span data-l="en">Continue</span>' : '<span data-l="tr">Modül testini çöz</span><span data-l="en">Take the module quiz</span>'; } });
// reference search
if ($('#rq')) $('#rq').oninput = e => { const w = fold(e.target.value.trim()); $$('[data-k]').forEach(d => { d.hidden = !d.dataset.k.includes(w); if (d.matches('details')) d.open = !!w && !d.hidden; });
  $$('.units').forEach(u => u.hidden = !u.querySelector('.unit:not([hidden])')); if ($('#none')) $('#none').hidden = !!$('.unit:not([hidden])'); };
// lesson
const id = document.body.dataset.id;
if (id) {
  const me = P[id] = P[id] || {}; me.e = me.e || []; P._last = id; save();
  $$('.try input').forEach((c, i) => { c.checked = me.e.includes(i); c.onchange = () => { me.e = me.e.filter(x => x !== i); if (c.checked) me.e.push(i); save(); }; });
  const turn = $('.turn'); let off = 0; try { off = localStorage.getItem('athene-turn'); } catch (e) {}
  if (turn && !off) { turn.classList.add('on'); turn.querySelector('button').onclick = () => { turn.classList.remove('on'); try { localStorage.setItem('athene-turn', 1); } catch (e) {} }; }
  const m = matchMedia('(orientation:landscape) and (max-height:520px)'); m.addEventListener('change', () => { if (m.matches) { const r = $('#lab').getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight * 2) setTimeout(() => $('#lab').scrollIntoView(), 120); } });
}
window.quiz = (box, done) => {
  let right = 0, n = 0; const qs = [...box.querySelectorAll('.q')];
  qs.forEach(q => { const bs = [...q.querySelectorAll('button')]; bs.map(b => [Math.random(), b]).sort((a, b) => a[0] - b[0]).forEach(x => q.insertBefore(x[1], q.querySelector('.why')));
    bs.forEach(b => b.onclick = () => { const ok = b.hasAttribute('data-ok'); right += ok; n++; bs.forEach(o => { o.disabled = true; if (o.hasAttribute('data-ok')) o.classList.add('yes'); }); if (!ok) b.classList.add('no'); q.querySelector('.why').hidden = false;
      if (n === qs.length) { const s = box.querySelector('.score'); s.hidden = false; s.innerHTML = `<span data-l="tr">${n} sorudan ${right} doğru.</span><span data-l="en">${right} out of ${n} correct.</span>`; done(right, n); } }); });
};
if (id && $('#quiz')) quiz($('#quiz'), (q, n) => { const m = P[id]; if (m.q === undefined || q > m.q) m.q = q; m.n = n; save(); });
// mixed quiz and module quiz: ten random questions from the pool on the page
if ($('#pool')) {
  const mix = $('#mix'), pool = [...$('#pool').content.children], mod = document.body.dataset.module; let sub = '';
  const M = P._mod = P._mod || {}, best = () => { const r = mod && M[mod]; if (r) $('#best').innerHTML = `<b><span data-l="tr">En iyi sonucun: ${r.q}/${r.n}</span><span data-l="en">Your best: ${r.q}/${r.n}</span></b>`; };
  const start = () => {
    const a = pool.filter(q => !sub || q.dataset.sub === sub).map(q => [Math.random(), q]).sort((x, y) => x[0] - y[0]).slice(0, 10);
    mix.replaceChildren(...a.map(x => document.importNode(x[1], true))); mix.insertAdjacentHTML('beforeend', '<p class="score" hidden role="status"></p>');
    mix.querySelectorAll('.q').forEach(q => q.addEventListener('click', () => { if (q.querySelector('button:disabled')) q.nextElementSibling.hidden = false; }));
    quiz(mix, (q, n) => { if (mod) { if (!M[mod] || q / n > M[mod].q / M[mod].n) M[mod] = {q, n}; save(); best(); } mix.querySelector('.score').scrollIntoView({block: 'center'}); });
  };
  $$('#qs button').forEach(b => b.onclick = () => { sub = b.dataset.sub || ''; $$('#qs button').forEach(o => o.setAttribute('aria-pressed', o === b)); start(); });
  $('#again').onclick = () => { start(); if (mod) $('#test').scrollIntoView(); else scrollTo(0, 0); }; best(); start();
}
lang();
}
