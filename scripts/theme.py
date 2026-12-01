"""Paletas, tipografía incrustada y utilidades de texto comunes a todas las tarjetas."""
from functools import cache
from html import escape
from pathlib import Path

WIDTH = 846
PX = 5
FONTS = Path(__file__).parent / "fonts"

PALETTES = {
    "light": {
        "sky": "#f1e2c4", "far": "#cbd5b5", "mid": "#9fbb92", "near": "#5f9a6e", "ground": "#2c5843",
        "ink": "#1c2b23", "mute": "#465448", "legend": "#cfe3d2", "orb": "#fffaf0", "star": "",
    },
    "dark": {
        "sky": "#13243a", "far": "#1d3a4c", "mid": "#245654", "near": "#3a8566", "ground": "#0f1d19",
        "ink": "#f4efe2", "mute": "#b9c6c0", "legend": "#8fb4a0", "orb": "#f0e6c4", "star": "#cfd9e6",
    },
}

DOG = {
    "C": "#c9793d", "c": "#a25a28", "L": "#e6ab72", "B": "#4a2811", "W": "#fbf8f1",
    "P": "#c98a7a", "N": "#0e0d11", "E": "#0e0d11", "H": "#ffffff",
}

FAMILY = {"body": "A", "pixel": "P"}
WIDTH_FACTOR = {("pixel", 400): 0.56, ("pixel", 700): 0.62, ("body", 400): 0.5, ("body", 800): 0.57}


@cache
def font_css() -> str:
    def face(family: str, weight: str, name: str) -> str:
        data = (FONTS / f"{name}.b64").read_text().strip()
        return f"@font-face{{font-family:'{family}';font-weight:{weight};src:url(data:font/woff2;base64,{data}) format('woff2')}}"

    return face("P", "400 700", "pixelify") + face("A", "400", "atkinson-400") + face("A", "800", "atkinson-800")


def estimate_width(content: str, size: float, font: str, weight: int) -> float:
    factor = WIDTH_FACTOR.get((font, weight), 0.6)
    return len(content) * size * factor


def text(x: float, y: float, content: str, size: int, fill: str, bg: str, font: str = "body",
         weight: int = 400, halo: bool = False, anchor: str = "start") -> str:
    """Texto con su fondo declarado en data-bg, que es contra lo que se mide el contraste."""
    extra = f' paint-order="stroke" stroke="{bg}" stroke-width="8" stroke-linejoin="round"' if halo else ""
    return (f'<text x="{x}" y="{y}" font-family="{FAMILY[font]}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}" data-bg="{bg}" data-font="{font}"{extra}>{escape(content)}</text>')


def svg(body: str, height: int, css: str = "", width: int = WIDTH) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img"><style>{font_css()}{css}</style>{body}</svg>')


def _luminance(color: str) -> float:
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(fg: str, bg: str) -> float:
    high, low = sorted((_luminance(fg), _luminance(bg)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def fmt(number: int) -> str:
    return f"{number:,}"
