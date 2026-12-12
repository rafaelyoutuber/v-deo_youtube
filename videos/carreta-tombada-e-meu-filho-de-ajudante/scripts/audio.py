# Áudio final: voz original + trilha lo-fi suave com ducking + efeitos sonoros (pop suave, whoosh).
import json, subprocess, wave
import numpy as np
B = "/home/user/work/build"; SR = 48000
TL = json.load(open(f"{B}/timeline.json"))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{B}/base.mkv", "-vn", "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
A = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
N = len(A); rng = np.random.default_rng(11)
fx = np.zeros_like(A)
def add(sig, t, g):
    i = int(t * SR)
    if i >= N or i < 0: return
    s = sig[:N - i]; fx[i:i + len(s)] += (s * g)[:, None]
def lp(x, a):
    y = np.zeros_like(x); v = 0.0
    a = np.broadcast_to(a, x.shape)
    for i in range(len(x)): v += a[i] * (x[i] - v); y[i] = v
    return y
# pop suave (bolha)
tt = np.arange(int(0.09 * SR)) / SR
pop = np.sin(2 * np.pi * (520 * tt + 1800 * tt ** 2)) * np.exp(-tt * 45)
# whoosh suave
tw = np.arange(int(0.45 * SR)) / SR
wh = lp(rng.standard_normal(len(tw)), np.linspace(0.01, 0.22, len(tw))) * np.sin(np.pi * tw / tw[-1]) ** 2
wh /= np.abs(wh).max()
FXT = json.load(open(f"{B}/fx_times.json"))
for t in FXT["pops"]: add(pop, t, 0.13)
starts = [c["t0"] for c in TL if c["kind"] == "body" and c.get("chapter")]
hook_cuts = [c["t0"] for c in TL if c["kind"] == "hook"][1:]
for t in starts + hook_cuts: add(wh, max(0, t - 0.22), 0.09)
ab = [c for c in TL if c["kind"] == "abertura"][0]
enc = [c for c in TL if c["kind"] == "encerramento"][0]
add(wh, ab["t0"] - 0.3, 0.12)

# ---------- efeitos descontraídos ligados à fala (sem exagero) ----------
def s2o(part, ts, kinds=("hook", "body")):
    return [c["t0"] + (ts - c["a"]) / c["sp"] for c in TL
            if c["kind"] in kinds and c["part"] == part and c["a"] - 0.02 <= ts <= c["b"] + 0.02]
def T(d): return np.arange(int(d * SR)) / SR
def norm(x): return x / (np.abs(x).max() + 1e-9)
# parafusadeira: motor (dente-de-serra ~95-140 Hz) com engrenagem e rampa de rotação
t = T(1.1); f = 95 + 45 * np.minimum(1, t / 0.15) - 10 * np.maximum(0, t - 0.8) / 0.3
ph = 2 * np.pi * np.cumsum(f) / SR
drill = np.sign(np.sin(ph)) * 0.4 + 0.6 * ((ph / (2 * np.pi)) % 1 - 0.5) * 2
drill += 0.35 * np.sin(ph * 7.3) + 0.25 * rng.standard_normal(len(t))
drill = lp(drill, 0.25) * np.minimum(1, t / 0.03) * np.minimum(1, (t[-1] - t) / 0.12)
drill = norm(drill)
# passarinho: 3 pios rápidos
bird = np.zeros(int(0.7 * SR))
for k, st in enumerate((0.0, 0.18, 0.36)):
    tt_ = T(0.12); fr = 3600 + 1400 * np.sin(np.pi * tt_ / tt_[-1]) - 900 * tt_ / tt_[-1]
    ch = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * tt_ / tt_[-1]) ** 2
    i = int(st * SR); bird[i:i + len(ch)] += ch
