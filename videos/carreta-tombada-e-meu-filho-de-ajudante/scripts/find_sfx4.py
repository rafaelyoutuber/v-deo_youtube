# Procura sons reais (CC0) no subconjunto comercial do Freesound (LAION), lendo o tar em streaming.
import tarfile, json, sys, os
out = "/home/user/sfxsearch"; os.makedirs(out, exist_ok=True)
WANT = {"trem": [("train horn", "locomotive horn", "train whistle")], "sirene": [("police siren", "siren")], "catraca": [("ratchet",)], "chuva": [("rain",), ("roof", "light rain", "gentle")], "porta": [("truck door", "car door"), ("slam", "close", "shut")]}
cnt = {k: 0 for k in WANT}
tf = tarfile.open(fileobj=sys.stdin.buffer, mode="r|")
pend = {}; n = 0
for m in tf:
    n += 1
    base, ext = os.path.splitext(m.name)
    data = tf.extractfile(m).read() if m.isfile() else b""
    pend.setdefault(base, {})[ext] = data
    e = pend[base]
    if ".json" in e and ".mp3" in e:
        j = json.loads(e[".json"]); cap = (j.get("comprehensive_caption") or "").lower()
        if j.get("license") == 0 and j.get("duration_ms", 99999) < 15000:
            for k, alts in WANT.items():
                if cnt[k] < 6 and all(any(w in cap for w in alt) for alt in alts):
                    open(f"{out}/{k}-{j['freesound_id']}.mp3", "wb").write(e[".mp3"])
                    open(f"{out}/{k}-{j['freesound_id']}.txt", "w").write(f"{j['username']} | {j['duration_ms']} | {cap[:300]}\n")
                    cnt[k] += 1; print(k, j["freesound_id"], cap[:140], flush=True)
        del pend[base]
    if all(v >= 4 for v in cnt.values()): break
    if n % 20000 == 0: print("scanned", n, cnt, flush=True)
print("fim", cnt)
