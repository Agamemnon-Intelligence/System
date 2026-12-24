/* R = ρL/A in series with a 5 Ω bulb. ρ in Ω·mm²/m at 20 °C; plastic is treated as a perfect insulator. */
{ const M = [['Bakır', 'Copper', 0], ['Demir', 'Iron', 1], ['Nikrom', 'Nichrome', 2], ['Plastik', 'Plastic', 3]], rho = [.0172, .097, 1.1, Infinity], col = ['#d9803f', '#8d99ad', '#c9b27a', '#d9584a'], B = 5;
const R = () => rho[p.m] * p.L / p.A, I = () => p.V / (R() + B), glow = () => (I() * B / p.V) ** 2; let s = 0;
sim({ bg: '#eef3fc',
  c: { m: ['s', 'Telin cinsi', 'Wire material', M, 2], L: ['r', 'Telin uzunluğu', 'Wire length', 1, 20, 5, .5, 'm'], A: ['r', 'Telin kesit alanı', 'Cross-section', .1, 2, .5, .1, 'mm²'], V: ['r', 'Pil gerilimi', 'Battery voltage', 1.5, 9, 4.5, 1.5, 'V'] },
  step(dt) { s += dt * I() * 90; },
  draw() { const x0 = W * .14, x1 = W * .86, y0 = H * .3, y1 = H * .78, half = clamp(p.L / 20, .05, 1) * (x1 - x0 - 60) / 2, cx = W / 2, w = 5 + p.A * 13, b = glow();
    ln([[cx - half, y0], [x0, y0], [x0, y1], [x1, y1], [x1, y0], [cx + half, y0]], C.n, 5);
    ln([[cx - half, y0], [cx + half, y0]], col[p.m], w); [-1, 1].forEach(q => cir(cx + q * half, y0, 9, '#fff', C.n, 3)); tag(T(M[p.m][0], M[p.m][1]) + ' · ' + nf(p.L, 1) + ' m', cx, y0 - 40);
    const P = [[x0, y0], [x0, y1], [x1, y1], [x1, y0]], len = [x1 - x0, y1 - y0, x1 - x0, y1 - y0], tot = len.reduce((a, c) => a + c), n = 26, pth = [[x1, y0], ...P];
    for (let i = 0; i < n; i++) { let u = (s + i * tot / n) % tot, j = 0; while (u > len[j]) u -= len[j++]; const a = pth[j], c = pth[j + 1], f = u / len[j]; cir(a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f, 4.5, C.b, '#fff', 1.5); }
    const lx = x0, ly = (y0 + y1) / 2; if (b > .002) { const G = g.createRadialGradient(lx, ly, 8, lx, ly, 40 + 70 * b); G.addColorStop(0, `rgba(255,205,60,${.25 + .75 * b})`); G.addColorStop(1, 'rgba(255,205,60,0)'); cir(lx, ly, 40 + 70 * b, G); } cir(lx, ly, 26, mix('#e6ebf5', '#ffd23f', Math.sqrt(b)), C.n, 4); ln([[lx - 17, ly - 17], [lx + 17, ly + 17]], C.n, 3); ln([[lx - 17, ly + 17], [lx + 17, ly - 17]], C.n, 3);
    box(cx - 60, y1 - 24, 120, 48, C.n, 8); box(cx + 34, y1 - 24, 26, 48, C.y, 8); box(cx + 60, y1 - 9, 8, 18, C.n, 2); txt(nf(p.V, 1) + ' V', cx - 14, y1 + 1, 18, '#fff', 'center', 700);
    txt(T('ampul', 'bulb'), lx + 40, ly + 1, 14, '#51608a'); },
  read() { const r = R(); return [['Telin direnci', 'Wire resistance', isFinite(r) ? nf(r, 2) + ' Ω' : T('çok büyük', 'extremely large')], ['Akım', 'Current', nf(I(), 2) + ' A'], ['Ampul parlaklığı', 'Bulb brightness', nf(glow() * 100, 0) + '%']]; },
  say() { return p.m === 3 ? T('Plastik yalıtkandır: elektriği iletmez, ampul yanmaz. Kabloların dışı bu yüzden plastikle kaplanır.', 'Plastic is an insulator: it does not conduct and the bulb stays off. That is why cables are covered in it.') : R() > 10 ? T('Telin direnci büyük. Akım azaldı, ampul sönükleşti. Teli kısalt ya da kalınlaştır.', 'The wire has a high resistance. The current dropped and the bulb is dim. Make the wire shorter or thicker.') : T('Tel uzadıkça direnç artar, kalınlaştıkça azalır. Aynı ölçülerde bakır, demir ve nikromu karşılaştır.', 'A longer wire has more resistance and a thicker one has less. Compare copper, iron and nichrome of the same size.'); }
}); }
