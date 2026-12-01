"""Código abierto: una tarjeta estrecha por repo, cada una con su enlace."""
from scripts import theme
from scripts.cards import base

WIDTH = 275
HEIGHT = 210


def render_title(ctx: dict, theme_name: str) -> tuple[str, str]:
    c = theme.PALETTES[theme_name]
    title = ctx["profile"]["open_source"]["title"]
    return base.card(c, 90, title=title, ground=10), title


def render(ctx: dict, theme_name: str) -> list[tuple[str, str, str, str]]:
    """Devuelve (slug, svg, alt, url) por repo público; los que no lo son se omiten."""
    c = theme.PALETTES[theme_name]
    known = (ctx.get("repos") or {}).get("repos", {})
    out = []
    for item in ctx["profile"]["open_source"]["items"]:
        if known.get(item["repo"], {}).get("public") is False:
            continue
        texts = theme.text(24, 50, item["name"], 26, c["ink"], c["sky"], font="pixel", weight=700)
        for offset, line in enumerate(item["lines"]):
            texts += theme.text(24, 96 + offset * 30, line, 24, c["ink"], c["sky"])
        texts += theme.text(24, HEIGHT - 12, item["stack"], 24, c["legend"], c["ground"])
        svg = base.card(c, HEIGHT, texts=texts, width=WIDTH)
        alt = f'{item["name"]}: {" ".join(item["lines"])}. {item["stack"]}.'
        out.append((item["repo"].split("/")[1], svg, alt, f'https://github.com/{item["repo"]}'))
    return out
