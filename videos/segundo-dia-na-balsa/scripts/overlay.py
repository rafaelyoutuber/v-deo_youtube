# Gráficos do vídeo: legendas suaves, caixas de vidro (glass widgets) à esquerda, capítulos e logo.
import json, subprocess, sys, math, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/home/user/balsa/scripts")
sys.path.insert(0, "/home/user/vin/src")
from mono import mono

B = "/home/user/balsa/build"
W, H, FPS = 1920, 1080, 30
TL = json.load(open(f"{B}/timeline.json"))
LIMIT = None; START = 0.0
if len(sys.argv) > 2: START, LIMIT = float(sys.argv[1]), float(sys.argv[2])
OUT = sys.argv[3] if len(sys.argv) > 3 else f"{B}/video_gfx.mp4"

SOFT_AMB = (255, 214, 140)      # âmbar suave para a palavra ativa
FS = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FM = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
BS = "/mnt/skills/examples/canvas-design/canvas-fonts/BigShoulders-Bold.ttf"
_fc = {}
def font(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
_emo = ImageFont.truetype(EMO, 109)
def emoji_img(e, size):
    im = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), e, font=_emo, embedded_color=True)
    bb = im.getbbox(); im = im.crop(bb) if bb else im
    r = size / max(im.size)
    return im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
eo = lambda x: 1 - (1 - clamp(x)) ** 3

# ---------- mapa fonte -> tempo final ----------
def clip_end(t):
    for c in TL:
        if c["t0"] <= t < c["t1"]: return c["t1"]
    return t
def s2o(part, ts, kinds=("hook", "body")):
    res = []
    for c in TL:
        if c["kind"] in kinds and c["part"] == part and c["a"] - 0.02 <= ts <= c["b"] + 0.02:
            res.append(c["t0"] + (ts - c["a"]) / c["sp"])
    return res

# ---------- legendas ----------
FIX = {"farangos": "faróis", "Gran": "Grão-Pará,", "gabine.": "cabine.", "piqui,": "pequi,", "presença": "prestação",
       "querosene": "Querosene", "babão": "babão", "chabinho": "chavinho", "rodo": "rodas"}
DROP_TEXT = {"Pará": None}
SKIP_PARTS = {6, 8}
words = []
for p in range(1, 9):
    if p in SKIP_PARTS: continue
    for s in json.load(open(f"/home/user/balsa/tr/p{p}.json")):
        if p == 4 and s["t"].strip() in ("Obrigado.", "Eita."): continue
        for i, (ws, we, w) in enumerate(s["w"]):
            w = w.strip()
            if not w: continue
            if w == "Pará" and i > 0 and s["w"][i - 1][2].strip() == "Gran": continue
            w = FIX.get(w, w)
            for c in TL:
                if c["kind"] in ("hook", "body") and c["part"] == p and c["a"] <= ws + 0.03 and ws < c["b"] - 0.05:
                    o0 = c["t0"] + (max(ws, c["a"]) - c["a"]) / c["sp"]
                    o1 = c["t0"] + (min(we, c["b"]) - c["a"]) / c["sp"]
                    words.append([o0, max(o1, o0 + 0.12), w, c["t1"]])
words.sort()
# blocos de até 6 palavras / 34 caracteres
chunks, cur = [], []
for w in words:
    if cur and (w[0] - cur[-1][1] > 0.6 or len(cur) >= 6 or len(" ".join(x[2] for x in cur + [w])) > 34 or cur[-1][3] != w[3]):
        chunks.append(cur); cur = []
    cur.append(w)
    if w[2][-1:] in ".?!": chunks.append(cur); cur = []
if cur: chunks.append(cur)
CAPS = []
for i, c in enumerate(chunks):
    st = c[0][0]; en = min(c[-1][1] + 0.5, c[-1][3])
    if i + 1 < len(chunks): en = min(en, chunks[i + 1][0][0])
    CAPS.append((st, en, c))
def fmt_word(w, first):
    w = w.strip()
    return w[:1].upper() + w[1:] if first else w
