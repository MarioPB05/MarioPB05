"""Cómo trabajo: tres frases."""
from scripts import sandy, theme
from scripts.cards import base

HEIGHT = 290


def render(ctx: dict, theme_name: str) -> tuple[str, str]:
    c = theme.PALETTES[theme_name]
    section = ctx["profile"]["how"]
    texts, scene = "", ""
    for index, line in enumerate(section["items"]):
        y = 112 + index * 46
        scene += f'<rect x="36" y="{y - 17}" width="10" height="10" fill="{c["near"]}"/>'
        texts += theme.text(60, y, line, 24, c["ink"], c["sky"])
    dog_w, dog_h = sandy.size("sit")
    scene += sandy.draw("sit", 820 - dog_w, HEIGHT - 20 + 5 - dog_h)
    svg = base.card(c, HEIGHT, scene, texts, section["title"], css=sandy.CSS, ground=20)
    return svg, f'{section["title"]}. {". ".join(section["items"])}.'
