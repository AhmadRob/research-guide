#!/usr/bin/env python3
"""Research.guide builder (sister of Metrics.guide and Algo.guide).
Pages: src/pages/<slug>.html, each starting with <!--meta {"ghost":"α","lede":"...","focus":2,"meta":[...]}-->
Shortcuts in the body:
  <sec id="x" t="Title" [deep] [noprint] [kind="practice"|"check"]> ... </sec>
  <g k="key">term</g>          glossary tooltip (key in src/glossary.json)
  <fig k="name" cap="..."/>     chart from src/figs.py
  <lab w="name"/>               interactive tool from src/widgets.js
Run: python3 build.py  → writes site/
"""
import json, re, html, os, sys, shutil
ROOT = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(ROOT, "src"); OUT = os.path.join(ROOT, "site")
sys.path.insert(0, SRC); from figs import FIGS

PARTS = json.load(open(os.path.join(SRC, "topics.json")))
GLOSS = json.load(open(os.path.join(SRC, "glossary.json")))
EXTRA = json.load(open(os.path.join(SRC, "extras.json")))
TOPICS = [dict(t, part=i + 1, ptitle=p["title"]) for i, p in enumerate(PARTS) for t in p["topics"]]
BY = {t["slug"]: t for t in TOPICS}
NAME = 'Research<em>.</em>guide'
CREDIT = ('Based on the course <b>ICS 500 Research Methods &amp; Experiment Design in Computing</b> taught by <b>Dr. Moataz Ahmed</b> '
          'at King Fahd University of Petroleum and Minerals (KFUPM). Prepared by Ahmed Abu Alrob.')
MISSING = set()
esc = lambda s: html.escape(s, quote=True)
built = lambda slug: os.path.exists(os.path.join(SRC, "pages", slug + ".html"))

LINKS = [("index.html", "Home"), ("midterm.html", "Midterm, solved"), ("which-method.html", "Which method?"), ("example-paper.html", "A paper, step by step"),
         ("formulas.html", "Formula sheet"), ("cheat-sheet.html", "Cheat sheet"), ("book.html", "Full book"), ("glossary.html", "Glossary"), ("practice.html", "Practice"), ("flashcards.html", "Flashcards")]

def sidebar(cur):
    h = ['<nav class="side" id="side" aria-label="All topics"><div class="side-links">']
    for u, t in LINKS: h.append(f'<a href="{u}"{" aria-current=\"page\"" if u == cur + ".html" else ""}>{t}</a>')
    h.append('</div>')
    for i, p in enumerate(PARTS):
        h.append(f'<div class="part"><h4><span class="mono">Part {i+1}</span>{esc(p["title"])}</h4><ul>')
        for t in p["topics"]:
            a = ' aria-current="page"' if t["slug"] == cur else ""
            star = ' <span class="star" title="Exam focus">★</span>' if t.get("focus") else ""
            h.append(f'<li><a href="{t["slug"]}.html"{a}>{esc(t["title"])}{star}</a></li>')
        h.append('</ul></div>')
    h.append(f'<p class="note">{CREDIT}</p></nav>')
    return "".join(h)

TOPNAV = ('<nav class="topnav" aria-label="Guide pages"><a href="midterm.html">Midterm</a><a href="which-method.html">Which method?</a>'
          '<a href="formulas.html">Formulas</a><a href="practice.html">Practice</a></nav>')

