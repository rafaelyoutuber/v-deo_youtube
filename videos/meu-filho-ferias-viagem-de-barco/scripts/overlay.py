# Gráficos do vídeo: legendas suaves, caixas de vidro (glass widgets) à esquerda, capítulos e logo.
import json, subprocess, sys, math, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/home/user/ferias/scripts")
from mono import mono

B = "/home/user/ferias/build"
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
# Legenda só nos trechos com fala (ganho 1). Trechos onde o Whisper errou/inventou ficam fora (DROPR).
DROPR = {}
FIX = {(9, 0.74): "Enzo,", (9, 14.08): "Enzo,", (27, 2.90): "barco.", (15, 3.34): "áudio.", (13, 8.39): "", (13, 8.51): "",
       (13, 9.63): "", (13, 10.09): "", (18, 15.68): "descrição", (18, 18.88): "", (18, 19.10): "", (38, 7.26): "no", (38, 18.64): "no",
       (32, 0.32): "galera,", (32, 0.58): "", (8, 1.42): "Norte,", (27, 0.78): "posicionado."}
FIXL = [(13, 16.0, 19.6), (20, 21.64, 22.4), (6, 8.6, 9.7)]   # trechos de palavras a remover (transcrição incerta)
words = []
import os
for p in range(1, 41):
    if not os.path.exists(f"/home/user/ferias/tr/p{p}.json"): continue
    raw = []
    for s_ in json.load(open(f"/home/user/ferias/tr/p{p}.json")):
        for (ws, we, w) in s_["w"]:
            w = w.strip()
            if not w: continue
            if w.startswith("-") and raw: raw[-1][1] = we; raw[-1][2] += w; continue   # "meio" + "-dia"
            raw.append([ws, we, w, False])
        if raw: raw[-1][3] = True      # fim de frase do Whisper: quebra a legenda aqui
    for ws, we, w, se in raw:
        if any(x <= ws < y for x, y in DROPR.get(p, [])): continue
        for (fp, ft), fw in FIX.items():
            if fp == p and abs(ft - ws) < 0.06: w = fw
        if not w or any(fp == p and a <= ws <= b for fp, a, b in FIXL): continue
        for c in TL:
            if c["kind"] in ("hook", "body") and c["part"] == p and c["g"] >= 0.99 and c["a"] <= ws + 0.03 and ws < c["b"] - 0.05:
                o0 = c["t0"] + (max(ws, c["a"]) - c["a"]) / c["sp"]
                o1 = c["t0"] + (min(we, c["b"]) - c["a"]) / c["sp"]
                words.append([o0, max(o1, o0 + 0.12), w, c["t1"], se])
