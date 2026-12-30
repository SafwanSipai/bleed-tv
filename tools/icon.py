"""Draws assets/bleed.ico: a play shape that runs off the edge of its tile, a full bleed."""
from PIL import Image, ImageDraw
import os

HOT, INK, N = (255, 75, 46, 255), (255, 255, 255, 255), 2048

def tile(size):
    edge = 0 if size <= 20 else round(N * 0.04)
    im = Image.new("RGBA", (N, N))
    mask = Image.new("L", (N, N))
    ImageDraw.Draw(mask).rounded_rectangle((edge, edge, N - edge, N - edge), radius=round(N * 0.22), fill=255)
    art = Image.new("RGBA", (N, N), HOT)
    ImageDraw.Draw(art).polygon([(N * 0.30, N * 0.17), (N * 1.16, N * 0.60), (N * 0.30, N * 1.03)], fill=INK)
    im.paste(art, (0, 0), mask)
    return im.resize((size, size), Image.LANCZOS)

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
sizes = [16, 20, 24, 32, 40, 48, 64, 128, 256]
tiles = [tile(s) for s in sizes]
tiles[-1].save(os.path.join(root, "bleed.ico"), append_images=tiles[:-1], sizes=[(s, s) for s in sizes])
sheet = Image.new("RGBA", (620, 280), (40, 40, 44, 255))
x = 10
for t in reversed(tiles): sheet.paste(t, (x, 10), t); x += t.width + 6
sheet.save(os.path.join(root, "..", "build", "icon.png"))
