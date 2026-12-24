/* Umbra behind an object lit by a point source. Similar triangles: shadow = height × (d + s) / d. */
{ const M = [['Tahta (opak)', 'Wood (opaque)', 0], ['Yağlı kâğıt (yarı saydam)', 'Greaseproof paper (translucent)', 1], ['Cam (saydam)', 'Glass (transparent)', 2]], N = [.72, .3, .05];
const size = () => p.h * (p.d + p.s) / p.d, k = () => (W - 130) / 120, v = () => Math.min(k(), (H - 90) / 62), ox = 50, cy = () => H / 2;
sim({ still: true, bg: '#16224d',
  c: { m: ['s', 'Cisim', 'Object', M, 0], d: ['r', 'Işık – cisim uzaklığı', 'Light to object', 20, 60, 40, 1, 'cm'], s: ['r', 'Cisim – perde uzaklığı', 'Object to screen', 5, 60, 40, 1, 'cm'], h: ['r', 'Cismin boyu', 'Height of the object', 4, 15, 10, 1, 'cm'], r: ['t', 'Işınları göster', 'Show the rays', true] },
  down(x, y) { return Math.abs(x - ox - p.d * k()) < 50; }, move(x) { setP('d', Math.round(clamp((x - ox) / k(), 20, 60))); }, over(x) { return Math.abs(x - ox - p.d * k()) < 30; },
  draw() { const X = ox + p.d * k(), S = X + p.s * k(), y = cy(), h = p.h * v() / 2, q = size() * v() / 2, dark = N[p.m];
    const far = (H * .5) * p.d * k() / (S - ox); // rays that just reach the edge of the canvas at the screen
    if (p.r) { for (let i = -9; i <= 9; i++) { const u = i / 9 * far, hit = Math.abs(u) < h; if (hit && !p.m) ln([[ox, y], [X, y + u]], 'rgba(255,217,102,.75)', 2); else { ln([[ox, y], [X, y + u]], 'rgba(255,217,102,.75)', 2); ln([[X, y + u], [S, y + u * (S - ox) / (X - ox)]], `rgba(255,217,102,${hit ? .75 * (1 - dark) : .75})`, 2); } } for (let i = 0; i < 9; i++) { const a = Math.PI / 2 + (i + 1) * Math.PI / 10; ln([[ox, y], [ox + Math.cos(a) * 44, y + Math.sin(a) * 44]], 'rgba(255,217,102,.75)', 2); } }
    if (!p.m) poly([[X, y - h], [S, y - q], [S, y + q], [X, y + h]], 'rgba(8,13,36,.6)');
    box(S, 14, 16, H - 28, '#fff4cf', 3); box(S, y - q, 16, q * 2, `rgba(18,32,74,${dark})`, 0);
    box(X - 7, y - h, 14, h * 2, ['#b9793f', 'rgba(233,226,205,.75)', 'rgba(170,215,255,.45)'][p.m], 3, '#fff', 1.5);
    cir(ox, y, 26, 'rgba(255,217,102,.28)'); cir(ox, y, 13, '#ffe27a');
    tag(nf(size(), 1) + ' cm', S - 34, clamp(y - q - 14, 20, H - 20)); txt(T('ışık kaynağı', 'light source'), 12, y + 62, 14, '#dfe8ff'); txt(T('cisim', 'object'), X, clamp(y + h + 20, 0, H - 40), 14, '#dfe8ff', 'center'); txt(T('perde', 'screen'), S + 20, H - 14, 14, '#dfe8ff', S > W - 60 ? 'right' : 'left'); },
  read() { return [['Gölgenin boyu', 'Height of the shadow', nf(size(), 1) + ' cm'], ['Gölge / cisim', 'Shadow / object', nf(size() / p.h, 2) + '×'], ['Işığı geçirme', 'Lets light through', [T('geçirmez', 'no'), T('kısmen', 'partly'), T('geçirir', 'yes')][p.m]]]; },
  say() { return p.m === 2 ? T('Saydam cam ışığın çoğunu geçirir. Perdede belirgin bir gölge oluşmaz.', 'Clear glass lets most light through. There is no clear shadow on the screen.') : p.m === 1 ? T('Yarı saydam madde ışığın bir kısmını geçirir. Gölge soluk görünür.', 'A translucent material lets some light through. The shadow is faint.') : p.d < 30 ? T('Cisim ışığa yakın: daha çok ışını keser ve gölge büyür.', 'The object is near the light: it blocks more rays and the shadow grows.') : T('Işık doğrular boyunca yayılır. Cismin arkasına ulaşamadığı yerde tam gölge oluşur. Cismi sürükleyip dene.', 'Light travels in straight lines. Where it cannot reach behind the object there is full shadow. Drag the object and try.'); }
}); }
