# Áudio do Short: voz original (sem música) + pop nas caixas de vidro + whoosh nas trocas do texto grande.
import json, subprocess, wave, sys
import numpy as np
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
for sw in T["switches"]: add(wh, max(0, sw - 0.25), 0.14)
add(wh, 0.0, 0.10)
# SEM música (pedido da Eduarda 11/12): só a voz original + efeitos leves.
mix = np.clip(A + fx, -1, 1)
f = int(0.5 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
w = wave.open(f"{B}/audio.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print("audio ok", N / SR)
