# Short "encontrei um amigo de longa data" — 9:16 (1080x1920) no modelo da referência: vídeo em cima, faixa de título no meio, imagem com texto grande embaixo.
# Estilo do canal: legenda só com letras (branco + palavra ativa âmbar suave), caixas de vidro à esquerda, card do lugar com globo.
import json, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = "/home/user/short/build"
W, H, FPS = 1080, 1920, 30
PH = 1000                      # altura do painel de vídeo
BAND0, BAND1 = 1000, 1200      # faixa do título
BOT0 = 1200                    # painel de baixo (imagem + texto grande)
TL = json.load(open(f"{B}/timeline.json"))
START, LIMIT = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (0.0, None)
OUT = sys.argv[3] if len(sys.argv) > 3 else f"{B}/gfx.mp4"

SOFT_AMB = (255, 214, 140); AMB = (242, 169, 0); GRAF = (21, 24, 29); CREME = (244, 241, 234)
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
def fade(im, a):
    if a >= 0.999: return im
    arr = np.asarray(im).copy(); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); return Image.fromarray(arr)
def s2o(part, ts):
    return [c["t0"] + ts - c["a"] for c in TL if c["part"] == part and c["a"] - 0.02 <= ts <= c["b"] + 0.02]
def clip_end(t):
    for c in TL:
        if c["t0"] <= t < c["t1"]: return c["t1"]
    return t
TOTAL = TL[-1]["t1"]

# ---------- legendas ----------
NORM = {"chilepe": "Chulepe", "chulepe": "Chulepe", "chilepinho.": "Chulepinho.", "pressão.": "Pressão.", "pressão,": "Pressão,", "paragomina": "Paragominas"}
DROP = [(1, 53.4, 54.1), (1, 55.0, 55.6)]   # "É, dois" (fala embolada): fora da legenda
EXTRA = {2: [[54.42, 54.78, "Vou", False]]}   # Whisper com VAD perdeu o "Vou"
words = []
for p in (1, 2, 3, 4):
    raw = []
    for s_ in json.load(open(f"/home/user/short/tr/p{p}.json")) if os.path.exists(f"/home/user/short/tr/p{p}.json") else []:
        for ws, we, w in s_["w"]:
            w = w.strip()
            if w: raw.append([ws, we, NORM.get(w.lower(), w), False])
        if raw: raw[-1][3] = True
    raw = sorted(raw + EXTRA.get(p, []))
    for ws, we, w, se in raw:
        if any(dp == p and a <= ws < b for dp, a, b in DROP): continue
        for c in TL:
            if c["part"] == p and c["a"] <= ws + 0.03 and ws < c["b"] - 0.05:
                o0 = c["t0"] + max(ws, c["a"]) - c["a"]; o1 = c["t0"] + min(we, c["b"]) - c["a"]
                words.append([o0, max(o1, o0 + 0.12), w, c["t1"], se])
words.sort()
CAPS, cur = [], []
for w in words:
    if cur and (w[0] - cur[-1][1] > 0.6 or len(cur) >= 4 or len(" ".join(x[2] for x in cur + [w])) > 22 or cur[-1][3] != w[3] or cur[-1][4]):
        CAPS.append(cur); cur = []
    cur.append(w)
if cur: CAPS.append(cur)
CAPT = []
for i, c in enumerate(CAPS):
    st = c[0][0]; en = min(c[-1][1] + 0.45, c[-1][3])
    if i + 1 < len(CAPS): en = min(en, CAPS[i + 1][0][0])
    CAPT.append((st, en, c))
_capc = {}
def caption_img(ci, active):
    if (ci, active) in _capc: return _capc[(ci, active)]
    st, en, c = CAPT[ci]
    f = font(FS, 56)
    toks = [(w[2][:1].upper() + w[2][1:]) if j == 0 else w[2] for j, w in enumerate(c)]
    toks[-1] = toks[-1].rstrip(",")
    sp = f.getlength(" "); widths = [f.getlength(t) for t in toks]
    tw = int(sum(widths) + sp * (len(toks) - 1))
    im = Image.new("RGBA", (tw + 80, 120), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh); x = 40
    for t, wd in zip(toks, widths):
        d.text((x, 33), t, font=f, fill=(0, 0, 0, 210), stroke_width=5, stroke_fill=(0, 0, 0, 210)); x += wd + sp
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im); x = 40
    for j, (t, wd) in enumerate(zip(toks, widths)):
        d.text((x, 30), t, font=f, fill=(SOFT_AMB if j == active else (246, 244, 238)) + (255,), stroke_width=1, stroke_fill=(30, 30, 30, 160)); x += wd + sp
    _capc[(ci, active)] = im
    return im
