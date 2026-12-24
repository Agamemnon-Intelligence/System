#!/usr/bin/env python3
"""Builds the /science pages from tools/science/*.txt.

Run from anywhere:  python3 tools/build_science.py
Simulations live in science/sims/<slug>.js; lessons and quizzes in tools/science/*.txt
("Turkish | English" on each line). Also adds the /science pages to sitemap.xml,
so run it after build_blog.py, which rewrites that file.
"""
import html, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "science"
URL = "https://athenesoftworks.com/science/"
SUB = {"fizik": ("Fizik", "Physics"), "kimya": ("Kimya", "Chemistry"), "biyoloji": ("Biyoloji", "Biology"),
       "dunya": ("Dünya ve Uzay", "Earth and Space"), "matematik": ("Matematik", "Mathematics")}
LEVEL = {"1": ("İlkokul", "Primary"), "2": ("Ortaokul", "Middle school"), "3": ("Lise", "High school")}
PATHS = [(("Hareket", "Motion"), ["motion-graphs", "free-fall", "projectile", "circular-motion", "braking-distance"]),
         (("Kuvvet ve enerji", "Forces and energy"), ["vectors", "forces", "inclined-plane", "energy-track", "collisions"]),
         (("Dalgalar ve ışık", "Waves and light"), ["string-wave", "interference", "doppler", "refraction", "lens"]),
         (("Atomdan tepkimeye", "From atoms to reactions"), ["build-an-atom", "molecule-shapes", "states-of-matter", "balancing-equations", "reaction-rate"]),
         (("Yaşamın kuralları", "The rules of life"), ["cell-explorer", "dna-to-protein", "heredity", "natural-selection", "ecosystem"]),
         (("Gezegenimiz", "Our planet"), ["water-cycle", "seasons", "greenhouse", "plate-tectonics", "earthquake"]),
         (("Gökyüzü", "The sky"), ["solar-system", "moon-phases", "eclipses", "orbits"]),
         (("İnsan bedeni", "The human body"), ["osmosis", "heart", "neuron", "epidemic"]),
         (("Sayılar ve şekiller", "Numbers and shapes"), ["fractions", "area-perimeter", "pythagoras", "functions", "unit-circle", "integral"])]
e = html.escape


def b(pair, tag="span"):
    tr, en = pair
    if tr == en:
        return e(tr) if tag == "span" else f"<{tag}>{e(tr)}</{tag}>"
    return f'<{tag} data-l="tr">{e(tr)}</{tag}><{tag} data-l="en">{e(en)}</{tag}>'


def fold(s):
    s = s.replace("İ", "i").replace("I", "i").lower().replace("ı", "i")
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))


def parse():
    sims = []
    for f in sorted((ROOT / "tools/science").glob("*.txt")):
        for no, line in enumerate(f.read_text("utf-8").splitlines(), 1):
            if not line.strip():
                continue
            if line[0] == "@":
                p = line[1:].split()
                s = dict(id=p[0], sub=p[1], lv=p[2], wide="w" in p[3:], i=[], f=[], e=[], k=[], q=[])
                sims.append(s)
                continue
            key, val = line.split(": ", 1)
            v = [x.strip() for x in val.split(" | ")]
            where = f"{f.name}:{no}"
            if key in ("f", "m", "k"):
                want = {"f": 3, "m": 4, "k": 4}[key]
                assert len(v) == want, f"{where}: expected {want} parts, got {len(v)}"
                s[key] = v if key == "m" else s[key] + [v]
                continue
            assert len(v) == 2 or (key[0] == "a" and len(v) == 1), f"{where}: expected 2 parts"
            v = (v[0], v[-1])
            if key in ("i", "e"):
                s[key].append(v)
            elif key == "q":
                s["q"].append(dict(q=v, a=[], x=None))
            elif key in ("a", "a*"):
                s["q"][-1]["a"].append((v, key == "a*"))
            elif key == "x":
                s["q"][-1]["x"] = v
            else:
                s[key] = v
    for s in sims:
        assert len(s["q"]) == 3 and all(len(q["a"]) == 3 and sum(o for _, o in q["a"]) == 1 and q["x"] for q in s["q"]), s["id"]
        assert (OUT / "sims" / f'{s["id"]}.js').exists(), s["id"]
        for k in "tdlm":
            assert k in s, (s["id"], k)
    assert len({s["id"] for s in sims}) == len(sims) == len(list((OUT / "sims").glob("*.js")))
    return sims


