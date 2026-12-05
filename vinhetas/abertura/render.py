import sys, math, glob, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
sys.path.insert(0, '/home/user/vin/src')
from mono import mono
W, H, FPS = 1920, 1080, 30
DUR = 8.5
NF = int(DUR * FPS)
NH = 6
T_SPLIT = 0.5 + 0.5 * NH
T_LOGO = T_SPLIT + 0.5
HOLD = 3.85
T_OUT = T_LOGO + HOLD
AMB = (242, 169, 0); GRA = (21, 24, 29); CRE = (244, 241, 234); BLK = (10, 11, 14)
FONT = '/mnt/skills/examples/canvas-design/canvas-fonts/BigShoulders-Bold.ttf'
_fc = {}
def F(s):
    if s not in _fc: _fc[s] = ImageFont.truetype(FONT, s)
    return _fc[s]
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
eo = lambda x: 1 - (1 - x) ** 3
ei = lambda x: x ** 3
def eob(x, s=1.9): x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
CL = '/home/user/vin/clips/'
def clipframes(t0):
    return sorted(glob.glob(CL + str(t0) + '/*.jpg'))
CLIPS = {k: clipframes(k) for k in (508, 300, 418, 958, 540, 268, 20, 289)}
_ic = {}
def clip(k, i):
    p = CLIPS[k][min(i, len(CLIPS[k]) - 1)]
    if p not in _ic:
        im = Image.open(p).convert('RGB')
        ch = 880; cw = W * ch / H
        _ic[p] = im.resize((W, H), Image.LANCZOS, box=((W - cw) / 2, 0, (W + cw) / 2, ch))  # tira legenda/logo queimadas do vlog
    return _ic[p]

def duotone(im, dark, light, gamma=1.0, contrast=1.5):
    g = np.asarray(im.convert('L')).astype(np.float32) / 255
    g = np.clip((g - 0.5) * contrast + 0.5, 0, 1) ** gamma
    d = np.array(dark, np.float32); l = np.array(light, np.float32)
    out = d + (l - d) * g[..., None]
    return Image.fromarray(out.astype(np.uint8))
def bw(im, contrast=1.7):
    g = np.asarray(im.convert('L')).astype(np.float32)
    g = np.clip((g - 128) * contrast + 128, 0, 255).astype(np.uint8)
    return Image.fromarray(g).convert('RGB')
def zoom(im, s, cx=W/2, cy=H/2):
    if abs(s - 1) < 1e-4: return im.copy()
    w, h = W / s, H / s
    cx = min(max(cx, w/2), W - w/2); cy = min(max(cy, h/2), H - h/2)
    return im.resize((W, H), Image.BICUBIC, box=(cx - w/2, cy - h/2, cx + w/2, cy + h/2))

# hazard stripe tile
def hazard(h, period=64):
    L = W + period * 4
    im = Image.new('RGB', (L, h), GRA); d = ImageDraw.Draw(im)
    for x in range(-h, L + h, period):
        d.polygon([(x, h), (x + h, 0), (x + h + period / 2, 0), (x + period / 2, h)], fill=AMB)
    return im
HZ = hazard(44)
def hz_band(off):
    off = int(off) % 128
    return HZ.crop((off, 0, off + W, 44))

