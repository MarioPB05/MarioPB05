"""Sandy: poses, fotogramas de animación y su CSS."""
from scripts import pixel, theme

# Por pose: región de la cola (fila inicial, columnas) con su segundo fotograma, y parche de parpadeo.
POSES = {
    "sit": {
        "sprite": "sandy-sit",
        "tail": {"rows": (22, 27), "cols": 5, "alt_row": 19, "alt": ["..B..", ".BCB.", ".BCB.", ".BCB.", ".BCCB", "..BCC", "...BB"]},
        "blink": {"col": 17, "row": 8, "patch": ["CC", "BB"]},
    },
    "happy": {
        "sprite": "sandy-happy",
        "tail": {"rows": (3, 9), "cols": 6, "alt_row": 3, "alt": ["....B.", "...BCB", "...BCB", "...BCB", "..BCCB", "..BCCB"]},
        "blink": {"col": 23, "row": 8, "patch": ["CC", "BB"]},
    },
    "sleep": {"sprite": "sandy-sleep"},
}

CSS = (
    ".tb,.bl{opacity:0}"
    "@media (prefers-reduced-motion:no-preference){"
    ".ta{animation:wag .7s steps(1) infinite}"
    ".tb{animation:wag .7s steps(1) infinite -.35s}"
    ".bl{animation:blink 4.6s steps(1) infinite}"
    ".z1{animation:doze 3s steps(1) infinite}"
    ".z2{animation:doze 3s steps(1) infinite -1.5s}}"
    "@keyframes wag{0%{opacity:1}50%{opacity:0}}"
    "@keyframes blink{0%,94%{opacity:0}95%,100%{opacity:1}}"
    "@keyframes doze{0%{opacity:1}50%{opacity:.2}}"
)


def _blank(width: int, height: int) -> list[str]:
    return ["." * width for _ in range(height)]


def _stamp(grid: list[str], patch: list[str], col: int, row: int) -> list[str]:
    out = list(grid)
    for offset, line in enumerate(patch):
        target = out[row + offset]
        out[row + offset] = target[:col] + line + target[col + len(line):]
    return out


def size(pose: str) -> tuple[int, int]:
    grid = pixel.load_sprite(POSES[pose]["sprite"])
    return len(grid[0]) * theme.PX, len(grid) * theme.PX


def draw(pose: str, x: int, y: int, flip: bool = True, animate: bool = True) -> str:
    """Sandy con la esquina superior izquierda en (x, y). Con flip mira hacia la izquierda."""
    spec = POSES[pose]
    grid = pixel.load_sprite(spec["sprite"])
    width, height = len(grid[0]), len(grid)
    layers = []
    tail = spec.get("tail") if animate else None
    if tail:
        first, last = tail["rows"]
        still = [row[:tail["cols"]] for row in grid[first:last]]
        grid = _stamp(grid, ["." * tail["cols"]] * (last - first), 0, first)
        layers.append(("ta", _stamp(_blank(width, height), still, 0, first)))
        layers.append(("tb", _stamp(_blank(width, height), tail["alt"], 0, tail["alt_row"])))
    blink = spec.get("blink") if animate else None
    if blink:
        layers.append(("bl", _stamp(_blank(width, height), blink["patch"], blink["col"], blink["row"])))
    parts = [pixel.sprite_svg(grid, theme.DOG, flip=flip, x=x, y=y)]
    for css_class, layer in layers:
        parts.append(f'<g class="{css_class}">{pixel.sprite_svg(layer, theme.DOG, flip=flip, x=x, y=y)}</g>')
    return "".join(parts)
