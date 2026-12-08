# Procura latidos reais (licença CC0) no subconjunto comercial do Freesound (LAION), lendo o tar em streaming.
import tarfile, json, sys, os
out = "/home/user/sfx/dl"; os.makedirs(out, exist_ok=True)
tf = tarfile.open(fileobj=sys.stdin.buffer, mode="r|")
pend = {}; found = 0; n = 0
for m in tf:
    n += 1
    base, ext = os.path.splitext(m.name)
    data = tf.extractfile(m).read() if m.isfile() else b""
    pend.setdefault(base, {})[ext] = data
    e = pend[base]
    if ".json" in e and ".mp3" in e:
        j = json.loads(e[".json"]); cap = (j.get("comprehensive_caption") or "").lower()
        if j.get("license") == 0 and "dog" in cap and "bark" in cap and j.get("duration_ms", 99999) < 8000:
            open(f"{out}/{j['freesound_id']}.mp3", "wb").write(e[".mp3"])
            open(f"{out}/{j['freesound_id']}.txt", "w").write(f"{j['username']} | {j['duration_ms']} | {cap[:200]}\n")
            found += 1; print(found, j["freesound_id"], cap[:120], flush=True)
            if found >= 12: break
        del pend[base]
    if n % 20000 == 0: print("scanned", n, flush=True)
