# Áudio simples e natural: voz original + música de vlog CC0 (ukulele, violão e percussão; mrfakename/cc0-music-captioned, 1451.wav) bem baixa com ducking.
# Sem efeitos sonoros ligados à fala (pedido do Rafa 17/12). Só um "pop" discreto nos 3 elementos que aparecem
# (globo, Inscreva-se, Instagram) e o clique dos botões. Vinhetas ficam com o áudio delas.
import json, subprocess, wave
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
R = "/home/user/work17"; B = f"{R}/build"; SR = 48000
TL = json.load(open(f"{B}/timeline.json"))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{B}/base.mkv", "-vn", "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
A = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
N = len(A); fx = np.zeros_like(A)
def add(sig, t, g):
    i = int(t * SR)
    if 0 <= i < N: s = sig[:N - i]; fx[i:i + len(s)] += (s * g)[:, None]
tt = np.arange(int(0.09 * SR)) / SR
pop = np.sin(2 * np.pi * (520 * tt + 1800 * tt ** 2)) * np.exp(-tt * 45)
tc = np.arange(int(0.03 * SR)) / SR
click = np.random.default_rng(3).standard_normal(len(tc)) * np.exp(-tc * 260)
T = json.load(open(f"{B}/fx_times.json"))
for t in T["city"] + T["sub_in"] + T["ig_in"]: add(pop, t, 0.12)
for t in T["sub"] + T["ig"]: add(click, t, 0.25)
# trilha: só nas prévias e no corpo (as vinhetas já têm a música delas)
seg = [(c["t0"], c["t1"]) for c in TL if c["kind"] in ("hook", "body")]
on = np.zeros(N, np.float32)
for a, b in seg: on[int(a * SR):int(b * SR)] = 1
on = uniform_filter1d(on, int(0.6 * SR))
mr = subprocess.run(["ffmpeg", "-v", "error", "-stream_loop", "1", "-i", f"{R}/musica-vlog-cc0-1451.wav", "-af", "highpass=f=90", "-ac", "2", "-ar", str(SR),
                     "-f", "s16le", "-"], capture_output=True).stdout
M = np.frombuffer(mr, np.int16).reshape(-1, 2).astype(np.float32) / 32768
M = np.pad(M, ((0, max(0, N - len(M))), (0, 0)))[:N]
M /= np.sqrt(np.mean(M ** 2)) + 1e-9; M *= 10 ** (-20 / 20)
v = np.abs(A).mean(1); hop = SR // 20; nfr = N // hop + 1
ev = np.array([v[i * hop:(i + 1) * hop].mean() if i * hop < N else 0 for i in range(nfr)])
evdb = 20 * np.log10(ev + 1e-6); talk = (evdb > np.percentile(evdb, 35)).astype(np.float32)
talk = uniform_filter1d(maximum_filter1d(talk, 9), 6)
gdb = -31.0 * talk + -25.0 * (1 - talk)   # v2 (Eduarda 17/12): música de vlog bem mais baixa
g = 10 ** (np.interp(np.arange(N) / hop, np.arange(nfr), gdb) / 20)
mus = M * (g * on)[:, None]
mix = np.clip(A + fx, -1, 1)   # v5 (Eduarda 17/12): sem música
f = int(0.5 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
w = wave.open(f"{B}/audio.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print("audio ok", N / SR)