def head(title, desc):
    return f'''<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="claude:search" content="A free multi-page study guide to research methods and experiment design in computing: confidence intervals, alpha, p-values, hypothesis tests, experimental design, regression and threats to validity, with charts, interactive tools, a solved midterm, practice and a glossary. Minimal off-white and violet design like a modern field guide or textbook.">
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,300..900&family=IBM+Plex+Mono:wght@400;500;600&family=Noto+Sans+Math&display=swap" rel="stylesheet">
<link rel="icon" href="assets/favicon.svg?v=2" type="image/svg+xml"><link rel="icon" href="assets/favicon-32.png?v=2" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="assets/apple-touch-icon.png?v=2">
<meta name="theme-color" content="#f7f6f3">
<link rel="stylesheet" href="assets/site.css?v=4">
<script>try{{var t=localStorage.getItem('rg-theme');if(t)document.documentElement.dataset.theme=t;else if(matchMedia('(prefers-color-scheme: dark)').matches)document.documentElement.dataset.theme='dark'}}catch(e){{}}</script><script>try{{if(localStorage.getItem('rg-side')==='1')document.documentElement.classList.add('side-hidden')}}catch(e){{}}</script><script>try{{var s=document.documentElement.style,w=localStorage.getItem('rg-sidew'),u=localStorage.getItem('rg-tocw');if(w)s.setProperty('--side-w',w+'px');if(u)s.setProperty('--toc-w',u+'px')}}catch(e){{}}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M1 1 L9 5 L1 9 Z" fill="var(--d-edge-strong)"/></marker>
</defs></svg>
<div class="ruler" aria-hidden="true"><i id="prog"></i></div>
<header class="top">
  <button class="iconbtn menu-btn" id="menuBtn" aria-label="Open topics" aria-expanded="false" aria-controls="side"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h10"/></svg></button>
  <a class="brand" href="index.html"><b>{NAME}</b><span class="mono">research methods, simply</span></a>
  {TOPNAV}
  <div class="search" role="search"><svg viewBox="0 0 24 24" fill="none" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg><input id="q" type="search" placeholder="Search topics and terms…" autocomplete="off" aria-label="Search the guide"><div class="results" id="res"></div></div>
  <button class="iconbtn" id="theme" aria-label="Switch light or dark"><svg class="tg" viewBox="0 0 24 24" aria-hidden="true"><mask id="tgm"><rect x="-6" y="-6" width="36" height="36" fill="#fff"/><circle class="tg-cut" cx="18.5" cy="5.5" r="7" fill="#000"/></mask><circle class="tg-core" cx="12" cy="12" r="8.5" mask="url(#tgm)"/><path class="tg-rays" d="M12 1.6v2.2M12 20.2v2.2M1.6 12h2.2M20.2 12h2.2M4.65 4.65l1.55 1.55M17.8 17.8l1.55 1.55M4.65 19.35l1.55-1.55M17.8 6.2l1.55-1.55"/></svg></button>
</header>
<div class="scrim" id="scrim"></div>
'''

FOOT = (f'<footer class="foot"><p class="credit">{CREDIT} Dr. Ahmed\'s contact (from the syllabus): moataz@kfupm.edu.sa, office 22/302. '
        'Not official course material: if this guide and the slides disagree, the slides and the instructor win.</p><div class="links"><a href="index.html">Research.guide</a>'
        '<a href="midterm.html">Midterm</a><a href="which-method.html">Which method?</a><a href="glossary.html">Glossary</a><a href="practice.html">Practice</a>'
        '<a href="https://ahmadrob.github.io/ICS-500-Study-Notes/">Old notes</a><a href="about.html">About</a></div></footer>')

TAIL = '''<script>window.MG={base:"",lang:"en",t:{"more":"More","right":"Correct.","wrong":"Not quite.","noHits":"No match for “%s”.","k_topic":"TOPIC","k_section":"SECTION","k_term":"TERM","k_page":"PAGE"}}</script>
<script src="assets/data.en.js?v=4"></script>
<script src="assets/site.js?v=4"></script>
</body>
</html>'''

def expand(body, used):
    def g(m):
        k = m.group(1)
        if k not in GLOSS:
            MISSING.add(k); return m.group(2)
        used.add(k); return f'<dfn data-g="{k}">{m.group(2)}</dfn>'
    body = re.sub(r'<g k="([\w-]+)">(.*?)</g>', g, body, flags=re.S)
    def fig(m):
        k = m.group(1); cap = m.group(2) or ""
        if k not in FIGS: raise SystemExit(f"unknown fig {k}")
        return f'<figure class="fig">{FIGS[k]()}' + (f'<figcaption>{cap}</figcaption>' if cap else "") + '</figure>'
    body = re.sub(r'<fig k="([\w-]+)"(?: cap="([^"]*)")?\s*/>', fig, body)
    body = re.sub(r'<lab w="([\w-]+)"\s*/>', r'<div class="lab no-print" data-widget="\1"></div>', body)
    return body

