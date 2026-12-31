"""KIEP 텍스처: 대형 지구의(에메랄드 바다 + 양피지 땅 + 금선), 해도(양피지). 국경선·글자 없음. 장식용 그래픽"""
import json,math,random,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
R='/srv/campus/'; O=R+'data/tex/'
def rings(g): return [p[0] for p in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates'])]
LAND=[r for f in json.load(open(R+'data/c50.json'))['features'] for r in rings(f['geometry'])]
def smooth(w,h,s,seed):
    a=np.random.RandomState(seed).rand(h//s+3,w//s+3); return np.asarray(Image.fromarray((a*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255
def fbm(w,h,s,seed,o=5): return sum(smooth(w,h,max(2,s>>i),seed+i)*.5**i for i in range(o))/sum(.5**i for i in range(o))
def mask(w,h,k=2):
    im=Image.new('L',(w*k,h*k)); d=ImageDraw.Draw(im)
    for r in LAND: d.polygon([((x+180)/360*w*k,(90-y)/180*h*k) for x,y in r],fill=255)
    return im.resize((w,h),Image.LANCZOS)
def blur(im,s): return np.asarray(im.filter(ImageFilter.GaussianBlur(s)),float)/255
RNG=[  # 주요 산맥·고원: (경위도 꺾은선, 폭(도), 높이 0..1). 실제 위치를 어림한 조형용 지형
 ([(73,36),(78,33),(84,29),(90,28.5),(96,29)],3.2,1.),([(74,38),(80,36),(88,36),(96,36),(101,34)],4.5,.82),([(80,33),(88,32),(96,33)],5,.85),([(70,40),(78,42),(86,43)],3,.62),([(86,48),(94,50),(100,50),(112,52)],3.6,.45),([(100,30),(102,26)],3.4,.6),([(112,56),(122,56),(132,56),(140,62),(150,64),(160,66)],4,.4),
 ([(45,38),(50,35),(54,31),(58,29)],3,.5),([(30,38),(36,38),(43,40)],2.8,.5),([(41,43),(47,42)],1.6,.62),([(60,34),(66,35),(71,36)],2.6,.62),([(6,45),(9,46.5),(14,47)],1.7,.62),([(-1,42.7),(2,42.5)],1.1,.42),([(20,43),(23,41),(21,38)],1.8,.34),([(20,49),(25,47),(25,45.5)],1.5,.34),([(59,52),(59,58),(60,64),(66,67)],1.8,.3),([(7,60),(12,64),(18,68)],2.4,.36),
 ([(-150,63),(-142,61),(-136,59),(-128,54),(-122,50)],3.2,.6),([(-118,52),(-114,47),(-110,43),(-107,39),(-105,35)],4,.62),([(-121,44),(-119,38),(-117,34)],2,.44),([(-108,30),(-104,24),(-99,19.5),(-93,16),(-86,13)],2.7,.46),([(-82,36),(-76,41),(-71,45)],2.2,.24),
 ([(-73,9),(-77,3),(-79,-3),(-77,-9),(-72,-14)],2.2,.74),([(-71,-15),(-68,-19),(-68,-24),(-70,-31)],3.,.95),([(-70,-33),(-71.5,-40),(-73,-48)],1.6,.58),([(-46,-15),(-43,-20),(-47,-23)],4.5,.3),([(-64,5),(-60,4)],3,.28),
 ([(-7,31.5),(-2,34),(4,35.5)],2,.42),([(37,14),(39,9),(37,6)],3.6,.66),([(36,1),(35,-3),(33,-9),(35,-14)],3.4,.48),([(29,-30),(27,-31.5),(20,-33)],2.6,.5),([(16,-13),(17,-21)],3,.34),([(17,20),(8,23)],3.4,.34),([(24,-3),(28,-12)],7,.27),([(47,-17),(46.5,-21)],1.8,.34),([(43,15),(41,20)],1.9,.44),
 ([(147,-37),(149,-33),(151,-28),(146,-20)],2.2,.28),([(128,-18),(133,-24)],6,.16),([(169,-45),(172,-42)],1.4,.5),([(134,-3.5),(140,-5),(146,-7)],1.8,.62),([(114,4),(116,1)],3,.36),([(96,4),(101,-2),(104,-4)],1.4,.4),([(107,-7),(113,-8)],1.,.4),
 ([(137,35.5),(140,38),(142.5,43)],1.4,.42),([(128.6,38.3),(127.5,41),(127,42)],1.3,.36),([(121,23.5),(121.2,24.4)],.7,.5),([(121,17),(121,16)],1.,.34),([(158,55),(160,57)],2,.42),([(-42,72),(-40,66),(-44,62)],9,.7),([(120,44),(118,40),(112,36)],3,.32),([(75,14),(76,10)],1.6,.3),([(78,20),(80,16)],5,.17),([(103,21),(107,17)],2,.32)]
def elev(lon,lat):
    """조형용 고도장 0..1 (lon -180..180, 배열)"""
    lon=np.asarray(lon,float); lat=np.asarray(lat,float); lon=(lon+180)%360-180; E=np.zeros_like(lon)
    for P,w,hh in RNG:
        best=np.full(lon.shape,1e9)
        for (x0,y0),(x1,y1) in zip(P,P[1:]):
            c=max(.25,math.cos(math.radians((y0+y1)/2))); X=lambda v:v*c; dx,dy=X(x1-x0),y1-y0; px,py=X(lon-x0),lat-y0; t=np.clip((px*dx+py*dy)/(dx*dx+dy*dy+1e-9),0,1); best=np.minimum(best,np.hypot(px-t*dx,py-t*dy))
        E=np.maximum(E,hh*np.exp(-(best/w)**2*.9))+.22*np.minimum(E,hh*np.exp(-(best/w)**2*.9))
    h,w_=lon.shape if lon.ndim==2 else (1,lon.size); n=fbm(w_,h,max(8,w_//40),77,4).reshape(lon.shape); return np.clip(E*(.72+.62*n)+.10*n,0,1.1)
def globe(w=6144,h=3072):
    L=mask(w,h); m=np.asarray(L,float)[...,None]/255; n=fbm(w,h,360,1)[...,None]; f=fbm(w,h,24,9,3)[...,None]
    lo=(np.arange(w//4)+.5)/(w//4)*360-180; la=90-(np.arange(h//4)+.5)/(h//4)*180; E=elev(*np.meshgrid(lo,la)); E=np.asarray(Image.fromarray(E.astype('f4')).resize((w,h),Image.BICUBIC),float)
    gy,gx=np.gradient(E+fbm(w,h,40,5,4)*.12*np.clip(E*3,.15,1)); sh=np.clip(1+(-gx-gy)*w/70,.45,1.5)[...,None]
    sea=np.array([8,62,54])*(.55+.7*n)+np.array([10,14,10])*(f-.5); near=blur(L,26)[...,None]; sea=sea+near*np.array([26,72,58])*.9
    land=(np.array([203,172,118])*(1-E[...,None]*.55)+np.array([128,78,38])*E[...,None]*.55)*(.72+.5*n)*sh+(f-.5)*26
    g=sea*(1-m)+land*m; e=np.abs(blur(L,1.6)-.5); c=np.clip(1-e*2.6,0,1)[...,None]; g=g*(1-c)+np.array([228,184,96])*c
    im=Image.fromarray(np.clip(g,0,255).astype('uint8')); d=ImageDraw.Draw(im,'RGBA')
    for r in(10,18,27):                                   # 해안을 따라 번지는 동판화 물결선
        q=blur(L,r); a=np.asarray(im,float); t=(np.exp(-((q-.18)/.035)**2)*(1-m[...,0])*.5)[...,None]; im=Image.fromarray(np.clip(a*(1-t)+np.array([196,168,98])*t,0,255).astype('uint8'))
    d=ImageDraw.Draw(im,'RGBA')
    for i in range(0,24): d.line((i*w/24,0,i*w/24,h),fill=(226,188,104,120),width=3)
    for i in range(1,12): d.line((0,i*h/12,w,i*h/12),fill=(226,188,104,120),width=3 if i!=6 else 9)
    for la_ in(23.44,-23.44,66.56,-66.56):
        y=(90-la_)/180*h
        for x in range(0,w,48): d.line((x,y,x+26,y),fill=(236,196,110,170),width=4)
    for x0 in range(0,w): 
        if x0%6==0: y=h/2-math.sin(x0/w*2*math.pi)*23.44/180*h; d.ellipse((x0-3,y-3,x0+3,y+3),fill=(236,196,110,150))
    im.save(O+'kiep_globe.jpg',quality=92)
def chart(w=3000,h=2000):
    """양피지 해도: 태평양 중심, 항정선과 수심선"""
    n=fbm(w,h,300,21); f=fbm(w,h,12,31,2); g=np.array([222,203,164])*(.8+.3*n)[...,None]+(f-.5)[...,None]*16; k=2; im=Image.new('L',(w*k,h*k)); d=ImageDraw.Draw(im); s=w/210
    for r in LAND:
        a=np.array(r); sh_=360 if a[:,0].mean()<-20 else 0; d.polygon([((x+sh_-60)*s*k,(h/2-(y-12)*s*1.02)*k) for x,y in r],fill=255)
    L=im.resize((w,h),Image.LANCZOS); m=np.asarray(L,float)[...,None]/255; g=g*(1-m*.42)+np.array([150,112,62])*m*.42
    for r,a_ in((8,.5),(16,.38),(26,.28),(40,.2)): q=blur(L,r); t=(np.clip(1-np.abs(q-.25)*r*1.5,0,1)*(1-m[...,0])*a_)[...,None]; g=g*(1-t)+np.array([24,92,78])*t
    c=np.clip(1-np.abs(blur(L,1.2)-.5)*2.4,0,1)[...,None]; g=g*(1-c)+np.array([58,38,20])*c; y,x=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y)); g*=(.72+.28*np.clip(e/170+n*.3-.1,0,1))[...,None]
    im=Image.fromarray(np.clip(g,0,255).astype('uint8')); d=ImageDraw.Draw(im,'RGBA')
    for cx,cy in((w*.43,h*.56),(w*.72,h*.7),(w*.18,h*.74)):
        for i in range(32): a=i*math.pi/16; d.line((cx,cy,cx+3000*math.cos(a),cy+3000*math.sin(a)),fill=(110,60,30,46 if i%2 else 84),width=2)
        for i in range(16): a=i*math.pi/8; r=(120,46,76,46)[i%4]*(1 if i%4==0 else .9); b=.16; d.polygon([(cx+r*math.sin(a),cy-r*math.cos(a)),(cx+26*math.sin(a+b*2),cy-26*math.cos(a+b*2)),(cx+26*math.sin(a-b*2),cy-26*math.cos(a-b*2))],fill=(20,80,66,220) if i%2==0 else (160,110,40,220))
        d.ellipse((cx-14,cy-14,cx+14,cy+14),fill=(186,138,60,255))
    r=random.Random(4)
    for i in range(16):
        x0,y0,x1,y1=[r.uniform(.1,.9)*v for v in(w,h,w,h)]; P=[(x0+(x1-x0)*t+math.sin(t*3.1)*(y1-y0)*.2,y0+(y1-y0)*t-math.sin(t*3.1)*(x1-x0)*.12) for t in np.linspace(0,1,70)]
        for a,b in list(zip(P,P[1:]))[::2]: d.line((*a,*b),fill=(150,40,28,150),width=4)
    for i,q in enumerate((30,44,86)): d.rectangle((q,q,w-q,h-q),outline=(70,46,22,230),width=(6,2,3)[i])
    for i in range(0,60,2): a=86+(w-172)*i/60; b=a+(w-172)/60; [d.rectangle((a,y0,b,y0+42),fill=(70,46,22,200)) for y0 in(44,h-86)]
    im.save(O+'kiep_chart.jpg',quality=92)
AT=[(-14,44,34,70.5),(70,138,14,56),(121,149,27.5,47.5),(92,180,-48,25),(60,100,3,38),(-24,64,-37,40)]     # 지도책 펼침면: 유럽, 중국, 일본·동아시아, 동남아·대양주, 인도·남아시아, 아프리카·중동 (서,동,남,북)
def atlas(w=1400,h=1190):
    """펼친 지도책 여섯 권의 지면: 상아색 바다 + 짙은 옥색 땅 + 금빛 해안. 경계선·글자 없음"""
    k=2; X,Y=np.meshgrid(np.arange(w),np.arange(h))
    for i,(x0,x1,y0,y1) in enumerate(AT):
        c=math.cos(math.radians((y0+y1)/2)); s=max(w/((x1-x0)*c),h/(y1-y0)); cx,cy=(x0+x1)/2,(y0+y1)/2; P=lambda x,y:((w/2+(x-cx)*c*s),(h/2-(y-cy)*s)); im=Image.new('L',(w*k,h*k)); d=ImageDraw.Draw(im)
        for r in LAND: d.polygon([tuple(v*k for v in P(x,y)) for x,y in r],fill=255)
        L=im.resize((w,h),Image.LANCZOS); m=np.asarray(L,float)[...,None]/255; n=fbm(w,h,160,300+i,4)[...,None]; E=elev((X-w/2)/(c*s)+cx,cy-(Y-h/2)/s)[...,None]
        g=np.array([236,222,190])*(.9+.16*n); e=blur(L,16)[...,None]; g=g*(1-e*.34)+np.array([150,176,150])*e*.34; g=g*(1-m)+(np.array([30,92,74])*(1-E*.8)+np.array([206,164,96])*E*.8)*(.8+.4*n)*m
        q=np.clip(1-np.abs(blur(L,1.6)-.5)*2.4,0,1)[...,None]; g=g*(1-q)+np.array([176,132,66])*q; g=g*(1-.42*np.exp(-np.abs(X-w/2)/34.))[...,None]; im=Image.fromarray(np.clip(g,0,255).astype('uint8')); d=ImageDraw.Draw(im,'RGBA')
        st=next(v for v in(5,10,15,20) if (x1-x0)/v<8)
        for a in range(-180,181,st): u=P(a,0)[0]; d.line((u,40,u,h-40),fill=(120,84,40,70),width=2)
        for a in range(-90,91,st): u=P(0,a)[1]; d.line((40,u,w-40,u),fill=(120,84,40,70),width=2)
        for a,b in((0,w//2),(w//2,w)): d.rectangle((a+34,34,b-34,h-34),outline=(120,84,40,220),width=5)
        im.save(O+f'kiep_at{i}.jpg',quality=92)
if __name__=='__main__': sys.path.insert(0,R+'blender'); [globals()[f]() for f in(sys.argv[1:] or('globe','chart','atlas'))]; print('ok')
