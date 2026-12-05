import json, subprocess, sys
sys.path.insert(0, "/home/user/balsa/scripts")
from edl import HOOK, BODY, ABERTURA, ABERTURA_DUR, ENCERRAMENTO, ENC_DUR
B = "/home/user/balsa/build"
RAW = "/home/user/balsa/raw/p{}.mp4"
VERT = {3, 4, 5}
def norm(i, p, a, b, sp):
    out = f"{B}/c{i:02d}.mp4"
    d = (b - a) / sp
    if p in VERT:
        vf = ("[0:v]split[x][y];[x]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
              "gblur=sigma=40,eq=brightness=-0.10:saturation=0.8[bg];[y]scale=-2:1080:flags=lanczos[fg];"
              "[bg][fg]overlay=(W-w)/2:0")
    else:
        vf = "[0:v]scale=1920:1080:flags=lanczos"
    vf += f",setpts=(PTS-STARTPTS)/{sp},fps=30,format=yuv420p[v]"
    af = f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS" + (f",atempo={sp}" if sp != 1 else "") + \
         f",aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04[a]"
    vf = vf.replace("[0:v]", f"[0:v]trim={a}:{b},", 1) if p not in VERT else vf.replace("[0:v]split", f"[0:v]trim={a}:{b},split", 1)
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
for p, a, b, sp, ch in HOOK:
    f, d = norm(i, p, a, b, sp); files.append(f)
    tl.append(dict(kind="hook", part=p, a=a, b=b, sp=sp, t0=t, t1=t + d, chapter=ch)); t += d; i += 1
tl.append(dict(kind="abertura", t0=t, t1=t + ABERTURA_DUR)); files.append(vin(ABERTURA, i)); t += ABERTURA_DUR; i += 1
for p, a, b, sp, ch in BODY:
    f, d = norm(i, p, a, b, sp); files.append(f)
    tl.append(dict(kind="body", part=p, a=a, b=b, sp=sp, t0=t, t1=t + d, chapter=ch)); t += d; i += 1
tl.append(dict(kind="encerramento", t0=t, t1=t + ENC_DUR)); files.append(vin(ENCERRAMENTO, i)); t += ENC_DUR
open(f"{B}/list.txt", "w").write("".join(f"file '{f}'\n" for f in files))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{B}/list.txt", "-c", "copy", f"{B}/base.mkv"], check=True)
json.dump(tl, open(f"{B}/timeline.json", "w"), indent=1)
print("total", t)
