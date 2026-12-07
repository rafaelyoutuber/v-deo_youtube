import json, wave, numpy as np, sys
from faster_whisper import WhisperModel
def load(i):
    w = wave.open(f"/home/user/entrega/wav/p{i}.wav"); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
for i in range(1, 29):
    segs, _ = m.transcribe(load(i), language="pt", word_timestamps=True, vad_filter=True)
    out = [{"s": s.start, "e": s.end, "t": s.text, "w": [[w.start, w.end, w.word] for w in s.words]} for s in segs]
    json.dump(out, open(f"/home/user/entrega/tr/p{i}.json", "w"), ensure_ascii=False)
    print(i, len(out), flush=True)
