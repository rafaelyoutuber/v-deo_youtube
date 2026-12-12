# Procura trilha instrumental acústica REAL (CC0, >=50 s) no subconjunto comercial do Freesound (LAION), em streaming.
import tarfile, json, sys, os
out = "/home/user/musica"; tag = sys.argv[1]
GOOD = ("acoustic guitar", "classical guitar", "fingerpick", "ukulele", "piano")
MUSIC = ("music", "melody", "melodic", "song", "chord", "tune", "instrumental", "loop", "piece")
BAD = ("synth", "electronic", "drum", "beat", "distort", "electric guitar", "noise", "voice", "vocal", "sing", "speech", "talk", "dark", "horror", "tense", "out of tune", "error", "glitch", "metal", "rock")
tf = tarfile.open(fileobj=sys.stdin.buffer, mode="r|"); pend = {}; n = 0; found = 0
for m in tf:
    n += 1
    base, ext = os.path.splitext(m.name)
    pend.setdefault(base, {})[ext] = tf.extractfile(m).read() if m.isfile() else b""
    e = pend[base]
    if ".json" in e and ".mp3" in e:
        j = json.loads(e[".json"]); cap = (j.get("comprehensive_caption") or "").lower()
        if j.get("license") == 0 and 50000 <= j.get("duration_ms", 0) <= 400000 and any(g in cap for g in GOOD) and any(w in cap for w in MUSIC) and not any(b in cap for b in BAD):
            fn = f"{out}/{tag}-{j['freesound_id']}"
            open(fn + ".mp3", "wb").write(e[".mp3"]); open(fn + ".txt", "w").write(f"{j['username']} | {j['duration_ms']} | {cap[:600]}\n")
            found += 1; print(tag, j["freesound_id"], j["duration_ms"], cap[:200], flush=True)
        del pend[base]
    if found >= 12: break
    if n % 40000 == 0: print(tag, "scanned", n, found, flush=True)
print("fim", tag, found)
