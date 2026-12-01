"""Genera los subconjuntos de fuente incrustables. Uso local, una sola vez; necesita fonttools y brotli."""
import base64
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "scripts" / "fonts"
ASCII = "".join(chr(c) for c in range(0x20, 0x7F)) + "·"


def build(source: str, name: str) -> None:
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["kern", "liga"]
    font = TTFont(source)
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=ASCII)
    subsetter.subset(font)
    tmp = OUT / f"{name}.woff2"
    font.flavor = "woff2"
    font.save(tmp)
    (OUT / f"{name}.b64").write_text(base64.b64encode(tmp.read_bytes()).decode())
    tmp.unlink()


if __name__ == "__main__":
    pixelify, atkinson_400, atkinson_800 = sys.argv[1:4]
    build(pixelify, "pixelify")
    build(atkinson_400, "atkinson-400")
    build(atkinson_800, "atkinson-800")