_capc = {}
def caption_img(ci, active):
    key = (ci, active)
    if key in _capc: return _capc[key]
    st, en, c = CAPS[ci]
    f = font(FS, 46)
    toks = [fmt_word(w[2], j == 0) for j, w in enumerate(c)]
    toks[-1] = toks[-1].rstrip(",")
    sp = f.getlength(" ")
    widths = [f.getlength(t) for t in toks]
    tw = int(sum(widths) + sp * (len(toks) - 1))
    pad_x, pad_y = 30, 16
    w_, h_ = tw + pad_x * 2, 46 + pad_y * 2 + 10
    im = Image.new("RGBA", (w_ + 40, h_ + 40), (0, 0, 0, 0))
    bg = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    x = 20 + pad_x
    for t, wd in zip(toks, widths):
        d.text((x, 20 + pad_y + 3), t, font=f, fill=(0, 0, 0, 200), stroke_width=4, stroke_fill=(0, 0, 0, 200)); x += wd + sp
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(im); x = 20 + pad_x
    for j, (t, wd) in enumerate(zip(toks, widths)):
        d.text((x, 20 + pad_y), t, font=f, fill=(SOFT_AMB if j == active else (246, 244, 238)) + (255,), stroke_width=1, stroke_fill=(30, 30, 30, 160)); x += wd + sp
    _capc[key] = im
    return im
def caption_at(t):
    for ci, (st, en, c) in enumerate(CAPS):
        if st <= t < en:
            act = -1
            for j, w in enumerate(c):
                if w[0] <= t: act = j
            a = clamp((t - st) / 0.12) * clamp((en - t) / 0.12)
            return caption_img(ci, act), a
    return None, 0

