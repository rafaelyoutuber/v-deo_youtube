import json, subprocess, sys
sys.path.insert(0, "/home/user/macapa/scripts")
from edl import HOOK, BODY, ABERTURA, ABERTURA_DUR, ENCERRAMENTO, ENC_DUR
B = "/home/user/macapa/build"
RAW = "/home/user/macapa/raw/p{}.mp4"
VERT = set()
def norm(i, p, a, b, sp, g=1.0):
    out = f"{B}/c{i:02d}.mp4"
    d = (b - a) / sp
    if p in VERT:  # 9:16 em tela cheia: escala pela largura e recorta a altura
        cy = {3: 0.40, 4: 0.58, 5: 0.52}[p]
        vf = (f"[0:v]scale=1920:-2:flags=lanczos,crop=1920:1080:0:'min(max(0,ih*{cy}-540),ih-1080)'")
    else:
        vf = "[0:v]scale=1920:1080:flags=lanczos,unsharp=5:5:0.5"
    vf += f",setpts=(PTS-STARTPTS)/{sp},fps=30,format=yuv420p[v]"
    af = f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS" + (f",atempo={sp}" if sp != 1 else "") + f",volume={g}" + \
         f",aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04[a]"
    vf = vf.replace("[0:v]", f"[0:v]trim={a}:{b},", 1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", RAW.format(p), "-filter_complex", vf + ";" + af,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "fast", "-crf", "15",
                    "-c:a", "pcm_s16le", "-t", f"{d:.3f}", out], check=True)
    return out, d
def vin(path, i):
    out = f"{B}/c{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "15",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", out], check=True)
    return out
tl = []; files = []; t = 0; i = 0
for p, a, b, sp, g, ch in HOOK:
    f, d = norm(i, p, a, b, sp, g); files.append(f)
    tl.append(dict(kind="hook", part=p, a=a, b=b, sp=sp, g=g, t0=t, t1=t + d, chapter=ch)); t += d; i += 1
tl.append(dict(kind="abertura", t0=t, t1=t + ABERTURA_DUR)); files.append(vin(ABERTURA, i)); t += ABERTURA_DUR; i += 1
for p, a, b, sp, g, ch in BODY:
    f, d = norm(i, p, a, b, sp, g); files.append(f)
    tl.append(dict(kind="body", part=p, a=a, b=b, sp=sp, g=g, t0=t, t1=t + d, chapter=ch)); t += d; i += 1
tl.append(dict(kind="encerramento", t0=t, t1=t + ENC_DUR)); files.append(vin(ENCERRAMENTO, i)); t += ENC_DUR
open(f"{B}/list.txt", "w").write("".join(f"file '{f}'\n" for f in files))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{B}/list.txt", "-c", "copy", f"{B}/base.mkv"], check=True)
json.dump(tl, open(f"{B}/timeline.json", "w"), indent=1)
print("total", t)
