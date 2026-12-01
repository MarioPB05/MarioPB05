"""Dibujo a rejilla de píxel: sprites, colinas y discos."""
import math
from pathlib import Path

SPRITES = Path(__file__).parent / "sprites"


def load_sprite(name: str) -> list[str]:
    lines = (SPRITES / f"{name}.txt").read_text().splitlines()
    rows = [line for line in lines if line.strip()]
    width = max(len(row) for row in rows)
    return [row.ljust(width, ".") for row in rows]


def sprite_svg(grid: list[str], palette: dict, px: int = 5, flip: bool = False, x: int = 0, y: int = 0) -> str:
    """Cada letra de la rejilla es un color de la paleta; los píxeles contiguos se unen en un rectángulo."""
    out = []
    for row_index, row in enumerate(grid):
        row = row[::-1] if flip else row
        col = 0
        while col < len(row):
            fill = palette.get(row[col])
            if not fill:
                col += 1
                continue
            run = 1
            while col + run < len(row) and row[col + run] == row[col]:
                run += 1
            out.append(f'<rect x="{x + col * px}" y="{y + row_index * px}" width="{run * px}" height="{px}" fill="{fill}"/>')
            col += run
    return "".join(out)


def ridge_path(values: list[float], top: int, base: int, step: int, width: int = 846, height: int = 300) -> str:
    """Silueta a escalones: altura en raíz cuadrada del valor, normalizada al máximo de la serie."""
    peak = max(values) if values else 0
    last = len(values) - 1
    path = f"M0 {height}"
    for col in range(width // step + 1):
        pos = col * step / width * last if last > 0 else 0
        low = int(pos)
        high = min(last, low + 1)
        value = values[low] + (values[high] - values[low]) * (pos - low) if values else 0
        rise = math.sqrt(value / peak) * (base - top) if peak > 0 else 0
        y = base - round(rise / 5) * 5
        path += f"V{y}H{(col + 1) * step}"
    return path + f"V{height}Z"


def smooth(values: list[float], radius: int) -> list[float]:
    out = []
    for index in range(len(values)):
        window = values[max(0, index - radius):index + radius + 1]
        out.append(sum(window) / len(window))
    return out


def disc(cx: int, cy: int, radius: int, fill: str, px: int = 5) -> str:
    """Círculo de píxeles; radio en celdas."""
    out = []
    for row in range(-radius, radius):
        half = round(math.sqrt(max(0, radius * radius - (row + 0.5) ** 2)))
        if half:
            out.append(f'<rect x="{cx - half * px}" y="{cy + row * px}" width="{2 * half * px}" height="{px}" fill="{fill}"/>')
    return "".join(out)
