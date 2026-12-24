{ let a, w, amax, tr0 = [];
const G = () => p.G, pv = () => [W * .55, 40], S = () => (H - 110) / 2;
const bob = () => { const [x, y] = pv(); return [x + Math.sin(a) * p.L * S(), y + Math.cos(a) * p.L * S()]; };
sim({ bg: '#e6f0ff',
  c: { L: ['r', 'İpin uzunluğu', 'String length', .4, 2, 1.4, .05, 'm'], m: ['r', 'Kütle', 'Mass', .2, 3, 1, .1, 'kg'], A: ['r', 'Bırakma açısı', 'Release angle', 5, 80, 35, 1, '°'], G: ['s', 'Nerede?', 'Where?', [['Ay', 'Moon', 1.62], ['Mars', 'Mars', 3.72], ['Dünya', 'Earth', 9.81], ['Jüpiter', 'Jupiter', 24.8]], 9.81], f: ['t', 'Hava direnci', 'Air resistance', false] },
  init() { a = p.A * Math.PI / 180; w = 0; tr0 = []; }, ch(k) { if (k === 'A') this.init(); },
  step(dt) { for (let i = 0; i < 8; i++) { w += (-G() / p.L * Math.sin(a) - (p.f ? .35 * w / p.m : 0)) * dt / 8; a += w * dt / 8; } tr0.push(bob()); if (tr0.length > 40) tr0.shift(); },
  down(x, y) { const b = bob(); if (dist(x, y, ...b) > 60) return false; w = 0; tr0 = []; }, move(x, y) { const [u, v] = pv(); a = clamp(Math.atan2(x - u, Math.max(1, y - v)), -1.5, 1.5); w = 0; }, over(x, y) { return dist(x, y, ...bob()) < 40; },
  draw() { const [x, y] = pv(), [u, v] = bob(), r = 16 + p.m * 7; box(x - 90, 22, 180, 14, C.n, 5); ln([[x, y], [x, H - 30]], C.k, 1.5, [6, 7]);
    tr0.forEach((q, i) => cir(...q, 2 + i / 14, 'rgba(47,107,255,' + i / 90 + ')')); ln([[x, y], [u, v]], C.n, 3); cir(x, y, 6, C.y); ball(u, v, r, C.r);
    g.beginPath(); const s = Math.PI / 2; g.arc(x, y, 60, Math.min(s, s - a), Math.max(s, s - a)); g.strokeStyle = C.y; g.lineWidth = 4; g.stroke(); tag(nf(Math.abs(a) * 180 / Math.PI, 0) + '°', x + Math.sin(a / 2) * 88, y + 88);
    const k = .5 * (p.L * w) ** 2, e = G() * p.L * (1 - Math.cos(a)), M = Math.max(k + e, G() * p.L * (1 - Math.cos(p.A * Math.PI / 180)), .01); bar(20, H - 175, 34, 130, k / M, C.g, T('Kinetik', 'Kinetic')); bar(84, H - 175, 34, 130, e / M, C.b, T('Potansiyel', 'Potential')); },
  read() { const T0 = TAU * Math.sqrt(p.L / G()), A = p.A * Math.PI / 180; return [['Açı', 'Angle', nf(Math.abs(a) * 180 / Math.PI, 0) + '°'], ['Periyot', 'Period', nf(T0 * (1 + A * A / 16 + 11 * A ** 4 / 3072), 2) + ' s'], ['Hız', 'Speed', nf(Math.abs(w * p.L), 2) + ' m/s'], ['Çekim ivmesi', 'Gravity', nf(G(), 2) + ' m/s²']]; },
  say() { return Math.abs(w * p.L) < .15 && Math.abs(a) > .05 ? T('Sarkaç en uçta: bir an durdu. Enerjisinin tamamı çekim potansiyel enerjisi.', 'At the end of the swing it stops for a moment. All its energy is gravitational potential energy.') : Math.abs(a) < .1 && Math.abs(w) > .2 ? T('Tam ortada: en hızlı an. Potansiyel enerji kinetik enerjiye dönüştü.', 'At the middle: the fastest moment. Potential energy has become kinetic energy.') : T('Topu tutup sürükle ve bırak. Kütleyi değiştir: periyot değişiyor mu?', 'Drag the ball and let go. Change the mass: does the period change?'); }
}); }
