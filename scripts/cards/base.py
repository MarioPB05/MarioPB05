"""Marco común de las tarjetas: fondo de cielo, franja de suelo, título y leyenda."""
from scripts import theme

GROUND = 40
RADIUS = 8


def card(c: dict, height: int, scene: str = "", texts: str = "", title: str = "", legend: str = "",
         css: str = "", width: int = theme.WIDTH, ground: int = GROUND) -> str:
    top = height - ground
    back = (f'<rect width="{width}" height="{height}" fill="{c["sky"]}"/>'
            f'<rect y="{top}" width="{width}" height="{ground}" fill="{c["ground"]}"/>')
    body = (f'<clipPath id="k"><rect width="{width}" height="{height}" rx="{RADIUS}"/></clipPath>'
            f'<g clip-path="url(#k)" shape-rendering="crispEdges">{back}{scene}</g>')
    if title:
        body += theme.text(36, 56, title, 36, c["ink"], c["sky"], font="pixel", weight=700)
    if legend:
        body += theme.text(36, height - 11, legend, 24, c["legend"], c["ground"], font="pixel")
    return theme.svg(body + texts, height, css, width)
