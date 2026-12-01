"""Trayectoria: línea de tiempo vertical."""
from scripts import sandy, theme
from scripts.cards import base

LINE_X = 190
PITCH = 30
GAP = 26


def render(ctx: dict, theme_name: str) -> tuple[str, str]:
    c = theme.PALETTES[theme_name]
    section = ctx["profile"]["path"]
    texts, nodes, spoken = "", "", []
    y = 112
    first = y
    for item in section["items"]:
        last = y
        texts += theme.text(36, y, item["when"], 26, c["ink"], c["sky"], weight=800)
        nodes += f'<rect x="{LINE_X - 5}" y="{y - 18}" width="15" height="15" fill="{c["near"]}"/>'
        for offset, line in enumerate(item["lines"]):
            texts += theme.text(LINE_X + 30, y + offset * PITCH, line, 24, c["ink"] if offset == 0 else c["mute"], c["sky"])
        spoken.append(f'{item["when"]}: {" ".join(item["lines"])}')
        y += len(item["lines"]) * PITCH + GAP
    height = y + 34
    rail = f'<rect x="{LINE_X}" y="{first - 18}" width="5" height="{last - first + 15}" fill="{c["mid"]}"/>'
    dog_w, dog_h = sandy.size("happy")
    scene = rail + nodes + sandy.draw("happy", 815 - dog_w, height - base.GROUND + 5 - dog_h)
    svg = base.card(c, height, scene, texts, section["title"], css=sandy.CSS)
    return svg, f'{section["title"]}. {". ".join(spoken)}.'
