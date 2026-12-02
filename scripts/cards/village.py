"""Edificios en pixel art de la tarjeta de trabajo. Coordenadas en píxeles, siempre múltiplos de 5; g es la línea del suelo."""


def r(x: int, y: int, w: int, h: int, fill: str, cls: str = "") -> str:
    attr = f' class="{cls}"' if cls else ""
    return f'<rect{attr} x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'


def colors(c: dict) -> dict:
    return {"wall": c["mid"], "shade": c["far"], "roof": c["near"], "dark": c["ground"], "lit": c["orb"], "signal": c["ink"]}


def shop(x: int, g: int, c: dict) -> str:
    k = colors(c)
    out = r(x, g - 100, 150, 100, k["wall"]) + r(x, g - 10, 150, 10, k["shade"])
    out += r(x + 20, g - 145, 110, 30, k["dark"]) + r(x + 15, g - 150, 120, 5, k["roof"])
    for i in range(5):
        out += r(x + 35 + i * 18, g - 135, 10, 10, k["lit"])
    for i in range(16):
        fill = k["roof"] if i % 2 == 0 else k["lit"]
        out += r(x - 5 + i * 10, g - 115, 10, 20, fill) + (r(x - 5 + i * 10, g - 95, 10, 5, fill) if i % 2 == 0 else "")
    out += r(x + 10, g - 80, 75, 55, k["dark"]) + r(x + 15, g - 75, 65, 45, k["lit"]) + r(x + 45, g - 75, 5, 45, k["dark"])
    out += r(x + 22, g - 60, 16, 20, k["roof"]) + r(x + 17, g - 60, 26, 8, k["roof"])
    out += r(x + 55, g - 50, 20, 15, k["wall"]) + r(x + 60, g - 58, 10, 8, k["wall"])
    out += r(x + 100, g - 75, 40, 75, k["dark"]) + r(x + 106, g - 68, 28, 30, k["lit"]) + r(x + 128, g - 30, 5, 5, k["lit"])
    return out + r(x + 95, g - 5, 50, 5, k["shade"])


def school(x: int, g: int, c: dict) -> str:
    k = colors(c)
    out = r(x, g - 90, 200, 90, k["wall"]) + r(x - 5, g - 100, 210, 10, k["roof"]) + r(x, g - 10, 200, 10, k["shade"])
    out += r(x + 70, g - 150, 60, 60, k["wall"])
    for i in range(4):
        out += r(x + 60 + i * 10, g - 155 - i * 5, 80 - i * 20, 5, k["roof"])
    out += r(x + 85, g - 140, 30, 30, k["lit"]) + r(x + 98, g - 132, 4, 12, k["dark"]) + r(x + 98, g - 124, 10, 4, k["dark"])
    out += r(x + 98, g - 195, 4, 25, k["roof"]) + r(x + 102, g - 195, 22, 14, k["roof"], "fl") + r(x + 102, g - 193, 22, 14, k["roof"], "fm")
    for offset in (12, 42, 138, 168):
        out += r(x + offset, g - 75, 20, 30, k["lit"]) + r(x + offset + 8, g - 75, 4, 30, k["wall"]) + r(x + offset - 2, g - 45, 24, 4, k["shade"])
    out += r(x + 80, g - 60, 40, 60, k["dark"]) + r(x + 98, g - 60, 4, 60, k["wall"]) + r(x + 75, g - 65, 50, 5, k["roof"])
    out += r(x + 86, g - 52, 8, 16, k["lit"]) + r(x + 106, g - 52, 8, 16, k["lit"])
    return out + r(x + 70, g - 5, 60, 5, k["shade"])


def station(x: int, g: int, c: dict) -> str:
    k = colors(c)
    out = r(x, g - 60, 90, 60, k["wall"]) + r(x - 5, g - 70, 100, 10, k["roof"]) + r(x, g - 10, 90, 10, k["shade"])
    out += r(x + 10, g - 40, 22, 40, k["dark"]) + r(x + 45, g - 45, 32, 22, k["lit"]) + r(x + 59, g - 45, 4, 22, k["wall"])
    mast = x + 43
    for i in range(9):
        half = 20 - i * 2
        y = g - 80 - i * 10
        out += r(mast - half, y, 5, 10, k["roof"]) + r(mast + half, y, 5, 10, k["roof"])
        if i % 3 == 0:
            out += r(mast - half, y, 2 * half + 5, 4, k["roof"])
    top = g - 165
    out += r(mast, top - 5, 5, 20, k["roof"]) + r(mast, top - 10, 5, 5, k["lit"], "tip")
    for n in (1, 2, 3):
        reach, height = 12 * n, 6 + 8 * n
        for side in (-1, 1):
            cx = mast + side * (reach + 6)
            wave = r(cx, top - height // 2, 5, height, k["signal"])
            wave += r(cx - side * 5, top - height // 2 - 5, 5, 5, k["signal"]) + r(cx - side * 5, top + height // 2, 5, 5, k["signal"])
            out += f'<g class="wv{n}">{wave}</g>'
    return out


CSS = (
    ".fm{opacity:0}"
    "@media (prefers-reduced-motion:no-preference){"
    ".wv1{animation:wave 2.4s steps(1) infinite}.wv2{animation:wave 2.4s steps(1) infinite .4s}"
    ".wv3{animation:wave 2.4s steps(1) infinite .8s}.tip{animation:wave 1.2s steps(1) infinite}"
    ".fl{animation:flag 1.6s steps(1) infinite}.fm{animation:flag 1.6s steps(1) infinite -.8s}}"
    "@keyframes wave{0%{opacity:1}55%{opacity:.15}}"
    "@keyframes flag{0%{opacity:1}50%{opacity:0}}"
)
