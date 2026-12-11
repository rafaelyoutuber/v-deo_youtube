# Capas do vídeo "mostrando pro meu filho como eu faço".
import sys, math
sys.path.insert(0, "/home/user/work/scripts")
from mono import mono
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
import numpy as np
BS = "/mnt/skills/examples/canvas-design/canvas-fonts/BigShoulders-Bold.ttf"
FBK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
AMB = (242, 169, 0); GRA = (21, 24, 29); RED = (214, 40, 40)
C = "/home/user/work/capa/"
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

S = "/home/user/work/capa/"   # quadros escolhidos pela nitidez e ampliados 4x com Real-ESRGAN (scripts/upscale.py)
def bright(path, gm=1.0, out=None):
    im = Image.open(path).convert("RGB")
    if gm != 1.0:
        a = np.asarray(im).astype(np.float32) / 255
        im = Image.fromarray((np.clip(a ** (1 / gm), 0, 1) * 255).astype(np.uint8))
    out = out or path.replace(".png", "_b.png"); im.save(out); return out
# capa 1: o Enzo batendo no pneu com a marreta, ao amanhecer
bg1 = bright(S + "f9_7.5_x4.png", 1.55)
im = base(bg1, cx=0.62, cy=0.5, zoom=1.12, side="L", dark=0.82)
rows(im, [("AULA DE", 104, (255, 255, 255), 0), ("CAMINHÃO", 168, AMB, 92), ("PRO MEU FILHO", 92, (255, 255, 255), 262)], 46, 40)
polaroid(im, S + "f35_21.3_x4.png", 205, 552, 240, -6, crop=(0, 0, 2400, 1856), label="O PAI ENSINA")
sticker(im, 540, 655, "CHECKLIST!", 42, RED, (255, 255, 255), -5)
logo(im, 1280 - 140, 20)
im.save("/home/user/work/capa/capa-mostrando-pro-meu-filho.jpg", quality=93)

# capa 2: a foto do caminhão na balança + o Enzo subindo na cabine
im = base("/home/user/work/bruto/pbalanca.jpeg", cx=0.56, cy=0.52, zoom=1.0, side="L", dark=0.85)
rows(im, [("SUBIMOS NA", 92, (255, 255, 255), 0), ("BALANÇA", 190, AMB, 84), ("COM MEU FILHO", 92, (255, 255, 255), 284)], 46, 40)
polaroid(im, S + "f21_6_x4.png", 1050, 560, 290, 5, crop=(700, 0, 2900, 1856), label="MEU AJUDANTE")
sticker(im, 300, 640, "28.590 KG", 44, AMB, GRA, -4)
logo(im, 1280 - 140, 20)
im.save("/home/user/work/capa/capa-mostrando-pro-meu-filho-v2.jpg", quality=93)