LOGO = '<svg viewBox="0 0 32 32" aria-hidden="true"><ellipse cx="16" cy="16" rx="14" ry="5.6" fill="none" stroke="#2f6bff" stroke-width="2.4" transform="rotate(35 16 16)"/><ellipse cx="16" cy="16" rx="14" ry="5.6" fill="none" stroke="#12a3b4" stroke-width="2.4" transform="rotate(-35 16 16)"/><circle cx="16" cy="16" r="4" fill="#f2b233"/></svg>'
NAV = [("", ("Simülasyonlar", "Simulations")), ("formulas/", ("Formüller", "Formulas")), ("glossary/", ("Sözlük", "Glossary")),
       ("periodic-table/", ("Periyodik tablo", "Periodic table")), ("quiz/", ("Karışık test", "Mixed quiz")), ("about/", ("Hakkında", "About"))]
HEAD_JS = "(function(){var d=document.documentElement,q=/[?&]lang=(tr|en)/.exec(location.search),l=q&&q[1];try{if(l)localStorage.setItem('athene-lang',l);else l=localStorage.getItem('athene-lang')}catch(e){}d.lang=l==='en'?'en':'tr'})()"


def page(path, title, desc, body, scripts="", attrs=""):
    up = "../" * path.count("/")
    tt = tuple(f"{t} | Athene Bilim" if n == 0 else f"{t} | Athene Science" for n, t in enumerate(title))
    nav = "".join('<a href="%s"%s>%s</a>' % ((up + h) or "./", ' aria-current="page"' if h == path else "", b(n)) for h, n in NAV)
    img = f"{URL}img/{path.strip('/')}.jpg" if (OUT / "img" / f"{path.strip('/')}.jpg").exists() else f"{URL}img/energy-track.jpg"
    doc = f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(tt[0])}</title>
