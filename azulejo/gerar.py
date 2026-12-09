"""Generate every SVG used by the profile README into assets/.

Run from the repository root:  python3 azulejo/gerar.py

Every file is written for the light and the dark theme, and every file that
contains words is written in Portuguese and in English (suffix -en).

Motion is CSS only, inside each file, because GitHub shows these SVG as images:
no scripts, no external resources, no hover. Three rules hold for all of them:

1. The drawing without any animation is the finished drawing. Elements that
   only exist during the animation carry opacity="0" as a plain attribute.
2. prefers-reduced-motion switches every animation off (see azulejo.REDUCED).
3. Only the banner plays once. Everything further down the page loops slowly,
   because an image starts animating when it loads, not when it is scrolled to.
"""
import json
from pathlib import Path

from azulejo import (MONO, MONO_B, SERIF, SERIF_IT, THEMES, defs, field_states, svg,
                     text_path, text_width, use)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
DATA = json.loads((Path(__file__).parent / "dados" / "dados.json").read_text(encoding="utf-8"))

LANGS = ("pt", "en")
EASE = "cubic-bezier(.2,.7,.2,1)"      # settle: fast start, soft landing
MOVE = "cubic-bezier(.4,0,.2,1)"       # travel between two resting places

T = {
    "pt": {
        "banner_title": "Yuran Carrelo, estudante de Engenharia Informática na Universidade de Aveiro",
        "banner_over": "ENGENHARIA INFORMÁTICA · UNIVERSIDADE DE AVEIRO",
        "banner_line": "Automação, web e bases de dados.",
        "headings": (("02", "Projetos"), ("03", "Ferramentas"), ("04", "Contacto")),
        "pulso": "Monitor de latência com página de estado",
        "cofre": "Cópias de segurança incrementais em Bash",
        "bancada": "Base de dados de uma loja de recondicionados",
        "measurements": "últimas {n} medições",
        "refused": "entrada → a_venda: recusado",
        "path": "entrada → … → vendida",
        "groups": ("DOMINO", "USO", "A APRENDER"),
        "tools_title": "Ferramentas. Domino: Python, Java, Bash. Uso: HTML, CSS, JSON, YAML, Markdown, "
                       "Git, Linux. A aprender: C, C++, SQL Server.",
        "tests": "TESTES A PASSAR",
        "ci": "PROJETOS COM O CI A PASSAR",
        "answers": "LIGAÇÕES COM RESPOSTA",
        "answers_sub": "pulso · {ok} de {total}",
        "updated": "Medido a {date}",
        "stats_title": "{tests} testes a passar nos três projetos; {ci_ok} de {ci_n} projetos com o CI a passar; "
                       "{pct} % das ligações do pulso com resposta. Medido a {date}.",
        "months": ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
                   "setembro", "outubro", "novembro", "dezembro"),
        "date": "{d} de {month} de {y}",
        "decimal": ",",
    },
    "en": {
        "banner_title": "Yuran Carrelo, Informatics Engineering student at the University of Aveiro",
        "banner_over": "INFORMATICS ENGINEERING · UNIVERSITY OF AVEIRO",
        "banner_line": "Automation, web and databases.",
        "headings": (("02", "Projects"), ("03", "Tools"), ("04", "Contact")),
        "pulso": "Latency monitor with a status page",
        "cofre": "Incremental backups in Bash",
        "bancada": "Database of a refurbished electronics shop",
        "measurements": "last {n} measurements",
        "refused": "entrada → a_venda: refused",
        "path": "entrada → … → vendida",
        "groups": ("KNOW WELL", "USE", "LEARNING"),
        "tools_title": "Tools. Know well: Python, Java, Bash. Use: HTML, CSS, JSON, YAML, Markdown, "
                       "Git, Linux. Learning: C, C++, SQL Server.",
        "tests": "TESTS PASSING",
        "ci": "PROJECTS WITH CI PASSING",
        "answers": "CONNECTIONS ANSWERED",
        "answers_sub": "pulso · {ok} of {total}",
        "updated": "Measured on {date}",
        "stats_title": "{tests} tests passing across the three projects; {ci_ok} of {ci_n} projects with CI passing; "
                       "{pct}% of pulso connections answered. Measured on {date}.",
        "months": ("January", "February", "March", "April", "May", "June", "July", "August",
                   "September", "October", "November", "December"),
        "date": "{d} {month} {y}",
        "decimal": ".",
    },
}

