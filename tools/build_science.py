#!/usr/bin/env python3
"""Builds the /science pages from tools/science/*.txt.

Run from anywhere:  python3 tools/build_science.py
Simulations live in science/sims/<slug>.js; lessons and quizzes in tools/science/*.txt
("Turkish | English" on each line). tools/science/modules.txt groups them into learning
modules; every simulation belongs to exactly one. curriculum.txt holds the grade 5-7 units of
the Türkiye Yüzyılı Maarif Modeli (outcome codes and texts from tymm.meb.gov.tr, 2 Sept 2026 PDFs). The shared simulation code is in
science/engine/. Also adds the /science pages to sitemap.xml,
so run it after build_blog.py, which rewrites that file.
"""
import hashlib, html, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "science"
URL = "https://athenesoftworks.com/science/"
SUB = {"fizik": ("Fizik", "Physics"), "kimya": ("Kimya", "Chemistry"), "biyoloji": ("Biyoloji", "Biology"),
       "dunya": ("Dünya ve Uzay", "Earth and Space"), "matematik": ("Matematik", "Mathematics")}
LEVEL = {"1": ("İlkokul", "Primary"), "2": ("Ortaokul", "Middle school"), "3": ("Lise", "High school")}
FEATURED = ["energy-track", "projectile", "orbits", "circuits", "molecule-shapes", "ph-scale", "solar-system", "moon-phases", "plate-tectonics",
            "cell-explorer", "heart", "natural-selection", "pythagoras", "unit-circle", "probability"]
# landing page menu: each subject is a planet that has something to do with it
SKY = [("fizik", ("Jüpiter en büyük gezegen. Yer çekimi Dünya’dakinin yaklaşık 2,5 katı.", "Jupiter is the largest planet. Its gravity is about 2.5 times Earth’s.")),
       ("kimya", ("Venüs’ün bulutları sülfürik asitten oluşur.", "The clouds of Venus are made of sulfuric acid.")),
       ("dunya", ("Dünya, üzerinde yaşam olduğunu bildiğimiz tek yer.", "Earth is the only place we know of that has life.")),
       ("biyoloji", ("Bilim insanları Mars’ta geçmiş yaşamın izlerini arıyor.", "Scientists are looking for signs of past life on Mars.")),
       ("matematik", ("Neptün’ün yeri, teleskopla görülmeden önce hesapla bulundu.", "Neptune’s position was found by calculation before anyone saw it through a telescope."))]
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
        if f.name in ("modules.txt", "curriculum.txt"):
            continue
        for no, line in enumerate(f.read_text("utf-8").splitlines(), 1):
            if not line.strip():
                continue
            if line[0] == "@":
                p = line[1:].split()
                s = dict(id=p[0], sub=p[1], lv=p[2], wide="w" in p[3:], body="b" in p[3:], i=[], f=[], e=[], k=[], q=[])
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


