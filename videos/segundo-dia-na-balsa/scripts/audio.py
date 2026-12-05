# Áudio final: voz original + trilha lo-fi suave com ducking + efeitos sonoros (pop suave, whoosh).
import json, subprocess, wave
import numpy as np
B = "/home/user/balsa/build"; SR = 48000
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
for t in json.load(open(f"{B}/pops.json")): add(pop, t, 0.13)
starts = [c["t0"] for c in TL if c["kind"] == "body" and c.get("chapter")]
hook_cuts = [c["t0"] for c in TL if c["kind"] == "hook"][1:]
for t in starts + hook_cuts: add(wh, max(0, t - 0.22), 0.09)
ab = [c for c in TL if c["kind"] == "abertura"][0]
enc = [c for c in TL if c["kind"] == "encerramento"][0]
add(wh, ab["t0"] - 0.3, 0.12)

# trilha lo-fi 80 BPM (acordes suaves + kick leve + chimbal)
bpm = 80; beat = 60 / bpm; bar = beat * 4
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
venv = np.abs(A).mean(1); k = int(0.3 * SR)
sm = np.convolve(venv, np.ones(k) / k, mode="same")
duck = np.where(sm > 0.015, 0.07, 0.20)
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
