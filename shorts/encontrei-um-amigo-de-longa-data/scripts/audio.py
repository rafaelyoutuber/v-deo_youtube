# Áudio do Short: voz original + violão dedilhado com ducking + pop nas caixas de vidro + whoosh na troca REENCONTRO -> BOA VIAGEM.
import json, subprocess, wave, sys
import numpy as np
from scipy.signal import lfilter
B = "/home/user/short/build"; SR = 48000
TL = json.load(open(f"{B}/timeline.json"))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{B}/base.mkv", "-vn", "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
A = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
# voz um pouco mais presente: compressão leve por envelope
N = len(A); rng = np.random.default_rng(7); fx = np.zeros_like(A)
def add(sig, t, g):
    i = int(t * SR)
    if 0 <= i < N: s = sig[:N - i]; fx[i:i + len(s)] += (s * g)[:, None]
def lp(x, a):
    y = np.zeros_like(x); v = 0.0
    for i in range(len(x)): v += a[i] * (x[i] - v); y[i] = v
    return y
tt = np.arange(int(0.09 * SR)) / SR
pop = np.sin(2 * np.pi * (520 * tt + 1800 * tt ** 2)) * np.exp(-tt * 45)
tw = np.arange(int(0.45 * SR)) / SR
wh = lp(rng.standard_normal(len(tw)), np.linspace(0.01, 0.22, len(tw))) * np.sin(np.pi * tw / tw[-1]) ** 2; wh /= np.abs(wh).max()
T = json.load(open(f"{B}/fx_times.json"))
for t in T["pops"]: add(pop, t, 0.13)
add(wh, max(0, T["switch"] - 0.25), 0.14)
add(wh, 0.0, 0.10)
# trilha NOVA (pedido da Eduarda 10/12: diferente da lo-fi): violão dedilhado sintetizado (Karplus-Strong),
# clima de estrada/amizade, G - D - Em - C a 78 bpm, com baixo nas cabeças e chocalho bem leve.
def pluck(freq, dur, bright=0.5, decay=0.996):
    n = int(dur * SR); p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p); buf = lfilter([bright], [1, -(1 - bright)], buf)
    out = np.zeros(n)
    for k in range(0, n, p):
        m = min(p, n - k); out[k:k + m] = buf[:m]
        buf = decay * 0.5 * (buf + np.roll(buf, -1))
    return out * np.minimum(1, np.arange(n) / (0.004 * SR))
bpm = 78; beat = 60 / bpm; bar = beat * 4; music = np.zeros(N)
CH = [[98.0, 146.8, 196.0, 246.9, 293.7, 392.0],    # G
      [73.4, 146.8, 220.0, 293.7, 370.0, 293.7],    # D
      [82.4, 123.5, 164.8, 196.0, 246.9, 329.6],    # Em
      [65.4, 130.8, 196.0, 261.6, 329.6, 392.0]]    # C
PAT = [0, 2, 3, 4, 5, 4, 3, 2]                       # dedilhado em colcheias
for ci in range(int(N / SR / bar) + 1):
    ch = CH[ci % 4]; t0 = ci * bar
    for k, s_ in enumerate(PAT):
        i = max(0, int((t0 + k * beat / 2 + rng.normal(0, 0.006)) * SR))
        if i >= N: break
        note = pluck(ch[s_], 2.2, 0.45 + 0.1 * rng.random()) * (0.55 if k % 2 else 0.7)
        e = note[:N - i]; music[i:i + len(e)] += e
    for b_ in (0, 2):                                # baixo
        i = int((t0 + b_ * beat) * SR)
        if i < N: e = pluck(ch[0] if b_ == 0 else ch[1] / 2 * (1 if ci % 4 != 1 else 2), 2.5, 0.3, 0.997)[:N - i]; music[i:i + len(e)] += 0.9 * e
st = np.arange(int(0.06 * SR)) / SR; shk = rng.standard_normal(len(st)) * np.exp(-st * 60)
shk = np.diff(np.r_[0, shk])
for b_ in range(int(N / SR / (beat / 2)) + 1):
    i = int(b_ * beat / 2 * SR); e = shk[:max(0, N - i)]; music[i:i + len(e)] += (0.05 if b_ % 2 else 0.03) * e
music = lfilter([0.6], [1, -0.4], music); music /= np.abs(music).max()
# ducking pela energia da voz (janela 50 ms): fala -> trilha baixinha, pausa -> sobe um pouco
m = np.abs(A).mean(1); k = int(0.05 * SR)
envv = np.convolve(m, np.ones(k) / k, mode="same")
duck = np.where(envv > 0.02, 0.06, 0.13)
duck = np.convolve(duck, np.ones(int(0.3 * SR)) / int(0.3 * SR), mode="same")
f = int(1.2 * SR); duck[-f:] *= np.linspace(1, 0, f)
mix = np.clip(A + fx + (music * duck)[:, None], -1, 1)
w = wave.open(f"{B}/audio.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print("audio ok", N / SR)
