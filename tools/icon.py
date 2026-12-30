"""Draws assets/bleed.ico: a lowercase b with "tv" cut out of it, bleeding from the cuts.

Usage: python tools/icon.py. Needs Pillow and Microsoft Edge, which turns the drawing into pixels.
The sizes under 32 pixels use a simpler drawing, because the letters would only be a smudge there.
"""
import pathlib, subprocess, tempfile
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
EDGE = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
TILE, INK, BLOOD = "#101012", "#f7f5f2", "#ff4b2e"
B = "M88 62q0-14 14-14h76q14 0 14 14v74A144 144 0 1 1 268 406H102q-14 0-14-14Z"

def drip(x, top, end, w):
    """A run of blood from `top` that hangs in a drop at `end`."""
    h = w / 2; r = h * 1.4; n = h * .78
    return (f"M{x-h*1.7} {top}Q{x-h} {top+8} {x-h} {top+34}L{x-n} {end-r*2.6}C{x-n} {end-r*1.8} {x-r} {end-r*1.6} {x-r} {end-r}"
            f"A{r} {r} 0 0 0 {x+r} {end-r}C{x+r} {end-r*1.6} {x+n} {end-r*1.8} {x+n} {end-r*2.6}L{x+h} {top+34}Q{x+h} {top+8} {x+h*1.7} {top}Z")

def tee(x, y, k):
    p = lambda a, b: f"{x+a*k:.1f} {y+b*k:.1f}"
    return (f"M{p(18,8)}L{p(46,0)}L{p(46,34)}L{p(72,34)}L{p(72,58)}L{p(46,58)}L{p(46,112)}Q{p(46,128)} {p(60,128)}Q{p(67,128)} {p(74,125)}"
            f"L{p(74,149)}Q{p(64,153)} {p(52,153)}Q{p(18,153)} {p(18,118)}L{p(18,58)}L{p(0,58)}L{p(0,34)}L{p(18,34)}Z")

def vee(x, y, w, h, t):
    m = x + w / 2
    return f"M{x} {y}H{x+t}L{m} {y+h*.66}L{x+w-t} {y}H{x+w}L{m+t*.52} {y+h}H{m-t*.52}Z"

def drawing(cut, pool, drips, soft):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs>
<filter id="wet" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{soft}"/><feColorMatrix values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 22 -9"/></filter>
<clipPath id="cut"><path d="{cut}"/></clipPath></defs>
<rect width="512" height="512" rx="114" fill="{TILE}"/><path d="{B}" fill="{INK}"/><path d="{cut}" fill="{TILE}"/>
<g fill="{BLOOD}"><path d="{pool}" clip-path="url(#cut)"/><g filter="url(#wet)"><path d="{pool}" clip-path="url(#cut)"/><path d="{' '.join(drips)}"/></g></g></svg>'''

FULL = drawing(tee(148, 172, 1.12) + vee(246, 210, 142, 133, 41),
    "M130 318Q168 304 196 320T246 316Q290 300 318 312T400 298V360H130Z",
    [drip(194, 330, 452, 21), drip(317, 334, 482, 22), drip(227, 330, 392, 12)], 4)
SMALL = drawing("M268 180A82 82 0 1 1 267.9 180Z", "M170 262Q220 236 268 262T370 250V350H170Z", [drip(272, 318, 500, 58)], 6)

def pixels(svg):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        page, shot = pathlib.Path(d, "icon.html"), pathlib.Path(d, "icon.png")
        page.write_text(f"<style>*{{margin:0}}svg{{display:block;width:1024px}}</style>{svg}")
        subprocess.run([EDGE, "--headless", "--disable-gpu", f"--user-data-dir={d}/edge", "--window-size=1024,1024",
            "--default-background-color=00000000", f"--screenshot={shot}", page.as_uri()], check=True, capture_output=True)
        return Image.open(shot).convert("RGBA")

full, small = pixels(FULL), pixels(SMALL)
sizes = [16, 20, 24, 32, 40, 48, 64, 128, 256]
tiles = [(small if s < 32 else full).resize((s, s), Image.LANCZOS) for s in sizes]
tiles[-1].save(ROOT / "assets/bleed.ico", append_images=tiles[:-1], sizes=[(s, s) for s in sizes])

# A sheet to look at: every size on dark and light, and the small ones enlarged.
sheet = Image.new("RGBA", (1240, 860), "#2a2a2e"); sheet.paste("#eceae6", (620, 0, 1240, 860))
for left in (20, 640):
    sheet.alpha_composite(full.resize((440, 440), Image.LANCZOS), (left, 20)); x = left
    for t in reversed(tiles[:-1]): sheet.alpha_composite(t, (x, 480)); x += t.width + 12
    x = left
    for t in tiles[:4]: big = t.resize((t.width * 5, t.width * 5), 0); sheet.alpha_composite(big, (x, 640)); x += big.width + 12
sheet.save(ROOT / "build/icon.png")
