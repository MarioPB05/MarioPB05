"""Cabecera: nombre, rol y Sandy ante las colinas del último año de contribuciones."""
import random

from scripts import pixel, sandy, theme

HEIGHT = 300
GROUND = 260
# Zonas ocupadas por el nombre, el rol y el stack: ahí no caen estrellas.
TEXT_BOXES = ((0, 15, 700, 105), (0, 100, 440, 140), (0, 140, 470, 185))
ORB = (745, 55)
DOING = {"sit": "sits watching", "happy": "stands wagging her tail at", "sleep": "sleeps in front of"}


def _stars(color: str) -> str:
    rng = random.Random(11)
    spots, tries = [], 0
    while len(spots) < 20 and tries < 4000:
        tries += 1
        x, y = rng.randrange(2, theme.WIDTH // 5 - 2) * 5, rng.randrange(2, 38) * 5
        in_text = any(x0 - 10 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in TEXT_BOXES)
        near_orb = abs(x - ORB[0]) < 45 and abs(y - ORB[1]) < 45
        crowded = any(abs(x - sx) < 60 and abs(y - sy) < 35 for sx, sy in spots)
        aligned = sum(1 for _, sy in spots if sy == y) >= 2
        if not (in_text or near_orb or crowded or aligned):
            spots.append((x, y))
    out = [f'<rect class="s{i % 3}" x="{x}" y="{y}" width="5" height="5" fill="{color}"/>' for i, (x, y) in enumerate(spots)]
    return "".join(out)


def render(ctx: dict, theme_name: str) -> tuple[str, str]:
    c = theme.PALETTES[theme_name]
    profile, weeks, pose = ctx["profile"], ctx["weeks"], ctx["dog_state"]
    scene = f'<rect width="{theme.WIDTH}" height="{HEIGHT}" fill="{c["sky"]}"/>'
    if c["star"]:
        scene += _stars(c["star"])
    scene += pixel.disc(ORB[0], ORB[1], 4, c["orb"])
    scene += f'<path d="{pixel.ridge_path(pixel.smooth(weeks, 6), 160, GROUND, 10)}" fill="{c["far"]}"/>'
    scene += f'<path d="{pixel.ridge_path(pixel.smooth(weeks, 2), 175, GROUND, 10)}" fill="{c["mid"]}"/>'
    scene += f'<path d="{pixel.ridge_path(weeks, 185, GROUND, 15)}" fill="{c["near"]}"/>'
    scene += f'<rect y="{GROUND}" width="{theme.WIDTH}" height="{HEIGHT - GROUND}" fill="{c["ground"]}"/>'
    dog_w, dog_h = sandy.size(pose)
    scene += sandy.draw(pose, 810 - dog_w, GROUND + 5 - dog_h)
    if pose == "sleep":
        zx = 810 - dog_w + 6
        scene += f'<g class="z1">{theme.text(zx, GROUND - dog_h - 6, "z", 24, c["ink"], c["sky"], font="pixel", weight=700)}</g>'
        scene += f'<g class="z2">{theme.text(zx - 24, GROUND - dog_h - 30, "z", 32, c["ink"], c["sky"], font="pixel", weight=700)}</g>'
    body = f'<clipPath id="k"><rect width="{theme.WIDTH}" height="{HEIGHT}" rx="8"/></clipPath><g clip-path="url(#k)" shape-rendering="crispEdges">{scene}</g>'
    body += theme.text(36, 86, profile["name"], 74, c["ink"], c["sky"], font="pixel", weight=700, halo=True)
    body += theme.text(38, 128, profile["role"], 29, c["ink"], c["sky"], halo=True)
    body += theme.text(38, 166, " · ".join(profile["stack"]), 24, c["mute"], c["sky"], halo=True)
    body += theme.text(38, 289, profile["legend"], 24, c["legend"], c["ground"], font="pixel")
    css = sandy.CSS + (
        "@media (prefers-reduced-motion:no-preference){"
        ".s0{animation:twinkle 3.1s steps(1) infinite}.s1{animation:twinkle 4.3s steps(1) infinite -1.2s}}"
        "@keyframes twinkle{0%,80%{opacity:1}81%,100%{opacity:.25}}"
    )
    alt = (f'{profile["name"]}, {profile["role"]}. Works with {", ".join(profile["stack"])}. '
           f'Sandy, a pixel-art dog, {DOING[pose]} hills drawn from {theme.fmt(ctx["total"])} contributions in the last year.')
    return theme.svg(body, HEIGHT, css), alt