bird = norm(bird)
# boing (susto "Eita!")
t = T(0.6); fr = 180 + 120 * np.exp(-t * 6) * (1 + 0.5 * np.sin(2 * np.pi * 14 * t))
boing = norm(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 5))
# caixa registradora (ka-ching) para "caminhão dá dinheiro"
t = T(0.9)
bell = sum(np.sin(2 * np.pi * f_ * t) * np.exp(-t * d_) for f_, d_ in ((2093, 4), (2637, 5), (3136, 6), (4186, 7)))
click = np.zeros(len(t)); n_ = int(0.03 * SR); click[:n_] = rng.standard_normal(n_) * np.exp(-np.arange(n_) / SR * 150)
kaching = np.zeros(int(1.05 * SR)); kaching[:len(t)] += 0.8 * click; kaching[int(0.12 * SR):int(0.12 * SR) + len(t)] += norm(bell)
kaching = norm(kaching)
# brilho (polimento ficou bonito)
t = T(0.9); sparkle = np.zeros(len(t))
for k in range(9):
    st = int(k * 0.08 * SR); tt_ = T(0.25); f_ = 2500 + 350 * k
    s_ = np.sin(2 * np.pi * f_ * tt_) * np.exp(-tt_ * 14); sparkle[st:st + len(s_)] += s_[:len(sparkle) - st]
sparkle = norm(sparkle)
# borbulhar (pequi fervendo)
bub = np.zeros(int(1.4 * SR))
for k in range(14):
    st = int(rng.uniform(0, 1.25) * SR); tt_ = T(0.05); f_ = rng.uniform(350, 800)
    s_ = np.sin(2 * np.pi * (f_ * tt_ + 3000 * tt_ ** 2)) * np.exp(-tt_ * 60); bub[st:st + len(s_)] += s_
bub = norm(bub)
# buzina de navio (grave, com batimento)
t = T(1.8); env = np.minimum(1, t / 0.12) * np.minimum(1, (t[-1] - t) / 0.4)
horn = sum(np.sign(np.sin(2 * np.pi * f_ * t)) * 0.3 + np.sin(2 * np.pi * f_ * t) for f_ in (98, 99.5, 147))
horn = norm(lp(horn * env, 0.08))
# buzina de caminhão "bi-bi"
hb = np.zeros(int(0.62 * SR))
for st in (0.0, 0.3):
    t = T(0.2); x = sum(np.sign(np.sin(2 * np.pi * f_ * t)) for f_ in (330, 415)) * np.minimum(1, t / 0.01) * np.minimum(1, (t[-1] - t) / 0.02)
    i = int(st * SR); hb[i:i + len(x)] += lp(x, 0.3)
hb = norm(hb)
# "ta-da" (arpejo alegre) para a rampa no lugar
tada = np.zeros(int(1.3 * SR))
for k, (st, f_, d_) in enumerate(((0, 523, 0.12), (0.1, 659, 0.12), (0.2, 784, 0.9), (0.2, 1047, 0.9))):
    t = T(d_); x = (np.sin(2 * np.pi * f_ * t) + 0.3 * np.sin(4 * np.pi * f_ * t)) * np.exp(-t * (3 if d_ > 0.5 else 12)) * np.minimum(1, t / 0.005)
    i = int(st * SR); tada[i:i + len(x)] += x
tada = norm(tada)
# tique-taque do relógio (8h22)
tick = np.zeros(int(1.6 * SR))
for k in range(4):
    t = T(0.03); f_ = 2600 if k % 2 == 0 else 2000
    x = np.sin(2 * np.pi * f_ * t) * np.exp(-t * 220); i = int(k * 0.4 * SR); tick[i:i + len(x)] += x
tick = norm(tick)
# clique do mouse + "plim" do sininho (botão se inscreva)
t = T(0.04); mclick = norm(rng.standard_normal(len(t)) * np.exp(-t * 300) + np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 200))
t = T(1.2); ding = norm(sum(np.sin(2 * np.pi * f_ * t) * np.exp(-t * d_) for f_, d_ in ((1568, 3), (2349, 4), (3136, 6))))
# "fita acelerando" (entrada dos trechos rápidos)
t = T(0.7); fr = 200 + 1600 * (t / t[-1]) ** 1.5
ffs = norm(lp(np.sign(np.sin(2 * np.pi * np.cumsum(fr) / SR)) * 0.5 + 0.5 * rng.standard_normal(len(t)), 0.15) * np.sin(np.pi * t / t[-1]))
# som REAL (Freesound, licença CC0): buzina de navio 365307
def real(path, ss, dur, fo=0.08):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(b, np.int16).astype(np.float32) / 32768
    f_ = int(0.01 * SR); x[:f_] *= np.linspace(0, 1, f_); g_ = int(fo * SR); x[-g_:] *= np.linspace(1, 0, g_)
    return norm(x)
