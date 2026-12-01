"""En GitHub: cifras que se redibujan cada noche."""
from scripts import theme
from scripts.cards import base

HEIGHT = 250
GAP = 34


def render(ctx: dict, theme_name: str) -> tuple[str, str]:
    c = theme.PALETTES[theme_name]
    section = ctx["profile"]["github"]
    current, longest = ctx["streaks"]
    tiles = [(theme.fmt(ctx["total"]), "contributions"), (theme.fmt(current), "day streak"), (theme.fmt(longest), "best streak")]
    repos = ctx.get("repos")
    if repos:
        tiles += [(theme.fmt(repos["public_repos"]), "public repos"), (theme.fmt(repos["stars"]), "stars")]
    texts = ""
    x = 36
    for figure, label in tiles:
        texts += theme.text(x, 138, figure, 44, c["ink"], c["sky"], weight=800)
        texts += theme.text(x, 172, label, 24, c["mute"], c["sky"])
        x += round(max(theme.estimate_width(figure, 44, "body", 800), theme.estimate_width(label, 24, "body", 400))) + GAP
    svg = base.card(c, HEIGHT, "", texts, section["title"], section["legend"])
    return svg, f'{section["title"]}: ' + ", ".join(f"{figure} {label}" for figure, label in tiles) + ". " + section["legend"] + "."
