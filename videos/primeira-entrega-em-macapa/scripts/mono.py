from PIL import Image, ImageDraw
def bez(p0,p1,p2,p3,n=40):
    return [((1-t)**3*p0[0]+3*(1-t)**2*t*p1[0]+3*(1-t)*t*t*p2[0]+t**3*p3[0],
             (1-t)**3*p0[1]+3*(1-t)**2*t*p1[1]+3*(1-t)*t*t*p2[1]+t**3*p3[1]) for t in [i/n for i in range(1,n+1)]]
OUT=[(0,0),(150,0)]+bez((150,0),(222,0),(262,40),(262,92))+bez((262,92),(262,136),(236,168),(192,180))+[(236,300),(176,300),(136,186),(58,186),(58,300),(0,300)]
HOLE=[(58,50),(58,138),(146,138)]+bez((146,138),(184,138),(204,120),(204,94))+bez((204,94),(204,68),(184,50),(146,50))
A=[(222,300),(332,0),(372,0),(482,300),(424,300),(352,92),(280,300)]
DASH=[[(345,262),(359,262),(362,300),(342,300)],[(346.75,204),(357.25,204),(359.5,242),(344.5,242)],[(348.15,160),(355.85,160),(357.5,190),(346.5,190)],[(349.55,128),(354.45,128),(355.5,148),(348.5,148)]]
def mono(color, width, road=None):
    """RGBA monogram, width px. road= color of the dashes (None = transparent cutout shows A solid?)"""
    ss=3; s=width*ss/482; pad=4*ss
    W=int(482*s)+2*pad; H=int(300*s)+2*pad
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    f=lambda P:[(pad+x*s,pad+y*s) for x,y in P]
    d.polygon(f(OUT),255); d.polygon(f(HOLE),0); d.polygon(f(A),255)
    for q in DASH: d.polygon(f(q),255)
    m=m.resize((W//ss,H//ss),Image.LANCZOS)
    im=Image.new('RGBA',m.size,color+(0,)); im.putalpha(m); return im
if __name__=='__main__':
    im=mono((242,169,0),700); bg=Image.new('RGBA',im.size,(21,24,29,255)); bg.alpha_composite(im); bg.save('/tmp/claude-0/vin/mono_test.png'); print(im.size)
