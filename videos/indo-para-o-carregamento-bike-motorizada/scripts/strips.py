import subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 18)
rows = []
for i in range(1, 40):
    p = f"raw/p{i}.mp4"
    if not os.path.exists(p): continue
    d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
    n = 12; step = max(d / n, 0.5); ts = [step*k + 0.2 for k in range(n) if step*k+0.2 < d]
    row = Image.new("RGB", (60 + 12*170, 100), (30,30,30)); dr = ImageDraw.Draw(row); dr.text((5, 35), str(i), font=f, fill=(255,200,0))
    for k, t in enumerate(ts):
        r = subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",p,"-frames:v","1","-vf","scale=166:94:force_original_aspect_ratio=decrease,pad=166:94:(ow-iw)/2:(oh-ih)/2","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
        import io
        im = Image.open(io.BytesIO(r)); row.paste(im, (60+k*170, 3)); dr.text((62+k*170, 78), f"{t:.0f}", font=f, fill=(255,255,255))
    rows.append(row)
for g in range(0, len(rows), 10):
    ch = rows[g:g+10]; out = Image.new("RGB", (ch[0].width, 100*len(ch)))
    for j, r in enumerate(ch): out.paste(r, (0, 100*j))
    out.save(f"sheets/strip{g//10}.jpg", quality=80)