# sons REAIS (Freesound, licença CC0, via LAION): caixa registradora 311012, câmera 295275, bipe 260901, ar comprimido 552509,
# buzina a ar 297019 e, novos neste vídeo, buzina de trem 135377, sirene 611419, catraca 32133, porta 495558, chuva 485629
R_ = "/home/user/work/sfx/"
caixa = real(R_ + "caixa-freesound-311012.mp3", 0.0, 0.75, 0.1)
camera = real(R_ + "camera-freesound-295275.mp3", 0.0, 1.0, 0.1)
bipe = real(R_ + "bipe-freesound-260901.mp3", 0.0, 0.5, 0.1)
ar = real(R_ + "ar-freio-freesound-552509.mp3", 0.0, 1.5, 0.4)
buzina = real(R_ + "buzina-ar-freesound-297019.mp3", 0.2, 1.3, 0.35)
trem = real(R_ + "trem-freesound-135377.mp3", 0.0, 1.5, 0.4)
sirene = real(R_ + "sirene-freesound-611419.mp3", 0.3, 2.2, 0.8)
catraca = real(R_ + "catraca-freesound-32133.mp3", 0.0, 2.0, 0.15)
porta = real(R_ + "porta-freesound-495558.mp3", 0.75, 0.7, 0.2)
chuva = real(R_ + "chuva-freesound-485629.mp3", 0.7, 4.0, 1.2)
SFX = [(1, 97.6, sirene, 0.05),         # viatura da PRF passando
       (7, 60.6, ar, 0.10),             # "fedor de freio queimado"
       (10, 14.7, sparkle, 0.06),       # pôr do sol: "agradecer por mais um dia"
       (12, 30.4, tick, 0.07),          # pisca-alerta ligado
       (13, 13.9, porta, 0.22),         # desce pra carimbar a nota
       (20, 0.3, trem, 0.07),           # o trem carregando dormentes
       (26, 11.0, boing, 0.05),         # "Depois você liga, tô gravando o vídeo"
       (29, 38.7, sparkle, 0.06),       # "olha essas plantas"
       (30, 215.3, tada, 0.08),         # "Tamo dentro!"
       (34, 0.6, catraca, 0.16),        # cintas da carga
       (35, 29.0, chuva, 0.07),         # "deu uma chuva"
       (35, 82.7, caixa, 0.12),         # "mais uma entrega"
       (17, 17.4, buzina, 0.10)]        # "Saudações aos de coragem"
for p, ts, sig, g in SFX:
    for o in s2o(p, ts, kinds=("body",)): add(sig, o, g)
for o in FXT["ach"]: add(ding, o, 0.08); add(sparkle, o + 0.1, 0.06)
for o in FXT["clock"]: add(tick, o + 0.3, 0.07); add(tick, o + 1.9, 0.06); add(bipe, o + 2.9, 0.09)
for o in FXT["ruler"]: add(wh, o + 0.2, 0.08); add(bipe, o + 1.9, 0.07)
for o in FXT["wood"]:
    for k in range(3): add(pop, o + 0.3 + k * 0.7, 0.13)
for o in FXT["foto"]: add(camera, max(0, o - 0.25), 0.22); add(wh, max(0, o - 0.3), 0.06)
for o in FXT["route"]: add(wh, o, 0.10)
for i, o in enumerate(FXT["res"]): add(pop, o, 0.15)
res = [c for c in TL if c["kind"] == "resumo"][0]
add(wh, res["t0"] - 0.25, 0.12)
for o in FXT["ff"]: add(ffs, max(0, o - 0.25), 0.07)
for o in FXT["sub_in"]: add(pop, o, 0.14)
for o in FXT["sub"]: add(mclick, o, 0.22); add(ding, o + 0.18, 0.09)
c0, c1, c2 = FXT["cc"]
add(pop, c0, 0.16); add(mclick, c1, 0.2); add(pop, c1 + 0.05, 0.12); add(pop, c2, 0.14)