# Slugs stay Portuguese in both languages so the file names are predictable.
HEADING_SLUGS = ("projetos", "ferramentas", "contacto")

PROJECTS = {
    "pulso": "PYTHON · GITHUB ACTIONS · HTML",
    "cofre": "BASH · RSYNC · CRON",
    "bancada": "SQL · SQLITE · PYTHON",
}

# (label, what is written on the tile). File extensions and commands, not logos.
TOOLS = (
    (("Python", ".py"), ("Java", ".java"), ("Bash", ".sh")),
    (("HTML", ".html"), ("CSS", ".css"), ("JSON", ".json"), ("YAML", ".yml"),
     ("Markdown", ".md"), ("Git", "git"), ("Linux", "~/")),
    (("C", ".c"), ("C++", ".cpp"), ("SQL Server", ".sql")),
)


def num(value, lang, digits=1):
    return f"{value:.{digits}f}".replace(".", T[lang]["decimal"])


def date_text(iso, lang):
    y, m, d = (int(part) for part in iso.split("-"))
    return T[lang]["date"].format(d=d, month=T[lang]["months"][m - 1], y=y)


def sheen_gradient(theme):
    """The light that runs over the glaze: a soft band, strongest in the middle."""
    strength = "0.6" if theme == "light" else "0.2"
    return ('<linearGradient id="sheen"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity="{strength}"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')


# --- banner: the wall is tiled, light crosses it, the name is left behind -----------