words.sort()
# blocos de até 6 palavras / 34 caracteres
chunks, cur = [], []
for w in words:
    if cur and (w[0] - cur[-1][1] > 0.6 or len(cur) >= 6 or len(" ".join(x[2] for x in cur + [w])) > 34 or cur[-1][3] != w[3]):
        chunks.append(cur); cur = []
    cur.append(w)
    if w[2][-1:] in ".?!" or w[4]: chunks.append(cur); cur = []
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
    (1, 0.4, 3.3, None, "Férias de dezembro do Enzo", None),
    (4, 3.0, 3.4, None, "Embarque pela passarela", None),
    (6, 0.5, 3.6, None, "Embaixo vai a carga", None),
    (8, 10.2, 2.8, None, "Fila do embarque", None),
    (8, 19.4, 2.6, None, "Depois: caminhão e estrada!", None),
    (9, 5.4, 3.8, None, "Quem chega cedo pega lugar bom", None),
    (10, 7.4, 2.8, None, "Tomada perto da rede", None),
    (10, 10.6, 3.0, None, "Ganchos das redes", None),
    (10, 23.4, 3.6, None, "Bebedouro e banheiros no corredor", None),
    (11, 0.5, 3.6, None, "Na bolsa: lençóis e rede", None),
    (12, 27.0, 4.4, None, "Você já viajou de rede?", "Comenta aí"),
    (14, 31.2, 2.6, None, "Hora do teste!", None),
    (16, 4.6, 3.6, None, "Teste lá no bebedouro", None),
    (16, 25.3, 2.4, None, "Áudio chegou certinho!", None),
    (18, 1.0, 4.0, None, "Link do microfone na descrição", None),
    (26, 7.0, 4.0, None, "Reduz ruído • bateria longa", None),
    (17, 7.6, 3.6, None, "Camarote: quarto reservado", None),
    (17, 16.0, 3.6, None, "Rede: mais em conta", None),
    (20, 17.4, 3.6, None, "Lá embaixo: janela de vidro", None),
    (21, 0.4, 2.8, None, "Banheiros", None),
    (22, 0.2, 3.0, None, "Área do bar: lanches", None),
    (23, 0.3, 2.8, None, "Área de lazer", None),
    (23, 49.7, 3.0, None, "Segurança em primeiro lugar", None),
    (25, 0.9, 3.4, None, "Água gelada ou quente?", None),
    (28, 0.3, 2.6, None, "Comida de casa", None),
    (29, 0.6, 3.4, None, "Dentes escovados!", None),
    (30, 1.0, 3.4, None, "Atrás de um docinho", None),
    (32, 11.5, 2.4, None, "Lixo no lixo!", None),
    (33, 0.8, 3.4, None, "Paisagem da viagem", None),
    (36, 0.3, 4.4, None, "Já fez viagem longa de barco?", "Comenta aí"),
    (38, 3.4, 3.2, None, "Apresentador: Enzo!", None),
    (38, 8.1, 2.8, None, "Vem chuva aí!", None),
    (39, 0.5, 3.2, None, "Painel dos motores", None),
    (40, 0.5, 3.6, None, "Noite no barco", None),
    (40, 5.0, 5.0, None, "O Enzo leva jeito pra youtuber?", "Comenta aí"),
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
    (3, 0.6, 3.2, "Amapá", "saindo do", 0.035, -51.07),
    (7, 2.7, 2.6, "Belém", "Pará • destino", -1.455, -48.49),
]
CT = []
for p, ts, dur, nm, rg, la, lo in CITIES:
    for o in s2o(p, ts, kinds=("body",)):
        CT.append((o, min(o + dur, clip_end(o)), nm, rg, la, lo))