<meta name="description" content="{e(desc[0])}">
<meta name="author" content="Mert Yeşil, Miraz Bakış">
<meta name="theme-color" content="#ffffff">
<link rel="canonical" href="{URL}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Athene Bilim">
<meta property="og:title" content="{e(title[0])}">
<meta property="og:description" content="{e(desc[0])}">
<meta property="og:image" content="{img}">
<link rel="icon" href="{up}icon.svg" type="image/svg+xml">
<script>{HEAD_JS}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@600..900&family=Red+Hat+Text:wght@400..700&display=swap">
<link rel="stylesheet" href="{up}science.css">
</head>
<body data-t-tr="{e(tt[0])}" data-t-en="{e(tt[1])}"{attrs}>
<a class="skip" href="#main">{b(("İçeriğe geç", "Skip to content"))}</a>
<header class="top"><div class="wrap"><a class="brand" href="{up or './'}">{LOGO}{b(("Athene Bilim", "Athene Science"))}</a><nav aria-label="Menu">{nav}</nav><button class="lang" id="lang" type="button" aria-label="Türkçe / English"><span class="a">TR</span><span class="b">EN</span></button></div></header>
{body}
<footer><div class="wrap"><nav>{nav}<a href="{up}../">Athene Softworks</a></nav>
<p>{b(("Hazırlayanlar:", "Created by"))} <strong>Mert Yeşil</strong> {b(("ve", "and"))} <strong>Miraz Bakış</strong></p>
<p>© 2026 Athene Softworks</p></div></footer>
{scripts}<script src="{up}page.js"></script>
</body>
</html>
"""
    d = OUT / path
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(doc, "utf-8")


def card(s, up="", key=False):
    k = ""
    if key:
        words = [*s["t"], *s["d"], *SUB[s["sub"]], *(x for t in s["k"] for x in (t[0], t[2]))]
        k = f' data-k="{e(fold(" ".join(words)))}"'
    return (f'<a class="card" href="{up}{s["id"]}/" data-id="{s["id"]}" data-sub="{s["sub"]}" data-lv="{s["lv"]}"{k}>'
            f'<div class="pic"><img src="{up}img/{s["id"]}.jpg" alt="" width="640" height="400" loading="lazy"></div>'
            f'<h3>{b(s["t"])}</h3><p>{b(s["d"])}</p><small>{b(SUB[s["sub"]])}</small></a>')


def question(q):
    opts = "".join(f'<button type="button"{" data-ok" if ok else ""}>{b(a)}</button>' for a, ok in q["a"])
    return f'<fieldset class="q"><legend>{b(q["q"])}</legend>{opts}<p class="why" hidden>{b(q["x"])}</p></fieldset>'


def fx(f):
    return f'<div class="fx"><b>{e(f[0])}</b><span>{b((f[1], f[2]))}</span></div>'


TURN = '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="9" y="3" width="14" height="26" rx="3" fill="none" stroke="#fff" stroke-width="2.4"/><path d="M14 25h4" stroke="#f2b233" stroke-width="2.4" stroke-linecap="round"/></svg>'


def lesson(s, sims):
    rel = [x for x in sims if x["sub"] == s["sub"] and x is not s]
    pos = [x for x in sims if x["sub"] == s["sub"]].index(s)
    rel = (rel[pos:] + rel[:pos])[:4]
    lv = tuple(", ".join(LEVEL[c][n] for c in s["lv"]) for n in (0, 1))
    turn = (f'<div class="turn">{TURN}<span>{b(("Telefonunu yan çevirirsen simülasyon tüm ekranı kaplar.", "Turn your phone sideways and the simulation fills the screen."))}</span>'
            f'<button type="button">{b(("Tamam", "OK"))}</button></div>') if s["wide"] else ""
    formulas = "".join(fx(f) for f in s["f"])
    tries = "".join(f'<li><label><input type="checkbox" id="try-{n}"><span>{b(x)}</span></label></li>' for n, x in enumerate(s["e"]))
    terms = "".join(f"<dt>{b((k[0], k[2]))}</dt><dd>{b((k[1], k[3]))}</dd>" for k in s["k"])
    m = s["m"]
    body = f"""<main id="main" data-sub="{s['sub']}"><div class="wrap">
