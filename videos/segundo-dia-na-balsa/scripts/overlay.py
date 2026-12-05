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
    ImageDraw.Draw(bg).rounded_rectangle((20, 20, 20 + w_, 20 + h_), 22, fill=(12, 14, 18, 120))
    im.alpha_composite(bg.filter(ImageFilter.GaussianBlur(1.5)))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    x = 20 + pad_x
    for t, wd in zip(toks, widths):
        d.text((x, 20 + pad_y + 2), t, font=f, fill=(0, 0, 0, 160)); x += wd + sp
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(im); x = 20 + pad_x
    for j, (t, wd) in enumerate(zip(toks, widths)):
        d.text((x, 20 + pad_y), t, font=f, fill=(SOFT_AMB if j == active else (246, 244, 238)) + (255,)); x += wd + sp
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
    f = font(FS, 34); fs = font(FM, 22)
    ew = 40 if emoji else 0
    tw = f.getlength(text); sw = fs.getlength(sub) if sub else 0
    w = int(max(tw, sw) + ew + (16 if emoji else 0) + 44)
    h = 70 if not sub else 96
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 22
    if emoji:
        e = emoji_img(emoji, ew); im.alpha_composite(e, (x, (h - e.height) // 2)); x += ew + 16
    if sub:
        d.text((x, 16), sub.upper(), font=fs, fill=(255, 220, 160, 230))
        d.text((x, 40), text, font=f, fill=(255, 255, 255, 250))
    else:
        d.text((x, (h - 40) // 2 - 2), text, font=f, fill=(255, 255, 255, 250))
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
    (3, 65.2, 3.4, "📍", "Grão-Pará (SC)", "Santa Catarina"),
    (3, 72.3, 3.0, "📍", "Vindo da Bahia", "Bahia"),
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
        WG.append([o, o + dur, widget_content(txt, e, sub)])
WG.sort(key=lambda x: x[0])
for i in range(len(WG) - 1):
    if WG[i][1] > WG[i + 1][0] - 0.1: WG[i][1] = WG[i + 1][0] - 0.1

# capítulos
CH = []; n = 0
for c in TL:
    if c["kind"] == "body" and c.get("chapter"):
        n += 1; CH.append((c["t0"], n, c["chapter"]))
def chapter_content(n, name):
    f = font(FB, 30); fs = font(FM, 20)
    lab = f"CAPÍTULO {n}"
    w = int(max(f.getlength(name), fs.getlength(lab)) + 52)
    im = Image.new("RGBA", (w, 92), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((22, 18, 26, 74), fill=(242, 169, 0, 230))
    d.text((40, 16), lab, font=fs, fill=(255, 220, 160, 230))
    d.text((40, 40), name, font=f, fill=(255, 255, 255, 250))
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
            x = int(64 - 40 * (1 - p)); y = 300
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
