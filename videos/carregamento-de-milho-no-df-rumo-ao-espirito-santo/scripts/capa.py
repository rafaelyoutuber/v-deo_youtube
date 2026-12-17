# Capas do vídeo de 17/12: carregamento de milho no DF rumo ao Espírito Santo (brutos IMG_2062..2075).
import sys, math
sys.path.insert(0, "/home/user/work17/scripts")
from mono import mono
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
import numpy as np
BS = "/mnt/skills/examples/canvas-design/canvas-fonts/BigShoulders-Bold.ttf"
FBK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
AMB = (242, 169, 0); GRA = (21, 24, 29); RED = (214, 40, 40)

def grade(im):
    im = im.filter(ImageFilter.UnsharpMask(2, 90, 2))
    return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.3)).enhance(1.1)
def base(bgp, cx=0.5, cy=0.5, zoom=1.0, side='L', dark=0.75):
    im = Image.open(bgp).convert("RGB")
    w, h = int(1280 * zoom), int(1280 * zoom * im.height / im.width)
    if h < 720: h = 720; w = int(720 * im.width / im.height)
    im = im.resize((w, h), Image.LANCZOS)
    x0 = int(min(max(0, w * cx - 640), w - 1280)); y0 = int(min(max(0, h * cy - 360), h - 720))
    im = grade(im.crop((x0, y0, x0 + 1280, y0 + 720)))
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:720, 0:1280]
    g = np.clip(1 - (xx if side == 'L' else 1279 - xx) / 760, 0, 1)[..., None] * dark
    a = a * (1 - g) + np.array(GRA) * g
    a = a * np.array([1.05, 1.0, 0.92])
    v = np.clip(((xx - 640) / 900) ** 2 + ((yy - 360) / 560) ** 2, 0, 1)[..., None] * 0.3
    return Image.fromarray(np.clip(a * (1 - v), 0, 255).astype(np.uint8))
def txt(im, xy, s, f, fill, stroke=7):
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).text((xy[0] + 6, xy[1] + 8), s, font=f, fill=210, stroke_width=stroke + 3, stroke_fill=210)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=GRA)
def sticker(im, cx, cy, s, size, bg, fg, ang):
    f = ImageFont.truetype(FBK, size)
    w = int(f.getlength(s)) + size * 1.3; h = int(size * 1.75)
    st = Image.new("RGBA", (int(w) + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
    d.rounded_rectangle((14, 14, 14 + w, 14 + h), 18, fill=(255, 255, 255, 255))
    d.rounded_rectangle((22, 22, 6 + w, 6 + h), 12, fill=bg + (255,))
    d.text((14 + size * 0.65, 14 + h / 2), s, font=f, fill=fg, anchor="lm")
    st = st.rotate(ang, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", st.size, (0, 0, 0, 0)); sh.putalpha(st.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.6)))
    im.paste((0, 0, 0), (int(cx - st.width / 2) + 6, int(cy - st.height / 2) + 10), sh.getchannel("A"))
    im.paste(st, (int(cx - st.width / 2), int(cy - st.height / 2)), st)
def polaroid(im, path, cx, cy, w, ang, crop=None, label=None):
    p = Image.open(path).convert("RGB")
    if crop: p = p.crop(crop)
    p = grade(p); h = int(w * p.height / p.width); p = p.resize((w, h), Image.LANCZOS)
    pad = 14; bot = 64 if label else pad
    card = Image.new("RGBA", (w + 2 * pad, h + pad + bot), (250, 248, 242, 255)); card.paste(p, (pad, pad))
    if label:
        f = ImageFont.truetype(BS, 46); d = ImageDraw.Draw(card)
        d.text((card.width / 2, h + pad + bot / 2), label, font=f, fill=GRA, anchor="mm")
    card = card.rotate(ang, resample=Image.BICUBIC, expand=True)
    sh = card.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.65))
    im.paste((0, 0, 0), (int(cx - card.width / 2) + 10, int(cy - card.height / 2) + 14), sh)
    im.paste(card, (int(cx - card.width / 2), int(cy - card.height / 2)), card)
def logo(im, x=1280 - 140, y=720 - 96):
    lg = mono(AMB, 110); im.paste(lg, (x, y), lg)
def rows(im, R, x, y0):
    for s_, sz, col, dy in R:
        f = ImageFont.truetype(BS, sz); txt(im, (x, y0 + dy), s_, f, col)

S = "/home/user/work17/capa/"   # quadros ampliados 4x com Real-ESRGAN (scripts/upscale.py)
# capa 1: o DAF na cooperativa + o Rafa de capacete
im = base(S + "f2062_38.0_x4.png", cx=0.36, cy=0.5, zoom=1.0, side="L", dark=0.82)
rows(im, [("CARREGANDO", 118, (255, 255, 255), 0), ("MILHO NO DF", 150, AMB, 104), ("RUMO AO ESPÍRITO SANTO", 58, (255, 255, 255), 268)], 46, 52)
polaroid(im, S + "f2065_6.5_x4.png", 1090, 420, 260, 5, crop=(500, 0, 2100, 1280), label="BORA RAPAZIADA")
sticker(im, 300, 600, "DF → ES", 46, RED, (255, 255, 255), -4)
logo(im, 1280 - 140, 20)
im.save(S + "capa-carregamento-milho-df.jpg", quality=93)
# capa 2: o milho caindo da tubulação na carreta
im = base(S + "f2072_2.0_x4.png", cx=0.0, cy=0.55, zoom=1.4, side="L", dark=0.85)
rows(im, [("MIL QUILOS", 130, (255, 255, 255), 0), ("POR PESADA", 150, AMB, 116), ("CARREGAMENTO NA COOPERATIVA", 54, (255, 255, 255), 282)], 46, 46)
sticker(im, 300, 560, "PLANALTINA - DF", 42, AMB, GRA, 3)
logo(im, 1280 - 140, 20)
im.save(S + "capa-carregamento-milho-df-v2.jpg", quality=93)
