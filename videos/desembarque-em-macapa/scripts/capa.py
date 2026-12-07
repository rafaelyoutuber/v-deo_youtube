import sys
sys.path.insert(0, "/home/user/macapa/scripts")
from mono import mono
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
BS = "/mnt/skills/examples/canvas-design/canvas-fonts/BigShoulders-Bold.ttf"
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
AMB = (242, 169, 0); GRA = (21, 24, 29)
def make(bgp, out, y0, warm):
    im = Image.open(bgp).convert("RGB").resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.12)
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:720, 0:1280]
    g = np.clip(1 - xx / 1000, 0, 1)[..., None] * 0.55          # escurece à esquerda para o texto
    a = a * (1 - g) + np.array(GRA) * g
    if warm: a = a * np.array([1.06, 1.0, 0.9])
    v = np.clip(((xx - 640) / 900) ** 2 + ((yy - 360) / 600) ** 2, 0, 1)[..., None] * 0.35
    im = Image.fromarray(np.clip(a * (1 - v), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    def txt(xy, s, f, fill):
        sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).text((xy[0] + 6, xy[1] + 8), s, font=f, fill=200, stroke_width=10, stroke_fill=200)
        im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(8)))
        ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, stroke_width=7, stroke_fill=GRA)
    txt((52, y0), "DESEMBARQUE", ImageFont.truetype(BS, 150), (255, 255, 255))
    txt((52, y0 + 150), "EM MACAPÁ", ImageFont.truetype(BS, 190), AMB)
    f = ImageFont.truetype(FB, 34); s = "CHEGAMOS NO AMAPÁ"
    w = int(f.getlength(s)) + 56
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((58, y0 + 380, 58 + w, y0 + 380 + 62), 31, fill=AMB)
    d.text((86, y0 + 390), s, font=f, fill=GRA)
    lg = mono(AMB, 120); im.paste(lg, (1280 - 150, 720 - 100), lg)
    im.save(out, quality=92)
make("capa/p9_2.png", "capa/capa-desembarque-em-macapa.jpg", 40, False)
make("capa/p7_6.png", "capa/capa-desembarque-em-macapa-v2.jpg", 40, True)
