import json, wave, numpy as np, sys, os
from faster_whisper import WhisperModel
def load(i):
    w = wave.open(f"/home/user/ferias/wav/p{i}.wav"); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
for i in [int(x) for x in sys.argv[1:]] or range(1, 41):
    if not os.path.exists(f"/home/user/ferias/wav/p{i}.wav"): continue
    segs, _ = m.transcribe(load(i), language="pt", word_timestamps=True, vad_filter=True)
    out = [{"s": s.start, "e": s.end, "t": s.text, "w": [[w.start, w.end, w.word] for w in s.words]} for s in segs]
    json.dump(out, open(f"/home/user/ferias/tr/p{i}.json", "w"), ensure_ascii=False)
    print(i, " | ".join(f"[{s['s']:.1f}-{s['e']:.1f}]{s['t']}" for s in out), flush=True)