def spaced(d, xy, txt, f, fill, sp, anchor_center=True, stroke=0, sfill=None):
    widths = [f.getlength(c) for c in txt]
    tot = sum(widths) + sp * (len(txt) - 1)
    x, y = xy
    if anchor_center: x -= tot / 2
    for c, w in zip(txt, widths):
        d.text((x, y), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
        x += w + sp
    return tot
def text_w(txt, f, sp): return sum(f.getlength(c) for c in txt) + sp * (len(txt) - 1)

# word layer (big slam word)
def word_layer(txt, size, mode):
    f = F(size)
    bb = f.getbbox(txt)
    tw, th = bb[2] - bb[0] + 40, bb[3] + 40
    m = Image.new('L', (tw, th), 0); d = ImageDraw.Draw(m)
    if mode == 'outline':
        d.text((20 - bb[0], 10), txt, font=f, fill=255, stroke_width=7, stroke_fill=255)
        m2 = Image.new('L', (tw, th), 0); ImageDraw.Draw(m2).text((20 - bb[0], 10), txt, font=f, fill=255)
        m = ImageChops.subtract(m, m2)
    else:
        d.text((20 - bb[0], 10), txt, font=f, fill=255)
    return m

def paste_mask(base, mask, color, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        mask = mask.resize((max(1, int(mask.width * scale)), max(1, int(mask.height * scale))), Image.BICUBIC)
    if alpha < 1: mask = mask.point(lambda v: int(v * alpha))
    base.paste(Image.new('RGB', mask.size, color), (int(cx - mask.width / 2), int(cy - mask.height / 2)), mask)

def paste_rgba(base, im, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 1:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    base.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)

HITS = [  # clip, word, treatment, align
    (508, 'ESTRADA', 'duo', 'left'),
    (300, 'CARGA', 'bw', 'right'),
    (20, 'DIESEL', 'duo', 'center'),
    (289, 'CAMINHÃO', 'bw', 'right'),
    (418, 'ROTINA', 'duo', 'center'),
    (958, 'VIDA REAL', 'bw', 'left'),
]
WL = {}
for _, w, tr, _a in HITS:
    WL[w] = (word_layer(w, 300, 'fill'), word_layer(w, 300, 'outline'))

LOGO_W = 560
LOGO = mono(AMB, LOGO_W)
LOGO_G = mono((255, 255, 255), LOGO_W)
LCX, LCY = W / 2, 395
NAME_F = F(132)
TAG_F = F(44)

# marquee
MQ_F = F(380)
mq_txt = 'VIDA NA ESTRADA  •  VIDA NA ESTRADA  •  VIDA NA ESTRADA  •  '
mqw = int(MQ_F.getlength(mq_txt))
MQ = Image.new('L', (mqw, 460), 0)
ImageDraw.Draw(MQ).text((0, 0), mq_txt, font=MQ_F, fill=0, stroke_width=3, stroke_fill=255)
m2 = Image.new('L', MQ.size, 0); ImageDraw.Draw(m2).text((0, 0), mq_txt, font=MQ_F, fill=255)
MQ = ImageChops.subtract(MQ, m2)
_half = int(MQ_F.getlength('VIDA NA ESTRADA  •  '))

def bg_gradient():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W/2) / W) ** 2 + ((y - H*0.42) / H) ** 2)
    k = np.clip(1 - r * 1.25, 0, 1)[..., None]
    c0 = np.array((12, 14, 17), np.float32); c1 = np.array((34, 39, 47), np.float32)
    return Image.fromarray((c0 + (c1 - c0) * k).astype(np.uint8))
BG = bg_gradient()

def chroma(im, px):
    if px < 1: return im
    r, g, b = im.split()
    r = ImageChops.offset(r, int(px), 0); b = ImageChops.offset(b, -int(px), 0)
    return Image.merge('RGB', (r, g, b))

def shake_img(im, amp, t):
    if amp < 0.5: return im
    dx = amp * math.sin(t * 97.0) ; dy = amp * math.cos(t * 71.0)
    s = 1 + 2.2 * amp / W * 2
    return zoom(im, s, W/2 - dx, H/2 - dy)

def chevron_poly(x, h=H, depth=220):
    return [(x - depth, 0), (x, h / 2), (x - depth, h)]

