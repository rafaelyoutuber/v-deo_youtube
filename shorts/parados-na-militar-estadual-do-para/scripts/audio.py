# Áudio do Short: voz original + trilha lo-fi suave com ducking + pop nas caixas de vidro + whoosh na troca PARADOS -> LIBERADOS.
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
# trilha lo-fi (mesma do canal)
bpm = 88; beat = 60 / bpm; bar = beat * 4; music = np.zeros(N)
chords = [[220, 261.6, 329.6, 392], [174.6, 220, 261.6, 329.6], [130.8, 196, 246.9, 329.6], [196, 246.9, 293.7, 349.2]]
for ci in range(int(N / SR / bar) + 2):
    ch = chords[ci % 4]; i0 = int(ci * bar * SR); i1 = min(N, int((ci + 1) * bar * SR))
    if i0 >= N: break
    t_ = np.arange(i1 - i0) / SR; e = np.minimum(1, t_ / 0.25) * np.exp(-t_ * 0.35)
    for fq in ch: music[i0:i1] += 0.08 * e * (np.sin(2 * np.pi * fq * t_) + 0.2 * np.sin(4 * np.pi * fq * t_))
    music[i0:i1] += 0.10 * e * np.sin(np.pi * ch[0] * t_)
kt = np.arange(int(0.25 * SR)) / SR
kick = np.sin(2 * np.pi * (50 * kt + 40 * (1 - np.exp(-kt * 30)) / 30)) * np.exp(-kt * 16)
ht = np.arange(int(0.04 * SR)) / SR; hat = np.diff(np.r_[0, rng.standard_normal(len(ht))]) * np.exp(-ht * 110)
for b in range(int(N / SR / beat) + 1):
    i = int(b * beat * SR)
    if b % 4 in (0, 2): s = kick[:max(0, N - i)]; music[i:i + len(s)] += 0.35 * s
    for h in (0.0, 0.5):
        j = int((b + h) * beat * SR); s = hat[:max(0, N - j)]; music[j:j + len(s)] += (0.05 if h else 0.07) * s
music = lfilter([0.35], [1, -0.65], music); music /= np.abs(music).max()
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
