# Capas do vídeo "Primeira entrega em Macapá": foto do Rafa, título grande e adesivos descontraídos.
import sys, math
sys.path.insert(0, "/home/user/entrega/scripts")
from mono import mono
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
BS = "/mnt/skills/examples/canvas-design/canvas-fonts/BigShoulders-Bold.ttf"
FBK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
AMB = (242, 169, 0); GRA = (21, 24, 29); RED = (214, 40, 40)
def base(bgp, shift=0, zoom=1.0, warm=True, side='L'):
    im = Image.open(bgp).convert("RGB")
    w, h = int(1280 * zoom), int(1280 * zoom * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
    x0 = (w - 1280) // 2 - shift; y0 = (h - 720) // 2
    im = im.crop((x0, y0, x0 + 1280, y0 + 720))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.3)).enhance(1.1)
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:720, 0:1280]
    g = np.clip(1 - (xx if side == 'L' else 1279 - xx) / 820, 0, 1)[..., None] * 0.75
    a = a * (1 - g) + np.array(GRA) * g
    if warm: a = a * np.array([1.05, 1.0, 0.92])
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
    d.rounded_rectangle((14, 14, 14 + w, 14 + h), 18, fill=(255, 255, 255, 255))           # borda branca de adesivo
    d.rounded_rectangle((22, 22, 6 + w, 6 + h), 12, fill=bg + (255,))
    d.text((14 + size * 0.65, 14 + h / 2), s, font=f, fill=fg, anchor="lm")
    st = st.rotate(ang, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", st.size, (0, 0, 0, 0)); sh.putalpha(st.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.6)))
    im.paste((0, 0, 0), (int(cx - st.width / 2) + 6, int(cy - st.height / 2) + 10), sh.getchannel("A"))
    im.paste(st, (int(cx - st.width / 2), int(cy - st.height / 2)), st)
def arrow(im, pts, col=(255, 255, 255)):
    d = ImageDraw.Draw(im)
    d.line(pts, fill=GRA, width=18, joint="curve"); d.line(pts, fill=col, width=10, joint="curve")
    (x1, y1), (x2, y2) = pts[-2], pts[-1]; a = math.atan2(y2 - y1, x2 - x1)
    head = [(x2 + 30 * math.cos(a), y2 + 30 * math.sin(a)), (x2 + 26 * math.cos(a + 2.3), y2 + 26 * math.sin(a + 2.3)),
            (x2 + 26 * math.cos(a - 2.3), y2 + 26 * math.sin(a - 2.3))]
    d.polygon(head, fill=col, outline=GRA, width=4)
def title(im, y0, x=46, right=False):
    rows = [("PRIMEIRA", 132, (255, 255, 255), 0), ("ENTREGA", 196, AMB, 120), ("EM MACAPÁ", 132, (255, 255, 255), 300)]
    for s_, sz, col, dy in rows:
        f = ImageFont.truetype(BS, sz)
        xx = (1280 - x - f.getlength(s_)) if right else x
        txt(im, (xx, y0 + dy), s_, f, col)
def logo(im):
    lg = mono(AMB, 110); im.paste(lg, (1280 - 140, 720 - 96), lg)
# capa 1: Rafa sorrindo no meio da descarga (texto à direita)
im = base("f_25.95.png", shift=30, zoom=1.06, side="R")
title(im, 36, right=True)
sticker(im, 250, 640, "DEU BOM!", 46, RED, (255, 255, 255), -6)
sticker(im, 990, 640, "2 ENTREGAS NUM DIA", 34, AMB, GRA, 3)
im.save("capa-primeira-entrega-em-macapa.jpg", quality=92)
# capa 2: o parceiro "Cachorro Louco" na descarga (texto à direita)
im = base("g_4.6.png", shift=60, zoom=1.12, side="R")
title(im, 36, right=True)
sticker(im, 330, 90, "COM O CACHORRO LOUCO!", 32, RED, (255, 255, 255), -6)
arrow(im, [(330, 140), (350, 200), (410, 225)])
sticker(im, 990, 640, "DESCARGA NA RAÇA", 34, AMB, GRA, 3)
im.save("capa-primeira-entrega-em-macapa-v2.jpg", quality=92)