<div class="head"><div class="crumb"><a href="../">{b(("Simülasyonlar", "Simulations"))}</a> / <span class="meta">{b(SUB[s['sub']])}</span> · {b(lv)}</div><h1>{b(s['t'])}</h1><p>{b(s['d'])}</p></div>
{turn}
<div class="lab" id="lab"><div class="left"><div class="stage"><canvas id="cv" role="img" aria-label="{e(s['t'][0])} / {e(s['t'][1])}"></canvas></div>
<div class="bar"><button class="play" id="play" type="button"></button><button id="stepb" type="button">{b(("Adım", "Step"))}</button><button id="slow" type="button" aria-pressed="false">{b(("Yavaş", "Slow"))}</button><button id="reset" type="button">{b(("Sıfırla", "Reset"))}</button><button class="full" id="full" type="button">{b(("Tam ekran", "Full screen"))}</button></div>
<p class="say" id="say"></p></div>
<div class="panel" id="panel"><dl class="read" id="read"></dl></div></div>
<noscript><p>{b(("Simülasyon için JavaScript gerekir. Konu anlatımı aşağıdadır.", "The simulation needs JavaScript. The lesson is below."))}</p></noscript>
</div>
<div class="wrap band lesson"><main-col>
<section><h2>{b(("Konu anlatımı", "The idea"))}</h2>{"".join(b(x, "p") for x in s['i'])}{formulas}</section>
<section><h2>{b(("Bunları dene", "Try these"))}</h2><ul class="try">{tries}</ul></section>
<section><h2>{b(("Kendini sına", "Check yourself"))}</h2><div id="quiz">{"".join(question(q) for q in s['q'])}<p class="score" hidden role="status"></p></div></section>
</main-col>
<aside><section><h2>{b(("Kavramlar", "Key terms"))}</h2><dl>{terms}</dl></section>
<section class="myth"><h3>{b(("Sık yapılan hata", "Common mistake"))}</h3><p><q>{b((m[0], m[1]))}</q></p><p><strong>{b(("Doğrusu:", "In fact:"))}</strong> {b((m[2], m[3]))}</p></section>
<section><h3>{b(("Günlük hayatta", "In real life"))}</h3><p>{b(s['l'])}</p></section></aside>
</div>
<div class="wash"><div class="wrap band"><h2>{b(("Sıradaki simülasyonlar", "Next simulations"))}</h2><div class="grid" style="margin-top:1.3rem">{"".join(card(x, "../") for x in rel)}</div></div></div></main>"""
    body = body.replace("<main-col>", '<div class="col">').replace("</main-col>", "</div>")
    page(s["id"] + "/", s["t"], s["d"], body, f'<script src="../sim.js"></script>\n<script src="../sims/{s["id"]}.js"></script>\n', f' data-id="{s["id"]}"')


def build():
    sims = parse()
    by = {s["id"]: s for s in sims}
    shown = sorted(sims, key=lambda s: ([*SUB].index(s["sub"])))
    nq = sum(len(s["q"]) for s in sims)
    (OUT / "icon.svg").write_text(LOGO.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" '), "utf-8")
    for s in sims:
        lesson(s, sims)
    subs = "".join(f'<button type="button" data-sub="{k}" aria-pressed="false">{b(v)}</button>' for k, v in SUB.items())
    lvs = "".join(f'<button type="button" class="lv" data-v="{k}" aria-pressed="false">{b(v)}</button>' for k, v in LEVEL.items())
    paths = "".join(f'<div><h3>{b(t)}</h3><ol>' + "".join(f'<li><a href="{i}/"><i data-id="{i}"></i>{b(by[i]["t"])}</a></li>' for i in p) + "</ol></div>" for t, p in PATHS)
    tools = [("formulas/", ("Formüller", "Formulas"), ("Bütün formüller tek sayfada, yazdırmaya hazır.", "Every formula on one page, ready to print.")),
             ("glossary/", ("Sözlük", "Glossary"), ("Kavramların kısa ve sade açıklamaları.", "Short, plain explanations of the terms.")),
             ("periodic-table/", ("Periyodik tablo", "Periodic table"), ("118 element, Türkçe ve İngilizce.", "All 118 elements in Turkish and English.")),
             ("quiz/", ("Karışık test", "Mixed quiz"), (f"{nq} soruluk havuzdan 10 soru.", f"10 questions from a pool of {nq}."))]
    first = dict(fizik="energy-track", kimya="ph-scale", biyoloji="cell-explorer", dunya="seasons", matematik="probability")
    groups = ""
    for k, v in SUB.items():
        g = sorted((s for s in sims if s["sub"] == k), key=lambda s: s["id"] != first[k])
        groups += f'<section class="grp" data-sub="{k}"><h3>{b(v)}<small>{b((f"{len(g)} simülasyon", f"{len(g)} simulations"))}</small></h3><div class="grid big">{"".join(card(s, "", True) for s in g)}</div></section>'
    spots = "".join(f'<a class="spot" href="{i}/" data-to="{i}">{b(n)}</a>' for i, n in [
        ("projectile", ("Eğik atış", "Projectiles")), ("orbits", ("Yörüngeler", "Orbits")), ("pendulum", ("Sarkaç", "Pendulum")),
        ("reaction-rate", ("Tepkimeler", "Reactions")), ("induction", ("Elektrik üretimi", "Making electricity")), ("unit-circle", ("Sinüs dalgası", "Sine wave")), ("ecosystem", ("Av ve avcı", "Predator and prey"))])
    days = "".join(f'<a class="today" href="{s["id"]}/" data-title-tr="{e(s["t"][0])}" data-title-en="{e(s["t"][1])}"><img data-src="img/{s["id"]}.jpg" alt=""><div><b>{b(("Günün deneyi", "Experiment of the day"))}</b><h2>{b(s["t"])}</h2><p>{b(s["e"][0])}</p><span class="btn">{b(("Dene", "Try it"))}</span></div></a>' for s in sims)
    page("", ("Etkileşimli bilim simülasyonları", "Interactive science simulations"),
         (f"Fizik, kimya, biyoloji, dünya bilimleri ve matematik için {len(sims)} ücretsiz etkileşimli simülasyon, konu anlatımı ve test.", ""),
         f"""<main id="main"><div class="hero"><canvas id="hero" role="img" aria-label="Bilim manzarası / Science landscape"></canvas><div class="wrap"><h1>{b(("Bilimi deneyerek öğren", "Learn science by trying it"))}</h1>
