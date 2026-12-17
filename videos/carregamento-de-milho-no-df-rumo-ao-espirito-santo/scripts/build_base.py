# Monta a base 1080p (sem gráficos): prévias, vinheta de abertura, corpo, vinheta de encerramento.
# Brutos vieram em 568x320 (iPhone pelo WhatsApp): limpeza leve + escala lanczos + nitidez.
import json, subprocess, sys, os
sys.path.insert(0, "/home/user/work17/scripts")
from edl import HOOK, BODY, ABERTURA, ABERTURA_DUR, ENCERRAMENTO, ENC_DUR
from smartcut import snap, report
B = "/home/user/work17/build"
RAW = "/home/user/work17/raw/p{}.mov"
JOBS = []
_dur = {}
def DUR(p):
    if p not in _dur:
        _dur[p] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", RAW.format(p)], capture_output=True, text=True).stdout)
    return _dur[p]
def norm(i, p, a, b, g):
    out = f"{B}/c{i:02d}.mp4"
    d = round((b - a) * 30) / 30; b = a + d
    vf = (f"[0:v]trim={a:.4f}:{b:.4f},hqdn3d=2:1.5:5:5,scale=1920:1080:flags=lanczos,unsharp=5:5:0.8:3:3:0.3,"
          "eq=contrast=1.03:saturation=1.08,setpts=PTS-STARTPTS,fps=30,format=yuv420p[v]")
    af = (f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,volume={g},aresample=48000,aformat=channel_layouts=stereo,"
          f"afade=t=in:d=0.03,afade=t=out:st={d - 0.04:.3f}:d=0.04[a]")
    JOBS.append(["ffmpeg", "-v", "error", "-y", "-i", RAW.format(p), "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]",
                 "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-threads", "2", "-c:a", "pcm_s16le", "-t", f"{d:.3f}", out])
    return out, d
def vin(path, i):
    out = f"{B}/c{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "15",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", out], check=True)
    return out
def S(p, a, b, g, o):
    if g >= 0.99 and not o.get("br"):
        a, b, notes = snap(p, a, b)
        if notes: print("AVISO", p, notes)
        print(report(p, a, b))
    if "bmax" in o: b = min(b, o["bmax"])
    b = min(b, DUR(p) - 0.035)   # nunca passar do fim do bruto
    return a, b
tl = []; files = []; t = 0; i = 0
for kind, L in (("hook", HOOK), ("body", BODY)):
    if kind == "body":
        tl.append(dict(kind="abertura", t0=t, t1=t + ABERTURA_DUR)); files.append(vin(ABERTURA, i)); t += ABERTURA_DUR; i += 1
    for p, a, b, sp, g, ch, *o in L:
        o = o[0] if o else {}
        a, b = S(p, a, b, g, o)
        f, d = norm(i, p, a, b, g); files.append(f)
        tl.append(dict(kind=kind, part=p, a=a, b=a + d, sp=1, g=g, t0=t, t1=t + d, chapter=ch, **o)); t += d; i += 1
tl.append(dict(kind="encerramento", t0=t, t1=t + ENC_DUR)); files.append(vin(ENCERRAMENTO, i)); t += ENC_DUR
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda c: subprocess.run(c, check=True), JOBS))
open(f"{B}/list.txt", "w").write("".join(f"file '{f}'\n" for f in files))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{B}/list.txt", "-c", "copy", f"{B}/base.mkv"], check=True)
json.dump(tl, open(f"{B}/timeline.json", "w"), indent=1)
print("total", t)