# ---------- caixas de vidro ----------
def glass_box(base, x, y, w, h, alpha, radius=20):
    """base: PIL RGB frame; desenha um retângulo de vidro fosco"""
    reg = base.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(16))
    arr = np.asarray(reg).astype(np.float32)
    arr = arr * 0.72 + np.array([255, 255, 255], np.float32) * 0.10  # escurece de leve + véu branco
    reg = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=int(255 * alpha))
    # sombra suave
    shp = 24
    sh = Image.new("L", (w + shp * 2, h + shp * 2), 0)
    ImageDraw.Draw(sh).rounded_rectangle((shp, shp + 6, shp + w, shp + h + 6), radius, fill=int(90 * alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    base.paste((0, 0, 0), (x - shp, y - shp), sh)
    base.paste(reg, (x, y), m)
    br = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(br).rounded_rectangle((0, 0, w - 1, h - 1), radius, outline=(255, 255, 255, int(90 * alpha)), width=2)
    ImageDraw.Draw(br).line((radius, 1, w - radius, 1), fill=(255, 255, 255, int(140 * alpha)), width=2)
    base.paste(br, (x, y), br)

def widget_content(text, emoji, sub=None):
    f = font(FS, 46); fs = font(FM, 26)
    ew = 54 if emoji else 0
    tw = f.getlength(text); sw = fs.getlength(sub) if sub else 0
    w = int(max(tw, sw) + ew + (20 if emoji else 0) + 60)
    h = 94 if not sub else 124
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 30
    if emoji:
        e = emoji_img(emoji, ew); im.alpha_composite(e, (x, (h - e.height) // 2)); x += ew + 20
    if sub:
        d.text((x, 20), sub.upper(), font=fs, fill=(255, 220, 160, 230))
        d.text((x, 52), text, font=f, fill=(255, 255, 255, 250))
    else:
        d.text((x, (h - 54) // 2 - 2), text, font=f, fill=(255, 255, 255, 250))
    return im

# (parte, tempo de origem, duração, emoji, texto, subtítulo)
WIDGETS = [
    (1, 3.9, 3.6, "☀️", "Nascer do sol na balsa", None),
    (1, 12.6, 3.2, "⬆️", "Subindo pro andar de cima", None),
    (2, 14.1, 3.4, "⚓", "Cabine do comandante", None),
    (2, 33.8, 3.2, "🚛", "Caminhões embarcados", None),
    (2, 54.6, 3.0, "🥈", "Segundo a desembarcar", None),
    (2, 65.1, 3.2, "🎣", "Fala, Querosene!", None),
    (3, 3.0, 3.6, "🔧", "Manutenção no caminhão", None),
    (3, 7.4, 3.8, "💡", "Troca de 2 faróis", None),
    (3, 18.0, 3.0, "🪛", "Parafusadeira", None),
    (3, 27.6, 4.0, "🔦", "Farol antigo x novo", None),
    (3, 41.6, 3.6, "🧴", "Limpeza + cola nova", None),
    (3, 58.6, 3.4, "👷", "9 anos de empregado", None),
    (3, 127.9, 3.6, "💰", "Caminhões financiados", None),
    (3, 140.4, 4.8, "🚛", "Caminhão dá dinheiro", None),
    (4, 0.5, 3.6, "✨", "Polimento das rodas", None),
    (4, 31.5, 4.0, "🔍", "Antes x depois", None),
    (4, 59.4, 3.2, "🟡", "Cargueiro limpinho", None),
    (5, 0.2, 3.0, "🍲", "Pequi no fogareiro", None),
    (5, 8.9, 3.2, "🍚", "Joga direto no arroz", None),
    (8, 0.8, 3.6, "🚢", "Navio passando", None),
    (6, 1.0, 3.6, "🏡", "Casas na beira do rio", None),
    (7, 14.2, 3.0, "🍽️", "Hora da janta", None),
]
WG = []
for p, ts, dur, e, txt, sub in WIDGETS:
    for o in s2o(p, ts, kinds=("body",)):
        WG.append([o, min(o + dur, clip_end(o)), widget_content(txt, e, sub)])
WG.sort(key=lambda x: x[0])
for i in range(len(WG) - 1):
    if WG[i][1] > WG[i + 1][0] - 0.1: WG[i][1] = WG[i + 1][0] - 0.1

# capítulos
CH = []; n = 0
for c in TL:
    if c["kind"] == "body" and c.get("chapter"):
        n += 1; CH.append((c["t0"], n, c["chapter"]))
def chapter_content(n, name):
    f = font(FB, 40); fs = font(FM, 24)
    lab = f"CAPÍTULO {n}"
    w = int(max(f.getlength(name), fs.getlength(lab)) + 70)
    im = Image.new("RGBA", (w, 118), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((28, 22, 33, 96), fill=(242, 169, 0, 230))
    d.text((50, 20), lab, font=fs, fill=(255, 220, 160, 230))
    d.text((50, 50), name, font=f, fill=(255, 255, 255, 250))
    return im
CHI = [(t0, t0 + 3.4, chapter_content(n, name)) for t0, n, name in CH]
json.dump([[t0, n, name] for t0, n, name in CH], open(f"{B}/chapters.json", "w"), ensure_ascii=False)
json.dump([w[0] for w in WG] + [c[0] for c in CHI], open(f"{B}/pops.json", "w"))

# logo (monograma RA + nome), canto inferior esquerdo
def make_logo():
    m = mono((242, 169, 0), 92)
    f = font(BS, 21)
    w = max(m.width, int(f.getlength("RAFAEL ALENCAR") + 3 * 13)) + 20
    im = Image.new("RGBA", (w + 20, m.height + 50), (0, 0, 0, 0))
    im.alpha_composite(m, ((im.width - m.width) // 2, 6))
    d = ImageDraw.Draw(im)
    tx = "RAFAEL ALENCAR"; tw = sum(f.getlength(c) for c in tx) + 3 * (len(tx) - 1)
    x = (im.width - tw) / 2
    for ch in tx:
        d.text((x, m.height + 14), ch, font=f, fill=(245, 245, 240, 235)); x += f.getlength(ch) + 3
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.7)))
    out = Image.new("RGBA", (im.width + 8, im.height + 8), (0, 0, 0, 0))
    out.alpha_composite(sh, (5, 6)); out.alpha_composite(im, (0, 0))
    return out
LOGO = make_logo()

# ---------- globo (cidade) ----------
from global_land_mask import globe as _glm
_lat = np.linspace(89.75, -89.75, 360); _lon = np.linspace(-179.75, 179.75, 720)
LAND = _glm.is_land(*np.meshgrid(_lat, _lon, indexing="ij"))
def globe_img(lat0, lon0, D=250):
    ss = 2; n = D * ss
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    X = (x - n / 2 + 0.5) / (n / 2); Y = -(y - n / 2 + 0.5) / (n / 2)
    r2 = X ** 2 + Y ** 2; inside = r2 <= 1
    Z = np.sqrt(np.clip(1 - r2, 0, 1))
    p0, l0 = np.radians(lat0), np.radians(lon0)
    lat = np.arcsin(np.clip(Z * np.sin(p0) + Y * np.cos(p0), -1, 1))
    lon = l0 + np.arctan2(X, Z * np.cos(p0) - Y * np.sin(p0))
    li = np.clip(((90 - np.degrees(lat)) * 2).astype(int), 0, 359)
    lj = (((np.degrees(lon) + 180) % 360) * 2).astype(int) % 720
    land = LAND[li, lj]
    ocean = np.array([38, 110, 190], np.float32); green = np.array([70, 150, 70], np.float32)
    col = np.where(land[..., None], green, ocean)
    shade = (0.55 + 0.45 * (Z * 0.8 + 0.2 * (X * -0.3 + Y * 0.5 + 0.6)))[..., None]
    col = np.clip(col * shade, 0, 255)
    a = np.where(inside, 255, 0).astype(np.uint8)
    im = Image.fromarray(np.dstack([col.astype(np.uint8), a]), "RGBA").resize((D, D), Image.LANCZOS)
    # brilho e borda
    d = ImageDraw.Draw(im); d.ellipse((1, 1, D - 2, D - 2), outline=(255, 255, 255, 120), width=2)
    # pino no centro (o local)
    cx = cy = D / 2
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(230, 50, 50, 255), outline=(255, 255, 255, 255), width=4)
    return im
_gcache = {}
def city_card(name, region, lat, lon, t_rel):
    lon_v = lon + 25 * (1 - eo(t_rel / 1.6))          # globo gira até parar no local
    key = (name, round(lon_v, 1))
    if key not in _gcache:
        g = globe_img(lat, lon_v)
        f = font(FB, 60); fs = font(FM, 30)
        w = int(max(f.getlength(name), fs.getlength(region.upper())) + g.width + 90)
        h = g.width + 40
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        im.alpha_composite(g, (20, 20))
        tx = g.width + 46
        d.text((tx, h // 2 - 58), region.upper(), font=fs, fill=(255, 220, 160, 235))
        d.text((tx, h // 2 - 18), name, font=f, fill=(255, 255, 255, 255))
        _gcache[key] = im
    return _gcache[key]
CITIES = [  # parte, tempo, duração, nome, região, lat, lon
    (3, 66.3, 4.0, "Grão-Pará", "Santa Catarina", -28.19, -49.22),
    (3, 73.2, 3.6, "Bahia", "Brasil", -12.6, -41.7),
]
CT = []
for p, ts, dur, nm, rg, la, lo in CITIES:
    for o in s2o(p, ts, kinds=("hook", "body")):
        CT.append((o, min(o + dur, clip_end(o)), nm, rg, la, lo))

# ---------- pequi ----------
def pequi_card():
    S = 210
    im = Image.new("RGBA", (S * 3, S * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = 3
    # casca verde (metade de trás)
    d.ellipse((10 * k, 18 * k, 140 * k, 146 * k), fill=(92, 128, 52, 255))
    d.ellipse((18 * k, 26 * k, 132 * k, 138 * k), fill=(240, 236, 200, 255))      # polpa branca da casca
    # caroços amarelos
    for (x, y, r) in ((52, 70, 30), (98, 70, 30), (75, 108, 30)):
        d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(246, 178, 22, 255), outline=(214, 138, 8, 255), width=4 * k)
        d.ellipse(((x - r * 0.55) * k, (y - r * 0.6) * k, (x - r * 0.1) * k, (y - r * 0.2) * k), fill=(255, 226, 120, 200))
    ic = im.resize((S, S), Image.LANCZOS)
    f = font(FB, 60); fs = font(FM, 30)
    w = int(S + max(f.getlength("Pequi"), fs.getlength("FRUTO DO CERRADO")) + 90); h = S + 40
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.alpha_composite(ic, (20, 20))
    d = ImageDraw.Draw(out)
    d.text((S + 50, h // 2 - 58), "FRUTO DO CERRADO", font=fs, fill=(255, 220, 160, 235))
    d.text((S + 50, h // 2 - 18), "Pequi", font=f, fill=(255, 255, 255, 255))
    return out
PEQUI = pequi_card()
PQ = [(o, min(o + 3.4, clip_end(o))) for o in s2o(5, 2.64, kinds=("hook", "body"))]
json.dump([w[0] for w in WG] + [c[0] for c in CHI] + [c[0] for c in CT] + [p[0] for p in PQ], open(f"{B}/pops.json", "w"))

def right_card(im, t, st, en, cont):
    p = eo((t - st) / 0.4); q = clamp((en - t) / 0.3); a = min(p, q)
    x = int(W - 64 - cont.width + 40 * (1 - p)); y = 250
    glass_box(im, x, y, cont.width, cont.height, a, 24)
    c2 = cont if a >= 0.999 else Image.fromarray((np.asarray(cont) * np.array([1, 1, 1, a])).astype(np.uint8))
    im.paste(c2, (x, y), c2)

def in_kind(t, kinds):
    for c in TL:
        if c["t0"] <= t < c["t1"]: return c["kind"] in kinds
    return False

def compose(fr, t):
    if not in_kind(t, ("hook", "body")): return fr
    im = fr
    # caixas de vidro (esquerda)
    for st, en, cont in WG + []:
        if st <= t < en:
            p = eo((t - st) / 0.35); q = clamp((en - t) / 0.25)
            a = min(p, q)
            x = int(64 - 40 * (1 - p)); y = 280
            glass_box(im, x, y, cont.width, cont.height, a)
            c2 = cont if a >= 0.999 else Image.fromarray((np.asarray(cont) * np.array([1, 1, 1, a])).astype(np.uint8))
            im.paste(c2, (x, y), c2)
    for st, en, cont in CHI:
        if st <= t < en:
            p = eo((t - st) / 0.4); q = clamp((en - t) / 0.3); a = min(p, q)
            x = int(64 - 40 * (1 - p)); y = 64
            glass_box(im, x, y, cont.width, cont.height, a, 16)
            c2 = cont if a >= 0.999 else Image.fromarray((np.asarray(cont) * np.array([1, 1, 1, a])).astype(np.uint8))
            im.paste(c2, (x, y), c2)
    for st, en, nm, rg, la, lo in CT:
        if st <= t < en: right_card(im, t, st, en, city_card(nm, rg, la, lo, t - st))
    for st, en in PQ:
        if st <= t < en: right_card(im, t, st, en, PEQUI)
    # logo
    if in_kind(t, ("body",)):
        im.paste(LOGO, (40, H - LOGO.height - 28), LOGO)
    # legenda
    cap, a = caption_at(t)
    if cap is not None:
        c2 = cap if a >= 0.999 else Image.fromarray((np.asarray(cap) * np.array([1, 1, 1, a])).astype(np.uint8))
        im.paste(c2, ((W - cap.width) // 2, H - 150 - cap.height // 2), c2)
    return im

if __name__ == "__main__":
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(START), "-i", f"{B}/base.mkv"] + (["-t", str(LIMIT)] if LIMIT else []) +
                           ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    n = 0; FB_ = W * H * 3
    while True:
        raw = dec.stdout.read(FB_)
        if len(raw) < FB_: break
        t = START + n / FPS
        fr = Image.frombytes("RGB", (W, H), raw)
        enc.stdin.write(compose(fr, t).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print("frames", n)
