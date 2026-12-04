"""Generate every brand asset into marca/saida/. Run: python3 marca/gerar.py"""
from pathlib import Path

from azulejo import MONO, SERIF, SERIF_IT, THEMES, field, svg, text_path, tile

OUT = Path(__file__).parent / "saida"
OUT.mkdir(exist_ok=True)

PROJECTS = {
    "pulso": ("wave", "pulso", "Monitor de latência com página de estado", "PYTHON · GITHUB ACTIONS · HTML"),
    "cofre": ("vault", "cofre", "Cópias de segurança incrementais em Bash", "BASH · RSYNC · CRON"),
    "bancada": ("grid", "bancada", "Base de dados de uma loja de recondicionados", "SQL · SQLITE · PYTHON"),
}


def banner(theme):
    c = THEMES[theme]
    body = field("star", 596, 22, 7, 3, 92, c, seed=11)
    body += text_path("ENGENHARIA INFORMÁTICA · UNIVERSIDADE DE AVEIRO", 56, 96, 15, MONO, c["soft"], tracking=2.2)
    body += text_path("Yuran Carrelo", 52, 176, 78, SERIF, c["ink"], tracking=-1)
    body += f'<rect x="56" y="204" width="64" height="5" fill="{c["gold"]}"/>'
    body += text_path("Automação, web e bases de dados.", 56, 250, 22, SERIF_IT, c["ink"])
    body += text_path("Python · Bash · Java · SQL", 56, 284, 15, MONO, c["blue"], tracking=1)
    return svg(1280, 332, body, c, "Yuran Carrelo, estudante de Engenharia Informática na Universidade de Aveiro")


def strip(theme, motif="star"):
    """Thin divider: a row of small tiles."""
    c = THEMES[theme]
    body = "".join(tile(motif, 4 + i * 32, 4, 28, c, ghost=(i % 5 not in (0, 1))) for i in range(40))
    return svg(1280, 36, body, c, "", bg=False)


def heading(theme, number, label):
    c = THEMES[theme]
    body = tile("star", 0, 6, 44, c)
    body += text_path(number, 62, 26, 13, MONO, c["soft"], tracking=2)
    body += text_path(label, 62, 49, 22, SERIF, c["ink"])
    width = 1280
    body += f'<rect x="330" y="33" width="{width - 330}" height="2" fill="{c["line"]}"/>'
    return svg(width, 56, body, c, label, bg=False)


def cover(theme, key):
    motif, name, tagline, stack = PROJECTS[key]
    c = THEMES[theme]
    body = field(motif, 692, 22, 6, 3, 92, c, seed=len(key) * 5)
    body += text_path(stack, 56, 100, 15, MONO, c["soft"], tracking=2.2)
    body += text_path(name, 52, 186, 92, SERIF, c["ink"], tracking=-1)
    body += f'<rect x="56" y="212" width="64" height="5" fill="{c["gold"]}"/>'
    body += text_path(tagline, 56, 258, 23, SERIF_IT, c["ink"])
    return svg(1280, 332, body, c, f"{name}: {tagline}")


def card(theme, key):
    """Compact project card for the profile README (two per row)."""
    motif, name, tagline, stack = PROJECTS[key]
    c = THEMES[theme]
    body = f'<rect x="1" y="1" width="618" height="198" fill="none" stroke="{c["line"]}" stroke-width="2"/>'
    body += "".join(tile(motif, 440 + (i % 2) * 84, 16 + (i // 2) * 84, 80, c, **({"gold_cell": 2 + i * 2} if motif == "grid" else {})) for i in range(4))
    body += text_path(stack, 32, 52, 11.5, MONO, c["soft"], tracking=1.6)
    body += text_path(name, 30, 112, 52, SERIF, c["ink"], tracking=-0.5)
    body += f'<rect x="32" y="130" width="44" height="4" fill="{c["gold"]}"/>'
    body += text_path(tagline, 32, 166, 16.5, SERIF_IT, c["ink"])
    return svg(620, 200, body, c, f"{name}: {tagline}")


def main():
    for theme in THEMES:
        (OUT / f"banner-{theme}.svg").write_text(banner(theme))
        (OUT / f"faixa-{theme}.svg").write_text(strip(theme))
        for number, label in (("01", "Sobre mim"), ("02", "Projetos"), ("03", "Ferramentas"), ("04", "Contacto")):
            slug = label.lower().replace(" ", "-")
            (OUT / f"titulo-{slug}-{theme}.svg").write_text(heading(theme, number, label))
        for key in PROJECTS:
            (OUT / f"capa-{key}-{theme}.svg").write_text(cover(theme, key))
            (OUT / f"cartao-{key}-{theme}.svg").write_text(card(theme, key))
    print(sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