def parse_modules(by):
    """@id subject slug slug … followed by t (title), d (description) and g (goals)."""
    mods = []
    for no, line in enumerate((ROOT / "tools/science/modules.txt").read_text("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        if line[0] == "@":
            p = line[1:].split()
            mods.append(dict(id=p[0], sub=p[1], sims=[by[x] for x in p[2:]], g=[]))
            continue
        key, val = line.split(": ", 1)
        v = tuple(x.strip() for x in val.split(" | "))
        assert len(v) == 2 and key in "tdg", f"modules.txt:{no}"
        if key == "g":
            mods[-1]["g"].append(v)
        else:
            mods[-1][key] = v
    used = [s["id"] for m in mods for s in m["sims"]]
    assert sorted(used) == sorted(by), "every simulation must be in exactly one module"
    assert len({m["id"] for m in mods}) == len(mods)
    for m in mods:
        for s in m["sims"]:
            assert s["sub"] == m["sub"], (m["id"], s["id"])
            s["mod"] = m
    return mods


LOGO = '<svg viewBox="0 0 32 32" aria-hidden="true"><ellipse cx="16" cy="16" rx="14" ry="5.6" fill="none" stroke="#2f6bff" stroke-width="2.4" transform="rotate(35 16 16)"/><ellipse cx="16" cy="16" rx="14" ry="5.6" fill="none" stroke="#12a3b4" stroke-width="2.4" transform="rotate(-35 16 16)"/><circle cx="16" cy="16" r="4" fill="#f2b233"/></svg>'
NAV = [("", ("Simülasyonlar", "Simulations")), ("grades/", ("Sınıflar", "Grades")), ("modules/", ("Modüller", "Modules")), ("formulas/", ("Formüller", "Formulas")), ("glossary/", ("Sözlük", "Glossary")),
       ("periodic-table/", ("Periyodik tablo", "Periodic table")), ("quiz/", ("Karışık test", "Mixed quiz")), ("about/", ("Hakkında", "About"))]
HEAD_JS = "(function(){var d=document.documentElement,q=/[?&]lang=(tr|en)/.exec(location.search),l=q&&q[1];try{if(l)localStorage.setItem('athene-lang',l);else l=localStorage.getItem('athene-lang')}catch(e){}d.lang=l==='en'?'en':'tr'})()"


def versioned(doc, folder):
    """Add ?v=<content hash> to local scripts and styles, so browsers never pair a new page with an old cached file."""
    def add(m):
        f = (folder / m[2]).resolve()
        return f'{m[1]}="{m[2]}?v={hashlib.sha256(f.read_bytes()).hexdigest()[:8]}"'
    return re.sub(r'(href|src)="((?!https?:)[^"?]+\.(?:css|js))"', add, doc)


def page(path, title, desc, body, scripts="", attrs="", img=""):
    up = "../" * path.count("/")
    tt = tuple(f"{t} | Athene Bilim" if n == 0 else f"{t} | Athene Science" for n, t in enumerate(title))
    nav = "".join('<a href="%s"%s>%s</a>' % ((up + h) or "./", ' aria-current="page"' if h == path else "", b(n)) for h, n in NAV)
    img = f"{URL}img/{img}.jpg" if img else f"{URL}img/{path.strip('/')}.jpg" if (OUT / "img" / f"{path.strip('/')}.jpg").exists() else f"{URL}img/energy-track.jpg"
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
    (d / "index.html").write_text(versioned(doc, d), "utf-8")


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


BODY = '<script src="../engine/body.js"></script>\n'
ENGINE = "".join(f'<script src="../engine/{x}.js"></script>\n' for x in ("draw", "controls", "sim", "share", "notebook"))
TURN = '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="9" y="3" width="14" height="26" rx="3" fill="none" stroke="#fff" stroke-width="2.4"/><path d="M14 25h4" stroke="#f2b233" stroke-width="2.4" stroke-linecap="round"/></svg>'


PDF = {"fen": "https://tymm.meb.gov.tr/assets/pdf/fen-bilimleri-dersi_20260902_111309_119.pdf",
       "mat": "https://tymm.meb.gov.tr/assets/pdf/ortaokul-matematik-dersi_20260902_111111_630.pdf"}
COURSE = {"fen": ("Fen Bilimleri", "Science"), "mat": ("Matematik", "Mathematics")}
UNIT = {"fen": ("ünite", "unit"), "mat": ("tema", "theme")}


def parse_curriculum(by):
    """@grade course number, then t, d, k (topics), o (CODE slug,slug|- text) and quiz lines as in the lessons.
    "@missing grade course" lists themes that have no simulation yet."""
    units, missing = [], {}
    for no, line in enumerate((ROOT / "tools/science/curriculum.txt").read_text("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        if line[0] == "@":
            p = line[1:].split()
            u = dict(k=[], o=[], q=[])
            if p[0] == "missing":
                missing[p[1], p[2]] = u["o"]
            else:
                u.update(grade=p[0], course=p[1], no=p[2].rstrip("ab"), id="-".join(p), sub="dunya" if p[1] == "fen" else "matematik")
                units.append(u)
            head = p[0]
            continue
        key, val = line.split(": ", 1)
        v = [x.strip() for x in val.split(" | ")]
        assert len(v) == 2 or (key[0] == "a" and len(v) == 1), f"curriculum.txt:{no}"
        v = (v[0], v[-1])
        if key == "o":
            n = 1 if head == "missing" else 2
            *lead, text = v[0].split(" ", n)
            u["o"].append((lead[0], [] if n == 1 or lead[1] == "-" else lead[1].split(","), (text, v[1])))
        elif key == "k":
            u["k"].append(v)
        elif key == "q":
            u["q"].append(dict(q=v, a=[], x=None))
        elif key in ("a", "a*"):
            u["q"][-1]["a"].append((v, key == "a*"))
        elif key == "x":
            u["q"][-1]["x"] = v
        else:
            u[key] = v
    for u in units:
        pre = f'{"FB" if u["course"] == "fen" else "MAT"}.{u["grade"]}.{u["no"]}.'
        assert all(c.startswith(pre) for c, _, _ in u["o"]), u["id"]
        assert u["q"] and all(len(q["a"]) == 3 and sum(o for _, o in q["a"]) == 1 and q["x"] for q in u["q"]), u["id"]
        seen = list(dict.fromkeys(x for _, xs, _ in u["o"] for x in xs if x != "periodic-table"))
        u["sims"] = [by[x] for x in seen]
        assert seen, u["id"]
        if u["course"] == "fen":
            u["sub"] = u["sims"][0]["sub"]
    assert len({u["id"] for u in units}) == len(units)
    return units, missing


def unit_card(u, up=""):
    n, c = len(u["sims"]), len(u["o"])
    done = sum(bool(x) for _, x, _ in u["o"])
    return (f'<a class="mod" href="{up}grades/{u["id"]}/" data-sub="{u["sub"]}"><img src="{up}img/{u["sims"][0]["id"]}.jpg" alt="" width="640" height="400" loading="lazy">'
            f'<div><small>{b((f"{u['no']}. {UNIT[u['course']][0]} · {n} simülasyon", f"{UNIT[u['course']][1].capitalize()} {u['no']} · {n} simulation{'s' * (n > 1)}"))}</small><h3>{b(u["t"])}</h3><p>{b(u["d"])}</p>'
            f'<p class="cover">{b((f"{c} öğrenme çıktısının {done} tanesi simülasyonlu", f"{done} of {c} outcomes have a simulation"))}</p>{ticks(u)}</div></a>')


def unit_page(u, units):
    same = [x for x in units if x["grade"] == u["grade"]]
    k = same.index(u)
    names = {"periodic-table": ("Periyodik tablo", "Periodic table"), **{s["id"]: s["t"] for s in u["sims"]}}
    steps = "".join(step(s) for s in u["sims"])
    outs = "".join(f'<li><code>{c}</code><p>{b(t)}</p><p class="via">' + (" · ".join(f'<a href="../../{x}/">{b(names[x])}</a>' for x in xs) if xs else f'<span>{b(("Simülasyonu henüz yok", "No simulation yet"))}</span>') + "</p></li>" for c, xs, t in u["o"])
    pool = "".join(f'<div>{question(q)}<span hidden></span></div>' for q in u["q"])
    near = "".join(unit_card(same[(k + d) % len(same)], "../../") for d in (1, 2, 3))
    g, cs, un = u["grade"], COURSE[u["course"]], UNIT[u["course"]]
    page(f'grades/{u["id"]}/', (f'{g}. sınıf {u["t"][0]}', f'Grade {g} {u["t"][1]}'), u["d"], f"""<main id="main" data-sub="{u['sub']}"><div class="wrap">
<div class="head"><div class="crumb"><a href="../">{b(("Sınıflar", "Grades"))}</a> / <a class="meta" href="../{g}/">{b((f"{g}. sınıf", f"Grade {g}"))}</a> · {b((f"{cs[0]}, {u['no']}. {un[0]}", f"{cs[1]}, {un[1]} {u['no']}"))}</div><h1>{b(u['t'])}</h1><p>{b(u['d'])}</p>
<p class="progress" data-progress="{" ".join(s["id"] for s in u["sims"])}"></p><div class="btns"><a class="btn" id="next" href="../../{u['sims'][0]['id']}/">{b(("Başla", "Start"))}</a><a class="btn alt" href="#test">{b(("Teste geç", "Go to the quiz"))}</a></div></div></div>
<div class="wrap band lesson"><div class="col">
<section><h2>{b(("Simülasyonlar", "Simulations"))}</h2><ol class="steps">{steps}</ol></section>
<section><h2>{b(("Öğrenme çıktıları", "Learning outcomes"))}</h2><ul class="outs">{outs}</ul></section>
<section id="test"><h2>{b(("Kendini sına", "Check yourself"))}</h2><p>{b((f"{g}. sınıf düzeyinde {len(u['q'])} soru.", f"{len(u['q'])} questions at grade {g} level."))} <span id="best"></span></p><div id="mix"></div><button class="btn ink" id="again" type="button" style="margin-top:1.4rem">{b(("Yeniden çöz", "Try again"))}</button><template id="pool">{pool}</template></section>
</div>
<aside><section><h2>{b(("Konular", "Topics"))}</h2><ul class="goals">{"".join(f"<li>{b(x)}</li>" for x in u["k"])}</ul></section>
<section><h3>{b(("Kaynak", "Source"))}</h3><p>{b(("Kodlar ve öğrenme çıktıları MEB Türkiye Yüzyılı Maarif Modeli öğretim programından alınmıştır.", "Codes and outcomes come from Türkiye’s national curriculum (the English is our translation)."))} <a href="{PDF[u['course']]}">{b(("Programı aç (PDF)", "Open the programme (PDF, Turkish)"))}</a></p><p>{b(("Bu sayfayı MEB hazırlamamıştır. Simülasyonlar ders kitabının yerini tutmaz, konuyu denemeni sağlar.", "This page was not made by the Ministry of Education. The simulations support the textbook and do not replace it."))}</p></section></aside></div>
<div class="wash"><div class="wrap band"><h2>{b(("Sıradaki üniteler", "Next units"))}</h2><div class="mods">{near}</div></div></div></main>""", attrs=f' data-module="g{u["id"]}"', img=u["sims"][0]["id"])


def unit_row(u):
    """One bar of the grade page: opens to show the simulations, topics and a link to the unit."""
    done = sum(bool(x) for _, x, _ in u["o"])
    words = fold(" ".join([*u["t"], *u["d"], *(x for k in u["k"] for x in k), *(x for s in u["sims"] for x in s["t"])]))
    sims = "".join(f'<a href="../../{s["id"]}/"><img src="../../img/{s["id"]}.jpg" alt="" width="640" height="400" loading="lazy"><span>{b(s["t"])}</span><i data-id="{s["id"]}"></i></a>' for s in u["sims"])
    un = UNIT[u["course"]]
    label = ("Üniteyi aç", "Open unit") if u["course"] == "fen" else ("Temayı aç", "Open theme")
    title = (f"{u['no']}. {un[0].replace('ü', 'Ü').replace('tema', 'Tema')} – {u['t'][0]}", f"{un[1].capitalize()} {u['no']} – {u['t'][1]}")
    return (f'<details class="unit" data-k="{e(words)}"><summary>{b(title)}</summary><div class="in"><p>{b(u["d"])}</p>'
            f'<div class="usims">{sims}</div><h3>{b(("Konular", "Topics"))}</h3><ul>{"".join(f"<li>{b(k)}</li>" for k in u["k"])}</ul>'
            f'<p class="cover">{b((f"{len(u['o'])} öğrenme çıktısının {done} tanesi simülasyonlu", f"{done} of {len(u['o'])} outcomes have a simulation"))}</p>'
            f'<div class="btns"><a class="btn" href="../{u["id"]}/">{b(label)}</a><a class="btn alt" href="../{u["id"]}/#test">{b(("Testi çöz", "Take the quiz"))}</a></div></div></details>')


def soon_row(no, t):
    return (f'<details class="unit soon" data-k="{e(fold(" ".join(t)))}"><summary>{b((f"{no}. Tema – {t[0]}", f"Theme {no} – {t[1]}"))}<em>{b(("Yakında", "Coming soon"))}</em></summary>'
            f'<div class="in"><p>{b(("Bu temanın simülasyonu henüz hazır değil.", "There is no simulation for this theme yet."))}</p></div></details>')


def grade_pages(units, missing):
    grades = sorted({u["grade"] for u in units})
    cards = ""
    for g in grades:
        us = [u for u in units if u["grade"] == g]
        ids = " ".join(dict.fromkeys(s["id"] for u in us for s in u["sims"]))
        n = {c: sum(u["course"] == c for u in us) for c in COURSE}
        cards += f'<a class="gradecard" href="{g}/"><b>{g}</b><div><h2>{b((f"{g}. sınıf", f"Grade {g}"))}</h2><p>{b((f"{n['fen']} fen bilimleri ünitesi, {n['mat']} matematik teması", f"{n['fen']} science units, {n['mat']} mathematics theme{'s' * (n['mat'] != 1)}"))}</p></div></a>'
        body = ""
        for c in COURSE:
            rows = [(k, soon_row(k, t)) for k, _, t in missing.get((g, c), [])] + [(u["no"], unit_row(u)) for u in us if u["course"] == c]
            body += f'<section class="units" data-sub="{"fizik" if c == "fen" else "matematik"}"><h2 class="subj">{b(COURSE[c])}</h2>{"".join(x for _, x in sorted(rows, key=lambda x: int(x[0])))}</section>'
        tabs = "".join(f'<a href="../{x}/"{" aria-current=" + chr(34) + "page" + chr(34) if x == g else ""}>{b((f"{x}. sınıf", f"Grade {x}"))}</a>' for x in grades)
        page(f"grades/{g}/", (f"{g}. sınıf fen bilimleri ve matematik", f"Grade {g} science and mathematics"), (f"{g}. sınıf Türkiye Yüzyılı Maarif Modeli ünitelerine göre simülasyonlar, öğrenme çıktıları ve testler.", ""),
             f"""<main id="main"><div class="wrap band"><div class="crumb"><a href="../">{b(("Sınıflar", "Grades"))}</a></div><h1>{b((f"{g}. sınıf", f"Grade {g}"))}</h1><p>{b(("Türkiye Yüzyılı Maarif Modeli’ndeki ünite sırasıyla.", "In the unit order of Türkiye’s national curriculum."))}</p><nav class="tabs" aria-label="Sınıflar / Grades">{tabs}</nav>
<p class="progress" data-progress="{ids}"></p><input class="search" id="rq" type="search" data-ph-tr="Ünite veya konu ara…" data-ph-en="Search units or topics…">{body}<p class="none" id="none" hidden>{b(("Sonuç yok. Başka bir kelime dene.", "Nothing found. Try another word."))}</p></div></main>""", img=us[0]["sims"][0]["id"])
    page("grades/", ("Sınıflara göre simülasyonlar", "Simulations by grade"), ("5, 6 ve 7. sınıf Türkiye Yüzyılı Maarif Modeli ünitelerine göre etkileşimli simülasyonlar.", ""),
         f"""<main id="main"><div class="wrap band"><h1>{b(("Sınıfını seç", "Choose your grade"))}</h1><p>{b(("Üniteler MEB’in Türkiye Yüzyılı Maarif Modeli öğretim programına göre dizildi. Her ünitede simülasyonlar, resmî öğrenme çıktıları ve sınıf düzeyinde sorular var.", "Units follow Türkiye’s national curriculum. Each has simulations, the official learning outcomes and questions at grade level."))}</p><div class="gradecards">{cards}</div></div></main>""")


def step(s):
    return f'<li><a href="../../{s["id"]}/"><img src="../../img/{s["id"]}.jpg" alt="" width="640" height="400" loading="lazy"><div><h3>{b(s["t"])}</h3><p>{b(s["d"])}</p></div><i data-id="{s["id"]}"></i></a></li>'


def ticks(m, up=""):
    """Progress marks for a module, filled in by page.js."""
    return '<span class="ticks" aria-hidden="true">' + "".join(f'<i data-id="{s["id"]}"></i>' for s in m["sims"]) + "</span>"


def module_card(m, up=""):
    n = len(m["sims"])
    return (f'<a class="mod" href="{up}modules/{m["id"]}/" data-mod="{m["id"]}" data-sub="{m["sub"]}"><img src="{up}img/{m["sims"][0]["id"]}.jpg" alt="" width="640" height="400" loading="lazy">'
            f'<div><small>{b(SUB[m["sub"]])} · {b((f"{n} simülasyon", f"{n} simulations"))}</small><h3>{b(m["t"])}</h3><p>{b(m["d"])}</p>{ticks(m)}</div></a>')


def module_page(m, mods):
    ids = " ".join(s["id"] for s in m["sims"])
    k = mods.index(m)
    steps = "".join(step(s) for s in m["sims"])
    fs = [(f, s) for s in m["sims"] for f in s["f"]]
    formulas = f'<section><h2>{b(("Bu modülün formülleri", "Formulas in this module"))}</h2><div class="fxs">{"".join(fx(f) for f, _ in fs)}</div></section>' if fs else ""
    seen, terms = set(), ""
    for s in m["sims"]:
        for t in s["k"]:
            if fold(t[0]) not in seen:
                seen.add(fold(t[0]))
                terms += f"<dt>{b((t[0], t[2]))}</dt><dd>{b((t[1], t[3]))}</dd>"
    pool = "".join(f'<div data-sub="{s["sub"]}">{question(q)}<a class="src" href="../../{s["id"]}/" hidden>{b(s["t"])}</a></div>' for s in m["sims"] for q in s["q"])
    near = "".join(module_card(mods[(k + d) % len(mods)], "../../") for d in (1, 2, 3))
    nq = min(10, 3 * len(m["sims"]))
    page(f'modules/{m["id"]}/', m["t"], m["d"], f"""<main id="main" data-sub="{m['sub']}"><div class="wrap">
<div class="head"><div class="crumb"><a href="../">{b(("Modüller", "Modules"))}</a> / <span class="meta">{b(SUB[m['sub']])}</span></div><h1>{b(m['t'])}</h1><p>{b(m['d'])}</p>
<p class="progress" data-progress="{ids}"></p><div class="btns"><a class="btn" id="next" href="../../{m['sims'][0]['id']}/">{b(("Modüle başla", "Start the module"))}</a><a class="btn alt" href="#test">{b(("Modül testine geç", "Go to the module quiz"))}</a></div></div></div>
<div class="wrap band lesson"><div class="col">
<section><h2>{b(("Simülasyonlar", "Simulations"))}</h2><ol class="steps">{steps}</ol></section>
{formulas}
<section id="test"><h2>{b(("Modül testi", "Module quiz"))}</h2><p>{b((f"Bu modülün konularından {nq} soru.", f"{nq} questions on the topics in this module."))} <span id="best"></span></p><div id="mix"></div><button class="btn ink" id="again" type="button" style="margin-top:1.4rem">{b(("Yeniden çöz", "Try again"))}</button><template id="pool">{pool}</template></section>
</div>
<aside><section><h2>{b(("Neler öğreneceksin?", "What you will learn"))}</h2><ul class="goals">{"".join(f"<li>{b(g)}</li>" for g in m["g"])}</ul></section>
<section><h2>{b(("Kavramlar", "Key terms"))}</h2><dl>{terms}</dl></section></aside></div>
<div class="wash"><div class="wrap band"><h2>{b(("Sıradaki modüller", "Next modules"))}</h2><div class="mods">{near}</div></div></div></main>""", attrs=f' data-module="{m["id"]}"', img=m["sims"][0]["id"])


def lesson(s, sims):
    m = s["mod"]
    ms = m["sims"]
    pos = ms.index(s)
    rel = ms[pos + 1:] + ms[:pos]
    rel = (rel + [x for x in sims if x["sub"] == s["sub"] and x["mod"] is not m])[:4]
    after = ms[pos + 1] if pos + 1 < len(ms) else None
    go = (f'<a class="btn" href="../{after["id"]}/">{b(("Sıradaki:", "Next:"))} {b(after["t"])}</a>' if after else
          f'<a class="btn" href="../modules/{m["id"]}/#test">{b(("Modül testini çöz", "Take the module quiz"))}</a>')
    strip = (f'<nav class="strip" aria-label="Modül / Module"><a href="../modules/{m["id"]}/">{b(m["t"])}</a><ol>' + "".join(
        f'<li><a href="../{x["id"]}/"{" aria-current=\"page\"" if x is s else ""}><i data-id="{x["id"]}"></i>{b(x["t"])}</a></li>' for x in ms) + "</ol></nav>")
    lv = tuple(", ".join(LEVEL[c][n] for c in s["lv"]) for n in (0, 1))
    turn = (f'<div class="turn">{TURN}<span>{b(("Telefonunu yan çevirirsen simülasyon tüm ekranı kaplar.", "Turn your phone sideways and the simulation fills the screen."))}</span>'
            f'<button type="button">{b(("Tamam", "OK"))}</button></div>') if s["wide"] else ""
    formulas = "".join(fx(f) for f in s["f"])
    tries = "".join(f'<li><label><input type="checkbox" id="try-{n}"><span>{b(x)}</span></label></li>' for n, x in enumerate(s["e"]))
    terms = "".join(f"<dt>{b((k[0], k[2]))}</dt><dd>{b((k[1], k[3]))}</dd>" for k in s["k"])
    myth = s["m"]
    body = f"""<main id="main" data-sub="{s['sub']}"><div class="wrap">
<div class="head"><div class="crumb"><a href="../">{b(("Simülasyonlar", "Simulations"))}</a> / <a class="meta" href="../modules/{m['id']}/">{b(m['t'])}</a> · {b(lv)}</div><h1>{b(s['t'])}</h1><p>{b(s['d'])}</p></div>
{strip}
{turn}
<div class="lab" id="lab"><div class="left"><div class="stage"><canvas id="cv" role="img" aria-label="{e(s['t'][0])} / {e(s['t'][1])}"></canvas></div>
<div class="bar"><button class="play" id="play" type="button"></button><button id="stepb" type="button">{b(("Adım", "Step"))}</button><button id="slow" type="button" aria-pressed="false">{b(("Yavaş", "Slow"))}</button><button id="reset" type="button">{b(("Sıfırla", "Reset"))}</button><button class="full" id="full" type="button">{b(("Tam ekran", "Full screen"))}</button></div>
<p class="say" id="say"></p></div>
<div class="panel" id="panel"><dl class="read" id="read"></dl></div></div>
<noscript><p>{b(("Simülasyon için JavaScript gerekir. Konu anlatımı aşağıdadır.", "The simulation needs JavaScript. The lesson is below."))}</p></noscript>
<section class="book" id="book" hidden></section>
</div>
<div class="wrap band lesson"><main-col>
<section><h2>{b(("Konu anlatımı", "The idea"))}</h2>{"".join(b(x, "p") for x in s['i'])}{formulas}</section>
<section><h2>{b(("Bunları dene", "Try these"))}</h2><ul class="try">{tries}</ul></section>
<section><h2>{b(("Kendini sına", "Check yourself"))}</h2><div id="quiz">{"".join(question(q) for q in s['q'])}<p class="score" hidden role="status"></p></div></section>
</main-col>
<aside><section><h2>{b(("Kavramlar", "Key terms"))}</h2><dl>{terms}</dl></section>
<section class="myth"><h3>{b(("Sık yapılan hata", "Common mistake"))}</h3><p><q>{b((myth[0], myth[1]))}</q></p><p><strong>{b(("Doğrusu:", "In fact:"))}</strong> {b((myth[2], myth[3]))}</p></section>
<section><h3>{b(("Günlük hayatta", "In real life"))}</h3><p>{b(s['l'])}</p></section></aside>
</div>
<div class="wash"><div class="wrap band"><h2>{b(("Sıradaki simülasyonlar", "Next simulations"))}</h2><div class="btns">{go}</div><div class="grid" style="margin-top:1.3rem">{"".join(card(x, "../") for x in rel)}</div></div></div></main>"""
    body = body.replace("<main-col>", '<div class="col">').replace("</main-col>", "</div>")
    page(s["id"] + "/", s["t"], s["d"], body, f'{ENGINE}{BODY if s["body"] else ""}<script src="../sims/{s["id"]}.js"></script>\n', f' data-id="{s["id"]}"')


def build():
    sims = parse()
    mods = parse_modules({s["id"]: s for s in sims})
    nq = sum(len(s["q"]) for s in sims)
    (OUT / "icon.svg").write_text(LOGO.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" '), "utf-8")
    for s in sims:
        lesson(s, sims)
    for m in mods:
        module_page(m, mods)
    units, missing = parse_curriculum({s["id"]: s for s in sims})
    for u in units:
        unit_page(u, units)
    grade_pages(units, missing)
    subs = "".join(f'<button type="button" data-sub="{k}" aria-pressed="false">{b(v)}</button>' for k, v in SUB.items())
    lvs = "".join(f'<button type="button" class="lv" data-v="{k}" aria-pressed="false">{b(v)}</button>' for k, v in LEVEL.items())
    by = {s["id"]: s for s in sims}
    shown = sorted(sims, key=lambda s: [*SUB].index(s["sub"]))
    ways = "".join(f'<li data-sub="{m["sub"]}"><h3><a href="modules/{m["id"]}/">{b(m["t"])}</a></h3><ol>' + "".join(f'<li><a href="{s["id"]}/"><i data-id="{s["id"]}"></i>{b(s["t"])}</a></li>' for s in m["sims"]) + "</ol></li>" for m in mods)
    grades = "".join(f'<a href="grades/{x}/">{b((f"{x}. sınıf", f"Grade {x}"))}</a>' for x in sorted({u["grade"] for u in units}))
    order = [by[i] for i in FEATURED] + [s for s in shown if s["id"] not in FEATURED]
    cards = "".join(card(s, "", True) for s in order)
    count = {k: sum(s["sub"] == k for s in sims) for k in SUB}
    menu = "".join(f'<button type="button" class="sub" data-sub="{k}" aria-pressed="false"><span>{b(SUB[k])}</span><canvas aria-hidden="true"></canvas></button>' for k, _ in SKY)
    heads = "".join(f'<div class="title" data-sub="{k}"><h2>{b(SUB[k])}</h2><p>{b(fact)}</p></div>' for k, fact in SKY)
    alls = "".join(f'<span data-sub="{k}">{b((f"{count[k]} simülasyonun hepsini göster", f"Show all {count[k]} simulations"))}</span>' for k in SUB)
    days = "".join(f'<div class="today"><div class="live"><img data-src="img/{s["id"]}.jpg" alt=""><iframe data-src="{s["id"]}/?embed" title="{e(s["t"][0])} / {e(s["t"][1])}"></iframe></div><div class="side"><h3>{b(s["t"])}</h3><p>{b(s["e"][0])}</p>{question(s["q"][0])}<p class="score" hidden></p><a class="btn" href="{s["id"]}/">{b(("Dersi aç", "Open the lesson"))}</a></div></div>' for s in sims)
    page("", ("Etkileşimli bilim simülasyonları", "Interactive science simulations"),
         (f"Fizik, kimya, biyoloji, dünya bilimleri ve matematik için {len(sims)} ücretsiz etkileşimli simülasyon, konu anlatımı ve test.", ""),
         f"""<main id="main"><div class="space"><canvas id="hero" aria-hidden="true"></canvas>
<div class="intro"><h1>{b(("Bilimi deneyerek öğren", "Learn science by trying it"))}</h1><p>{b((f"{len(sims)} ücretsiz simülasyon. Bir gezegen seç ve başla.", f"{len(sims)} free simulations. Pick a planet to begin."))}</p>
<form class="ask" id="ask"><input id="q" type="search" data-ph-tr="Ara: hız, asit, hücre…" data-ph-en="Search: velocity, acid, cell…"></form></div>
<div class="arc" id="arc" role="group" aria-label="Dersler / Subjects">{menu}</div>
<div class="wrap pick" id="sims"><div class="top2">{heads}<div class="title" id="found" hidden><h2>{b(("Arama sonuçları", "Search results"))}</h2><p><span id="hits"></span> {b(("simülasyon", "simulations"))}</p></div><div class="chips">{lvs}</div></div>
<div class="grid" id="cards">{cards}</div><p class="none" id="none" hidden>{b(("Sonuç yok. Başka bir kelime dene ya da düzeyi değiştir.", "Nothing found. Try another word or change the level."))}</p>
<p class="more"><button class="btn glass" id="all" type="button" hidden>{alls}</button></p>
<div id="ways"><h3>{b(("Modüller: sırayla öğren", "Modules: learn step by step"))}</h3><ul class="paths">{ways}</ul><h3 class="byclass">{b(("Sınıfına göre", "By grade"))}</h3><nav class="tabs" aria-label="Sınıflar / Grades">{grades}</nav></div></div></div>
<div class="night" id="day" hidden><div class="wrap band"><h2>{b(("Günün deneyi", "Experiment of the day"))}</h2></div></div><template id="days">{days}</template></main>""",
         '<script src="engine/draw.js"></script>\n<script src="planets.js"></script>\n<script src="hero.js"></script>\n', ' class="dark"')
    p = OUT / "index.html"
    p.write_text(p.read_text("utf-8").replace('content="#ffffff"', 'content="#070a1c"'), "utf-8")
    page("modules/", ("Öğrenme modülleri", "Learning modules"), (f"{len(sims)} simülasyon {len(mods)} modülde: hedefler, sıralı simülasyonlar, formüller ve modül testi.", ""),
         f"""<main id="main"><div class="wrap band"><h1>{b(("Modüller", "Modules"))}</h1><p>{b(("Her modül bir konuyu baştan sona işler: simülasyonları sırayla dene, formüllere bak, sonunda testi çöz.", "Each module covers one topic from start to finish: try the simulations in order, look at the formulas, then take the quiz."))}</p>
<p class="progress" data-progress="{" ".join(s["id"] for s in sims)}"></p>
""" + "".join(f'<h2 class="subj" data-sub="{k}">{b(v)}</h2><div class="mods">{"".join(module_card(m, "../") for m in mods if m["sub"] == k)}</div>' for k, v in SUB.items()) + "</div></main>")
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
    page("about/", ("Hakkında", "About"), ("Athene Bilim nedir, kim hazırladı, derste nasıl kullanılır?", ""),
         f"""<main id="main"><div class="wrap band prose"><h1>{b(("Hakkında", "About"))}</h1>
{b(("Athene Bilim, fen ve matematik konularını deneyerek öğrenmek için hazırlanmış ücretsiz bir sitedir. İlkokuldan liseye kadar öğrenciler ve öğretmenler içindir.", "Athene Science is a free site for learning science and mathematics by experimenting. It is for students and teachers from primary to high school."), "p")}
<h2>{b(("Hazırlayanlar", "Created by"))}</h2><div class="people"><b>Mert Yeşil</b><b>Miraz Bakış</b></div>
<h2>{b(("Öğrenciler için", "For students"))}</h2>
{b(("Önce tahmin et, sonra dene. Bir seferde yalnızca bir ayarı değiştirirsen neyin neye yol açtığını görürsün. Ardından konu anlatımını oku ve testi çöz.", "Predict first, then try. Change one setting at a time so you can see what causes what. Then read the lesson and take the quiz."), "p")}
<h2>{b(("Öğretmenler için", "For teachers"))}</h2>
{b(("Simülasyonlar akıllı tahtada tam ekran çalışır. “Bunları dene” soruları grup etkinliği olarak, “Sık yapılan hata” bölümü ise ders başında tartışma sorusu olarak kullanılabilir. Bir sayfayı İngilizce paylaşmak için adresin sonuna ?lang=en ekle.", "Simulations run full screen on smart boards. Use “Try these” as group work and “Common mistake” as a discussion starter. To share a page in English, add ?lang=en to its address."), "p")}
<h2>{b(("Deney defteri", "Lab notebook"))}</h2>
{b(("Simülasyonda “Deftere yaz” düğmesi o anki ayarları ve ölçümleri tabloya ekler. Ayarı değiştirip ölçümü tekrarladıkça grafik çizilir. Tabloyu CSV olarak indirip Excel’de açabilirsin. “Bağlantıyı kopyala” ise ayarları içeren bir adres verir: öğretmen aynı başlangıç durumunu bütün sınıfa gönderebilir.", "The “Save reading” button adds the current settings and readouts to a table. As you change a setting and repeat the reading, a graph appears. You can download the table as CSV and open it in a spreadsheet. “Copy link” gives an address that includes the settings, so a teacher can send the same starting point to the whole class."), "p")}
{b(("Klavye: simülasyona tıkladıktan sonra P oynatır ya da durdurur, R sıfırlar, F tam ekran yapar, N deftere yazar.", "Keyboard: after clicking the simulation, P plays or pauses, R resets, F toggles full screen and N saves a reading."), "p")}
<h2>{b(("Modeller hakkında", "About the models"))}</h2>
{b(("Her simülasyon gerçeğin sadeleştirilmiş bir modelidir. Taneciklerin boyu, renkleri ve sayıları gerçek ölçekte değildir. İklim, salgın ve ekosistem modelleri temel fikri gösterir, tahmin yapmak için kullanılamaz.", "Every simulation is a simplified model of reality. The size, colour and number of particles are not to scale. The climate, epidemic and ecosystem models show the main idea and cannot be used for prediction."), "p")}
<h2>{b(("Gizlilik", "Privacy"))}</h2>
{b(("Üyelik ve reklam yok. Test sonuçların ve deney defterin yalnızca kendi tarayıcında saklanır. Yazı tipleri Google Fonts üzerinden yüklenir.", "No accounts and no ads. Your quiz results and lab notebook are kept only in your own browser. Fonts are loaded from Google Fonts."), "p")}</div></main>""")
    sm = ROOT / "sitemap.xml"
    x = re.sub(r"  <url><loc>https://athenesoftworks\.com/science/.*?</url>\n", "", sm.read_text("utf-8"))
    urls = ["", *(n for n, _ in NAV if n), *(f'modules/{m["id"]}/' for m in mods), *(f"grades/{g}/" for g in sorted({u["grade"] for u in units})), *(f'grades/{u["id"]}/' for u in units), *(s["id"] + "/" for s in sims)]
    sm.write_text(x.replace("</urlset>", "".join(f"  <url><loc>{URL}{u}</loc></url>\n" for u in urls) + "</urlset>"), "utf-8")
    print(len(sims), "simulations,", len(mods), "modules,", len(units), "grade units,", nq, "questions,", len(ts), "terms")


build()
