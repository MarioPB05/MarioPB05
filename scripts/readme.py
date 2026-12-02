"""Genera el README del perfil a partir de las tarjetas dibujadas."""
from html import escape

from scripts import theme

def picture(slug: str, alt: str, width: str) -> str:
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{slug}-dark.svg">'
            f'<img src="assets/{slug}-light.svg" width="{width}" alt="{escape(alt, quote=True)}"></picture>')


def render_readme(profile: dict, cards: list[dict]) -> str:
    """cards: {"slug", "alt"} en orden, con "url" opcional y "group" para las que van en fila."""
    full = str(theme.WIDTH)
    lines, row = [], []
    for card in cards:
        if card.get("group"):
            row.append(f'<a href="{card["url"]}">{picture(card["slug"], card["alt"], "32%")}</a>')
            continue
        image = picture(card["slug"], card["alt"], full)
        lines.append(f'<a href="{card["url"]}">{image}</a>' if card.get("url") else image)
    if row:
        lines.append('<p align="center">\n' + "\n".join(row) + "\n</p>")
    lines.append(f'<p align="center"><b>{escape(profile["name"])}</b> · {escape(profile["role"])} · '
                 f'<a href="{escape(profile["linkedin"], quote=True)}">LinkedIn</a></p>')
    return "\n\n".join(lines) + "\n"
