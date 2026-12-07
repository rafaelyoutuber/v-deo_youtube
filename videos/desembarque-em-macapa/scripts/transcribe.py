import json, wave, numpy as np
from faster_whisper import WhisperModel
def load(i):
    w = wave.open(f"/home/user/macapa/wav/p{i}.wav"); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8")
for i in range(1, 11):
    segs, _ = m.transcribe(load(i), language="pt", word_timestamps=True, vad_filter=False)
    out = [{"s": s.start, "e": s.end, "t": s.text, "w": [[w.start, w.end, w.word] for w in s.words]} for s in segs]
    json.dump(out, open(f"/home/user/macapa/tr/p{i}.json", "w"), ensure_ascii=False)
    print(i, len(out), flush=True)