def sections(body, toc):
    n = 0
    def sec(m):
        nonlocal n
        attrs = m.group(1)
        sid = re.search(r'id="([^"]+)"', attrs).group(1); title = re.search(r't="([^"]+)"', attrs).group(1)
        kind = (re.search(r'kind="([^"]+)"', attrs) or [None, ""])[1]
        cls = "blk reveal" + (" deep" if " deep" in attrs else "") + (" no-print" if "noprint" in attrs else "") + (f" k-{kind}" if kind else "")
        n += 1; toc.append((sid, html.unescape(title), " deep" in attrs))
        extra = ""
        if kind == "practice":
            extra = '<span class="toolbar" style="margin:0 0 0 auto"><button class="chip" type="button" data-open-all="1">Show all answers</button><button class="chip" type="button" data-open-all="0">Hide all</button></span>'
        if kind == "check": extra = '<span class="score"></span>'
        return f'<section class="{cls}" id="{sid}"><div class="sh"><span class="mono">{n:02d}</span><h2>{title}</h2>{extra}</div>'
    return re.sub(r'<sec\b([^>]*)>', sec, body).replace('</sec>', '</section>')

def load(slug):
    if not built(slug): return {"lede": "This page is being written."}, "<p>Soon.</p>"
    raw = open(os.path.join(SRC, "pages", slug + ".html")).read()
    m = re.match(r'\s*<!--meta (.*?)-->', raw, re.S)
    return (json.loads(m.group(1)), raw[m.end():]) if m else ({}, raw)

def topic_page(t):
    meta, body = load(t["slug"])
    used = set(); body = expand(body, used); toc = []
    body = sections(body, toc)
    words = len(re.sub(r'<[^>]+>', ' ', re.sub(r'<svg.*?</svg>', '', body, flags=re.S)).split())
    t.update(mins=max(3, round(words / 190)), secs=[(a, b) for a, b, _ in toc], lede_txt=re.sub(r'<[^>]+>', '', meta["lede"]), used=used,
             qs=re.findall(r'<div class="q">.*?</details></div>', body, re.S))
    t["quiz"] = [dict(q, p=f'Part {t["part"]} · {t["ptitle"]}', u=t["slug"] + ".html", tt=t["title"]) for raw_q in re.findall(r"data-quiz='(.*?)'", body, re.S) for q in json.loads(html.unescape(raw_q))]
    i = TOPICS.index(t); prv = TOPICS[i - 1] if i else None; nxt = TOPICS[i + 1] if i + 1 < len(TOPICS) else None
    pager = '<nav class="pager" aria-label="Previous and next topic">'
    pager += f'<a href="{prv["slug"]}.html"><span class="mono">← Previous</span><b>{esc(prv["title"])}</b></a>' if prv else '<span></span>'
    pager += f'<a class="nx" href="{nxt["slug"]}.html"><span class="mono">Next →</span><b>{esc(nxt["title"])}</b></a>' if nxt else ''
    pager += '</nav>'
    f = t.get("focus", 0)
    badge = {2: '<span class="prio">★ core of the course</span>', 1: '<span class="prio">★ exam focus</span>'}.get(f, "")
    metas = "".join(f'<span class="mono">{esc(x)}</span>' for x in meta.get("meta", []))
    hero = (f'<div class="hero"><div class="ghost" aria-hidden="true">{meta.get("ghost","")}</div>'
            f'<div class="crumb"><span class="mono">Part {t["part"]}</span><span class="mono">{esc(t["ptitle"])}</span></div>'
            f'<h1>{esc(t["title"])}</h1><p class="lede">{meta["lede"]}</p>'
            f'<div class="meta"><span class="mono">≈ {t["mins"]} min read</span>{badge}{metas}</div>'
            '<div class="layers" role="group" aria-label="Reading depth"><button type="button" id="lvQuick" aria-pressed="false">Quick revision</button><button type="button" id="lvFull" aria-pressed="true">Full guide</button></div></div>')
    tocs = "".join(f'<a href="#{a}"{" class=deep" if d else ""}>{esc(b)}</a>' for a, b, d in toc)
    page = (head(f'{t["title"]} · Research.guide', t["lede_txt"]) + '<div class="shell has-toc">' + sidebar(t["slug"]) +
            f'<main id="main" tabindex="-1"><div class="col">{hero}{body}{pager}{FOOT}</div></main>'
            f'<aside class="toc" id="toc" aria-label="On this page"><div class="mono" style="margin-bottom:10px">On this page</div>{tocs}</aside></div>' + TAIL)
    open(os.path.join(OUT, t["slug"] + ".html"), "w").write(page)

