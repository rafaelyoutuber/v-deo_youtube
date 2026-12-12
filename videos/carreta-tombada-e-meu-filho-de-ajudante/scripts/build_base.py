import json, subprocess, sys, os
sys.path.insert(0, "/home/user/work/scripts")
from edl import HOOK, BODY, ABERTURA, ABERTURA_DUR, ENCERRAMENTO, ENC_DUR, VERT, RESUMO, RESUMO_DUR, NIGHT, FOTO
from smartcut import snap
B = "/home/user/work/build"
RAW = "/home/user/work/raw/p{}.mp4"
def norm(i, p, a, b, sp, g=1.0, z=1.0):
    out = f"{B}/c{i:02d}.mp4"
    d0 = round((b - a) / sp * 30) / 30
    if os.environ.get("REUSE") and os.path.exists(out):   # reaproveita trecho já renderizado com a mesma duração
        pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout
        if abs(float(pr) - d0) < 0.02: return out, d0
    d = round((b - a) / sp * 30) / 30   # duração em quadros inteiros (áudio não desalinha)
    b = a + d * sp
    if p in VERT:  # 9:16 em tela cheia: escala pela largura e recorta a altura
        cy = VERT[p]
        vf = ("[0:v]hqdn3d=1.5:1.2:4:4," + f"scale=1920:-2:flags=lanczos,crop=1920:1080:0:'min(max(0,ih*{cy}-540),ih-1080)'")
    else:
        gm = NIGHT.get(p)
        vf = ("[0:v]hqdn3d=3:2.5:6:6," if gm else "[0:v]hqdn3d=1.5:1.2:4:4,") + "scale=1920:1080:flags=lanczos,unsharp=5:5:0.6:3:3:0.2," + \
             (f"eq=gamma={gm}:contrast=1.05:saturation=1.12" if gm else "eq=contrast=1.03:saturation=1.08")
    if z != 1.0:  # zoom de destaque
        vf += f",scale={int(1920*z)//2*2}:-2:flags=lanczos,crop=1920:1080"
    vf += f",setpts=(PTS-STARTPTS)/{sp},fps=30,format=yuv420p[v]"
    af = f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS" + (f",atempo={sp}" if sp != 1 else "") + f",volume={g}" + \
         f",aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04[a]"
    ss = max(0.0, round(a - 2.0, 3))   # busca rápida no bruto (antes o trim decodificava desde o início)
    vf = vf.replace("[0:v]", f"[0:v]trim={a - ss:.4f}:{b - ss:.4f},", 1)
    af = af.replace(f"atrim={a}:{b}", f"atrim={a - ss:.4f}:{b - ss:.4f}")
    JOBS.append(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-i", RAW.format(p), "-filter_complex", vf + ";" + af,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-threads", "2",
                    "-c:a", "pcm_s16le", "-t", f"{d:.3f}", out])
    return out, d
def vin(path, i):
    out = f"{B}/c{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "15",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", out], check=True)
    return out
tl = []; files = []; t = 0; i = 0; JOBS = []
_dur = {}
def DUR(p):
    if p not in _dur:
        _dur[p] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", RAW.format(p)], capture_output=True, text=True).stdout)
    return _dur[p]
def S(p, a, b, g, o):
    if g >= 0.99 and not o.get("ff") and not o.get("br"):
        a, b, _ = snap(p, a, b)
    if "a0" in o: a = o["a0"]
    if "bmax" in o: b = min(b, o["bmax"])
    if b > DUR(p) - 0.003: b = DUR(p) - 0.035   # nunca passar do fim do bruto
    return a, b
for p, a, b, sp, g, ch, *o in HOOK:
    o = o[0] if o else {}
    a, b = S(p, a, b, g, o)
    f, d = norm(i, p, a, b, sp, g, o.get("z", 1.0)); files.append(f)
    tl.append(dict(kind="hook", part=p, a=a, b=b, sp=sp, g=g, t0=t, t1=t + d, chapter=ch, **o)); t += d; i += 1
tl.append(dict(kind="abertura", t0=t, t1=t + ABERTURA_DUR)); files.append(vin(ABERTURA, i)); t += ABERTURA_DUR; i += 1
def foto(path, i, d):
    out = f"{B}/c{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", str(d), "-i", path, "-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo",
                    "-filter_complex", f"[0:v]scale=2112:-2:flags=lanczos,crop=1920:1080:'96-60*t/{d}':'760+260*t/{d}',unsharp=5:5:0.5,eq=saturation=1.1:contrast=1.04,fps=30,format=yuv420p[v]",
                    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-c:a", "pcm_s16le", "-t", str(d), out], check=True)
    return out
for p, a, b, sp, g, ch, *o in BODY:
    o = o[0] if o else {}
    if p == "foto":
        d = o["dur"]; files.append(foto(FOTO, i, d)); tl.append(dict(kind="foto", t0=t, t1=t + d)); t += d; i += 1; continue
    a, b = S(p, a, b, g, o)
    f, d = norm(i, p, a, b, sp, g, o.get("z", 1.0)); files.append(f)
    tl.append(dict(kind="body", part=p, a=a, b=b, sp=sp, g=g, t0=t, t1=t + d, chapter=ch, **o)); t += d; i += 1
def still(path, i, d):
    out = f"{B}/c{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", str(d), "-i", path, "-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo",
                    "-filter_complex", f"[0:v]scale=2016:-2:flags=lanczos,crop=1920:1080:'48-48*t/{d}':'28-28*t/{d}',eq=saturation=1.12:contrast=1.04,fps=30,format=yuv420p[v]",
                    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-c:a", "pcm_s16le", "-t", str(d), out], check=True)
    return out
tl.append(dict(kind="resumo", t0=t, t1=t + RESUMO_DUR)); files.append(still(RESUMO, i, RESUMO_DUR)); t += RESUMO_DUR; i += 1
tl.append(dict(kind="encerramento", t0=t, t1=t + ENC_DUR)); files.append(vin(ENCERRAMENTO, i)); t += ENC_DUR
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex: list(ex.map(lambda c: subprocess.run(c, check=True), JOBS))
open(f"{B}/list.txt", "w").write("".join(f"file '{f}'\n" for f in files))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{B}/list.txt", "-c", "copy", f"{B}/base.mkv"], check=True)
json.dump(tl, open(f"{B}/timeline.json", "w"), indent=1)
print("total", t)
