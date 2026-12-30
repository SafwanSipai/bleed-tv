"""Takes Windows hinting out of Inter, so letters keep the shape they were drawn in.

Usage: python tools/fonts.py <folder with Inter's .ttf files>. Needs fonttools. Writes to assets/fonts.
"""
import pathlib, sys
from fontTools.ttLib import TTFont

out = pathlib.Path(__file__).resolve().parent.parent / "assets" / "fonts"
for cut in ("Regular", "Medium", "SemiBold"):
    font = TTFont(pathlib.Path(sys.argv[1]) / f"Inter-{cut}.ttf")
    for table in ("fpgm", "prep", "cvt "):
        if table in font:
            del font[table]
    for name in font.getGlyphOrder():
        font["glyf"][name].removeHinting()
    font["gasp"].gaspRange = {0xFFFF: 0x000A}  # smooth at every size, never fit to the pixel grid
    font.save(out / f"Inter-{cut}.ttf")