def scene_intro(t):
    im = Image.new('RGB', (W, H), BLK); d = ImageDraw.Draw(im)
    p = eo(seg(t, 0.02, 0.30))
    x1 = p * W
    open_ = ei(seg(t, 0.30, 0.5))
    hh = 4 + open_ * (H / 2)
    glow = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(glow)
    gd.rectangle((0, H/2 - hh - 20, x1, H/2 + hh + 20), fill=110)
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    im.paste(Image.new('RGB', (W, H), AMB), (0, 0), glow)
    d.rectangle((0, H/2 - hh, x1, H/2 + hh), fill=AMB)
    # leading spark
    if p < 1:
        d.ellipse((x1 - 14, H/2 - 14, x1 + 14, H/2 + 14), fill=(255, 245, 210))
    # tiny label
    if 0.06 < t < 0.33:
        a = int(255 * min(1, seg(t, 0.06, 0.12)))
        spaced(d, (W/2, H/2 - 80), 'RAFAEL ALENCAR APRESENTA', F(34), (a * 154 // 255, a * 163 // 255, a * 174 // 255), 10)
    return im

def scene_hits(t):
    k = min(NH - 1, int((t - 0.5) / 0.5)); lt = t - 0.5 - k * 0.5; fi = int(lt * FPS)
    ck, word, tr, al = HITS[k]
    src = clip(ck, fi + 2)
    if ck == 958: src = zoom(src, 1.34 - 0.12 * eo(lt / 0.5), W * 0.58, H * 0.5)
    else: src = zoom(src, 1.14 - 0.12 * eo(lt / 0.5))
    if tr == 'duo': im = duotone(src, (16, 18, 22), AMB, 1.0, 1.6)
    else: im = bw(src, 1.8)
    # darken edges for text legibility
    im = Image.blend(im, Image.new('RGB', (W, H), (0, 0, 0)), 0.18 if tr == 'duo' else 0.28)
    d = ImageDraw.Draw(im)
    fill_m, out_m = WL[word]
    sl = eo(seg(lt, 0, 0.12)); s = 1.55 - 0.55 * sl + 0.06 * lt
    cy = H / 2 + 10
    if al == 'left': cx = 120 + fill_m.width / 2
    elif al == 'right': cx = W - 120 - fill_m.width / 2
    else: cx = W / 2
    a = clamp(lt / 0.05)
    if tr == 'duo':
        # grafite slab behind
        sw = fill_m.width * s + 80
        x0 = cx - sw / 2; sk = 60
        if lt > 0.02:
            d.polygon([(x0 + sk, cy - 175 * s), (x0 + sw + sk, cy - 175 * s), (x0 + sw - sk, cy + 165 * s), (x0 - sk, cy + 165 * s)], fill=GRA)
        paste_mask(im, fill_m, AMB, cx, cy, s, a)
    else:
        # echo outlines + amber fill
        for j, (ds, aa) in enumerate(((1.22, 0.25), (1.11, 0.45))):
            paste_mask(im, out_m, AMB, cx, cy, s * ds, a * aa)
        paste_mask(im, fill_m, AMB, cx, cy, s, a)
    # counter chip
    num = f'0{k + 1}'
    d.rectangle((W - 230, 92, W - 70, 150), fill=GRA)
    spaced(d, (W - 150, 96), f'{num} / 0{NH}', F(44), AMB, 4)
    # odometer
    km = int(1287 + (t - 0.5) * 2350)
    d.rectangle((70, 92, 360, 150), fill=GRA)
    spaced(d, (215, 96), f'KM {km:06d}', F(44), CRE, 4)
    # hazard bands
    bi = eo(seg(t, 0.5, 0.68))
    im.paste(hz_band(t * 900), (0, int(-44 + 44 * bi)))
    im.paste(hz_band(-t * 900), (0, int(H - 44 * bi)))
    # slice glitch on entry
    if lt < 0.1:
        dx = int((1 - lt / 0.1) * 90)
        top = im.crop((0, 0, W, H // 2)); bot = im.crop((0, H // 2, W, H))
        im2 = Image.new('RGB', (W, H), AMB)
        im2.paste(top, (dx, 0)); im2.paste(bot, (-dx, H // 2)); im = im2
    if fi < 2:
        im = Image.blend(im, Image.new('RGB', (W, H), (255, 240, 200)), 0.55 if fi == 0 else 0.2)
    return im

def scene_split(t):
    lt = t - T_SPLIT
    im = Image.new('RGB', (W, H), BLK)
    sw = W // 3
    for i, ck in enumerate((540, 958, 268)):
        e = eo(seg(lt, 0.0 + i * 0.04, 0.2 + i * 0.04))
        dirn = -1 if i % 2 == 0 else 1
        src = clip(ck, int(lt * FPS) + 3)
        src = zoom(src, 1.25)
        strip = src.crop((i * sw, 0, (i + 1) * sw, H))
        strip = duotone(strip, (16, 18, 22), AMB if i != 1 else CRE, 1.0, 1.5)
        im.paste(strip, (i * sw, int(dirn * (1 - e) * H)))
    d = ImageDraw.Draw(im)
    for i in (1, 2): d.rectangle((i * sw - 5, 0, i * sw + 5, H), fill=AMB)
    # chevron wipe
    wp = ei(seg(t, T_SPLIT + 0.22, T_LOGO))
    if wp > 0:
        x = -300 + wp * (W + 900)
        band = 260
        d.polygon([(-400, 0)] + chevron_poly(x)[::1] + [(-400, H)], fill=AMB)
        for j in range(3):
            xx = x - band - j * 90
            d.polygon([(xx - 220, 0), (xx - 220 + 50, 0), (xx + 50, H/2), (xx - 220 + 50, H), (xx - 220, H), (xx, H/2)], fill=GRA)
        d.polygon([(-400, 0)] + chevron_poly(x - band - 270) + [(-400, H)], fill=GRA)
    return im

def scene_logo(t):
    lt = t - T_LOGO
    im = BG.copy()
    # marquee
    mo = int((lt * 260) % _half)
    mq = MQ.crop((mo, 0, mo + W, MQ.height))
    a = 0.55 * clamp(lt / 0.3)
    im.paste(Image.new('RGB', (W, MQ.height), (52, 58, 68)), (0, 300), mq.point(lambda v: int(v * a)))
    d = ImageDraw.Draw(im)
    # shockwave
    if 0.18 < lt < 0.75:
        q = eo(seg(lt, 0.18, 0.75)); r = 60 + q * 1250; wdt = max(2, int(40 * (1 - q)))
        ring = Image.new('L', (W, H), 0)
        ImageDraw.Draw(ring).ellipse((LCX - r, LCY - r * 0.92, LCX + r, LCY + r * 0.92), outline=int(255 * (1 - q)), width=wdt)
        im.paste(Image.new('RGB', (W, H), AMB), (0, 0), ring)
        r2 = r * 0.7
        ring = Image.new('L', (W, H), 0)
        ImageDraw.Draw(ring).ellipse((LCX - r2, LCY - r2 * 0.92, LCX + r2, LCY + r2 * 0.92), outline=int(150 * (1 - q)), width=max(2, wdt // 2))
        im.paste(Image.new('RGB', (W, H), CRE), (0, 0), ring)
    # logo slam
    p = seg(lt, 0, 0.18)
    if lt < 0.18:
        s = 3.4 - 2.4 * ei(p)
        for j, (ds, aa) in enumerate(((1.35, 0.15), (1.17, 0.3))):
            paste_rgba(im, LOGO, LCX, LCY, s * ds, aa * p)
        paste_rgba(im, LOGO, LCX, LCY, s, clamp(p * 1.6))
    else:
        q = seg(lt, 0.18, 0.4)
        s = 1 - 0.07 * math.sin(math.pi * q) * (1 - q)
        s *= 1 + 0.035 * seg(lt, 0.4, HOLD + 0.05)
        paste_rgba(im, LOGO, LCX, LCY, s)
        # light sweep 1.1-1.6
        sp = seg(lt, 1.1, 1.55)
        if not 0 < sp < 1: sp = seg(lt, 2.75, 3.2)
        if 0 < sp < 1:
            L = LOGO.resize((int(LOGO.width * s), int(LOGO.height * s)))
            band = Image.new('L', L.size, 0); bd = ImageDraw.Draw(band)
            bx = -200 + sp * (L.width + 400)
            bd.polygon([(bx, 0), (bx + 90, 0), (bx - 60, L.height), (bx - 150, L.height)], fill=200)
            band = band.filter(ImageFilter.GaussianBlur(10))
            band = ImageChops.multiply(band, L.getchannel('A'))
            im.paste(Image.new('RGB', L.size, (255, 250, 230)), (int(LCX - L.width / 2), int(LCY - L.height / 2)), band)
    # name
    sp = 16
    wr = text_w('RAFAEL', NAME_F, sp); wa = text_w('ALENCAR', NAME_F, sp); gap = 46
    tot = wr + gap + wa; x0 = W / 2 - tot / 2; ny = 640
    e1 = eob(seg(lt, 0.32, 0.62)); e2 = eob(seg(lt, 0.40, 0.70))
    if lt > 0.32:
        spaced(d, (x0 - (1 - e1) * 1100, ny), 'RAFAEL', NAME_F, CRE, sp, anchor_center=False)
    if lt > 0.40:
        spaced(d, (x0 + wr + gap + (1 - e2) * 1100, ny), 'ALENCAR', NAME_F, CRE, sp, anchor_center=False)
    # underline
    u = eo(seg(lt, 0.66, 0.92))
    if u > 0:
        hw = 330 * u
        d.rectangle((W / 2 - hw, 812, W / 2 + hw, 819), fill=AMB)
    # tagline pill
    pp = seg(lt, 0.95, 1.2)
    if pp > 0:
        ps = eob(pp, 2.6)
        tw = text_w('VIDA NA ESTRADA', TAG_F, 14)
        pill = Image.new('RGBA', (int(tw + 90), 84), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle((0, 0, pill.width - 1, 83), radius=42, fill=AMB + (255,))
        spaced(pd, (pill.width / 2, 12), 'VIDA NA ESTRADA', TAG_F, GRA, 14)
        paste_rgba(im, pill, W / 2, 890, max(0.01, ps))
    # hazard bands slide back in
    bi = eo(seg(lt, 1.25, 1.5))
    if bi > 0:
        im.paste(hz_band(t * 300), (0, int(-44 + 44 * bi)))
        im.paste(hz_band(-t * 300), (0, int(H - 44 * bi)))
    return im

def frame(n):
    t = n / FPS
    if t < 0.5: im = scene_intro(t)
    elif t < T_SPLIT: im = scene_hits(t)
    elif t < T_LOGO: im = scene_split(t)
    else: im = scene_logo(t)
    # global fx
    amp = 0; ch = 0
    for hit in [0.5 + 0.5 * i for i in range(NH)]:
        if hit <= t < hit + 0.2: dt = t - hit; amp = max(amp, 14 * (1 - dt / 0.2)); ch = max(ch, 10 * (1 - dt / 0.15))
    if T_LOGO + 0.18 <= t < T_LOGO + 0.55:
        dt = t - T_LOGO - 0.18; amp = max(amp, 30 * (1 - dt / 0.37)); ch = max(ch, 14 * (1 - dt / 0.25))
    im = chroma(im, ch); im = shake_img(im, amp, t)
    if T_LOGO + 0.15 <= t < T_LOGO + 0.25:
        im = Image.blend(im, Image.new('RGB', (W, H), (255, 244, 214)), 0.7 if t < T_LOGO + 0.2 else 0.3)
    # outro: zoom into road + fade
    if t >= T_OUT:
        q = ei(seg(t, T_OUT, T_OUT + 0.6))
        im = zoom(im, 1 + q * 9, LCX + 75, LCY + 60)
        im = Image.blend(im, Image.new('RGB', (W, H), BLK), seg(t, T_OUT + 0.3, T_OUT + 0.6))
    return im

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        for tt in map(float, sys.argv[2:]):
            frame(int(round(tt * FPS))).save(f'/home/user/vin/out/still_{tt:.2f}.jpg', quality=85)
    else:
        out = sys.argv[2]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for n in range(NF):
            p.stdin.write(frame(n).tobytes())
        p.stdin.close(); p.wait(); print('ok', out)