def plain_page(e):
    slug = e["slug"]
    if slug in GEN: meta, raw = {}, GEN[slug]()
    else: meta, raw = load(slug)
    used = set(); body = expand(raw, used); toc = []
    body = sections(body, toc).replace("{{STATS}}", stats()).replace("{{PARTS}}", parts_cards())
    e["secs"] = [(a, b) for a, b, _ in toc]
    has = e.get("toc") and toc
    tocs = "".join(f'<a href="#{a}">{esc(b)}</a>' for a, b, _ in toc)
    page = (head(e["ptitle"], e["desc"]) + f'<div class="shell{" has-toc" if has else ""}">' + sidebar(slug) +
            f'<main id="main" tabindex="-1"><div class="col{" wide" if e.get("wide") else ""}">{body}{FOOT}</div></main>' +
            (f'<aside class="toc" id="toc" aria-label="On this page"><div class="mono" style="margin-bottom:10px">On this page</div>{tocs}</aside>' if has else "") + '</div>' + TAIL)
    open(os.path.join(OUT, slug + ".html"), "w").write(page)

def gen_glossary():
    first = {}
    for t in TOPICS:
        for k in sorted(t.get("used", ())): first.setdefault(k, t)
    keys = sorted(GLOSS, key=lambda k: GLOSS[k]["t"].lower().lstrip("αβ0123456789 (").replace("α", "a"))
    h = ['<div class="hero"><div class="crumb"><span class="mono">Reference</span></div><h1>Glossary</h1>'
         f'<p class="lede">{len(GLOSS)} terms from the whole course, A to Z. Each links to the page that explains it.</p></div>']
    cur = None; body = []; letters = []
    for k in keys:
        L = GLOSS[k]["t"].lstrip("(")[:1].upper()
        if not ("A" <= L <= "Z"): L = "#"
        if L != cur:
            if cur is not None: body.append("</dl>")
            body.append(f'<h3 class="gl-l" id="letter-{L if L != "#" else "sym"}">{L}</h3><dl class="gl">'); letters.append(L); cur = L
        t = first.get(k)
        link = f' <a class="gl-to" href="{t["slug"]}.html">{esc(t["title"])} →</a>' if t else ""
        body.append(f'<dt id="{k}">{esc(GLOSS[k]["t"])}</dt><dd>{esc(GLOSS[k]["d"])}{link}</dd>')
    body.append("</dl>")
    nav = '<nav class="gl-nav" aria-label="Letters">' + "".join(f'<a href="#letter-{L if L != "#" else "sym"}">{L}</a>' for L in letters) + "</nav>"
    return "".join(h) + nav + "".join(body)