<p>{b((f"{len(sims)} canlı simülasyon, kısa dersler ve testler. Ücretsiz, üyelik yok. Gökyüzüne dokun, topu ateşle.", f"{len(sims)} live simulations with short lessons and quizzes. Free, no account. Tap the sky to fire the cannon."))}</p>
<form class="ask" id="ask" action="#sims"><input id="q0" type="search" data-ph-tr="Ne öğrenmek istiyorsun?" data-ph-en="What do you want to learn?"><button class="btn">{b(("Bul", "Find"))}</button></form></div>{spots}</div>
<div class="wrap band" id="day" hidden></div><template id="days">{days}</template>
<div class="wrap band" id="sims" style="padding-top:0"><p class="go" id="resume" hidden>{b(("Kaldığın yer:", "Where you left off:"))} <a></a></p><h2>{b(("Bütün simülasyonlar", "All simulations"))}</h2>
<div class="find"><input id="q" type="search" data-ph-tr="Ara: hız, asit, hücre…" data-ph-en="Search: velocity, acid, cell…"><div class="chips"><button type="button" aria-pressed="true">{b(("Tümü", "All"))}</button>{subs}</div><div class="chips">{lvs}</div></div>
{groups}<p class="none" id="none" hidden>{b(("Sonuç yok. Başka bir kelime dene ya da filtreleri kaldır.", "Nothing found. Try another word or clear the filters."))}</p></div>
<div class="wash"><div class="wrap band"><h2>{b(("Nereden başlamalı?", "Where to start"))}</h2><p>{b(("Sırayla ilerle. Testini çözdüğün konular işaretlenir.", "Work through them in order. Topics are ticked once you finish the quiz."))}</p><div class="paths">{paths}</div></div></div>
<div class="wrap band"><h2>{b(("Başvuru sayfaları", "Reference"))}</h2><div class="tools">{"".join(f'<a href="{h}"><h3>{b(t)}</h3><p>{b(d)}</p></a>' for h, t, d in tools)}</div></div>
<div class="makers"><div class="wrap band"><div><strong>Mert Yeşil</strong><strong>Miraz Bakış</strong></div><p>{b(("Bu siteyi, bilimi yalnızca okumak yerine kurcalayarak öğrenmek isteyen herkes için hazırladık.", "We made this site for everyone who would rather tinker with science than only read about it."))}</p></div></div></main>""",
         '<script src="sim.js"></script>\n<script src="hero.js"></script>\n')
    terms = {}
    for s in sims:
        for k in s["k"]:
            terms.setdefault(fold(k[0]), (k, s))
    ts = [terms[k] for k in sorted(terms)]
    page("glossary/", ("Bilim sözlüğü", "Science glossary"), (f"{len(ts)} bilim kavramının sade açıklaması.", ""),
         f"""<main id="main"><div class="wrap band"><h1>{b(("Sözlük", "Glossary"))}</h1><p>{b((f"{len(ts)} kavram. Her birinin yanında ilgili simülasyon var.", f"{len(ts)} terms, each linked to its simulation."))}</p>
