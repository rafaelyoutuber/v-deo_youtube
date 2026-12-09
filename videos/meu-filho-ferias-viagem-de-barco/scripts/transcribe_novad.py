# Segunda transcrição SEM filtro de voz, só para conferir se algum corte pega fala que a primeira não viu.
import json, wave, numpy as np, sys
from faster_whisper import WhisperModel
def load(i):
    w = wave.open(f"/home/user/ferias/wav/p{i}.wav"); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
for i in [int(x) for x in sys.argv[1:]]:
    segs, _ = m.transcribe(load(i), language="pt", word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
    out = [[w.start, w.end, w.word, w.probability] for s in segs for w in s.words]
    json.dump(out, open(f"/home/user/ferias/tr_nv/p{i}.json", "w"), ensure_ascii=False); print(i, flush=True)
