import sys, subprocess, json
sys.argv = ["x"]; sys.path.insert(0, "/home/user/ferias/scripts")
import overlay as O
from PIL import Image
def frame(t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", f"{O.B}/base.mkv", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (1920, 1080), r)
ts = [float(x) for x in open("/tmp/ts.txt").read().split()]
ims = [O.compose(frame(t), t).resize((960, 540)) for t in ts]
sheet = Image.new("RGB", (1920, 540 * ((len(ims) + 1) // 2)))
for i, im in enumerate(ims): sheet.paste(im, ((i % 2) * 960, (i // 2) * 540))
sheet.save("/home/user/ferias/build/test.jpg", quality=85)
print("WG", [round(w[0], 1) for w in O.WG][:50]); print("CT", [round(c[0],1) for c in O.CT], "OB", [round(c[0],1) for c in O.OB], "SUB", O.SUB, "ROUTE", O.ROUTE)