<input class="search" id="rq" type="search" data-ph-tr="Kavram ara" data-ph-en="Search terms"><dl class="terms">""" +
         "".join(f'<div data-k="{e(fold(" ".join(k)))}"><dt>{b((k[0], k[2]))}</dt><dd>{b((k[1], k[3]))}</dd><a href="../{s["id"]}/">{b(s["t"])}</a></div>' for k, s in ts) + "</dl></div></main>")
    fs = "".join(f'<h2>{b(v)}</h2><div class="fxs">' + "".join(
        f'<div class="fx" data-k="{e(fold(" ".join([*f, *s["t"]])))}"><b>{e(f[0])}</b><span>{b((f[1], f[2]))}</span><a href="../{s["id"]}/">{b(s["t"])}</a></div>' for s in sims if s["sub"] == k for f in s["f"]) + "</div>"
        for k, v in SUB.items())
    page("formulas/", ("Formüller", "Formulas"), ("Fizik, kimya, biyoloji ve matematik formülleri tek sayfada.", ""),
         f"""<main id="main"><div class="wrap band"><h1>{b(("Formüller", "Formulas"))}</h1><p>{b(("Formüle ait simülasyonu açıp değerleri kendin değiştirebilirsin.", "Open the matching simulation to change the values yourself."))}</p><div class="find"><input class="search" id="rq" type="search" data-ph-tr="Formül ara" data-ph-en="Search formulas"><button class="btn ink" type="button" onclick="print()">{b(("Yazdır", "Print"))}</button></div>{fs}</div></main>""")
    page("periodic-table/", ("Periyodik tablo", "Periodic table"), ("118 elementin Türkçe adı, atom kütlesi, grubu ve elektron dizilimi.", ""),
         f"""<main id="main"><div class="wrap band"><h1>{b(("Periyodik tablo", "Periodic table"))}</h1><p>{b(("Bir elemente dokun. Türlere göre süzebilir ya da arayabilirsin.", "Tap an element. You can filter by type or search."))}</p>
<div class="turn on">{TURN}<span>{b(("Tablo geniştir: telefonunu yan çevir ya da kaydır.", "The table is wide: turn your phone sideways or scroll."))}</span></div>
<div class="el" id="el" aria-live="polite"></div><div class="find"><input id="eq" type="search" data-ph-tr="Element ara: demir, Fe, 26" data-ph-en="Search: iron, Fe, 26"></div><div class="chips" id="cats" style="margin-bottom:1rem"></div><div class="pt"><div id="pt"></div></div>
<p>{b(("Köşeli parantez, kararlı izotopu olmayan elementlerde en uzun ömürlü izotopun kütle numarasını gösterir.", "Square brackets give the mass number of the longest-lived isotope for elements with no stable one."))}</p></div></main>""",
         '<script src="../elements.js"></script>\n')
    pool = "".join(f'<div data-sub="{s["sub"]}">{question(q)}<a class="src" href="../{s["id"]}/" hidden>{b(s["t"])}</a></div>' for s in sims for q in s["q"])
    page("quiz/", ("Karışık test", "Mixed quiz"), (f"{nq} soruluk havuzdan rastgele 10 soruluk bilim testi.", ""),
         f"""<main id="main"><div class="wrap band"><h1>{b(("Karışık test", "Mixed quiz"))}</h1><p>{b(("Her seferinde 10 yeni soru. Bir ders seçebilir ya da hepsini karıştırabilirsin.", "Ten new questions each time. Pick a subject or mix them all."))}</p>
