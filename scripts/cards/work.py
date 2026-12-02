"""En qué trabajo: un pueblo con un edificio por producto; arriba lo construido, en el suelo su escala."""
from scripts import sandy, theme
from scripts.cards import village

HEIGHT = 490
GROUND = 390
COLUMNS = ((36, village.shop), (300, village.school), (575, village.station))


def render(ctx: dict, theme_name: str) -> tuple[str, str]:
    c = theme.PALETTES[theme_name]
    profile, section = ctx["profile"], ctx["profile"]["work"]
    scene = village.r(0, 0, theme.WIDTH, GROUND, c["sky"]) + village.r(0, GROUND, theme.WIDTH, HEIGHT - GROUND, c["ground"])
    texts, spoken = "", []
    for (x, building), item in zip(COLUMNS, section["items"]):
        texts += theme.text(x, 108, item["name"], 24, c["ink"], c["sky"], weight=800)
        for offset, line in enumerate(item["built"]):
            texts += theme.text(x, 142 + offset * 30, line, 24, c["ink"], c["sky"])
        for offset, line in enumerate(item["figures"]):
            texts += theme.text(x, GROUND + 40 + offset * 30, line, 24, c["legend"], c["ground"])
        scene += building(x, GROUND, c)
        spoken.append(f'{item["name"]}: {" ".join(item["built"])}. {", ".join(item["figures"])}')
    dog_w, dog_h = sandy.size("sleep")
    scene += sandy.draw("sleep", 840 - dog_w, GROUND + 5 - dog_h)
    body = (f'<clipPath id="k"><rect width="{theme.WIDTH}" height="{HEIGHT}" rx="8"/></clipPath>'
            f'<g clip-path="url(#k)" shape-rendering="crispEdges">{scene}</g>')
    body += theme.text(36, 56, section["title"], 36, c["ink"], c["sky"], font="pixel", weight=700)
    body += theme.text(810, 54, profile["team_line"], 24, c["mute"], c["sky"], anchor="end")
    svg = theme.svg(body + texts, HEIGHT, sandy.CSS + village.CSS)
    return svg, f'{section["title"]}, {profile["team_line"]}. {". ".join(spoken)}.'
