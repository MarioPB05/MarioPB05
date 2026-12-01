"""Comprobaciones que cada tarjeta debe pasar antes de publicarse."""
import xml.etree.ElementTree as ET

from scripts import theme

MIN_FONT = 24
LARGE_FONT = 32
MAX_KB = 150
SVG = "{http://www.w3.org/2000/svg}"


def check_svg(svg: str) -> list[str]:
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as error:
        return [f"SVG mal formado: {error}"]
    warnings = []
    width = float(root.get("viewBox", f"0 0 {theme.WIDTH} 0").split()[2])
    for node in root.iter(f"{SVG}text"):
        content = "".join(node.itertext())
        label = content[:30]
        size = float(node.get("font-size", "0"))
        if size < MIN_FONT:
            warnings.append(f"texto de {size:g} px (mínimo {MIN_FONT}): «{label}»")
        fill, bg = node.get("fill"), node.get("data-bg")
        if fill and bg:
            ratio = theme.contrast(fill, bg)
            needed = 3 if size >= LARGE_FONT else 4.5
            if ratio < needed:
                warnings.append(f"contraste {ratio:.1f} (mínimo {needed}): «{label}»")
        estimated = theme.estimate_width(content, size, node.get("data-font", "body"), int(node.get("font-weight", "400")))
        x = float(node.get("x", "0"))
        anchor = node.get("text-anchor", "start")
        left = x - estimated if anchor == "end" else x - estimated / 2 if anchor == "middle" else x
        if left < 0 or left + estimated > width:
            warnings.append(f"texto más ancho que la tarjeta: «{label}»")
    size_kb = len(svg.encode()) / 1024
    if size_kb > MAX_KB:
        warnings.append(f"fichero de {size_kb:.0f} KB (máximo {MAX_KB})")
    return warnings
