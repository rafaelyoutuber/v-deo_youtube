# Áudio do Short: voz original + trilha REAL de ukulele dedilhado (Freesound 240484, CC0, via LAION) bem baixa com ducking
# + pop nas caixas de vidro + whoosh nas trocas do texto grande.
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
# trilha leve e natural (pedido da Eduarda 12/12): gravação real, esticada para a duração do Short, baixinha sob a fala
import os
MUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "ukulele-freesound-240484.mp3")
mdur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", MUS], capture_output=True, text=True).stdout)
tempo = max(0.95, min(1.0, mdur / (N / SR + 0.3)))
mr = subprocess.run(["ffmpeg", "-v", "error", "-i", MUS, "-af", f"atempo={tempo:.4f},aresample=48000,highpass=f=90", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
M = np.frombuffer(mr, np.int16).astype(np.float32) / 32768
M = np.pad(M, (0, max(0, N - len(M))))[:N]
M /= np.sqrt(np.mean(M ** 2)) + 1e-9; M *= 10 ** (-20 / 20)          # música em -20 dBFS RMS antes do ganho
# envelope da voz (janelas de 50 ms, suavizado) -> ducking
v = np.abs(A).mean(1); hop = SR // 20; nfr = N // hop + 1
ev = np.array([v[i * hop:(i + 1) * hop].mean() if i * hop < N else 0 for i in range(nfr)])
evdb = 20 * np.log10(ev + 1e-6); talk = (evdb > np.percentile(evdb, 35)).astype(np.float32)
from scipy.ndimage import maximum_filter1d, uniform_filter1d
talk = uniform_filter1d(maximum_filter1d(talk, 9), 6)             # segura 0,45 s e suaviza
gdb = -16.0 * talk + -11.0 * (1 - talk)                             # sob a fala -16 dB, nas pausas -11 dB (relativo)
g = 10 ** (np.interp(np.arange(N) / hop, np.arange(nfr), gdb) / 20)
mus = M * g
fi = int(1.2 * SR); mus[:fi] *= np.linspace(0, 1, fi); fo = int(2.5 * SR); mus[-fo:] *= np.linspace(1, 0, fo)
mix = np.clip(A + fx + mus[:, None], -1, 1)
f = int(0.5 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
w = wave.open(f"{B}/audio.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print("audio ok", N / SR)