def banner(theme, lang):
    c, t = THEMES[theme], T[lang]
    pitch, size, x0, y0, cols, rows = 96, 92, 20, 22, 13, 3
    final = {(col + 6, row): state for (col, row), state in field_states(7, 3, seed=11).items()}

    # The wall is laid again every `cycle` seconds: an image starts moving when it
    # loads, which can be before anyone is looking at it, so one run is easy to miss.
    # Every animation lasts one whole cycle and only its delay differs, which keeps
    # all of them in step for ever. `hold` gives the page time to appear first.
    cycle, hold = 30, 0.8
    sweep_start, sweep_time, sweep_from, sweep_to, band = hold + 1.45, 1.7, -340, 1500, 180
    speed = (sweep_to - sweep_from) / sweep_time

    def pc(seconds):
        return f"{100 * seconds / cycle:.2f}%"

    body = text_path(t["banner_over"], 56, 96, 15, MONO, c["soft"], tracking=2.2)
    body += text_path("Yuran Carrelo", 52, 176, 78, SERIF, c["ink"], tracking=-1)
    body += f'<g transform="translate(56 204)"><rect class="b" width="64" height="5" fill="{c["gold"]}"/></g>'
    body += text_path(t["banner_line"], 56, 250, 22, SERIF_IT, c["ink"])
    body += text_path("Python · Bash · Java · SQL", 56, 284, 15, MONO, c["blue"], tracking=1)
    assert text_width(t["banner_over"], 15, MONO, 2.2) + 56 < x0 + 6 * pitch, "banner text runs under the tiles"

    clip = ""
    for col in range(cols):
        for row in range(rows):
            x, y = x0 + col * pitch, y0 + row * pitch
            cx, cy = x + size / 2, y + size / 2
            lay = hold + 0.075 * col + 0.06 * row
            # the moment the middle of the band of light is over this tile
            lift = sweep_start + (cx + 0.364 * cy - band / 2 - sweep_from) / speed
            state = final.get((col, row))
            clip += f'<rect x="{x}" y="{y}" width="{size}" height="{size}"/>'
            if state == "full":
                body += use("ghost", cx, cy, size)
                body += use("star", cx, cy, size, f' class="i" style="animation-delay:{lay:.2f}s"')
                continue
            if state == "ghost":
                body += use("ghost", cx, cy, size)
            else:
                # Hides what is underneath (the name) until the tile is lifted.
                body += (f'<g class="k" opacity="0" style="animation-delay:{lift:.2f}s">'
                         f'<rect x="{x - 2}" y="{y - 2}" width="{pitch}" height="{pitch}" fill="{c["bg"]}"/>'
                         + use("ghost", cx, cy, size) + '</g>')
            # Two nested layers so that laying (inner) and lifting (outer) can each
            # keep their own delay from one cycle to the next.
            body += (f'<g transform="translate({cx:g} {cy:g}) scale({size / 100:g})">'
                     f'<g class="o" style="animation-delay:{lift:.2f}s">'
                     f'<use href="#star" x="-50" y="-50" class="x" opacity="0" '
                     f'style="animation-delay:{lay:.2f}s"/></g></g>')

    body += (f'<g clip-path="url(#wall)"><g class="s" opacity="0"><rect x="0" y="-40" width="{band}" height="560" '
             'fill="url(#sheen)" transform="skewX(-20)"/></g></g>')

    lift_ease = "cubic-bezier(.5,0,.75,.4)"
    back, gone = 0.84 * cycle, 0.87 * cycle     # the wall is cleared again before the next run
    assert sweep_start + sweep_time + 0.5 + gone < hold + cycle, "the wall is not clear in time"
    css = (
        f".i{{animation:i {cycle}s infinite both}}"
        f".x{{animation:x {cycle}s infinite both}}"
        f".o{{animation:o {cycle}s infinite}}"
        f".k{{animation:k {cycle}s linear infinite both}}"
        f".b{{animation:b {cycle}s {hold + 2.35:.2f}s infinite both}}"
        f".s{{animation:s {cycle}s linear {sweep_start}s infinite}}"
        f"@keyframes i{{0%{{opacity:0;transform:scale(.8);animation-timing-function:{EASE}}}"
        f"{pc(.55)},{pc(back)}{{opacity:1;transform:none}}{pc(gone)},to{{opacity:0;transform:none}}}}"
        f"@keyframes x{{0%{{opacity:0;transform:scale(.8);animation-timing-function:{EASE}}}"
        f"{pc(.55)},50%{{opacity:1;transform:none}}50.01%,to{{opacity:0;transform:none}}}}"
        f"@keyframes o{{0%{{opacity:1;transform:none;animation-timing-function:{lift_ease}}}"
        f"{pc(.5)},60%{{opacity:0;transform:scale(.88)}}60.01%,to{{opacity:1;transform:none}}}}"
        f"@keyframes k{{0%,{pc(gone)},to{{opacity:1}}{pc(.45)},{pc(back)}{{opacity:0}}}}"
        f"@keyframes b{{0%{{transform:scaleX(0);animation-timing-function:{EASE}}}"
        f"{pc(.7)},95%{{transform:scaleX(1)}}95.01%,to{{transform:scaleX(0)}}}}"
        f"@keyframes s{{0%{{opacity:1;transform:translateX({sweep_from}px)}}"
        f"{pc(sweep_time)}{{opacity:1;transform:translateX({sweep_to}px)}}"
        f"{pc(sweep_time + .01)},to{{opacity:0;transform:translateX({sweep_to}px)}}}}"
    )
    d = defs(c, "star") + sheen_gradient(theme) + f'<clipPath id="wall">{clip}</clipPath>'
    return svg(1280, 332, body, c, t["banner_title"], css=css, defs_=d)


# --- divider: a row of small tiles, with a slow wave of tiles forming ---------------