def caption_at(t):
    for ci, (st, en, c) in enumerate(CAPT):
        if st <= t < en:
            act = max([j for j, w in enumerate(c) if w[0] <= t], default=-1)
            return caption_img(ci, act), clamp((t - st) / 0.1) * clamp((en - t) / 0.1)
    return None, 0

# ---------- caixas de vidro ----------
def glass_box(base, x, y, w, h, alpha, radius=22):
    reg = base.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(16))
    arr = np.asarray(reg).astype(np.float32) * 0.72 + 255 * 0.10
    reg = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=int(255 * alpha))
    shp = 24; sh = Image.new("L", (w + shp * 2, h + shp * 2), 0)
    ImageDraw.Draw(sh).rounded_rectangle((shp, shp + 6, shp + w, shp + h + 6), radius, fill=int(90 * alpha))
    base.paste((0, 0, 0), (x - shp, y - shp), sh.filter(ImageFilter.GaussianBlur(12)))
    base.paste(reg, (x, y), m)
    br = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(br)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius, outline=(255, 255, 255, int(90 * alpha)), width=2)
    d.line((radius, 1, w - radius, 1), fill=(255, 255, 255, int(140 * alpha)), width=2)
    base.paste(br, (x, y), br)
def widget_content(text, sub=None):
    f = font(FS, 48); fs = font(FM, 28)
    w = int(max(f.getlength(text), fs.getlength(sub.upper()) if sub else 0) + 64)
    h = 100 if not sub else 134
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if sub:
        d.text((32, 20), sub.upper(), font=fs, fill=(255, 220, 160, 235)); d.text((32, 56), text, font=f, fill=(255, 255, 255, 250))
    else:
        d.text((32, (h - 58) // 2 - 2), text, font=f, fill=(255, 255, 255, 250))
    return im
WIDGETS = [  # parte, tempo no bruto, duração, texto, subtítulo
    (1, 0.3, 4.6, "Amigo de longa data", "Reencontro"),
    (1, 33.0, 3.0, "Filho do Ceará do Breu", "Quem é ele"),
    (1, 36.4, 4.2, "Me entregou a 1ª carreta", "O pai dele"),
    (1, 44.1, 2.0, "Aprendi muito com ele", None),
    (2, 1.0, 3.6, "Pernoite no posto", None),
    (3, 2.9, 5.4, "Cada um pro seu lado", "Hora de seguir"),
    (4, 37.2, 2.6, "Pé no assoalho", None),
    (4, 40.0, 2.6, "Tem amigo assim na estrada?", "Comenta aí"),
]
WG = []
for p, ts, dur, txt, sub in WIDGETS:
    for o in s2o(p, ts): WG.append([o, min(o + dur, clip_end(o)), widget_content(txt, sub)])
WG.sort(key=lambda x: x[0])
for i in range(len(WG) - 1):
    if WG[i][1] > WG[i + 1][0] - 0.1: WG[i][1] = WG[i + 1][0] - 0.1
POP_TIMES = [g[0] for g in WG]

# ---------- card do lugar (globo) à direita ----------
from global_land_mask import globe as _glm
_lat = np.linspace(89.75, -89.75, 360); _lon = np.linspace(-179.75, 179.75, 720)
LAND = _glm.is_land(*np.meshgrid(_lat, _lon, indexing="ij"))
def globe_img(lat0, lon0, D=170):
    ss = 2; n = D * ss
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    X = (x - n / 2 + 0.5) / (n / 2); Y = -(y - n / 2 + 0.5) / (n / 2)
    r2 = X ** 2 + Y ** 2; inside = r2 <= 1; Z = np.sqrt(np.clip(1 - r2, 0, 1))
    p0, l0 = np.radians(lat0), np.radians(lon0)
    lat = np.arcsin(np.clip(Z * np.sin(p0) + Y * np.cos(p0), -1, 1))
    lon = l0 + np.arctan2(X, Z * np.cos(p0) - Y * np.sin(p0))
    li = np.clip(((90 - np.degrees(lat)) * 2).astype(int), 0, 359); lj = (((np.degrees(lon) + 180) % 360) * 2).astype(int) % 720
    col = np.where(LAND[li, lj][..., None], np.array([70, 150, 70], np.float32), np.array([38, 110, 190], np.float32))
    col = np.clip(col * (0.55 + 0.45 * (Z * 0.8 + 0.2 * (X * -0.3 + Y * 0.5 + 0.6)))[..., None], 0, 255)
    im = Image.fromarray(np.dstack([col.astype(np.uint8), np.where(inside, 255, 0).astype(np.uint8)]), "RGBA").resize((D, D), Image.LANCZOS)
    d = ImageDraw.Draw(im); d.ellipse((1, 1, D - 2, D - 2), outline=(255, 255, 255, 120), width=2)
    c = D / 2; d.ellipse((c - 10, c - 10, c + 10, c + 10), fill=(230, 50, 50, 255), outline=(255, 255, 255, 255), width=3)
    return im
_gc = {}
def city_card(name, region, lat, lon, tr):
    lon_v = lon + 25 * (1 - eo(tr / 1.6)); key = round(lon_v, 1)
    if key not in _gc:
        g = globe_img(lat, lon_v); f = font(FB, 56); fs = font(FM, 26)
        w = int(max(f.getlength(name), fs.getlength(region.upper())) + g.width + 80); h = g.width + 36
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        im.alpha_composite(g, (18, 18)); tx = g.width + 40
        d.text((tx, h // 2 - 52), region.upper(), font=fs, fill=(255, 220, 160, 235)); d.text((tx, h // 2 - 18), name, font=f, fill=(255, 255, 255, 255))
        _gc[key] = im
    return _gc[key]
CT = [(o, min(o + 4.2, clip_end(o)), "Paragominas", "Pará", -2.99, -47.35) for o in s2o(2, 57.4)]

# ---------- faixa do título ----------
def make_band():
    im = Image.new("RGBA", (W, BAND1 - BAND0), GRAF + (255,)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 5), fill=AMB + (255,)); d.rectangle((0, im.height - 6, W, im.height), fill=AMB + (255,))
    f = font(BS, 88)
    for k, line in enumerate(("ENCONTREI UM AMIGO", "DE LONGA DATA")):
        tw = f.getlength(line); x = (W - tw) / 2; y = 10 + k * 90
        d.text((x, y), line, font=f, fill=AMB + (255,), stroke_width=3, stroke_fill=(0, 0, 0, 255))
    e = emoji_img("🤝", 92)
    im.alpha_composite(e, (40, (im.height - e.height) // 2)); im.alpha_composite(e, (W - 40 - e.width, (im.height - e.height) // 2))
    return im
BAND = make_band()

# ---------- painel de baixo: imagem + texto grande (troca para LIBERADOS no fim) ----------
SWITCH = s2o(3, 2.62)[0]       # carreta do amigo saindo: REENCONTRO -> BOA VIAGEM
def load_bg(path):
    im = Image.open(path).convert("RGB")
    return im
BG_P, BG_L = load_bg(f"{B}/bg_reencontro.png"), load_bg(f"{B}/bg_boaviagem.png")
BOTH = H - BOT0
def big_word(text, color, size=200):
    while font(BS, size).getlength(text) > 900: size -= 6
    f = font(BS, size); tw = int(f.getlength(text)) + 60
    im = Image.new("RGBA", (tw + 60, size + 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((44, 34), text, font=f, fill=(0, 0, 0, 200), stroke_width=12, stroke_fill=(0, 0, 0, 200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d.text((30, 20), text, font=f, fill=color + (255,), stroke_width=9, stroke_fill=(10, 10, 10, 255))
    return im.rotate(4, resample=Image.BICUBIC, expand=True)
WORD_P = big_word("REENCONTRO!", AMB)
WORD_L = big_word("BOA VIAGEM!", (70, 210, 95))
def stripe(color):
    im = Image.new("RGBA", (W, BOTH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 670), (W, 510), (W, 590), (0, 750)], fill=color + (215,))   # embaixo, para não cobrir os rostos
    return im
STR_P, STR_L = stripe(AMB), stripe((70, 210, 95))
def bottom(t):
    lib = t >= SWITCH; bg = BG_L if lib else BG_P; t0 = SWITCH if lib else 0.0; tend = TOTAL if lib else SWITCH
    # zoom lento (Ken Burns) para não ficar parado
    z = 1.0 + 0.06 * clamp((t - t0) / max(1, tend - t0))
    bw = int(W * z); bh = int(bg.height * bw / bg.width)
    if bh < BOTH: bh = int(BOTH * z); bw = int(bg.width * bh / bg.height)
    im = bg.resize((bw, bh), Image.BILINEAR)
    x0 = (bw - W) // 2; y0 = (bh - BOTH) // 2
    im = im.crop((x0, y0, x0 + W, y0 + BOTH)).convert("RGBA")
    im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 40)))
    im.alpha_composite(STR_L if lib else STR_P)
    wd = WORD_L if lib else WORD_P
    p = eo((t - t0) / 0.35); s = 1.35 - 0.35 * p
    if t - t0 < 0.35:
        wd = wd.resize((max(1, int(wd.width * s)), max(1, int(wd.height * s))), Image.BILINEAR); wd = fade(wd, p)
    pulse = 1 + 0.025 * np.sin(2 * np.pi * (t - t0) / 1.6) if t - t0 >= 0.35 else 1
    if pulse != 1: wd = wd.resize((int(wd.width * pulse), int(wd.height * pulse)), Image.BILINEAR)
    im.alpha_composite(wd, (int(W / 2 - wd.width / 2) - 40, int(590 - wd.height / 2)))
    return im.convert("RGB")
_bcache = {}

def compose(top, t):
    fr = Image.new("RGB", (W, H), GRAF)
    fr.paste(top, (0, 0))
    # vinheta escura suave em baixo do vídeo (legenda mais legível)
    for st, en, cont in WG:
        if st <= t < en:
            p = eo((t - st) / 0.35); a = min(p, clamp((en - t) / 0.25))
            x = int(44 - 40 * (1 - p)); y = 150
            glass_box(fr, x, y, cont.width, cont.height, a); c2 = fade(cont, a); fr.paste(c2, (x, y), c2)
    for st, en, nm, rg, la, lo in CT:
        if st <= t < en:
            cont = city_card(nm, rg, la, lo, t - st)
            p = eo((t - st) / 0.4); a = min(p, clamp((en - t) / 0.3))
            x = int(W - 44 - cont.width + 40 * (1 - p)); y = 150
            glass_box(fr, x, y, cont.width, cont.height, a, 24); c2 = fade(cont, a); fr.paste(c2, (x, y), c2)
    cap, a = caption_at(t)
    if cap is not None:
        c2 = fade(cap, a); fr.paste(c2, ((W - cap.width) // 2, PH - 150 - cap.height // 2), c2)
    fr.paste(bottom(t), (0, BOT0))
    fr.paste(BAND, (0, BAND0), BAND)
    return fr

if __name__ == "__main__":
    if START == -1:   # quadros de teste
        for tt in [float(x) for x in sys.argv[3:]]:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(tt), "-i", f"{B}/base.mkv", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            compose(Image.frombytes("RGB", (W, PH), raw), tt).save(f"{B}/test_{tt:.1f}.png")
        sys.exit()
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(START), "-i", f"{B}/base.mkv"] + (["-t", str(LIMIT)] if LIMIT else []) +
                           ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    n = 0; FBY = W * PH * 3
    while True:
        raw = dec.stdout.read(FBY)
        if len(raw) < FBY: break
        enc.stdin.write(compose(Image.frombytes("RGB", (W, PH), raw), START + n / FPS).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print("frames", n)
