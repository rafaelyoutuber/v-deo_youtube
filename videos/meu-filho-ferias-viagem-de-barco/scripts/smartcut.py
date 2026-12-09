# Cortes inteligentes: ajusta cada início/fim de trecho para cair numa pausa,
# nunca no meio de uma palavra, e só depois que a frase terminou (transcrição com tempo de cada palavra
# + energia do áudio para achar onde a voz realmente acaba).
import json, wave, os
import numpy as np
R = "/home/user/ferias"
_w, _e = {}, {}
def words(p):
    if p not in _w:
        f = f"{R}/tr/p{p}.json"
        _w[p] = [(w[0], w[1], w[2].strip()) for s in (json.load(open(f)) if os.path.exists(f) else []) for w in s["w"] if w[2].strip()]
    return _w[p]
def env(p):   # energia em janelas de 10 ms (dB)
    if p not in _e:
        w = wave.open(f"{R}/wav/p{p}.wav"); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        n = len(x) // 160; fr = x[:n * 160].reshape(n, 160)
        _e[p] = 10 * np.log10((fr ** 2).mean(1) + 1e-9)
    return _e[p]
LEAD, TAIL, MINGAP = 0.16, 0.38, 0.06
def snap(p, a, b, speech=True):
    W = words(p); notes = []
    if not speech or not W: return a, b, notes
    for ws, we, w in W:                       # nunca cortar dentro de uma palavra
        if ws < a < we: notes.append(f"início dentro de '{w}'"); a = ws
        if ws < b < we: notes.append(f"fim dentro de '{w}'"); b = we
    prev = [we for ws, we, w in W if we <= a + 0.02]; nxt_in = [ws for ws, we, w in W if ws >= a - 0.02]
    pe = prev[-1] if prev else -1
    if nxt_in and nxt_in[0] - a < LEAD: a = max(pe + MINGAP, nxt_in[0] - LEAD, 0)
    inside = [(ws, we, w) for ws, we, w in W if ws >= a - 0.02 and we <= b + 0.02]
    lastst = inside[-1][0] if inside else a
    after = [ws for ws, we, w in W if ws > lastst + 1e-6 and ws >= b - 0.02]
    ns = after[0] if after else 1e9
    if inside:
        le = inside[-1][1]; last = inside[-1][2]
        # procura o fim real da voz: primeira janela de 80 ms bem abaixo do nível da fala
        e = env(p); i0 = int(le * 100); seg = e[max(0, i0 - 40):i0]
        ref = np.percentile(seg, 80) if len(seg) else -30
        floor = np.percentile(e, 10)
        thr = max(floor + 4, ref - 14)
        end_v = le
        for k in range(i0, min(len(e) - 8, i0 + 70)):
            if e[k:k + 8].max() < thr: end_v = k / 100; break
        else: end_v = le + 0.25
        b2 = max(b, le + 0.18, end_v + 0.14, min(le + TAIL, ns - MINGAP))
        b2 = min(b2, ns - MINGAP) if ns < 1e8 else b2
        if b2 < le + 0.05: notes.append(f"pouca folga depois de '{last}'")
        if last[-1:] not in ".?!," and ns - le < 0.45: notes.append(f"FRASE CONTINUA depois de '{last}' (próxima em {ns - le:.2f}s)")
        b = b2
    return round(a, 3), round(b, 3), notes
def report(p, a, b):
    W = words(p)
    inc = [w for ws, we, w in W if ws >= a - 0.02 and we <= b + 0.02]
    nxt = [w for ws, we, w in W if ws >= b]
    return f"p{p} {a:.2f}-{b:.2f}: …{' '.join(inc[-5:])} ‖ depois: {' '.join(nxt[:3])}"