def strip(theme):
    c = THEMES[theme]
    body = ""
    for i in range(40):
        cx = 18 + i * 32
        if i % 5 in (0, 1):
            body += use("star", cx, 18, 28)
        else:
            body += use("ghost", cx, 18, 28)
            body += use("star", cx, 18, 28, f' class="w" opacity="0" style="animation-delay:{i * 0.2:.1f}s"')
    css = (f".w{{animation:w 18s {MOVE} infinite}}"
           "@keyframes w{0%,9%,100%{opacity:0}3%,6%{opacity:1}}")
    return svg(1280, 36, body, c, "", bg=False, css=css, defs_=defs(c, "star"))


# --- section heading: tile, number, word and a rule ------------------------------------

def heading(theme, number, label, delay):
    c = THEMES[theme]
    width = 760
    body = use("star", 22, 28, 44)
    body += ('<g clip-path="url(#t)"><g class="s" opacity="0"><rect x="0" y="-10" width="36" height="80" '
             'fill="url(#sheen)" transform="skewX(-20)"/></g></g>')
    body += text_path(number, 62, 26, 13, MONO, c["soft"], tracking=2)
    body += text_path(label, 62, 49, 22, SERIF, c["ink"])
    body += f'<rect x="250" y="33" width="{width - 250}" height="2" fill="{c["line"]}"/>'
    # light running once along the grout line
    body += f'<g transform="translate(250 33)"><rect class="r" opacity="0" width="56" height="2" fill="{c["gold"]}"/></g>'
    css = (
        f".s{{animation:s 16s linear {delay}s infinite}}.r{{animation:r 16s {MOVE} {delay}s infinite}}"
        "@keyframes s{0%{opacity:1;transform:translateX(-30px)}7%{opacity:1;transform:translateX(70px)}"
        "7.1%,100%{opacity:0;transform:translateX(70px)}}"
        "@keyframes r{0%,5%{opacity:0;transform:none}8%{opacity:1}17%{opacity:1}"
        f"20%,100%{{opacity:0;transform:translateX({width - 250 - 56}px)}}}}"
    )
    d = defs(c, "star") + sheen_gradient(theme) + '<clipPath id="t"><rect x="0" y="6" width="44" height="44"/></clipPath>'
    return svg(width, 56, body, c, label, bg=False, css=css, defs_=d)


# --- project cards: the left half names the project, the right half shows it working --

PX, PY, PW, PH = 396, 16, 208, 168     # the demo panel: one large tile