def gen_practice():
    nq = sum(len(t.get("qs", [])) for t in TOPICS); nz = sum(len(t.get("quiz", [])) for t in TOPICS)
    h = ['<div class="hero"><div class="crumb"><span class="mono">Practice</span></div><h1>Practice</h1>'
         f'<p class="lede">{nq} worked problems from every topic, with answers, and a random mixed quiz drawn from {nz} questions. The <a href="midterm.html">solved midterm</a> is on its own page.</p></div>',
         '<section class="blk" id="test-me"><div class="sh"><h2>Test me</h2></div><div class="lab no-print" data-widget="testme"></div></section>']
    for i, p in enumerate(PARTS):
        h.append(f'<section class="blk" id="part-{i+1}"><div class="sh"><span class="mono">Part {i+1}</span><h2>{esc(p["title"])}</h2><span class="toolbar" style="margin:0 0 0 auto"><button class="chip" type="button" data-open-all="1">Show all answers</button><button class="chip" type="button" data-open-all="0">Hide all</button></span></div>')
        for t in (BY[x["slug"]] for x in p["topics"]):
            if t.get("qs"): h.append(f'<h3 class="pr-t"><a href="{t["slug"]}.html">{esc(t["title"])}</a></h3>' + "".join(t["qs"]))
        h.append("</section>")
    return "".join(h)

def gen_flashcards():
    return ('<div class="hero"><div class="crumb"><span class="mono">Practice</span></div><h1>Flashcards</h1>'
            f'<p class="lede">{len(GLOSS)} cards, one per glossary term, grouped by part. Mark the ones you know; the rest come back. Your progress stays in this browser.</p></div>'
            '<section class="blk"><div data-widget="flashcards"></div><p class="mono">Tap the card or press Space to flip. Arrow keys move between cards.</p></section>')

def gen_book():
    toc = ['<nav class="bk-toc" aria-label="Contents">']
    parts = []
    for i, p in enumerate(PARTS):
        toc.append(f'<h3><span class="mono">Part {i+1}</span> {esc(p["title"])}</h3><ol>')
        parts.append(f'<div class="bk-part" id="part-{i+1}"><span class="mono">Part {i+1}</span><h2>{esc(p["title"])}</h2><p>{esc(p["blurb"])}</p></div>')
        for t in (BY[x["slug"]] for x in p["topics"]):
            meta, body = load(t["slug"])
            body = sections(expand(body, set()), [])
            sl = t["slug"]
            body = re.sub(r'id="([^"]+)"', lambda m: f'id="{sl}-{m.group(1)}"', body)
            body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{sl}-{m.group(1)}"', body)
            toc.append(f'<li><a href="#bk-{sl}">{esc(t["title"])}</a></li>')
            parts.append(f'<article class="bk-topic" id="bk-{sl}"><div class="bk-head"><span class="mono">Part {i+1} · {esc(p["title"])}</span>'
                         f'<h2 class="bk-title">{esc(t["title"])}</h2><p class="lede">{meta.get("lede","")}</p>'
                         f'<a class="mono no-print" href="{sl}.html">Open as its own page →</a></div>{body}</article>')
        toc.append('</ol>')
    toc.append('</nav>')
    hero = ('<div class="hero"><div class="crumb"><span class="mono">Reference</span></div><h1>The full book</h1>'
            f'<p class="lede">All {len(TOPICS)} topics of the course in one place, in reading order: every explanation, chart, worked example and practice question. '
            'Use it to read straight through, to search with Ctrl+F, or to print or save as a PDF. Interactive tools are left out of the printed copy.</p>'
            '<div class="toolbar no-print" style="margin-top:12px"><button class="chip" type="button" onclick="window.print()">Print or save as PDF</button>'
            '<a class="chip" href="cheat-sheet.html">Cheat sheet</a><a class="chip" href="formulas.html">Formula sheet</a></div></div>')
    return hero + "".join(toc) + "".join(parts)

GEN = {"glossary": gen_glossary, "practice": gen_practice, "flashcards": gen_flashcards, "book": gen_book}

def stats():
    labs = sum(len(re.findall(r'<lab w=', load(t["slug"])[1])) for t in TOPICS)
    figs = sum(len(re.findall(r'<fig k=', load(t["slug"])[1])) for t in TOPICS)
    nq = sum(len(t.get("qs", [])) for t in TOPICS)
    return (f'<div class="stat-row"><div><b>{len(TOPICS)}</b><span>topics</span></div><div><b>{figs}</b><span>charts</span></div><div><b>{labs}</b><span>interactive tools</span></div>'
            f'<div><b>{nq}</b><span>worked problems</span></div></div>')