# ---------- objetos citados (ilustração no card da direita) ----------
def _ill(kind, D=220):
    k = 4; S = D * k; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = S / 100
    if kind == "cafe":
        d.ellipse((10*u, 78*u, 90*u, 94*u), fill=(235, 235, 232, 255))                    # pires
        d.ellipse((14*u, 80*u, 86*u, 90*u), fill=(210, 210, 206, 255))
        d.ellipse((66*u, 44*u, 92*u, 70*u), outline=(250, 250, 248, 255), width=int(6*u))  # alça
        d.polygon([(22*u, 40*u), (78*u, 40*u), (72*u, 84*u), (28*u, 84*u)], fill=(250, 250, 248, 255))
        d.ellipse((22*u, 34*u, 78*u, 46*u), fill=(250, 250, 248, 255))
        d.ellipse((25*u, 36*u, 75*u, 44*u), fill=(111, 66, 36, 255))                      # café
        d.rectangle((28*u, 58*u, 72*u, 64*u), fill=(242, 169, 0, 255))                    # faixa âmbar
        for x0 in (38, 50, 62):                                                          # vapor
            pts = [((x0 + 4 * math.sin(j / 3)) * u, (30 - j * 1.6) * u) for j in range(14)]
            d.line(pts, fill=(255, 255, 255, 190), width=int(3*u), joint="curve")
    elif kind == "prato":
        d.ellipse((4*u, 10*u, 96*u, 94*u), fill=(246, 246, 243, 255))                     # prato
        d.ellipse((14*u, 19*u, 86*u, 85*u), outline=(215, 215, 210, 255), width=int(1.5*u))
        d.ellipse((20*u, 26*u, 52*u, 52*u), fill=(252, 250, 240, 255))                    # arroz
        for j in range(22):
            x = 23 + (j * 37) % 25; y = 29 + (j * 23) % 19
            d.ellipse((x*u, y*u, (x+3.5)*u, (y+2)*u), fill=(226, 222, 205, 255))
        d.ellipse((50*u, 24*u, 80*u, 50*u), fill=(84, 46, 26, 255))                       # feijão
        for j in range(14):
            x = 54 + (j * 29) % 21; y = 28 + (j * 17) % 17
            d.ellipse((x*u, y*u, (x+3.5)*u, (y+2.5)*u), fill=(58, 30, 16, 255))
        d.rounded_rectangle((26*u, 54*u, 58*u, 76*u), 8*u, fill=(160, 82, 40, 255))        # bife
        d.line((32*u, 60*u, 52*u, 70*u), fill=(120, 58, 26, 255), width=int(2*u))
        for x, y in ((60, 54), (68, 58), (62, 64), (72, 66)):                               # salada
            d.ellipse((x*u, y*u, (x+12)*u, (y+9)*u), fill=(84, 168, 72, 255))
        d.ellipse((64*u, 68*u, 76*u, 80*u), fill=(222, 62, 50, 255))
        d.ellipse((67*u, 71*u, 73*u, 77*u), fill=(245, 120, 100, 255))
    elif kind == "madeira":
        for r_, (y, n_) in enumerate(((64, 4), (46, 4), (28, 3))):
            for c_ in range(n_):
                x = 8 + c_ * 22 + (r_ % 2) * 11
                d.rounded_rectangle((x*u, y*u, (x+20)*u, (y+16)*u), 2*u, fill=(150, 82, 40, 255), outline=(95, 50, 22, 255), width=int(1.2*u))
                d.ellipse(((x+6)*u, (y+4)*u, (x+14)*u, (y+12)*u), outline=(196, 128, 70, 255), width=int(1*u))
        d.rectangle((4*u, 80*u, 96*u, 86*u), fill=(242, 169, 0, 255))
    elif kind == "galao":
        d.rounded_rectangle((20*u, 24*u, 80*u, 94*u), 8*u, fill=(240, 240, 236, 255), outline=(200, 200, 196, 255), width=int(1.5*u))
        d.rounded_rectangle((52*u, 8*u, 70*u, 26*u), 3*u, fill=(214, 40, 40, 255))
        d.rounded_rectangle((26*u, 12*u, 50*u, 30*u), 6*u, outline=(240, 240, 236, 255), width=int(5*u))
        d.rectangle((22*u, 62*u, 78*u, 92*u), fill=(242, 169, 0, 200))
        d.polygon([(50*u, 40*u), (40*u, 56*u), (50*u, 62*u), (60*u, 56*u)], fill=(214, 40, 40, 255))
    elif kind == "bike":
        O = (240, 120, 30, 255); K = (25, 25, 28, 255)
        for cx in (22, 78):
            d.ellipse(((cx-18)*u, 52*u, (cx+18)*u, 88*u), outline=K, width=int(4*u))
            d.ellipse(((cx-3)*u, 67*u, (cx+3)*u, 73*u), fill=(160, 160, 160, 255))
        d.line((22*u, 70*u, 44*u, 46*u, 70*u, 46*u, 78*u, 70*u), fill=O, width=int(5*u), joint="curve")
        d.line((44*u, 46*u, 50*u, 72*u, 22*u, 70*u), fill=O, width=int(4*u), joint="curve")
        d.line((70*u, 46*u, 72*u, 28*u), fill=K, width=int(4*u)); d.line((64*u, 28*u, 80*u, 26*u), fill=K, width=int(4*u))
        d.rounded_rectangle((36*u, 36*u, 58*u, 44*u), 4*u, fill=K)             # banco
        d.ellipse((52*u, 34*u, 68*u, 46*u), fill=K)                                # tanque
        d.rounded_rectangle((44*u, 54*u, 58*u, 68*u), 2*u, fill=(120, 120, 124, 255))  # motor
        d.line((58*u, 66*u, 70*u, 76*u), fill=(200, 200, 205, 255), width=int(4*u))     # escapamento
        for j in range(3):
            d.ellipse(((2 - j*4)*u, (60 - j*6)*u, (8 - j*4 + j*3)*u, (66 - j*6 + j*3)*u), fill=(200, 200, 200, 160))
    elif kind == "canhoto":
        d.rounded_rectangle((22*u, 8*u, 78*u, 92*u), 4*u, fill=(250, 250, 246, 255))
        for j, y in enumerate(range(20, 60, 8)):
            d.line((30*u, y*u, (70 - (j % 2) * 14)*u, y*u), fill=(150, 150, 150, 255), width=int(2.5*u))
        for j in range(18):
            w_ = 1 + (j * 7) % 3
            d.rectangle(((30 + j * 2.2)*u, 66*u, (30 + j * 2.2 + w_ * 0.7)*u, 80*u), fill=(40, 40, 40, 255))
        d.ellipse((60*u, 70*u, 90*u, 100*u - 0.1), fill=(242, 169, 0, 255))
        d.line((67*u, 85*u, 73*u, 91*u, 84*u, 77*u), fill=(255, 255, 255, 255), width=int(4*u), joint="curve")
    elif kind == "microfone":
        K = (28, 28, 32, 255); G = (120, 120, 128, 255)
        d.rounded_rectangle((50*u, 20*u, 90*u, 84*u), 8*u, fill=(240, 240, 236, 255))          # receptor
        d.rounded_rectangle((58*u, 12*u, 82*u, 22*u), 3*u, fill=G)                                 # conector
        d.ellipse((62*u, 34*u, 78*u, 50*u), fill=(242, 169, 0, 255))
        d.rounded_rectangle((60*u, 60*u, 80*u, 66*u), 2*u, fill=(200, 200, 196, 255))
        d.rounded_rectangle((10*u, 30*u, 40*u, 82*u), 12*u, fill=K)                               # transmissor
        d.ellipse((15*u, 34*u, 35*u, 54*u), fill=(70, 70, 76, 255))
        for k_ in range(4):
            d.line(((17 + k_ * 5)*u, 38*u, (17 + k_ * 5)*u, 50*u), fill=(40, 40, 44, 255), width=int(1.2*u))
        d.rounded_rectangle((20*u, 66*u, 30*u, 74*u), 2*u, fill=(90, 200, 120, 255))
        for k_, r_ in enumerate((10, 16, 22)):                                                    # sinal sem fio
            d.arc(((42 - r_)*u, (20 - r_)*u, (42 + r_)*u, (20 + r_)*u), 300, 350, fill=(255, 214, 140, 255), width=int(2.5*u))
    elif kind == "rede":
        d.line((6*u, 30*u, 14*u, 40*u), fill=(150, 110, 70, 255), width=int(2*u))
        d.line((94*u, 30*u, 86*u, 40*u), fill=(150, 110, 70, 255), width=int(2*u))
        cols = [(66, 120, 190, 255), (242, 169, 0, 255), (210, 70, 60, 255), (66, 120, 190, 255), (240, 240, 236, 255)]
        for k_ in range(5):
            y0 = 40 + k_ * 3.2
            pts = [((14 + j * 3.6)*u, (y0 + 34 * math.sin(math.pi * j / 20) - k_ * 0.6 * math.sin(math.pi * j / 20))*u) for j in range(21)]
            d.line(pts, fill=cols[k_], width=int(4*u), joint="curve")
        for j in range(0, 21, 2):
            x = 14 + j * 3.6; y = 40 + 34 * math.sin(math.pi * j / 20) + 15
            d.line((x*u, y*u, x*u, (y + 6)*u), fill=(255, 255, 255, 200), width=int(1*u))
    elif kind == "bote":
        O = (244, 110, 30, 255)
        d.ellipse((6*u, 36*u, 94*u, 88*u), fill=O)
        d.ellipse((20*u, 46*u, 80*u, 78*u), fill=(255, 160, 80, 255))
        d.ellipse((26*u, 50*u, 74*u, 74*u), fill=(38, 110, 190, 255))
        for a_ in (0, 90, 180, 270):
            d.arc((6*u, 36*u, 94*u, 88*u), a_ + 30, a_ + 60, fill=(255, 255, 255, 255), width=int(5*u))
        d.line((4*u, 92*u, 96*u, 92*u), fill=(90, 160, 220, 200), width=int(3*u))
    im = im.resize((D, D), Image.LANCZOS)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.45)))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(sh, (3, 6)); out.alpha_composite(im)
    return out