<div class="chips" id="qs"><button type="button" aria-pressed="true">{b(("Hepsi", "All"))}</button>{subs}</div><div id="mix" style="max-width:46rem"></div><button class="btn ink" id="again" type="button" style="margin-top:1.4rem">{b(("Yeni test", "New quiz"))}</button><template id="pool">{pool}</template></div></main>""",
         "")
    p = OUT / "quiz/index.html"
    p.write_text(p.read_text("utf-8").replace("</body>", """<script>
{ let sub = ''; const mix = document.getElementById('mix'), pool = [...document.getElementById('pool').content.children];
const start = () => { const a = pool.filter(q => !sub || q.dataset.sub === sub).map(q => [Math.random(), q]).sort((x, y) => x[0] - y[0]).slice(0, 10); mix.replaceChildren(...a.map(x => document.importNode(x[1], true))); mix.insertAdjacentHTML('beforeend', '<p class="score" hidden role="status"></p>'); mix.querySelectorAll('.q').forEach(q => q.addEventListener('click', () => { if (q.querySelector('button:disabled')) q.nextElementSibling.hidden = false; })); quiz(mix, () => mix.querySelector('.score').scrollIntoView({block: 'center'})); };
document.querySelectorAll('#qs button').forEach(b => b.onclick = () => { sub = b.dataset.sub || ''; document.querySelectorAll('#qs button').forEach(o => o.setAttribute('aria-pressed', o === b)); start(); });
document.getElementById('again').onclick = () => { start(); scrollTo(0, 0); }; start(); }
</script>
</body>"""), "utf-8")
    page("about/", ("Hakkında", "About"), ("Athene Bilim nedir, kim hazırladı, derste nasıl kullanılır?", ""),
         f"""<main id="main"><div class="wrap band prose"><h1>{b(("Hakkında", "About"))}</h1>
{b(("Athene Bilim, fen ve matematik konularını deneyerek öğrenmek için hazırlanmış ücretsiz bir sitedir. İlkokuldan liseye kadar öğrenciler ve öğretmenler içindir.", "Athene Science is a free site for learning science and mathematics by experimenting. It is for students and teachers from primary to high school."), "p")}
<h2>{b(("Hazırlayanlar", "Created by"))}</h2><div class="people"><b>Mert Yeşil</b><b>Miraz Bakış</b></div>
<h2>{b(("Öğrenciler için", "For students"))}</h2>
{b(("Önce tahmin et, sonra dene. Bir seferde yalnızca bir ayarı değiştirirsen neyin neye yol açtığını görürsün. Ardından konu anlatımını oku ve testi çöz.", "Predict first, then try. Change one setting at a time so you can see what causes what. Then read the lesson and take the quiz."), "p")}
<h2>{b(("Öğretmenler için", "For teachers"))}</h2>
{b(("Simülasyonlar akıllı tahtada tam ekran çalışır. “Bunları dene” soruları grup etkinliği olarak, “Sık yapılan hata” bölümü ise ders başında tartışma sorusu olarak kullanılabilir. Bir sayfayı İngilizce paylaşmak için adresin sonuna ?lang=en ekle.", "Simulations run full screen on smart boards. Use “Try these” as group work and “Common mistake” as a discussion starter. To share a page in English, add ?lang=en to its address."), "p")}
<h2>{b(("Modeller hakkında", "About the models"))}</h2>
{b(("Her simülasyon gerçeğin sadeleştirilmiş bir modelidir. Taneciklerin boyu, renkleri ve sayıları gerçek ölçekte değildir. İklim, salgın ve ekosistem modelleri temel fikri gösterir, tahmin yapmak için kullanılamaz.", "Every simulation is a simplified model of reality. The size, colour and number of particles are not to scale. The climate, epidemic and ecosystem models show the main idea and cannot be used for prediction."), "p")}
<h2>{b(("Gizlilik", "Privacy"))}</h2>
{b(("Üyelik ve reklam yok. Test sonuçların yalnızca kendi tarayıcında saklanır. Yazı tipleri Google Fonts üzerinden yüklenir.", "No accounts and no ads. Your quiz results are kept only in your own browser. Fonts are loaded from Google Fonts."), "p")}</div></main>""")
    sm = ROOT / "sitemap.xml"
    x = re.sub(r"  <url><loc>https://athenesoftworks\.com/science/.*?</url>\n", "", sm.read_text("utf-8"))
    urls = ["", *(n for n, _ in NAV if n), *(s["id"] + "/" for s in sims)]
    sm.write_text(x.replace("</urlset>", "".join(f"  <url><loc>{URL}{u}</loc></url>\n" for u in urls) + "</urlset>"), "utf-8")
    print(len(sims), "simulations,", nq, "questions,", len(ts), "terms")


build()