# trilha lo-fi 80 BPM (acordes suaves + kick leve + chimbal)
bpm = 88; beat = 60 / bpm; bar = beat * 4
music = np.zeros(N)
chords = [[220, 261.6, 329.6, 392], [174.6, 220, 261.6, 329.6], [130.8, 196, 246.9, 329.6], [196, 246.9, 293.7, 349.2]]
for ci in range(int(N / SR / bar) + 2):
    ch = chords[ci % 4]; i0 = int(ci * bar * SR); i1 = min(N, int((ci + 1) * bar * SR))
    if i0 >= N: break
    t_ = np.arange(i1 - i0) / SR
    e = np.minimum(1, t_ / 0.25) * np.exp(-t_ * 0.35)
    for fq in ch:
        music[i0:i1] += 0.08 * e * (np.sin(2 * np.pi * fq * t_) + 0.2 * np.sin(2 * np.pi * fq * 2 * t_))
    bassf = ch[0] / 2
    music[i0:i1] += 0.10 * e * np.sin(2 * np.pi * bassf * t_)
kt = np.arange(int(0.25 * SR)) / SR
kick = np.sin(2 * np.pi * (50 * kt + 40 * (1 - np.exp(-kt * 30)) / 30)) * np.exp(-kt * 16)
ht = np.arange(int(0.04 * SR)) / SR
hat = np.diff(np.r_[0, rng.standard_normal(len(ht))]) * np.exp(-ht * 110)
for b in range(int(N / SR / beat) + 1):
    i = int(b * beat * SR)
    if b % 4 in (0, 2):
        s = kick[:max(0, N - i)]; music[i:i + len(s)] += 0.35 * s
    for h in (0.0, 0.5):
        j = int((b + h) * beat * SR); s = hat[:max(0, N - j)]; music[j:j + len(s)] += (0.05 if h else 0.07) * s
from scipy.signal import lfilter
music = lfilter([0.35], [1, -0.65], music)
music /= np.abs(music).max()
# ducking: baixa na fala, sobe no silêncio
k = int(0.3 * SR)
duck = np.full(N, 0.22)  # trechos só de imagem: trilha mais presente
for c in TL:
    if c["kind"] in ("hook", "body") and c.get("g", 1) >= 0.99:
        duck[int(c["t0"] * SR):int(c["t1"] * SR)] = 0.07   # trechos com fala: trilha baixinha
    if c["kind"] == "resumo":
        duck[int(c["t0"] * SR):int(c["t1"] * SR)] = 0.32
    if c["kind"] == "foto":
        duck[int(c["t0"] * SR):int(c["t1"] * SR)] = 0.30
    if c.get("ff"):
        duck[int(c["t0"] * SR):int(c["t1"] * SR)] = 0.30   # trechos acelerados: trilha em evidência
# sem trilha nas vinhetas (elas têm áudio próprio), com fades de 0,4 s
gate = np.ones(N)
for c in (ab, enc):
    a0, a1 = int(c["t0"] * SR), int(c["t1"] * SR); gate[a0:a1] = 0
    f = int(0.4 * SR)
    gate[max(0, a0 - f):a0] = np.minimum(gate[max(0, a0 - f):a0], np.linspace(1, 0, a0 - max(0, a0 - f)))
    gate[a1:a1 + f] = np.minimum(gate[a1:a1 + f], np.linspace(0, 1, len(gate[a1:a1 + f])))
duck = np.convolve(duck, np.ones(k) / k, mode="same") * gate
mix = A + fx + (music * duck)[:, None]
mix = np.clip(mix, -1, 1)
w = wave.open(f"{B}/audio.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print("audio ok", N / SR)
