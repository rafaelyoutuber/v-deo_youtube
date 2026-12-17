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
def globe_img(lat0, lon0, D=250, pin=True):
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
    if pin: c = D / 2; d.ellipse((c - 12, c - 12, c + 12, c + 12), fill=(230, 50, 50, 255), outline=(255, 255, 255, 255), width=4)
    return im
# v2 (Eduarda 17/12): globo do mundo GIRANDO e parando na localização dele (sem card de vidro),
# e percurso animado no mapa quando ele diz de onde sai e para onde vai.
GD = 330
def draw_globe_spin(im, t, st, en, nm, rg, la, lo, side):
    r = t - st; SPIN = 2.6
    u = eo(r / SPIN)
    lon_v = lo + 540 * (1 - u); lat_v = la * u               # gira o mundo (1,5 volta) e inclina até o local
    g = globe_img(lat_v, lon_v, GD, pin=False) if r < SPIN else _gfinal(la, lo)
    p = eo(r / 0.5); q = clamp((en - t) / 0.35); a = min(p, q)
    sc = 0.6 + 0.4 * p
    gg = g.resize((int(GD * sc), int(GD * sc)), Image.LANCZOS)
    x0 = 70 if side == "L" else W - 70 - GD; y0 = 60
    cx, cy = x0 + GD // 2, y0 + GD // 2
    sh = Image.new("L", (GD + 80, GD + 80), 0); ImageDraw.Draw(sh).ellipse((40, 50, 40 + GD, 50 + GD), fill=int(120 * a))
    im.paste((0, 0, 0), (x0 - 40, y0 - 40), sh.filter(ImageFilter.GaussianBlur(18)))
    g2 = fade(gg, a); im.paste(g2, (cx - gg.width // 2, cy - gg.height // 2), g2)
    if r >= SPIN:   # pino cai + pulso + nome
        k = r - SPIN; drop = 1 - eo(k / 0.35)
        ring = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); rr = 16 + 90 * ((k % 1.2) / 1.2)
        ImageDraw.Draw(ring).ellipse((150 - rr, 150 - rr, 150 + rr, 150 + rr), outline=(255, 255, 255, int(200 * a * (1 - (k % 1.2) / 1.2))), width=4)
        im.paste(ring, (cx - 150, cy - 150), ring)
        pin = PIN if a >= 0.999 else fade(PIN, a)
        im.paste(pin, (cx - PIN.width // 2, int(cy - PIN.height + 6 - 120 * drop)), pin)
        lab = city_label(nm, rg); la_ = fade(lab, min(a, eo(k / 0.4)))
        lx = x0 + GD + 26 if side == "L" else x0 - 26 - lab.width
        im.paste(la_, (int(lx - 30 * (1 - eo(k / 0.4)) * (1 if side == "L" else -1)), cy - lab.height // 2), la_)
_gfin = {}
def _gfinal(la, lo):
    if (la, lo) not in _gfin: _gfin[(la, lo)] = globe_img(la, lo, GD, pin=False)
    return _gfin[(la, lo)]
def make_pin(S=70):
    k = 4; im = Image.new("RGBA", (S * k, int(S * 1.35) * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R_ = S * k / 2
    d.ellipse((0, 0, S * k - 1, S * k - 1), fill=(230, 50, 50, 255))
    d.polygon([(R_ * 0.35, R_ * 1.6), (R_ * 1.65, R_ * 1.6), (R_, int(S * 1.35) * k - 1)], fill=(230, 50, 50, 255))
    d.ellipse((R_ * 0.55, R_ * 0.55, R_ * 1.45, R_ * 1.45), fill=(255, 255, 255, 255))
    im = im.resize((S, int(S * 1.35)), Image.LANCZOS)
    sh = Image.new("RGBA", (im.width + 16, im.height + 16), (0, 0, 0, 0)); sh.putalpha(Image.new("L", sh.size, 0))
    a_ = Image.new("L", sh.size, 0); a_.paste(im.getchannel("A"), (8, 12)); sh.putalpha(a_.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.5)))
    sh.alpha_composite(im, (8, 4)); return sh
PIN = make_pin()
_lc = {}
def city_label(nm, rg):
    if (nm, rg) in _lc: return _lc[(nm, rg)]
    f = font(FX, 64); fs = font(FB, 32)
    w = int(max(f.getlength(nm), fs.getlength(rg.upper()))) + 40; h = 140
    im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.text((14, 14), rg.upper(), font=fs, fill=(0, 0, 0, 200), stroke_width=5, stroke_fill=(0, 0, 0, 200))
    d.text((14, 54), nm, font=f, fill=(0, 0, 0, 200), stroke_width=6, stroke_fill=(0, 0, 0, 200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    d.text((14, 12), rg.upper(), font=fs, fill=(255, 214, 140, 255), stroke_width=2, stroke_fill=(20, 20, 20, 255))
    d.text((14, 50), nm, font=f, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(20, 20, 20, 255))
    _lc[(nm, rg)] = im; return im
CITIES = [  # parte, tempo no bruto, duração, nome, região, lat, lon, lado
    (2066, 9.6, 5.4, "Planaltina", "Distrito Federal", -15.621, -47.652, "L"),
]   # Eduarda 17/12: sem localização de cidade onde ele ainda não está (Jetibá é o destino: vai no percurso)
CT = []
for p, ts, dur, nm, rg, la, lo, side in CITIES:
    for o in s2o(p, ts, kinds=("body",)): CT.append((o, min(o + dur, clip_end(o)), nm, rg, la, lo, side))
def draw_city(im, t, st, en, nm, rg, la, lo, side):
    draw_globe_spin(im, t, st, en, nm, rg, la, lo, side)

# ---------- percurso animado no mapa (quando ele fala de onde sai e para onde vai) ----------
MLAT = (-11.0, -23.5); MLON = (-51.5, -37.0); MW, MH = 620, 560
def make_map():
    la = np.linspace(MLAT[0], MLAT[1], MH); lo = np.linspace(MLON[0], MLON[1], MW)
    land = _glm.is_land(*np.meshgrid(la, lo, indexing="ij"))
    col = np.where(land[..., None], np.array([92, 150, 84], np.float32), np.array([40, 112, 186], np.float32))
    yy, xx = np.mgrid[0:MH, 0:MW]; col *= (0.88 + 0.12 * (1 - yy / MH))[..., None]
    im = Image.fromarray(col.clip(0, 255).astype(np.uint8)).convert("RGBA")
    m = Image.new("L", (MW, MH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, MW - 1, MH - 1), 28, fill=255); im.putalpha(m)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, MW - 1, MH - 1), 28, outline=(255, 255, 255, 230), width=4)
    return im
MAP = make_map()
def ll2xy(la, lo): return ((lo - MLON[0]) / (MLON[1] - MLON[0]) * MW, (la - MLAT[0]) / (MLAT[1] - MLAT[0]) * MH)
def route_map(r, dur, A, B_):
    im = MAP.copy(); d = ImageDraw.Draw(im)
    (an, ala, alo), (bn, bla, blo) = A, B_
    P0, P1 = ll2xy(ala, alo), ll2xy(bla, blo)
    mx, my = (P0[0] + P1[0]) / 2 + 40, (P0[1] + P1[1]) / 2 - 60   # curva suave
    pts = [((1 - k) ** 2 * P0[0] + 2 * (1 - k) * k * mx + k * k * P1[0], (1 - k) ** 2 * P0[1] + 2 * (1 - k) * k * my + k * k * P1[1]) for k in np.linspace(0, 1, 80)]
    for k in range(0, 79, 3): d.line(pts[k:k + 2], fill=(255, 255, 255, 200), width=5)
    prog = eo(clamp((r - 0.7) / (dur - 2.0))); n = int(prog * 79)
    if n > 0: d.line(pts[:n + 1], fill=(242, 169, 0, 255), width=9, joint="curve")
    fl = font(FB, 30)
    for (x, y), lb, c in ((P0, an, (242, 169, 0)), (P1, bn, (230, 50, 50))):
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=c + (255,), outline=(255, 255, 255, 255), width=4)
        tw = fl.getlength(lb); tx = min(MW - tw - 14, max(14, x - tw / 2)); ty = y + 20 if y < MH - 70 else y - 56
        d.text((tx, ty), lb, font=fl, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(20, 20, 20, 255))
    bx, by = pts[n]
    d.ellipse((bx - 17, by - 17, bx + 17, by + 17), fill=(242, 169, 0, 255), outline=(255, 255, 255, 255), width=5)
    f = font(FX, 46); fs = font(FB, 28)
    head = Image.new("RGBA", (MW, 120), (0, 0, 0, 0)); hd = ImageDraw.Draw(head)
    hd.text((4, 6), "PRÓXIMO DESTINO", font=fs, fill=(255, 214, 140, 255), stroke_width=4, stroke_fill=(20, 20, 20, 255))
    hd.text((4, 42), "DF → Espírito Santo", font=f, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(20, 20, 20, 255))
    out = Image.new("RGBA", (MW, MH + 110), (0, 0, 0, 0)); out.alpha_composite(head, (0, 0)); out.alpha_composite(im, (0, 110))
    return out
ROUTE = [(o, min(6.0, clip_end(o) - o), ("Planaltina - DF", -15.621, -47.652), ("Espírito Santo", -19.6, -40.6)) for o in s2o(2065, 4.9, kinds=("body",))]
RSC = 0.72
def draw_route(im, t, st, dur, A, B_):
    r = t - st; card = route_map(r, dur, A, B_)
    card = card.resize((int(card.width * RSC), int(card.height * RSC)), Image.LANCZOS)   # v4: percurso menor (Eduarda)
    p = eo(r / 0.45); q = clamp((st + dur - t) / 0.35); a = min(p, q)
    x = int(W - 60 - card.width + 60 * (1 - p)); y = 40
    sh = Image.new("L", (card.width + 60, card.height + 60), 0)
    ImageDraw.Draw(sh).rounded_rectangle((30, 30 + int(110 * RSC), 30 + card.width, 30 + card.height + 6), 22, fill=int(120 * a))
    im.paste((0, 0, 0), (x - 30, y - 30), sh.filter(ImageFilter.GaussianBlur(14)))
    c2 = fade(card, a); im.paste(c2, (x, y), c2)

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
SUB = s2o(2062, 21.2, kinds=("body",)); SUB_DUR = 5.6; SUB_CLICK = 2.0
# v5 (Eduarda 17/12): modelo do vídeo de referência — [joinha] [INSCREVA-SE vermelho] [sininho], pequeno, na altura da legenda.
# O cursor clica no joinha (1,0 s), no Inscreva-se (2,0 s) e no sininho (2,9 s).
C_LIKE, C_SUB, C_BELL = 1.0, 2.0, 2.9
BH = 62
def _thumb(S, fill):
    k = 4; im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = S * k / 100
    d.rounded_rectangle((6 * u, 44 * u, 26 * u, 94 * u), 5 * u, fill=fill)
    d.rounded_rectangle((32 * u, 40 * u, 94 * u, 94 * u), 14 * u, fill=fill)
    d.polygon([(32 * u, 44 * u), (44 * u, 8 * u), (56 * u, 6 * u), (62 * u, 14 * u), (60 * u, 44 * u)], fill=fill)
    return im.resize((S, S), Image.LANCZOS)
def _belli(S, fill):
    k = 4; im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0)); _bell(ImageDraw.Draw(im), S * k / 2, S * k * 0.47, S * k * 0.3, fill)
    return im.resize((S, S), Image.LANCZOS)
def _yt(S):
    k = 4; im = Image.new("RGBA", (int(S * 1.4) * k, S * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), int(S * k * 0.28), fill=(255, 255, 255, 255))
    w, h = im.size; d.polygon([(w * 0.4, h * 0.27), (w * 0.4, h * 0.73), (w * 0.65, h * 0.5)], fill=(230, 20, 20, 255))
    return im.resize((int(S * 1.4), S), Image.LANCZOS)
YT = _yt(30)
_sbc = {}
def sub_row(liked, subbed, belled, ang):
    key = (liked, subbed, belled, round(ang))
    if key in _sbc: return _sbc[key]
    f = font(FX, 28); txt = "INSCRITO" if subbed else "INSCREVA-SE"
    pw = int(font(FX, 28).getlength("INSCREVA-SE")) + YT.width + 48
    w = BH + 14 + pw + 14 + BH; im = Image.new("RGBA", (w + 16, BH + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 8
    d.rounded_rectangle((o, o, o + BH, o + BH), 12, fill=((230, 20, 20) if liked else (215, 215, 215)) + (255,))
    th = _thumb(34, (255, 255, 255, 255) if liked else (90, 90, 90, 255)); im.alpha_composite(th, (o + (BH - 34) // 2, o + (BH - 34) // 2 - 1))
    x = o + BH + 14
    d.rounded_rectangle((x, o, x + pw, o + BH), 12, fill=((96, 96, 100) if subbed else (230, 20, 20)) + (255,))
    im.alpha_composite(YT, (x + 16, o + (BH - YT.height) // 2))
    tw = f.getlength(txt); d.text((x + 16 + YT.width + (pw - 16 - YT.width - tw) / 2, o + BH / 2), txt, font=f, fill=(255, 255, 255, 255), anchor="lm")
    x += pw + 14
    d.rounded_rectangle((x, o, x + BH, o + BH), 12, fill=((230, 20, 20) if belled else (215, 215, 215)) + (255,))
    bl = _belli(40, (255, 255, 255, 255) if belled else (90, 90, 90, 255)).rotate(ang, resample=Image.BICUBIC, center=(20, 8))
    im.alpha_composite(bl, (x + (BH - 40) // 2, o + (BH - 40) // 2))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.45)))
    out = Image.new("RGBA", (im.width + 6, im.height + 8), (0, 0, 0, 0)); out.alpha_composite(sh, (3, 6)); out.alpha_composite(im)
    _sbc[key] = (out, [o + BH / 2, o + BH + 14 + pw / 2, x + BH / 2])
    return _sbc[key]
SMALL_CURSOR = CURSOR.resize((38, 38), Image.LANCZOS)
def draw_sub(im, t, st):
    r = t - st
    if not (0 <= r < SUB_DUR): return
    ang = 0
    if C_BELL + 0.1 <= r < C_BELL + 1.2:
        u = r - C_BELL - 0.1; ang = 18 * math.sin(u * 2 * math.pi * 3.2) * math.exp(-u * 2.4)
    row, cx = sub_row(r >= C_LIKE, r >= C_SUB, r >= C_BELL, ang)
    p = eo(r / 0.35); q = clamp((SUB_DUR - r) / 0.35); a = min(p, q)
    pres = 0.94 if any(c <= r < c + 0.1 for c in (C_LIKE, C_SUB, C_BELL)) else 1
    sc = (0.8 + 0.2 * p) * pres
    rw = row.resize((int(row.width * sc), int(row.height * sc)), Image.LANCZOS)
    X = W - 46 - row.width; Y = H - 92 - row.height // 2          # na altura da legenda, canto direito
    x = int(X + (row.width - rw.width) / 2); y = int(Y + (row.height - rw.height) / 2)
    r2 = fade(rw, a); im.paste(r2, (x, y), r2)
    # cursor: entra por baixo, passa pelo joinha, Inscreva-se e sininho
    if r >= 0.35:
        keys = [(0.35, X + cx[0] + 60, H + 40), (C_LIKE, X + cx[0], Y + 40), (C_SUB, X + cx[1], Y + 40), (C_BELL, X + cx[2], Y + 40), (SUB_DUR, X + cx[2] + 30, Y + 60)]
        for (t0, x0, y0), (t1, x1, y1) in zip(keys, keys[1:]):
            if t0 <= r < t1:
                u = eo((r - t0) / max(0.01, min(0.55, t1 - t0))); px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; break
        c = fade(SMALL_CURSOR, a); im.paste(c, (int(px), int(py)), c)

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
HAND = hand_img(80)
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
    IGS = 0.68; card = card.resize((int(card.width * IGS), int(card.height * IGS)), Image.LANCZOS); bx, by = int(bx * IGS), int(by * IGS)   # v5: menor
    p = eo(r / 0.45); q = clamp((IG_DUR - r) / 0.35); a = min(p, q)
    x = (W - card.width) // 2; y = int(H - 40 - card.height + 40 * (1 - p))   # v5: mais embaixo
    glass_box(im, x, y, card.width, card.height, a, 22); c2 = fade(card, a); im.paste(c2, (x, y), c2)
    # mãozinha sobe e toca no botão "Seguir"
    tx, ty = x + bx, y + by          # centro do botão "Seguir"
    m = eo((r - 0.5) / 1.2); back = eo((r - IG_CLICK - 0.35) / 0.5) if r > IG_CLICK + 0.35 else 0
    if r >= 0.5:
        press = 8 if IG_CLICK - 0.1 <= r < IG_CLICK + 0.15 else 0
        hx = int(tx - HAND.width * 0.42 + 110 * (1 - m)); hy = int(ty + 4 + 200 * (1 - m) + 15 * back) + press
        if IG_CLICK <= r < IG_CLICK + 0.3:
            rr = 14 + 70 * (r - IG_CLICK) / 0.3; ring = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse((110 - rr, 110 - rr, 110 + rr, 110 + rr), outline=(255, 255, 255, int(220 * (1 - (r - IG_CLICK) / 0.3))), width=5)
            im.paste(ring, (tx - 110, ty - 110), ring)
        h2 = fade(HAND, a); im.paste(h2, (hx, hy), h2)

json.dump({"hook": HOOK_T0, "city": [c[0] for c in CT] + [x[0] for x in ROUTE], "sub_in": SUB, "sub": [o + c for o in SUB for c in (C_LIKE, C_SUB, C_BELL)],
           "ig_in": IG, "ig": [o + IG_CLICK for o in IG]}, open(f"{B}/fx_times.json", "w"))

def compose(fr, t):
    if not in_kind(t, ("hook", "body")): return fr
    if in_kind(t, ("hook",)): draw_hook(fr, t)
    for st, en, nm, rg, la, lo, side in CT:
        if st <= t < en: draw_city(fr, t, st, en, nm, rg, la, lo, side)
    for st, dur, A_, B2 in ROUTE:
        if st <= t < st + dur: draw_route(fr, t, st, dur, A_, B2)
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
