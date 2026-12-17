# Gráficos do vídeo no estilo SIMPLES que o Rafa pediu (17/12):
# legenda simples (branca com contorno, como na referência), "Ainda nesse vídeo..." nas prévias,
# globo com localização só quando ele fala a cidade, Inscreva-se uma vez, mãozinha do Instagram uma vez,
# "Curte e comenta" já vem na vinheta de encerramento. Nada de cards de objetos, selos, rotas etc.
import json, subprocess, sys, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = "/home/user/work17"; B = f"{R}/build"
W, H, FPS = 1920, 1080, 30
TL = json.load(open(f"{B}/timeline.json"))
START, LIMIT = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (0.0, None)
OUT = sys.argv[3] if len(sys.argv) > 3 else f"{B}/video_gfx.mp4"
FS = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FX = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FM = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_fc = {}
def font(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
eo = lambda x: 1 - (1 - clamp(x)) ** 3
def fade(im, a):
    return im if a >= 0.999 else Image.fromarray((np.asarray(im) * np.array([1, 1, 1, a])).astype(np.uint8))
def clip_end(t):
    for c in TL:
        if c["t0"] <= t < c["t1"]: return c["t1"]
    return t
def s2o(part, ts, kinds=("hook", "body")):
    return [c["t0"] + (ts - c["a"]) for c in TL if c["kind"] in kinds and c.get("part") == part and c["a"] - 0.02 <= ts <= c["b"] + 0.02]
def in_kind(t, kinds):
    for c in TL:
        if c["t0"] <= t < c["t1"]: return c["kind"] in kinds
    return False

# ---------- legendas (como na referência: brancas, contorno preto, uma linha, sem destaque) ----------
FIX = {(2062, 22.09): "filezinho", (2062, 29.49): "", (2062, 46.35): "", (2062, 46.55): "",
       (2065, 5.06): "Distrito", (2065, 5.98): "Federal", (2066, 34.13): "Jetibá.",
       (2074, 2.86): "ontem,", (2074, 3.20): "estão", (2074, 6.18): "e", (2074, 6.30): "saí", (2074, 6.42): "pra",
       (2075, 4.72): "", (2075, 4.80): "aguardar", (2075, 5.12): "nota.", (2073, 23.88): "", (2073, 29.19): "ele dá", (2073, 0.0): "Ali,"}
words = []
for c in TL:
    if c["kind"] not in ("hook", "body") or c["g"] < 0.99: continue
    p = c["part"]
    segs = json.load(open(f"{R}/tr/p{p}.json"))
    for s in segs:
        ws_ = [w for w in s["w"] if w[2].strip()]
        for j, (ws, we, w) in enumerate(ws_):
            w = w.strip()
            for (fp, ft), fw in FIX.items():
                if fp == p and abs(ft - ws) < 0.03: w = fw
            if not w: continue
            if c["a"] - 0.03 <= ws and ws < c["b"] - 0.05:
                o0 = c["t0"] + ws - c["a"]; o1 = c["t0"] + min(we, c["b"]) - c["a"]
                words.append([o0, max(o1, o0 + 0.12), w, c["t1"], j == len(ws_) - 1])
words.sort()
# frases inteiras (pontuação, fim de segmento, pausa > 0,7 s ou troca de trecho), depois divididas em partes equilibradas de até ~38 caracteres
sents, cur = [], []
for w in words:
    if cur and (w[0] - cur[-1][1] > 1.4 or cur[-1][3] != w[3]):
        sents.append(cur); cur = []
    cur.append(w)
    if w[2][-1:] in ".?!" or w[4]: sents.append(cur); cur = []
if cur: sents.append(cur)
chunks = []
for se in sents:
    L = len(" ".join(x[2] for x in se)); n = max(1, math.ceil(L / 38))
    while n > 1:   # divisão equilibrada por caracteres
        tgt = L / n; parts = []; acc = []
        for x in se:
            if acc and len(" ".join(y[2] for y in acc + [x])) > tgt + 6 and len(parts) < n - 1: parts.append(acc); acc = []
            acc.append(x)
        parts.append(acc)
        if max(len(" ".join(y[2] for y in q)) for q in parts) <= 42: break
        n += 1
    else: parts = [se]
    for k, q in enumerate(parts): chunks.append((q, k == 0))
CAPS = []
for i, (c, first) in enumerate(chunks):
    st = c[0][0]; en = min(c[-1][1] + 0.45, c[-1][3])
    if i + 1 < len(chunks): en = min(en, chunks[i + 1][0][0][0])
    txt = " ".join(x[2] for x in c).rstrip(",")
    CAPS.append((st, en, txt[:1].upper() + txt[1:] if first else txt))
_capc = {}
def caption_img(txt):
    if txt in _capc: return _capc[txt]
    f = font(FS, 48)
    tw = int(f.getlength(txt)) + 40
    im = Image.new("RGBA", (tw + 40, 110), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((40, 30), txt, font=f, fill=(0, 0, 0, 160), stroke_width=5, stroke_fill=(0, 0, 0, 160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(im).text((40, 26), txt, font=f, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255))
    _capc[txt] = im
    return im
def caption_at(t):
    for st, en, txt in CAPS:
        if st <= t < en: return caption_img(txt), clamp((t - st) / 0.08) * clamp((en - t) / 0.08)
    return None, 0

# ---------- "Ainda nesse vídeo..." nas prévias ----------
HOOK_T0 = min(c["t0"] for c in TL if c["kind"] == "hook"); HOOK_T1 = max(c["t1"] for c in TL if c["kind"] == "hook")
def hook_title():
    f = font(FX, 76); txt = "Ainda nesse vídeo..."
    tw = int(f.getlength(txt))
    im = Image.new("RGBA", (tw + 80, 170), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((40, 22), txt, font=f, fill=(0, 0, 0, 190), stroke_width=6, stroke_fill=(0, 0, 0, 190))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(im)
    d.text((40, 18), txt, font=f, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(20, 20, 20, 255))
    d.rounded_rectangle((40, 122, 40 + int(tw * 0.42), 132), 5, fill=(242, 169, 0, 255))
    return im
HOOK_IMG = hook_title()
def draw_hook(im, t):
    r = t - HOOK_T0; p = eo(r / 0.5); q = clamp((HOOK_T1 - t) / 0.35); a = min(p, q)
    c = fade(HOOK_IMG, a)
    im.paste(c, ((W - c.width) // 2, int(56 - 30 * (1 - p))), c)

# ---------- vidro fosco (só para o card do globo e do Instagram) ----------
def glass_box(base, x, y, w, h, alpha, radius=24):
    reg = base.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(16))
    arr = np.asarray(reg).astype(np.float32) * 0.62 + 255 * 0.06
    reg = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=int(255 * alpha))
    shp = 24; sh = Image.new("L", (w + shp * 2, h + shp * 2), 0)
    ImageDraw.Draw(sh).rounded_rectangle((shp, shp + 6, shp + w, shp + h + 6), radius, fill=int(90 * alpha))
    base.paste((0, 0, 0), (x - shp, y - shp), sh.filter(ImageFilter.GaussianBlur(12)))
    base.paste(reg, (x, y), m)
    br = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(br).rounded_rectangle((0, 0, w - 1, h - 1), radius, outline=(255, 255, 255, int(90 * alpha)), width=2)
    base.paste(br, (x, y), br)

# ---------- globo com a localização (o mesmo dos primeiros vídeos) ----------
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
    col = np.where(LAND[li, lj][..., None], np.array([70, 150, 70], np.float32), np.array([38, 110, 190], np.float32))
    shade = (0.55 + 0.45 * (Z * 0.8 + 0.2 * (X * -0.3 + Y * 0.5 + 0.6)))[..., None]
    col = np.clip(col * shade, 0, 255)
    im = Image.fromarray(np.dstack([col.astype(np.uint8), np.where(inside, 255, 0).astype(np.uint8)]), "RGBA").resize((D, D), Image.LANCZOS)
    d = ImageDraw.Draw(im); d.ellipse((1, 1, D - 2, D - 2), outline=(255, 255, 255, 120), width=2)
    c = D / 2; d.ellipse((c - 12, c - 12, c + 12, c + 12), fill=(230, 50, 50, 255), outline=(255, 255, 255, 255), width=4)
    return im
_gc = {}
def city_card(name, region, lat, lon, r):
    lon_v = lon + 25 * (1 - eo(r / 1.6)); key = (name, round(lon_v, 1))
    if key not in _gc:
        g = globe_img(lat, lon_v); f = font(FB, 56); fs = font(FM, 28)
        w = int(max(f.getlength(name), fs.getlength(region.upper())) + g.width + 90); h = g.width + 40
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        im.alpha_composite(g, (20, 20)); tx = g.width + 46
        d.text((tx, h // 2 - 56), region.upper(), font=fs, fill=(255, 220, 160, 235))
        d.text((tx, h // 2 - 18), name, font=f, fill=(255, 255, 255, 255))
        _gc[key] = im
    return _gc[key]
CITIES = [  # parte, tempo no bruto, duração, nome, região, lat, lon, lado
    (2066, 11.9, 4.6, "Planaltina", "Distrito Federal", -15.621, -47.652, "L"),
    (2066, 27.6, 7.2, "Santa Maria de Jetibá", "Espírito Santo", -20.026, -40.744, "L"),
]
CT = []
for p, ts, dur, nm, rg, la, lo, side in CITIES:
    for o in s2o(p, ts, kinds=("body",)): CT.append((o, min(o + dur, clip_end(o)), nm, rg, la, lo, side))
def draw_city(im, t, st, en, nm, rg, la, lo, side):
    cont = city_card(nm, rg, la, lo, t - st)
    p = eo((t - st) / 0.4); q = clamp((en - t) / 0.3); a = min(p, q)
    x = int(64 - 40 * (1 - p)) if side == "L" else int(W - 64 - cont.width + 40 * (1 - p)); y = 64
    glass_box(im, x, y, cont.width, cont.height, a); c2 = fade(cont, a); im.paste(c2, (x, y), c2)

# ---------- botão "Inscreva-se" (uma vez) ----------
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
    f = font(FB, 40); tw = int(f.getlength("INSCREVA-SE")) + 80; h = 86; bw = h
    im = Image.new("RGBA", (tw + 18 + bw + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 10 + tw, 10 + h), h // 2, fill=(RED if state == 0 else GRAY) + (255,))
    d.text((50, 10 + h // 2 - 25), "INSCREVA-SE" if state == 0 else "INSCRITO", font=f, fill=(255, 255, 255, 255))
    if state:
        x0 = 50 + f.getlength("INSCRITO") + 18; y0 = 10 + h // 2
        d.line((x0, y0, x0 + 10, y0 + 11, x0 + 30, y0 - 12), fill=(255, 255, 255, 255), width=6, joint="curve")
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
    w = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(w)
    pts = [(24 + x * 4, 24 + y * 4) for x, y in [(0, 0), (0, 40), (10, 31), (17, 46), (24, 43), (17, 28), (30, 28)]]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(10, 10, 10, 255), width=10)
    return w.resize((S, S), Image.LANCZOS)
CURSOR = cursor_img()
SUB = s2o(2062, 21.2, kinds=("body",)); SUB_DUR = 6.5; SUB_CLICK = 2.3
def draw_sub(im, t, st):
    r = t - st
    if not (0 <= r < SUB_DUR): return
    state = 1 if r >= SUB_CLICK else 0; ang = 0
    if SUB_CLICK + 0.15 <= r < SUB_CLICK + 1.3:
        u = r - SUB_CLICK - 0.15; ang = 16 * math.sin(u * 2 * math.pi * 3.2) * math.exp(-u * 2.2)
    b = sub_button(state, ang); p = eo(r / 0.45); q = clamp((SUB_DUR - r) / 0.35)
    sc = 1.3 * (0.85 + 0.15 * p + 0.06 * math.sin(clamp(r / 0.6) * math.pi)) * (0.93 if SUB_CLICK <= r < SUB_CLICK + 0.12 else 1)
    b = b.resize((max(1, int(b.width * sc)), max(1, int(b.height * sc))), Image.LANCZOS)
    a = min(p, q); cx, cy = W - 80 - 360, H - 330
    b2 = fade(b, a); im.paste(b2, (int(cx - b.width / 2 + 60 * (1 - p)), int(cy - b.height / 2)), b2)
    tx, ty = cx - 90, cy - 6; m = eo((r - 0.5) / 1.1)
    if r >= 0.5:
        px = int(W + 40 + (tx - W - 40) * m); py = int(H + 60 + (ty - H - 60) * m)
        if SUB_CLICK <= r < SUB_CLICK + 0.25:
            rr = 14 + 60 * (r - SUB_CLICK) / 0.25; ring = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse((100 - rr, 100 - rr, 100 + rr, 100 + rr), outline=(255, 255, 255, int(200 * (1 - (r - SUB_CLICK) / 0.25))), width=4)
            im.paste(ring, (px - 100, py - 100), ring)
        c = fade(CURSOR, a); im.paste(c, (px, py), c)

# ---------- mãozinha do Instagram (uma vez, num trecho sem fala) ----------
IG_USER = "@rafaelalencar001"
def ig_logo(S=96):
    k = 4; n = S * k
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    u = np.clip((xx * 0.55 + (1 - yy) * 0.75) / 1.3, 0, 1)[..., None]   # degradê amarelo -> laranja -> rosa -> roxo
    stops = np.array([[254, 218, 117], [250, 126, 30], [214, 41, 118], [150, 47, 191], [79, 91, 213]], np.float32)
    pos = np.linspace(0, 1, len(stops)); col = np.zeros((n, n, 3), np.float32)
    for c in range(3): col[..., c] = np.interp(u[..., 0], pos, stops[:, c])
    im = Image.fromarray(col.astype(np.uint8)).convert("RGBA")
    m = Image.new("L", (n, n), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, n - 1, n - 1), int(n * 0.28), fill=255); im.putalpha(m)
    d = ImageDraw.Draw(im); lw = int(n * 0.075)
    d.rounded_rectangle((n * 0.2, n * 0.2, n * 0.8, n * 0.8), int(n * 0.17), outline=(255, 255, 255, 255), width=lw)
    d.ellipse((n * 0.355, n * 0.355, n * 0.645, n * 0.645), outline=(255, 255, 255, 255), width=lw)
    d.ellipse((n * 0.655, n * 0.27, n * 0.725, n * 0.34), fill=(255, 255, 255, 255))
    return im.resize((S, S), Image.LANCZOS)
IG_LOGO = ig_logo(118)
_emo = ImageFont.truetype(EMO, 109)
def hand_img(S=110):
    im = Image.new("RGBA", (180, 180), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 10), "👆", font=_emo, embedded_color=True)
    im = im.crop(im.getbbox()); r = S / max(im.size)
    return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
HAND = hand_img()
_igc = {}
def ig_card(state):
    if state in _igc: return _igc[state]
    f = font(FB, 56); fs = font(FM, 31); fb = font(FB, 40)
    bt = "Seguir" if state == 0 else "Seguindo ✓"
    btw = int(fb.getlength("Seguindo ✓")) + 56
    w = 30 + IG_LOGO.width + 26 + int(max(f.getlength(IG_USER), fs.getlength("ME SEGUE NO INSTAGRAM"))) + 36 + btw + 34; h = 180
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    im.alpha_composite(IG_LOGO, (30, (h - IG_LOGO.height) // 2)); tx = 30 + IG_LOGO.width + 26
    d.text((tx, 38), "ME SEGUE NO INSTAGRAM", font=fs, fill=(255, 220, 160, 235))
    d.text((tx, 78), IG_USER, font=f, fill=(255, 255, 255, 255))
    bx = w - 34 - btw; by = (h - 76) // 2
    d.rounded_rectangle((bx, by, bx + btw, by + 76), 18, fill=((0, 149, 246) if state == 0 else (60, 62, 68)) + (255,))
    d.text((bx + (btw - fb.getlength(bt)) / 2, by + 15), bt, font=fb, fill=(255, 255, 255, 255))
    _igc[state] = (im, (bx + btw // 2, by + 38))
    return _igc[state]
IG = s2o(2070, 20.3, kinds=("body",)); IG_DUR = 6.6; IG_CLICK = 2.4
def draw_ig(im, t, st):
    r = t - st
    if not (0 <= r < IG_DUR): return
    state = 1 if r >= IG_CLICK else 0
    card, (bx, by) = ig_card(state)
    p = eo(r / 0.45); q = clamp((IG_DUR - r) / 0.35); a = min(p, q)
    x = (W - card.width) // 2; y = int(H - 380 + 60 * (1 - p))
    glass_box(im, x, y, card.width, card.height, a, 30); c2 = fade(card, a); im.paste(c2, (x, y), c2)
    # mãozinha sobe e toca no botão "Seguir"
    tx, ty = x + bx, y + by          # centro do botão "Seguir"
    m = eo((r - 0.5) / 1.2); back = eo((r - IG_CLICK - 0.35) / 0.5) if r > IG_CLICK + 0.35 else 0
    if r >= 0.5:
        press = 8 if IG_CLICK - 0.1 <= r < IG_CLICK + 0.15 else 0
        hx = int(tx - HAND.width * 0.42 + 140 * (1 - m)); hy = int(ty + 6 + 260 * (1 - m) + 70 * back) + press
        if IG_CLICK <= r < IG_CLICK + 0.3:
            rr = 14 + 70 * (r - IG_CLICK) / 0.3; ring = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse((110 - rr, 110 - rr, 110 + rr, 110 + rr), outline=(255, 255, 255, int(220 * (1 - (r - IG_CLICK) / 0.3))), width=5)
            im.paste(ring, (tx - 110, ty - 110), ring)
        h2 = fade(HAND, a); im.paste(h2, (hx, hy), h2)

json.dump({"hook": HOOK_T0, "city": [c[0] for c in CT], "sub_in": SUB, "sub": [o + SUB_CLICK for o in SUB],
           "ig_in": IG, "ig": [o + IG_CLICK for o in IG]}, open(f"{B}/fx_times.json", "w"))

def compose(fr, t):
    if not in_kind(t, ("hook", "body")): return fr
    if in_kind(t, ("hook",)): draw_hook(fr, t)
    for st, en, nm, rg, la, lo, side in CT:
        if st <= t < en: draw_city(fr, t, st, en, nm, rg, la, lo, side)
    for st in SUB: draw_sub(fr, t, st)
    for st in IG: draw_ig(fr, t, st)
    cap, a = caption_at(t)
    if cap is not None:
        c2 = fade(cap, a); fr.paste(c2, ((W - cap.width) // 2, H - 92 - cap.height // 2), c2)
    return fr

if __name__ == "__main__":
    if os.environ.get("CAPS"):
        for st, en, txt in CAPS: print(f"{st:7.2f} {en:7.2f} {txt}")
        sys.exit()
    if os.environ.get("TEST"):
        for ts in map(float, os.environ["TEST"].split(",")):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ts), "-i", f"{B}/base.mkv", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            compose(Image.frombytes("RGB", (W, H), raw), ts).save(f"{B}/test_{ts:.1f}.jpg", quality=85)
        sys.exit()
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(START), "-i", f"{B}/base.mkv"] + (["-t", str(LIMIT)] if LIMIT else []) +
                           ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    n = 0; FB_ = W * H * 3
    while True:
        raw = dec.stdout.read(FB_)
        if len(raw) < FB_: break
        enc.stdin.write(compose(Image.frombytes("RGB", (W, H), raw), START + n / FPS).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print("frames", n)