def parts_cards():
    h = ['<div class="parts">']
    for i, p in enumerate(PARTS):
        h.append(f'<div class="pcard reveal"><div><span class="pn">PART {i+1}</span><h3>{esc(p["title"])}</h3><p>{esc(p["blurb"])}</p></div><ol>')
        for t in (BY[x["slug"]] for x in p["topics"]):
            star = " ★" if t.get("focus") else ""
            h.append(f'<li><a href="{t["slug"]}.html">{esc(t["title"])}{star}<span>{t.get("mins", "")} min</span></a></li>')
        h.append(f'</ol><div class="pg" aria-hidden="true">{i+1}</div></div>')
    return "".join(h) + '</div>'

def data_js():
    idx = []
    for t in TOPICS:
        idx.append({"t": t["title"], "d": t["lede_txt"], "u": t["slug"] + ".html", "k": "topic"})
        for sid, st in t["secs"]: idx.append({"t": st, "d": t["title"], "u": f'{t["slug"]}.html#{sid}', "k": "section"})
    for k, g in GLOSS.items(): idx.append({"t": g["t"], "d": g["d"], "u": "glossary.html#" + k, "k": "term"})
    for e in EXTRA:
        idx.append({"t": e["title"], "d": e["desc"], "u": e["slug"] + ".html", "k": "page"})
        for sid, st in e.get("secs", []):
            if e["slug"] not in ("practice", "glossary"): idx.append({"t": st, "d": e["title"], "u": f'{e["slug"]}.html#{sid}', "k": "section"})
    gl = {k: dict(v, u="glossary.html#" + k) for k, v in GLOSS.items()}
    part_of = {}
    for t in TOPICS:
        for k in t.get("used", ()): part_of.setdefault(k, t["part"])
    cards = [[f'Part {part_of.get(k, 1)} · {PARTS[part_of.get(k, 1) - 1]["title"]}', g["t"], g["d"], ""] for k, g in sorted(GLOSS.items(), key=lambda kv: (part_of.get(kv[0], 1), kv[1]["t"].lower()))]
    quiz = [q for t in TOPICS for q in t.get("quiz", [])]
    js = ("window.MG_GLOSS=" + json.dumps(gl, ensure_ascii=False) + ";\nwindow.MG_INDEX=" + json.dumps(idx, ensure_ascii=False) +
          ";\nwindow.MG_CARDS=" + json.dumps(cards, ensure_ascii=False) + ";\nwindow.MG_QUIZ=" + json.dumps(quiz, ensure_ascii=False) + ";\n")
    open(os.path.join(OUT, "assets", "data.en.js"), "w").write(js)

if __name__ == "__main__":
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "assets"))
    open(os.path.join(OUT, "assets", "site.css"), "w").write(open(os.path.join(SRC, "site.css")).read() + "\n" + open(os.path.join(SRC, "rg.css")).read())
    open(os.path.join(OUT, "assets", "site.js"), "w").write(open(os.path.join(SRC, "base.js")).read() + "\n" + open(os.path.join(SRC, "widgets.js")).read() +
        '\n$$("[data-widget]").forEach(el=>{const f=W[el.dataset.widget];if(f){try{f(el);$$("input[type=number]",el).forEach(i=>i.step="any")}catch(e){console.error(e);el.innerHTML=\'<div class="lab-pad">This tool could not load.</div>\'}}});\n}\n')
    for f in os.listdir(os.path.join(SRC, "static")): shutil.copy(os.path.join(SRC, "static", f), os.path.join(OUT, "assets" if f.endswith((".svg", ".png")) else "", f))
    for t in TOPICS: topic_page(t)
    for e in EXTRA:
        if e["slug"] in GEN or built(e["slug"]): plain_page(e)
    plain_page(next(e for e in EXTRA if e["slug"] == "index"))  # again, now that minutes are known
    data_js()
    if MISSING: print("MISSING GLOSS:", sorted(MISSING))
    print("built", len(TOPICS), "topics,", sum(1 for e in EXTRA if e["slug"] in GEN or built(e["slug"])), "pages")
