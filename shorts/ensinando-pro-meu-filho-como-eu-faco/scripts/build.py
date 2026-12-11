# Short "ensinando pro meu filho como eu faço". Monta o painel de cima (1080x1000) com os trechos da EDL, cortes ajustados por smartcut (sem cortar fala).
import json, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edl import CLIPS
import os
B0 = os.environ.get("SHORT", "/home/user/short")
from smartcut import snap
B = "/home/user/short/build"; RAW = "/tmp/bruto/parte{}.mp4"; PW, PH, FPS = 1080, 1000, 30
_d = {}
def DUR(p):
    if p not in _d: _d[p] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", RAW.format(p)], capture_output=True, text=True).stdout)
    return _d[p]
tl, files, t = [], [], 0.0
for i, (p, a, b, o) in enumerate(CLIPS):
    a, b, notes = snap(p, a, b, o.get("speech", True))
    if "a0" in o: a = o["a0"]
    if "bmax" in o: b = min(b, o["bmax"])
    if b > DUR(p) - 0.003: b = DUR(p) - 0.035
    d = round((b - a) * FPS) / FPS; b = a + d
    cx = o.get("cx", 0.5)
    cy = o.get("cy", 0.5)
    vf = (f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,hqdn3d={'5:4:8:8' if o.get('g',1)>1.2 else '3:2:6:6'},scale={PW}:{PH}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={PW}:{PH}:'min(max(0,iw*{cx}-{PW//2}),iw-{PW})':'min(max(0,ih*{cy}-{PH//2}),ih-{PH})',eq=gamma={o.get('g',1.0)}:contrast=1.06:saturation=1.15,unsharp=5:5:0.6,fps={FPS},format=yuv420p[v]")
    af = (f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
          f"volume={o.get('vol',1)},afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04[a]")
    out = f"{B}/c{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", RAW.format(p), "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-c:a", "pcm_s16le", "-t", f"{d:.3f}", out], check=True)
    files.append(out); tl.append(dict(part=p, a=a, b=b, t0=t, t1=t + d, **o)); t += d
    print(i, p, round(a, 2), round(b, 2), notes, flush=True)
open(f"{B}/list.txt", "w").write("".join(f"file '{f}'\n" for f in files))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{B}/list.txt", "-c", "copy", f"{B}/base.mkv"], check=True)
json.dump(tl, open(f"{B}/timeline.json", "w"), indent=1)
print("total", round(t, 2))
