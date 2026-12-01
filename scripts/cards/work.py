"""En qué trabajo: tres productos con su cifra."""
from scripts import sandy, theme
from scripts.cards import base

HEIGHT = 350
COLUMNS = (36, 306, 576)


def render(ctx: dict, theme_name: str) -> tuple[str, str]:
    c = theme.PALETTES[theme_name]
    profile, section = ctx["profile"], ctx["profile"]["work"]
    texts, spoken = "", []
    for x, item in zip(COLUMNS, section["items"]):
        texts += theme.text(x, 112, item["name"], 24, c["ink"], c["sky"], weight=800)
        texts += theme.text(x, 170, item["figure"], 50, c["ink"], c["sky"], weight=800)
        texts += theme.text(x, 204, item["label"], 24, c["mute"], c["sky"])
        texts += theme.text(x, 236, item["extra"], 24, c["mute"], c["sky"])
        spoken.append(f'{item["name"]}: {item["figure"]} {item["label"]}, {item["extra"]}')
    dog_w, dog_h = sandy.size("sleep")
    scene = sandy.draw("sleep", 810 - dog_w, HEIGHT - base.GROUND + 5 - dog_h)
    svg = base.card(c, HEIGHT, scene, texts, section["title"], profile["team_line"], sandy.CSS)
    return svg, f'{section["title"]}. {". ".join(spoken)}. {profile["team_line"]}.'
