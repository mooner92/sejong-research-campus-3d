"""전시 스크린·지구본 텍스처(장식용 그래픽, 실제 수치 아님)"""
import json,math,random,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
R='/srv/campus/'; O=R+'data/tex/'; os.makedirs(O,exist_ok=True)
def rings(g): return [p[0] for p in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates'])]
land=[r for f in json.load(open(R+'data/land110.json'))['features'] for r in rings(f['geometry'])]
kr=[r for f in json.load(open(R+'data/c50.json'))['features'] if f['properties']['ADM0_A3']=='KOR' for r in rings(f['geometry'])]
def smooth(w,h,s,seed): 
    a=np.random.RandomState(seed).rand(h//s+3,w//s+3); return np.asarray(Image.fromarray((a*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255
def cmap(v,st):
    v=np.clip(v,0,1)[...,None]; c=np.array([[int(s[i:i+2],16) for i in(1,3,5)] for s in st],float); x=v*(len(st)-1); i=np.minimum(x.astype(int),len(st)-2)[...,0]; f=x-i[...,None]; return c[i]*(1-f)+c[i+1]*f
def world(w,h):
    im=Image.new('L',(w,h)); d=ImageDraw.Draw(im)
    for r in land: d.polygon([((x+180)/360*w,(90-y)/180*h) for x,y in r],fill=255)
    return im
w,h=4096,2048; L=np.asarray(world(w,h).filter(ImageFilter.GaussianBlur(1.2)),float)[...,None]/255; n=(smooth(w,h,256,1)*.6+smooth(w,h,90,2)*.3+smooth(w,h,30,3)*.1); lat=np.abs(np.linspace(1,-1,h))[:,None]
ld=cmap(n*.75+lat*.35,['#1f7a66','#58a66a','#d9c35c','#ee8f3c','#d8452f']); oc=cmap(n*.8+lat*.1,['#06223f','#0c3a63','#13608c']); g=oc*(1-L)+ld*L
e=np.abs(np.asarray(world(w,h).filter(ImageFilter.GaussianBlur(3)),float)[...,None]/255-.5); g+=np.clip(.5-e,0,.5)*2*np.array([60,110,110])*.6
im=Image.fromarray(np.clip(g,0,255).astype('uint8')); d=ImageDraw.Draw(im,'RGBA')
for x in range(0,w,w//24): d.line((x,0,x,h),fill=(160,220,255,40),width=2)
for y in range(0,h,h//12): d.line((0,y,w,y),fill=(160,220,255,40),width=2)
im.save(O+'globe.png')
W,H=1280,720
def base(): 
    y=np.linspace(0,1,H)[:,None,None]; a=np.array([8,20,36])*(1-y)+np.array([12,34,54])*y; im=Image.fromarray(np.broadcast_to(a,(H,W,3)).astype('uint8').copy()); d=ImageDraw.Draw(im,'RGBA')
    for i in range(0,W,80): d.line((i,0,i,H),fill=(90,150,190,22))
    for i in range(0,H,80): d.line((0,i,W,i),fill=(90,150,190,22))
    return im,d
def series(d,x0,y0,x1,y1,c,seed,fill=True,up=.3):
    r=random.Random(seed); n=70; v=[]; a=.4
    for i in range(n): a+=r.gauss(0,.05); a=min(max(a,.12),.85); v.append(a*(1-up)+up*i/n)
    p=[(x0+(x1-x0)*i/(n-1),y1-(y1-y0)*q) for i,q in enumerate(v)]
    if fill: d.polygon(p+[(x1,y1),(x0,y1)],fill=(*c,50))
    d.line(p,fill=(*c,255),width=5,joint='curve')
C=[(64,214,200),(255,150,70),(110,180,255),(150,220,110),(250,210,90)]
im,d=base(); [series(d,60,90,W-60,H-60,C[i],i+3,i==0) for i in range(3)]; im.save(O+'lines.png')
im,d=base(); r=random.Random(2)
for i in range(24): x=60+i*49; v=80+r.random()*420*(.4+i/36); d.rounded_rectangle((x,H-60-v,x+34,H-60),8,fill=(*C[i%3 and 0],255 if i%3 else 200))
im.save(O+'bars.png')
def korea(seed,st):
    im,d=base(); k=Image.new('L',(W,H)); q=ImageDraw.Draw(k); s=125
    for r_ in kr: q.polygon([(W*.36+(x-127.8)*s*.81,H/2-(y-36.2)*s) for x,y in r_],fill=255)
    f=cmap(smooth(W,H,150,seed)*.7+smooth(W,H,60,seed+1)*.3,st); a=np.asarray(k.filter(ImageFilter.GaussianBlur(1)),float)[...,None]/255; im=Image.fromarray((np.asarray(im,float)*(1-a)+f*a).astype('uint8')); d=ImageDraw.Draw(im,'RGBA')
    for i in range(3): d.rounded_rectangle((W*.66,60+i*210,W-50,240+i*210),14,fill=(255,255,255,16)); series(d,W*.66+20,80+i*210,W-70,225+i*210,C[(i+seed)%5],seed+i)
    return im
korea(5,['#1b6fae','#38b6a8','#b8d957','#f5b83d','#e2532f']).save(O+'air.png'); korea(9,['#0d3d7a','#1c78b8','#4cc3dd','#a9ecec']).save(O+'water.png'); korea(14,['#1d5a3c','#4a9a55','#a6c95c','#e6dc93']).save(O+'land.png')
# 세계 교역망
im,d=base(); m=np.asarray(world(W,W//2).filter(ImageFilter.GaussianBlur(.8)),float)[...,None]/255; a=np.asarray(im,float); y0=(H-W//2)//2; a[y0:y0+W//2]=a[y0:y0+W//2]*(1-m*.75)+np.array([60,120,150])*m*.75; im=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(im,'RGBA'); P=lambda lo,la:((lo+180)/360*W,y0+(90-la)/180*W/2); K=P(127.5,36.5)
for i,(lo,la) in enumerate([(-122,37),(-74,40),(4,52),(55,25),(103,1),(151,-33),(-46,-23),(18,-33),(77,20),(139,35),(-99,19),(28,41)]):
    q=P(lo,la); pts=[]
    for j in range(41): t=j/40; pts.append((K[0]+(q[0]-K[0])*t,K[1]+(q[1]-K[1])*t-math.sin(math.pi*t)*abs(q[0]-K[0])*.22))
    d.line(pts,fill=(*C[i%2 and 4 or 0],230),width=4); d.ellipse((q[0]-7,q[1]-7,q[0]+7,q[1]+7),fill=(255,255,255,255))
d.ellipse((K[0]-13,K[1]-13,K[0]+13,K[1]+13),fill=(255,110,70,255)); im.save(O+'trade.png')
# 사람 연결망
im,d=base(); r=random.Random(6); N=[(r.uniform(80,W-80),r.uniform(80,H-80),r.uniform(12,34)) for _ in range(46)]
for i,a in enumerate(N):
    for b in N[:i]:
        if math.dist(a[:2],b[:2])<210: d.line((*a[:2],*b[:2]),fill=(200,210,230,90),width=3)
for i,(x,y,q) in enumerate(N): c=[(255,165,80),(255,205,120),(110,200,190),(240,120,100)][i%4]; d.ellipse((x-q,y-q,x+q,y+q),fill=(*c,255))
im.save(O+'people.png'); print(os.listdir(O))
# ---- 대형 LED 월(3.4:1) : 장식용
def wide(im,o): im.filter(ImageFilter.GaussianBlur(.6)).save(O+o,quality=93)
WW,HH=3400,960; G=Image.open(O+'globe.png'); a=np.asarray(G.crop((0,190,4096,1346)).resize((WW,HH),Image.LANCZOS),float); a=np.roll(a,-int(WW*.17),1); yy=np.linspace(0,1,HH)[:,None,None]
im=Image.fromarray(np.clip(a*.92*(1-.25*np.abs(yy-.5)),0,255).astype('uint8')); wide(im,'w_climate.jpg')
def dark(w,h,c0=(7,14,24),c1=(12,30,46)): y=np.linspace(0,1,h)[:,None,None]; return np.broadcast_to(np.array(c0)*(1-y)+np.array(c1)*y,(h,w,3)).copy()
f=smooth(WW,HH,420,21)*.5+smooth(WW,HH,170,22)*.32+smooth(WW,HH,60,23)*.18; v=np.zeros((HH,WW,3)); r=np.random.RandomState(4)      # 바람장 흐름선
gy,gx=np.gradient(np.asarray(Image.fromarray((f*255).astype('uint8')).filter(ImageFilter.GaussianBlur(26)),float)); im=Image.fromarray(dark(WW,HH).astype('uint8')); d=ImageDraw.Draw(im,'RGBA')
for _ in range(5200):
    x,y=r.rand()*WW,r.rand()*HH; p=[(x,y)]
    for _ in range(60):
        i,j=int(min(max(y,0),HH-1)),int(min(max(x,0),WW-1)); u,w=-gy[i,j]+.10,gx[i,j]; n=math.hypot(u,w)+1e-6; x+=u/n*6; y+=w/n*6; p.append((x,y))
    q=f[int(min(max(p[0][1],0),HH-1)),int(min(max(p[0][0],0),WW-1))]; c=cmap(np.array([(q-.25)*1.9]),['#1d6fb8','#35c0c4','#bfe36a','#f8bd45','#ef6a3a'])[0]; d.line(p,fill=(*[int(t) for t in c],95),width=2)
wide(im,'w_air.jpg')
f=smooth(WW,HH,300,31)*.6+smooth(WW,HH,110,32)*.3+smooth(WW,HH,45,33)*.1; f=np.asarray(Image.fromarray((f*255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)),float)/255; b=cmap((f-.2)*1.6,['#062a4d','#0d5c8f','#2fa3c4','#cfe9df','#f1ecd6']); k=np.abs((f*26)%1-.5)<.045; b[k]=b[k]*.55+np.array([255,255,255])*.45; wide(Image.fromarray(np.clip(b,0,255).astype('uint8')),'w_water.jpg')
im=Image.fromarray(dark(WW,HH,(10,18,16),(16,40,32)).astype('uint8')); d=ImageDraw.Draw(im,'RGBA'); R2=random.Random(5); CC=[(98,205,140),(240,190,80),(90,170,230),(236,120,84),(190,210,200)]    # 물질흐름도
xs=[200,1150,2150,3150]; lev=[[R2.uniform(60,210) for _ in range(5)] for _ in xs]
pos=[]
for L in lev: s=sum(L)+4*26; y=(HH-s)/2; q=[]; [q.append((y+sum(L[:i])+26*i,l)) for i,l in enumerate(L)]; pos.append(q)
for a_ in range(3):
    for i in range(5):
        for j in range(5):
            w=min(pos[a_][i][1],pos[a_+1][j][1])*R2.uniform(.12,.3); y0=pos[a_][i][0]+pos[a_][i][1]*(j+.5)/5; y1=pos[a_+1][j][0]+pos[a_+1][j][1]*(i+.5)/5; up=[];lo=[]
            for t in np.linspace(0,1,50): e=t*t*(3-2*t); x=xs[a_]+(xs[a_+1]-xs[a_])*t; y=y0+(y1-y0)*e; up.append((x,y-w/2)); lo.append((x,y+w/2))
            d.polygon(up+lo[::-1],fill=(*CC[i],105))
for a_,x in enumerate(xs):
    for i,(y,h_) in enumerate(pos[a_]): d.rounded_rectangle((x-16,y,x+16,y+h_),8,fill=(*CC[i],255))
wide(im,'w_circ.jpg')
f=smooth(WW,HH,380,41)*.6+smooth(WW,HH,130,42)*.28+smooth(WW,HH,40,43)*.12; b=cmap((f-.2)*1.6,['#1c4a3a','#3b7a4a','#8fb259','#dccf8a','#f3efe0']); gy,gx=np.gradient(np.asarray(Image.fromarray((f*255).astype('uint8')).filter(ImageFilter.GaussianBlur(4)),float)); sh=np.clip(1+(gx-gy)*.5,.55,1.35); wide(Image.fromarray(np.clip(b*sh[...,None],0,255).astype('uint8')),'w_land.jpg')
print('wide ok')
