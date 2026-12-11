"""Crea 4 ilustraciones planas de prueba en img/ (solo para el demo)."""
import os
from PIL import Image, ImageDraw

W, H = 1200, 2100
AQUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(AQUI, "img"), exist_ok=True)
ESCENAS = [
    ((18, 42, 84), (255, 138, 31), "luna"),
    ((240, 232, 214), (12, 30, 66), "papel"),
    ((28, 110, 120), (255, 209, 102), "ondas"),
    ((12, 30, 66), (82, 181, 192), "check"),
]
for i, (fondo, acento, tipo) in enumerate(ESCENAS, 1):
    im = Image.new("RGB", (W, H), fondo)
    d = ImageDraw.Draw(im)
    for k in range(14):  # textura suave de franjas
        y = k * H / 14
        tono = tuple(min(255, c + (k % 2) * 8) for c in fondo)
        d.rectangle([0, y, W, y + H / 14], fill=tono)
    if tipo == "luna":
        d.ellipse([350, 450, 850, 950], fill=acento)
        d.polygon([(0, 1700), (400, 1150), (700, 1500), (1000, 1050), (W, 1400), (W, H), (0, H)], fill=(8, 20, 40))
    elif tipo == "papel":
        d.rounded_rectangle([250, 500, 950, 1500], radius=40, fill=(255, 255, 255), outline=acento, width=12)
        for k in range(7):
            d.rounded_rectangle([330, 620 + k * 110, 870 - (k % 3) * 120, 660 + k * 110], radius=20, fill=acento)
    elif tipo == "ondas":
        for k in range(18):
            h = [200, 420, 640, 380, 820, 520, 300][k % 7]
            d.rounded_rectangle([140 + k * 52, 1050 - h / 2, 170 + k * 52, 1050 + h / 2], radius=15, fill=acento)
    else:
        d.ellipse([300, 600, 900, 1200], outline=acento, width=40)
        d.line([(450, 900), (570, 1030), (780, 760)], fill=acento, width=50, joint="curve")
    im.save(os.path.join(AQUI, "img", f"{i:02}.png"))
print("4 imágenes en", os.path.join(AQUI, "img"))