def panel(c):
    r, q = 26, 13
    x1, y1 = PX + PW, PY + PH
    corners = "".join(
        f'<path d="M{x} {y}h{sx * rr}a{rr} {rr} 0 0 {1 if sx * sy > 0 else 0} {-sx * rr} {sy * rr}z"/>'
        for rr in (r,) for x, y, sx, sy in ((PX, PY, 1, 1), (x1, PY, -1, 1), (x1, y1, -1, -1), (PX, y1, 1, -1)))
    inner = "".join(
        f'<path d="M{x} {y}h{sx * q}a{q} {q} 0 0 {1 if sx * sy > 0 else 0} {-sx * q} {sy * q}z"/>'
        for x, y, sx, sy in ((PX, PY, 1, 1), (x1, PY, -1, 1), (x1, y1, -1, -1), (PX, y1, 1, -1)))
    return (f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="{c["tile"]}"/>'
            f'<g fill="{c["blue"]}">{corners}</g><g fill="{c["tile"]}">{inner}</g>'
            f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="none" stroke="{c["line"]}" stroke-width="2"/>')


def demo_pulso(c, lang):
    """pulso measures latency and draws the chart: the real series is drawn, point by point."""
    p = DATA["pulso"]
    series = p["serie"][-24:]
    x0, x1, y0, y1 = PX + 20, PX + PW - 20, PY + 46, PY + 128
    lo, hi = min(series), max(series)
    span = (hi - lo) or 1
    pts = [(x0 + (x1 - x0) * i / max(len(series) - 1, 1), y1 - (y1 - y0) * (v - lo) / span)
           for i, v in enumerate(series)]
    path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    grid = "".join(f'<rect x="{x0}" y="{y:g}" width="{x1 - x0}" height="1" fill="{c["line"]}"/>'
                   for y in (y0, (y0 + y1) / 2, y1))
    label = f'{p["alvo"]} · {num(series[-1], lang)} ms'
    body = text_path(label, PX + PW / 2, PY + 27, 12.5, MONO_B, c["ink"], anchor="middle")
    body += grid
    body += (f'<path class="l" d="{path}" pathLength="1" fill="none" stroke="{c["blue"]}" stroke-width="3.5" '
             'stroke-linejoin="round" stroke-dasharray="1 1"/>')
    lx, ly = pts[-1]
    body += f'<g transform="translate({lx:.1f} {ly:.1f})"><circle class="d" r="5" fill="{c["gold"]}"/></g>'
    body += text_path(T[lang]["measurements"].format(n=len(series)), PX + PW / 2, PY + PH - 13, 11.5, MONO,
                      c["soft"], anchor="middle")
    css = (
        f".l{{animation:l 10s {MOVE} infinite}}.d{{animation:d 10s {EASE} infinite}}"
        "@keyframes l{0%{stroke-dashoffset:1;opacity:1}32%,90%{stroke-dashoffset:0;opacity:1}"
        "97%,100%{stroke-dashoffset:0;opacity:0}}"
        "@keyframes d{0%,30%{opacity:0;transform:scale(.6)}36%,90%{opacity:1;transform:none}97%,100%{opacity:0}}"
    )
    return body, css


def demo_cofre(c, lang):
    """cofre keeps dated snapshots: a new one arrives, the oldest is rotated out.

    Each column is a snapshot of three files. A filled cell is data copied in that
    snapshot; an outlined cell is a hard link to data that was already on disk.
    """
    pitch, cell, keep, steps = 33, 26, 5, 3
    gx, gy = PX + (PW - (keep * pitch + cell)) / 2, PY + 26
    cycle, step = 12.0, 4.0

    def column(j):
        out = ""
        for row in range(3):
            y = row * pitch - (3 * pitch - (pitch - cell)) / 2
            if row == j % 3:
                out += (f'<rect x="{-cell / 2}" y="{y}" width="{cell}" height="{cell}" fill="{c["blue"]}"/>'
                        f'<circle cx="0" cy="{y + cell / 2}" r="3" fill="{c["gold"]}"/>')
            else:
                out += (f'<rect x="{-cell / 2 + 1.5}" y="{y + 1.5}" width="{cell - 3}" height="{cell - 3}" fill="none" '
                        f'stroke="{c["blue"]}" stroke-width="3"/>')
        return out

    pct = lambda seconds: f"{100 * seconds / cycle:.2f}%"
    css, cols = "", ""
    for j in range(keep + steps):
        attrs = ""
        if j < steps:            # rotated out during step j
            a, b = j * step + 1.7, j * step + 2.2
            css += f".c{j}{{animation:c{j} {cycle}s linear infinite}}@keyframes c{j}{{0%,{pct(a)}{{opacity:1}}{pct(b)},100%{{opacity:0}}}}"
            attrs = f' class="c{j}"'
        elif j >= keep:          # arrives during step j - keep
            s = j - keep
            a, b = s * step + 0.4, s * step + 0.9
            css += (f".c{j}{{animation:c{j} {cycle}s {EASE} infinite}}@keyframes c{j}{{0%,{pct(a)}{{opacity:0;transform:scale(.85)}}"
                    f"{pct(b)},100%{{opacity:1;transform:none}}}}")
            attrs = f' class="c{j}" opacity="0"'
        cols += f'<g transform="translate({j * pitch + cell / 2} {3 * pitch / 2})"><g{attrs}>{column(j)}</g></g>'
    frames = "0%"
    for s in range(steps):
        a, b = s * step + 2.6, s * step + 3.2
        frames += f",{pct(a)}{{transform:translateX({-s * pitch}px)}}{pct(b)}"
    frames += f",100%{{transform:translateX({-steps * pitch}px)}}"
    css += f".g{{animation:g {cycle}s {MOVE} infinite}}@keyframes g{{{frames}}}"
    css += (f".a{{animation:a {step}s linear infinite}}.z{{animation:z {step}s linear infinite}}"
            "@keyframes a{0%,8%,36%,100%{opacity:0}12%,28%{opacity:1}}"
            "@keyframes z{0%,40%,68%,100%{opacity:0}44%,60%{opacity:1}}")
    body = f'<g transform="translate({gx} {gy})"><g class="g">{cols}</g></g>'
    y = PY + PH - 29
    for word, x, anchor, cls in (("limpar", gx, "start", "z"), ("guardar", gx + keep * pitch + cell, "end", "a")):
        body += text_path(word, x, y, 11.5, MONO, c["soft"], anchor=anchor)
        body += text_path(word, x, y, 11.5, MONO_B, c["ink"], anchor=anchor, attrs=f' class="{cls}" opacity="0"')
    return body, css


def demo_bancada(c, lang):
    """bancada's triggers refuse an invalid step: the unit tries to jump from
    `entrada` straight to `a_venda`, is sent back, and then goes state by state."""
    pitch, cell, n = 34, 26, 6
    gx, cy = PX + (PW - ((n - 1) * pitch + cell)) / 2, PY + 72
    body = f'<rect x="{gx + cell / 2}" y="{cy - 1}" width="{(n - 1) * pitch}" height="2" fill="{c["line"]}"/>'
    for i in range(n):
        body += (f'<rect x="{gx + i * pitch + 1.5}" y="{cy - cell / 2 + 1.5}" width="{cell - 3}" height="{cell - 3}" '
                 f'fill="{c["tile"]}" stroke="{c["blue"]}" stroke-width="3"/>')
    pos = lambda k: f"transform:translateX({(k - (n - 1)) * pitch}px)"
    frames = (f"0%,6%{{{pos(0)}}}9%{{{pos(4)}}}"
              f"10%{{transform:translateX({-pitch - 6}px)}}11%{{transform:translateX({-pitch + 5}px)}}12%{{{pos(4)}}}"
              f"16%,24%{{{pos(0)}}}")
    for k in range(1, n):
        frames += f"{24 + (k - 1) * 10 + 4}%,{24 + k * 10}%{{{pos(k)}}}"
    frames = frames.replace(f",{24 + (n - 1) * 10}%{{{pos(n - 1)}}}", f",94%{{{pos(n - 1)};opacity:1}}")
    frames += f"96.5%{{{pos(n - 1)};opacity:0}}97%{{{pos(0)};opacity:0}}100%{{{pos(0)};opacity:1}}"
    ux = gx + (n - 1) * pitch + cell / 2
    body += f'<g transform="translate({ux} {cy})"><rect class="u" x="-7" y="-7" width="14" height="14" fill="{c["gold"]}"/></g>'
    # the refusal mark, over the state the unit was not allowed to reach
    mx, my = gx + 4 * pitch + cell / 2, cy - cell / 2 - 12
    body += (f'<g class="n" opacity="0" stroke="{c["ink"]}" stroke-width="3">'
             f'<path d="M{mx - 5} {my - 5}l10 10M{mx + 5} {my - 5}l-10 10"/></g>')
    ty = PY + PH - 42
    body += text_path(T[lang]["path"], PX + PW / 2, ty, 11.5, MONO, c["soft"], anchor="middle", attrs=' class="p"')
    body += text_path(T[lang]["refused"], PX + PW / 2, ty, 11.5, MONO_B, c["ink"], anchor="middle",
                      attrs=' class="n" opacity="0"')
    css = (
        f".u{{animation:u 12s {MOVE} infinite}}.n{{animation:n 12s linear infinite}}.p{{animation:p 12s linear infinite}}"
        f"@keyframes u{{{frames}}}"
        "@keyframes n{0%,8%,22%,100%{opacity:0}9.5%,19%{opacity:1}}"
        "@keyframes p{0%,6%,24%,100%{opacity:1}8%,21%{opacity:0}}"
    )
    return body, css


DEMOS = {"pulso": demo_pulso, "cofre": demo_cofre, "bancada": demo_bancada}


def card(theme, lang, key):
    stack = PROJECTS[key]
    c, tagline = THEMES[theme], T[lang][key]
    assert 32 + text_width(tagline, 16.5, SERIF_IT) < PX - 8, f"tagline of {key} ({lang}) runs into the demo"
    body = f'<rect x="1" y="1" width="618" height="198" fill="none" stroke="{c["line"]}" stroke-width="2"/>'
    body += text_path(stack, 32, 52, 11.5, MONO, c["soft"], tracking=1.6)
    body += text_path(key, 30, 112, 52, SERIF, c["ink"], tracking=-0.5)
    body += f'<rect x="32" y="130" width="44" height="4" fill="{c["gold"]}"/>'
    body += text_path(tagline, 32, 166, 16.5, SERIF_IT, c["ink"])
    demo, css = DEMOS[key](c, lang)
    return svg(620, 200, body + panel(c) + demo, c, f"{key}: {tagline}", css=css)


# --- tools: one tile per tool; glazed when in use, bare outline while learning ----------

def tools(theme, lang):
    c, t = THEMES[theme], T[lang]
    width, pitch, size = 760, 108, 84
    master, used, learning = TOOLS
    corner = lambda r, fill: (
        f'<g fill="{fill}"><path d="M0 0h{r}a{r} {r} 0 0 1-{r} {r}z"/><path d="M100 0v{r}a{r} {r} 0 0 1-{r}-{r}z"/>'
        f'<path d="M100 100h-{r}a{r} {r} 0 0 1 {r}-{r}z"/><path d="M0 100v-{r}a{r} {r} 0 0 1 {r} {r}z"/></g>')
    d = (f'<g id="m"><rect width="100" height="100" fill="{c["tile"]}"/>' + corner(26, c["blue"]) + corner(13, c["tile"])
         + f'<rect x="1" y="1" width="98" height="98" fill="none" stroke="{c["line"]}" stroke-width="2"/></g>'
         f'<g id="u"><rect width="100" height="100" fill="{c["tile"]}"/>'
         f'<rect x="6" y="6" width="88" height="88" fill="none" stroke="{c["blue"]}" stroke-width="5"/></g>'
         f'<g id="n"><rect x="3" y="3" width="94" height="94" fill="none" stroke="{c["soft"]}" stroke-width="2.4" '
         'stroke-dasharray="7 6"/></g>')
    body, clip = "", ""

    def group(title, items, ref, col0, y, ink):
        nonlocal body, clip
        x0 = (width - 7 * pitch) / 2 + (pitch - size) / 2 + col0 * pitch
        body += text_path(title, x0, y + 12, 12.5, MONO, c["soft"], tracking=2.4)
        for i, (name, mark) in enumerate(items):
            x, ty = x0 + i * pitch, y + 26
            body += use(ref, x + size / 2, ty + size / 2, size)
            body += text_path(mark, x + size / 2, ty + size / 2 + 6.5, 19 if len(mark) < 5 else 16.5, MONO_B,
                              ink, anchor="middle")
            body += text_path(name, x + size / 2, ty + size + 22, 14.5, MONO, c["ink"], anchor="middle")
            if ref != "n":
                clip += f'<rect x="{x:g}" y="{ty}" width="{size}" height="{size}"/>'

    group(t["groups"][0], master, "m", 0, 4, c["ink"])
    group(t["groups"][2], learning, "n", 4, 4, c["soft"])
    group(t["groups"][1], used, "u", 0, 158, c["ink"])
    body += ('<g clip-path="url(#g)"><g class="s" opacity="0"><rect x="0" y="-40" width="150" height="460" '
             'fill="url(#sheen)" transform="skewX(-20)"/></g></g>')
    css = ("\n.s{animation:s 18s linear 3s infinite}"
           "@keyframes s{0%{opacity:1;transform:translateX(-260px)}14%{opacity:1;transform:translateX(980px)}"
           "14.1%,100%{opacity:0;transform:translateX(980px)}}").strip()
    d += sheen_gradient(theme) + f'<clipPath id="g">{clip}</clipPath>'
    return svg(width, 300, body, c, t["tools_title"], bg=False, css=css, defs_=d)


# --- numbers: written by the workflow, drawn here. No motion: numbers are for reading. ---

def stats(theme, lang):
    c, t = THEMES[theme], T[lang]
    tests, ci, p = DATA["testes"], DATA["ci"], DATA["pulso"]
    total_tests = sum(tests.values())
    ci_ok = sum(1 for state in ci.values() if state == "success")
    ok = p["amostras"] - p["falhas"]
    pct = 100 * ok / p["amostras"] if p["amostras"] else 0
    pct_text = num(pct, lang, 0 if pct == int(pct) else 1)
    date = date_text(DATA["atualizado"], lang)
    cells = (
        (str(total_tests), t["tests"], " · ".join(f"{k} {v}" for k, v in tests.items())),
        (f"{ci_ok}/{len(ci)}", t["ci"], " · ".join(ci)),
        (pct_text + (" %" if lang == "pt" else "%"), t["answers"], t["answers_sub"].format(ok=ok, total=p["amostras"])),
    )
    width, gap = 760, 14
    w = (width - 2 * gap) / 3
    body = ""
    for i, (big, label, sub) in enumerate(cells):
        x = i * (w + gap)
        body += f'<rect x="{x + 1:g}" y="1" width="{w - 2:g}" height="118" fill="{c["tile"]}" stroke="{c["line"]}" stroke-width="2"/>'
        body += f'<path d="M{x + 1:g} 1h22a22 22 0 0 1-22 22z" fill="{c["blue"]}"/><path d="M{x + 1:g} 1h11a11 11 0 0 1-11 11z" fill="{c["tile"]}"/>'
        body += text_path(big, x + 26, 62, 44, SERIF, c["ink"], tracking=-0.5)
        body += f'<rect x="{x + 28:g}" y="74" width="30" height="3" fill="{c["gold"]}"/>'
        body += text_path(label, x + 28, 94, 10.5, MONO_B, c["ink"], tracking=0.9)
        body += text_path(sub, x + 28, 109, 10, MONO, c["soft"])
        assert text_width(label, 10.5, MONO_B, 0.9) < w - 40, f"stats label too long: {label}"
    body += text_path(t["updated"].format(date=date), 2, 142, 11, MONO, c["soft"], tracking=0.4)
    title = t["stats_title"].format(tests=total_tests, ci_ok=ci_ok, ci_n=len(ci), pct=pct_text, date=date)
    return svg(width, 150, body, c, title, bg=False)


def build():
    """Return {file name: SVG text} for everything in assets/."""
    files = {}
    for theme in THEMES:
        files[f"faixa-{theme}.svg"] = strip(theme)
        for lang in LANGS:
            sfx = "" if lang == "pt" else "-en"
            files[f"banner{sfx}-{theme}.svg"] = banner(theme, lang)
            files[f"ferramentas{sfx}-{theme}.svg"] = tools(theme, lang)
            files[f"estatisticas{sfx}-{theme}.svg"] = stats(theme, lang)
            for i, ((number, label), slug) in enumerate(zip(T[lang]["headings"], HEADING_SLUGS)):
                files[f"titulo-{slug}{sfx}-{theme}.svg"] = heading(theme, number, label, 2 + i * 5)
            for key in PROJECTS:
                files[f"cartao-{key}{sfx}-{theme}.svg"] = card(theme, lang, key)
    return files


def main():
    files = build()
    OUT.mkdir(exist_ok=True)
    for stale in OUT.glob("*.svg"):
        if stale.name not in files:
            stale.unlink()
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8")
    print(f"{len(files)} files in {OUT.relative_to(ROOT)}/, "
          f"largest {max(len(v.encode()) for v in files.values()) / 1024:.1f} kB")


if __name__ == "__main__":
    main()
