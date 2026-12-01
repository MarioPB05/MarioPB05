"""Renderiza tarjetas con el Chrome del Mac a ancho de escritorio y de móvil. Uso local."""
import subprocess
import sys
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT = Path(__file__).resolve().parent.parent / "preview"
PAGE_BG = {"dark": "#0d1117", "light": "#ffffff"}


def sheet(name: str, theme_name: str, cards: list[tuple[str, str, int]], width: int) -> Path:
    """cards: (etiqueta, svg, alto). Devuelve la ruta del PNG."""
    OUT.mkdir(exist_ok=True)
    scale = width / 846
    rows, total = "", 24
    for index, (label, svg, height) in enumerate(cards):
        file = OUT / f"{name}-{theme_name}-{index}.svg"
        file.write_text(svg)
        rows += f'<p>{label}</p><img src="{file.name}" width="{width}">'
        total += round(height * scale) + 44
    html = OUT / f"{name}-{theme_name}-{width}.html"
    html.write_text(f'<body style="margin:0;padding:24px;background:{PAGE_BG[theme_name]};color:#8b949e;'
                    f'font:600 13px -apple-system;width:{width}px">{rows}'
                    '<style>p{margin:14px 0 8px}img{display:block;height:auto}</style>')
    png = OUT / f"{name}-{theme_name}-{width}.png"
    density = 2 if width > 400 else 3
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--force-device-scale-factor={density}",
                    f"--window-size={width + 48},{total + 24}", f"--screenshot={png}", f"file://{html}"],
                   check=True, capture_output=True)
    return png


def all_cards(ctx: dict, theme_name: str) -> list[tuple[str, str, int]]:
    import re
    from scripts.cards import github, hero, how, opensource, path, work

    def height(svg: str) -> int:
        return int(re.search(r'height="(\d+)"', svg).group(1))

    cards = []
    for module in (hero, work, how, github, path):
        svg = module.render(ctx, theme_name)[0]
        cards.append((module.__name__.split(".")[-1], svg, height(svg)))
    title = opensource.render_title(ctx, theme_name)[0]
    cards.append(("opensource", title, height(title)))
    return cards


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from scripts.cards import opensource
    from scripts.tests.test_cards import context

    for theme_name in ("dark", "light"):
        ctx = context()
        print(sheet("all", theme_name, all_cards(ctx, theme_name), 846))
        for slug, svg, _, _ in opensource.render(ctx, theme_name):
            (OUT / f"os-{slug}-{theme_name}.svg").write_text(svg)
    print(sheet("all", "dark", all_cards(context(), "dark"), 308))