_ocache = {}
def obj_card(kind, name, sub, t_rel):
    sc = round(0.6 + 0.4 * eo(t_rel / 0.5) + 0.05 * math.sin(clamp(t_rel / 0.5) * math.pi), 2)   # entra com "pulinho"
    key = (kind, sc)
    if key not in _ocache:
        g = _ill(kind); D = int(220 * sc); g = g.resize((D, D), Image.LANCZOS)
        f = font(FB, 60); fs = font(FM, 30)
        w = int(max(f.getlength(name), fs.getlength(sub.upper())) + 220 + 90); h = 260
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        im.alpha_composite(g, (20 + (220 - D) // 2, 20 + (220 - D) // 2))
        d.text((266, h // 2 - 58), sub.upper(), font=fs, fill=(255, 220, 160, 235))
        d.text((266, h // 2 - 18), name, font=f, fill=(255, 255, 255, 255))
        _ocache[key] = im
    return _ocache[key]
OBJS = [(13, 5.0, 3.6, "microfone", "Microfone de lapela", "novidade pro canal"),
        (12, 12.0, 3.2, "rede", "Rede armada", "o quarto da viagem"),
        (23, 39.6, 3.0, "bote", "Bote salva-vidas", "aula do pai"),
        (28, 2.7, 2.8, "prato", "Arroz com carne", "feito pela avó")]
OB = []
for p, ts, dur, k_, nm, sb in OBJS:
    for o in s2o(p, ts, kinds=("body",)):
        OB.append((o, min(o + dur, clip_end(o)), k_, nm, sb))

# ---------- selo "acelerado" nos trechos rápidos ----------
def ff_badge(sp):
    f = font(FB, 38); txt = f"{sp:g}x".replace(".", ",")
    w = int(f.getlength(txt)) + 120; h = 72
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x0 in (26, 50):
        d.polygon([(x0, 20), (x0, 52), (x0 + 24, 36)], fill=(255, 214, 140, 255))
    d.text((90, h // 2 - 23), txt, font=f, fill=(255, 255, 255, 255))
    return im
FF = [(c["t0"], c["t1"], ff_badge(c["sp"])) for c in TL if c["kind"] == "body" and c.get("ff")]

# ---------- botão "se inscreva" (aparece uma vez, no capítulo 1) ----------
RED = (204, 20, 20); GRAY = (72, 72, 76)
def _bell(d, cx, cy, r, fill):
    d.pieslice((cx - r, cy - r * 1.1, cx + r, cy + r * 0.9), 180, 360, fill=fill)
    d.rectangle((cx - r, cy - r * 0.1, cx + r, cy + r * 0.55), fill=fill)
    d.polygon([(cx - r * 1.3, cy + r * 0.75), (cx + r * 1.3, cy + r * 0.75), (cx + r, cy + r * 0.45), (cx - r, cy + r * 0.45)], fill=fill)
    d.ellipse((cx - r * 0.3, cy + r * 0.75, cx + r * 0.3, cy + r * 1.25), fill=fill)
_subc = {}
def sub_button(state, ang):
    key = (state, round(ang))
    if key in _subc: return _subc[key]
    f = font(FB, 40)
    txt = "INSCREVA-SE" if state == 0 else "INSCRITO  ✓"
    tw = int(font(FB, 40).getlength("INSCREVA-SE")) + 80
    h = 86; bw = h
    im = Image.new("RGBA", (tw + 18 + bw + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 10 + tw, 10 + h), h // 2, fill=(RED if state == 0 else GRAY) + (255,))
    t = txt if state == 0 else "INSCRITO"
    d.text((10 + 40, 10 + h // 2 - 25), t, font=f, fill=(255, 255, 255, 255))
    if state:  # check
        x0 = 10 + 40 + f.getlength("INSCRITO") + 18; y0 = 10 + h // 2
        d.line((x0, y0, x0 + 10, y0 + 11, x0 + 30, y0 - 12), fill=(255, 255, 255, 255), width=6, joint="curve")
    # sininho num círculo escuro
    bx = 10 + tw + 18
    d.ellipse((bx, 10, bx + bw, 10 + h), fill=(20, 22, 26, 225), outline=(255, 255, 255, 120), width=2)
    bl = Image.new("RGBA", (bw * 4, bw * 4), (0, 0, 0, 0))
    _bell(ImageDraw.Draw(bl), bw * 2, bw * 1.85, bw * 0.92, (255, 214, 140, 255) if state else (255, 255, 255, 255))
    bl = bl.rotate(ang, resample=Image.BICUBIC, center=(bw * 2, bw * 1.2)).resize((bw, bw), Image.LANCZOS)
    im.alpha_composite(bl, (bx, 10))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.5)))
    out = Image.new("RGBA", (im.width + 10, im.height + 12), (0, 0, 0, 0)); out.alpha_composite(sh, (4, 8)); out.alpha_composite(im)
    _subc[key] = out
    return out
def cursor_img(S=54):
    im = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = 4
    pts = [(0, 0), (0, 40), (10, 31), (17, 46), (24, 43), (17, 28), (30, 28)]
    pts = [(6 * k + x * k * 1.0, 6 * k + y * k * 1.0) for x, y in pts]
    d.polygon(pts, fill=(0, 0, 0, 255)); 
    inner = [(x + (0.0), y) for x, y in pts]
    im = im.resize((S, S), Image.LANCZOS)
    w = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(w)
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(10, 10, 10, 255), width=10)
    return w.resize((S, S), Image.LANCZOS)
CURSOR = cursor_img()
SUB = [o for o in s2o(20, 1.0, kinds=("body",))]   # perto da metade do vídeo
SUB_DUR = 6.5; SUB_CLICK = 2.3
def draw_sub(im, t, st):
    r = t - st
    if not (0 <= r < SUB_DUR): return
    state = 1 if r >= SUB_CLICK else 0
    ang = 0
    if SUB_CLICK + 0.15 <= r < SUB_CLICK + 1.3:
        u = r - SUB_CLICK - 0.15; ang = 16 * math.sin(u * 2 * math.pi * 3.2) * math.exp(-u * 2.2)
    b = sub_button(state, ang)
    p = eo(r / 0.45); q = clamp((SUB_DUR - r) / 0.35)
    sc = 1.3 * (0.85 + 0.15 * p + 0.06 * math.sin(clamp(r / 0.6) * math.pi)) * (0.93 if SUB_CLICK <= r < SUB_CLICK + 0.12 else 1)
    if sc != 1: b = b.resize((max(1, int(b.width * sc)), max(1, int(b.height * sc))), Image.LANCZOS)
    a = min(p, q)
    cx, cy = W - 80 - 360, H - 330
    x = int(cx - b.width / 2 + 60 * (1 - p)); y = int(cy - b.height / 2)
    b2 = b if a >= 0.999 else Image.fromarray((np.asarray(b) * np.array([1, 1, 1, a])).astype(np.uint8))
    im.paste(b2, (x, y), b2)
    # cursor entra pela direita e clica no botão
    tx, ty = cx - 90, cy - 6
    m = eo((r - 0.5) / 1.1)
    if r >= 0.5:
        px = int(W + 40 + (tx - W - 40) * m); py = int(H + 60 + (ty - H - 60) * m)
        c = CURSOR if a >= 0.999 else Image.fromarray((np.asarray(CURSOR) * np.array([1, 1, 1, a])).astype(np.uint8))
        if SUB_CLICK <= r < SUB_CLICK + 0.25:  # anel do clique
            rr = 14 + 60 * (r - SUB_CLICK) / 0.25
            ring = Image.new("RGBA", im.size if False else (200, 200), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse((100 - rr, 100 - rr, 100 + rr, 100 + rr), outline=(255, 255, 255, int(200 * (1 - (r - SUB_CLICK) / 0.25))), width=4)
            im.paste(ring, (px - 100, py - 100), ring)
        im.paste(c, (px, py), c)

# ---------- "curte e comenta" na vinheta de encerramento ----------
def like_icon(S, fill):
    k = 4; im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = S * k / 100
    d.rounded_rectangle((4 * u, 44 * u, 24 * u, 96 * u), 5 * u, fill=fill)
    d.rounded_rectangle((30 * u, 40 * u, 94 * u, 96 * u), 14 * u, fill=fill)
    d.polygon([(30 * u, 44 * u), (42 * u, 8 * u), (54 * u, 6 * u), (60 * u, 14 * u), (58 * u, 44 * u)], fill=fill)
    d.ellipse((42 * u, 2 * u, 62 * u, 22 * u), fill=fill)
    for yy in (56, 70, 84):
        d.line((66 * u, yy * u, 94 * u, yy * u), fill=(0, 0, 0, 0), width=int(3 * u))
    return im.resize((S, S), Image.LANCZOS)
def comment_icon(S, fill, dots_phase):
    k = 4; im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = S * k / 100
    d.rounded_rectangle((4 * u, 8 * u, 96 * u, 74 * u), 20 * u, fill=fill)
    d.polygon([(20 * u, 70 * u), (16 * u, 96 * u), (42 * u, 72 * u)], fill=fill)
    for j, xx in enumerate((30, 50, 70)):
        dy = -6 * u * max(0, math.sin(dots_phase * 2 * math.pi - j * 0.9))
        d.ellipse(((xx - 6) * u, (41 - 6) * u + dy, (xx + 6) * u, (41 + 6) * u + dy), fill=(21, 24, 29, 255))
    return im.resize((S, S), Image.LANCZOS)
AMB = (242, 169, 0)
ENC_T0 = [c for c in TL if c["kind"] == "encerramento"][0]["t0"]
CC_IN, CC_LIKE, CC_COM = 2.6, 3.5, 4.3
def draw_cc(im, t):
    r = t - ENC_T0
    if r < CC_IN or r > 12: return
    p = eo((r - CC_IN) / 0.45); q = clamp((11.6 - r) / 0.6); a = min(p, q)
    f = font(BS, 58); txt = "CURTE E COMENTA!"
    S = 70; gap = 22
    tw = int(f.getlength(txt) + 2 * 3)
    w = S * 2 + gap * 3 + tw + 60; h = 110
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(21, 24, 29, 235), outline=AMB + (255,), width=3)
    liked = r >= CC_LIKE
    li = like_icon(S, (AMB if liked else (246, 244, 238)) + (255,))
    if CC_LIKE <= r < CC_LIKE + 0.35:
        s2 = 1 + 0.35 * math.sin(math.pi * (r - CC_LIKE) / 0.35); li = li.resize((int(S * s2), int(S * s2)), Image.LANCZOS)
    x = 30; card.alpha_composite(li, (x + (S - li.width) // 2, (h - li.height) // 2 - 2))
    x += S + gap
    ph = (r - CC_COM) / 1.1 if r >= CC_COM else 0
    ci = comment_icon(S, ((246, 244, 238) if r < CC_COM else AMB) + (255,), ph)
    card.alpha_composite(ci, (x, (h - S) // 2 + 2)); x += S + gap + 6
    for ch in txt:
        d.text((x, h // 2 - 36), ch, font=f, fill=(255, 255, 255, 255)); x += f.getlength(ch) + 2
    sc = 0.7 + 0.3 * p
    c2 = card.resize((int(w * sc), int(h * sc)), Image.LANCZOS)
    if a < 0.999: c2 = Image.fromarray((np.asarray(c2) * np.array([1, 1, 1, a])).astype(np.uint8))
    cx, cy = 1400, 880
    im.paste(c2, (int(cx - c2.width / 2), int(cy - c2.height / 2)), c2)

# ---------- rota Mazagão -> Macapá (card animado à direita) ----------
def route_card(r, dur):
    w, h = 600, 280
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fs = font(FM, 26); f = font(FB, 44); fk = font(FB, 64)
    d.text((30, 22), "ROTA DE BARCO", font=fs, fill=(255, 220, 160, 235))
    d.text((30, 54), "Macapá → Belém", font=f, fill=(255, 255, 255, 255))
    A = (60, 210); Bp = (400, 150)
    pts = [(A[0] + (Bp[0] - A[0]) * k / 60, A[1] + (Bp[1] - A[1]) * k / 60 - 55 * math.sin(math.pi * k / 60)) for k in range(61)]
    for k in range(0, 60, 3): d.line(pts[k:k + 2], fill=(255, 255, 255, 170), width=5)
    prog = eo(clamp((r - 0.5) / (dur - 1.4)))
    n = int(prog * 60)
    if n > 0: d.line(pts[:n + 1], fill=(242, 169, 0, 255), width=7, joint="curve")
    for P, c in ((A, (255, 255, 255)), (Bp, (230, 50, 50))):
        d.ellipse((P[0] - 11, P[1] - 11, P[0] + 11, P[1] + 11), fill=c + (255,), outline=(20, 20, 20, 255), width=3)
    bx, by = pts[n]
    d.ellipse((bx - 17, by - 17, bx + 17, by + 17), fill=(242, 169, 0, 255), outline=(255, 255, 255, 255), width=4)
    d.text((430, 140), "AP", font=fs, fill=(255, 220, 160, 200)) if prog < 0.5 else d.text((430, 140), "PA", font=fs, fill=(255, 220, 160, 235))
    return im
ROUTE = [(o, 5.6) for o in s2o(31, 0.6, kinds=("body",))]

# ---------- resumo (foto da bike + números do dia) ----------
RES = [c for c in TL if c["kind"] == "resumo"][0]
RES_HEAD = chapter_content(0, "Resumo do dia").copy()
_d = ImageDraw.Draw(RES_HEAD); _d.rectangle((48, 18, RES_HEAD.width, 46), fill=(0, 0, 0, 0))
_d.text((50, 20), "FÉRIAS COM O PAI", font=font(FM, 24), fill=(255, 220, 160, 230))
RES_ITEMS = [(1.2, widget_content("Enzo de férias com o pai", None, "Quem vai")),
             (2.6, widget_content("Barco de passageiros até Belém", None, "Viagem")),
             (4.0, widget_content("De rede: mais em conta", None, "Hospedagem")),
             (5.4, widget_content("Microfone novo pro canal", None, "Novidade"))]
def draw_resumo(im, t):
    r = t - RES["t0"]; en = RES["t1"] - RES["t0"]
    q = clamp((en - r) / 0.4)
    for st, cont, y, rad in [(0.2, RES_HEAD, 64, 16)] + [(st, c, 250 + k * 150, 20) for k, (st, c) in enumerate(RES_ITEMS)]:
        if r < st: continue
        p = eo((r - st) / 0.35); a = min(p, q)
        x = int(64 - 40 * (1 - p))
        glass_box(im, x, y, cont.width, cont.height, a, rad)
        c2 = cont if a >= 0.999 else Image.fromarray((np.asarray(cont) * np.array([1, 1, 1, a])).astype(np.uint8))
        im.paste(c2, (x, y), c2)
    im.paste(LOGO, (W - LOGO.width - 40, H - LOGO.height - 28), LOGO)

json.dump({"res": [RES["t0"] + 0.2] + [RES["t0"] + st for st, _ in RES_ITEMS], "route": [o for o, _ in ROUTE], "pops": [w[0] for w in WG] + [c[0] for c in CHI] + [c[0] for c in CT] + [c[0] for c in OB],
           "ff": [c[0] for c in FF],
           "sub": [o + SUB_CLICK for o in SUB], "sub_in": SUB,
           "cc": [ENC_T0 + CC_IN, ENC_T0 + CC_LIKE, ENC_T0 + CC_COM]}, open(f"{B}/fx_times.json", "w"))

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
    if in_kind(t, ("resumo",)):
        draw_resumo(fr, t); return fr
    if in_kind(t, ("encerramento",)):
        draw_cc(fr, t); return fr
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
    for st, en, k_, nm, sb in OB:
        if st <= t < en: right_card(im, t, st, en, obj_card(k_, nm, sb, t - st))
    for st, en, b in FF:
        if st <= t < en:
            a = min(eo((t - st) / 0.3), clamp((en - t) / 0.3))
            x, y = W - 64 - b.width, 64
            glass_box(im, x, y, b.width, b.height, a, 36)
            b2 = b if a >= 0.999 else Image.fromarray((np.asarray(b) * np.array([1, 1, 1, a])).astype(np.uint8))
            im.paste(b2, (x, y), b2)
    for st, dur in ROUTE:
        if st <= t < st + dur: right_card(im, t, st, st + dur, route_card(t - st, dur))
    for st in SUB: draw_sub(im, t, st)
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
