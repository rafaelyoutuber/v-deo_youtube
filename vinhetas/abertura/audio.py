import numpy as np, wave
SR = 48000; DUR = 8.5; NH = 6; TS = 0.5 + 0.5 * NH; TL = TS + 0.5; TO = TL + 3.85; N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)
def add(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    s = sig[:N - i] * g
    L[i:i+len(s)] += s * (1 - max(0, pan)); R[i:i+len(s)] += s * (1 + min(0, pan))
def T(d): return np.arange(int(d * SR)) / SR
def lp(x, a):
    y = np.zeros_like(x); v = 0
    a = np.broadcast_to(a, x.shape)
    for i in range(len(x)): v += a[i] * (x[i] - v); y[i] = v
    return y
def norm(x): return x / (np.abs(x).max() + 1e-9)
# kick
t = T(0.35); kick = np.sin(2*np.pi*(48*t + 110*(1-np.exp(-t*28))/28)) * np.exp(-t*9); kick += 0.3*np.sin(2*np.pi*3000*t)*np.exp(-t*300)
# snare/clap
t = T(0.25); sn = rng.standard_normal(len(t)); sn = sn - lp(sn, 0.15); snare = norm(sn*np.exp(-t*18) + 0.5*np.sin(2*np.pi*190*t)*np.exp(-t*25))
# hat
t = T(0.05); hat = rng.standard_normal(len(t)); hat = np.diff(np.r_[0, hat]) * np.exp(-t*110); hat = norm(hat)
# impact (sub boom + crunch)
t = T(1.6); boom = np.sin(2*np.pi*(62*t - 14*t**2)) * np.exp(-t*2.2)
cr = rng.standard_normal(len(t)); cr = lp(cr, 0.25) * np.exp(-t*5)
impact = norm(boom + 0.6*cr)
t = T(0.6); hit = norm(np.sin(2*np.pi*(70*t + 80*(1-np.exp(-t*20))/20))*np.exp(-t*6) + 0.5*lp(rng.standard_normal(len(t)),0.3)*np.exp(-t*14))
# whoosh
def whoosh(d, a0=0.02, a1=0.4, rev=False):
    t = T(d); nz = rng.standard_normal(len(t)); c = np.linspace(a0, a1, len(t))
    if rev: c = c[::-1]
    o = lp(nz, c) * np.sin(np.pi * t / t[-1]) ** 2
    return norm(o)
# riser
t = T(0.5); riser = lp(rng.standard_normal(len(t)), np.linspace(0.01, 0.6, len(t))) * (t/t[-1])**2
riser += 0.3*np.sin(2*np.pi*(200*t + 900*t**2)) * (t/t[-1])**2
riser = norm(riser)
# truck horn (two tones, saw, slight detune)
def saw(f, t): return 2*((f*t) % 1) - 1
t = T(0.85)
env = np.minimum(1, t/0.02) * np.minimum(1, (t[-1]-t)/0.15)
horn = sum(saw(f*(1+dd), t) for f in (233, 294) for dd in (0, 0.004))
horn = lp(horn, 0.18) * env
horn = norm(horn)
# air brake pssh
t = T(0.55); ps = rng.standard_normal(len(t)); ps = ps - lp(ps, 0.35); ps *= np.minimum(1, t/0.01) * np.exp(-t*4.5); airbrake = norm(ps)
# shimmer
t = T(0.7); shim = sum(np.sin(2*np.pi*f*t) for f in (2093, 2637, 3136, 4186)) * np.exp(-t*5) * np.minimum(1, t/0.01); shim = norm(shim)
# pop
t = T(0.12); pop = np.sin(2*np.pi*(700*t + 4000*t**2)) * np.exp(-t*35)
# tick
t = T(0.02); tick = norm(rng.standard_normal(len(t)) * np.exp(-t*400))

beat = 0.5
# bass (distorted saw, E1/G1/A1 pattern) under hits 0.5-2.5 and 3.2-5.4
def bassnote(f, d):
    t = T(d); x = saw(f, t) + 0.5*saw(f*2, t); x = np.tanh(2.5*lp(x, 0.08)) * np.exp(-t*2.5) * np.minimum(1, t/0.005)
    return x
roots = [41.2, 41.2, 49.0, 55.0, 41.2, 55.0]
for i in range(NH):
    st = 0.5 + i*0.5
    add(bassnote(roots[i], 0.24), st, 0.30); add(bassnote(roots[i], 0.22), st+0.25, 0.22)
for i in range(8):
    st = TL + 0.25 + i*0.5
    add(bassnote(41.2 if i % 2 == 0 else 55.0, 0.45), st, 0.20)
# drums
for i in range(NH):
    st = 0.5 + i*0.5
    add(kick, st, 0.9); add(hit, st, 0.55)
    if i % 2 == 1: add(snare, st+0.25, 0.4)
    for k in range(4): add(hat, st + k*0.125, 0.12 if k % 2 else 0.2, 0.3 if k % 2 else -0.3)
    add(whoosh(0.22, 0.05, 0.5), st - 0.18, 0.25, -0.5 if i % 2 else 0.5)
# snare roll 2.5-3.0
for k in range(16):
    tt = TS + k*(0.5/16)
    add(snare, tt, 0.12 + 0.3*k/16)
add(riser, TS + 0.05, 0.35)
add(whoosh(0.5, 0.02, 0.6), TS + 0.05, 0.35)
add(airbrake, TS + 0.12, 0.22)
# intro
add(riser, 0.0, 0.3)
add(whoosh(0.35, 0.03, 0.5), 0.0, 0.35, 0.6)
for k in range(5): add(tick, 0.06 + k*0.06, 0.15)
# big slam at 3.18
add(whoosh(0.2, 0.1, 0.7), TL, 0.45)
add(impact, TL + 0.17, 1.0); add(kick, TL + 0.17, 0.9)
add(horn, TL + 0.18, 0.42)
# name whooshes
add(whoosh(0.3, 0.05, 0.6), TL + 0.28, 0.3, 0.7)
add(whoosh(0.3, 0.05, 0.6), TL + 0.36, 0.3, -0.7)
add(shim, TL + 0.66, 0.18)
add(pop, TL + 0.95, 0.45)
add(shim, TL + 1.1, 0.25)
add(shim, TL + 2.75, 0.2)
# groove after logo
for i in range(7):
    st = TL + 0.75 + i*0.5
    add(kick, st, 0.55 if i % 2 == 0 else 0.4)
    if i % 2 == 1: add(snare, st, 0.25)
    for k in range(2): add(hat, st + 0.25*k + 0.125, 0.12)
# outro
add(whoosh(0.6, 0.02, 0.7), TO - 0.05, 0.45)
mix = np.stack([L, R], 1)
mix = np.tanh(mix * 1.3) / np.tanh(1.3)
fade = np.ones(N); f0 = int((TO + 0.4)*SR); fade[f0:] = np.linspace(1, 0, N - f0)
mix *= fade[:, None]
mix = mix / np.abs(mix).max() * 0.89
with wave.open('/home/user/vin/out/vinheta.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok')
