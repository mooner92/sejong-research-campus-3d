"""국가기후위기적응센터(별관 5층) 그림. 전부 계산과 CC0 하늘(assets/ph/hdri)로 만든다. 실행: python tex_kaccc.py
kaccc_sky : 휜 수조 뒤판(왼쪽=도시의 달아오른 하늘과 능선, 오른쪽=비구름과 깊은 바다). 가로 14.3 m x 세로 2.5 m
kaccc_heat: 열화상 바닥에 남은 발자국과 휠체어 바퀴 자국의 온기(회색조). 바닥 x 18.4~35.7, y .6~11.36"""
import sys,os,math; sys.path.insert(0,'/srv/campus/blender')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
R='/srv/campus/'; O=R+'data/tex/'; OUT=os.environ.get('TEX_OUT',O)
def rs(a,w,h,m=Image.BICUBIC):
    return np.stack([np.asarray(Image.fromarray(a[...,i].astype('f4')).resize((w,h),m)) for i in range(a.shape[-1])],-1) if a.ndim==3 else np.asarray(Image.fromarray(a.astype('f4')).resize((w,h),m))
def fbm(w,h,sx,sy,seed,o=6,g=.55):
    q=np.random.RandomState(seed); a=np.zeros((h,w),'f4'); k=1.; t=0
    for i in range(o):
        gx,gy=max(2,int(w/sx*2**i)+3),max(2,int(h/sy*2**i)+3); a+=k*rs(q.rand(gy,gx),w,h); t+=k; k*=g
    return a/t
def gb(a,r): h,w=a.shape; k=max(1,int(r)); return rs(np.asarray(Image.fromarray(a.astype('f4')).resize((max(2,w//k),max(2,h//k)),Image.BOX)),w,h)
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def col(h): return np.array([int(h[i:i+2],16)/255 for i in(1,3,5)],'f4')
def ramp(x,st):
    x=np.clip(x,0,1); return np.stack([np.interp(x,[s[0] for s in st],[col(s[1])[i] for s in st]) for i in range(3)],-1).astype('f4')
def hdr(name,az0,az1,el0,el1,w,h):
    """하늘 사진에서 방위(0~1)와 고도(도) 구간을 잘라 밝기와 색을 돌려준다"""
    import bpy; im=bpy.data.images.load(f'{R}assets/ph/hdri/{name}.hdr'); W,H=im.size; a=np.empty(W*H*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(H,W,4)[::-1,:,:3]; bpy.data.images.remove(im)
    y0,y1=int(H*(.5-el1/180)),int(H*(.5-el0/180)); x=np.arange(int(W*az0),int(W*az1))%W; return rs(a[y0:y1][:,x],w,h)
def sky(W=5120,H=896):
    u=np.linspace(0,1,W,dtype='f4')[None]; v=np.linspace(1,0,H,dtype='f4')[:,None]; z=.5+2.5*v; ug=.483      # ug: 수문 자리
    # 도시 쪽: 해 진 뒤 달아오른 구름
    a=hdr('belfast_sunset_puresky',.48,.80,1.2,27,W,H); L=np.log2(a@np.array([.3,.6,.1],'f4')+1e-4); lo,hi=np.percentile(L,3),np.percentile(L,97); L=np.clip((L-lo)/(hi-lo),0,1); det=L-gb(L,90); hot=np.exp(-((u-.25)/.29)**2)*np.exp(-np.clip(v-.42,0,None)/.34)
    t=np.clip(.15+.80*hot+det*1.9*(.35+.8*hot)+.10*(fbm(W,H,900,90,3)-.5),0,1); c=ramp(t,[(0,'#170b22'),(.16,'#3a1734'),(.32,'#7d2c30'),(.48,'#c4541f'),(.64,'#ef8a2c'),(.82,'#ffbd62'),(1,'#ffe6b0')])
    # 능선 다섯 겹: 멀수록 하늘색에 묻힌다
    x=u[0]*W
    for i,(base,amp,cc,k) in enumerate([(.50,.13,'#e8702c',.45),(.455,.12,'#bb4a26',.62),(.405,.11,'#7d2c26',.78),(.355,.09,'#451b22',.9),(.31,.06,'#1f0f18',.96)]):
        n=fbm(W,8,W/(2.2+i*1.1),8,40+i,7,.5)[3]; r=base+(n-.5)*amp*2.6; m=np.clip((r[None]-v)*H/1.6,0,1); d=np.clip((r[None]-v)/.10,0,1); q=col(cc)[None,None]*(1-.0*d[...,None])+col('#ff9a4a')[None,None]*(d*.10*(1-i*.17))[...,None]; c=c*(1-m[...,None]*k)+q*(m*k)[...,None]
    # 바다 쪽: 비구름
    b=hdr('belfast_sunset_puresky',.02,.44,2,34,W,H); B=np.log2(b@np.array([.3,.6,.1],'f4')+1e-4); B=np.clip((B-np.percentile(B,2))/(np.percentile(B,98)-np.percentile(B,2)),0,1); big=fbm(W,H,1500,420,9,6,.55); s=np.clip(.52*B+.75*(big-.32),0,1); gl=np.exp(-((z-2.16)/.20)**2)*(.35+.65*np.exp(-((u-.70)/.17)**2))
    st=ramp(np.clip(s*.86+gl*.42,0,1),[(0,'#04090f'),(.25,'#0d1b26'),(.5,'#2a4350'),(.72,'#5d8088'),(.9,'#a9cfcf'),(1,'#e6fbf4')])
    y,xx=np.mgrid[0:H,0:W].astype('f4'); rn=fbm(W,H,26,900,12,3,.6); sh=np.take_along_axis(rn,((xx+y*.24).astype(int)%W),1); st=st*(1+.55*(sh-.5)*sm(z,2.9,2.2))[...,None]
    # 물속: 깊이, 빛기둥, 물결 그물 빛
    d=(2.06-z)/1.56; deep=ramp(np.clip(d,0,1),[(0,'#8ff5e6'),(.06,'#36cfc8'),(.20,'#0f939f'),(.42,'#04596e'),(.70,'#012c42'),(1,'#011422')])
    ry=fbm(W+400,H,95,4000,21,5,.66); ry=np.take_along_axis(ry,np.clip((xx+(y-H*.38)*.30+90).astype(int),0,W+399),1); ry=np.clip((ry-.47)/.30,0,1)**1.7; deep=deep*(1+1.15*(ry*np.exp(-np.clip(d,0,None)/.42))[...,None])
    def web(s0,seed):                                       # 가장 가까운 점과 두 번째 점의 거리 차 → 그물
        q=np.random.RandomState(seed); w2,h2=W//2,H//2; Y,X=np.mgrid[0:h2,0:w2].astype('f4'); wx=(fbm(w2,h2,120,60,seed+1)-.5)*70; wy=(fbm(w2,h2,120,60,seed+2)-.5)*40; X=X+wx; Y=(Y+wy)*1.9; gx,gy=int(w2/s0)+3,int(h2*1.9/s0)+3; P=(np.stack(np.meshgrid(np.arange(-1,gx),np.arange(-1,gy)),-1)+q.rand(gy+1,gx+1,2)*.95)*s0; ci=(X/s0).astype(int)+1; cj=(Y/s0).astype(int)+1; D=[]
        for i in(-1,0,1):
            for j in(-1,0,1): p=P[np.clip(cj+j,0,gy),np.clip(ci+i,0,gx)]; D.append(np.hypot(p[...,0]-X,p[...,1]-Y))
        D=np.sort(np.stack(D),0); return rs(np.exp(-(D[1]-D[0])/(s0*.075)),W,H)
    deep=deep+(col('#7ff0de')[None,None]*((gb(web(46,5),3)*.13+gb(web(27,8),2)*.06)*np.exp(-np.clip(d,0,None)/.34))[...,None])
    wl=sm(z,2.10,2.02); sea=st*(1-wl[...,None])+deep*wl[...,None]
    k=sm(u,ug-.090,ug+.015); k=np.clip(k+(big-.5)*1.1*k*(1-k)*4*.6,0,1)
    # 물속은 수문 두께 뒤에서 딱 바뀐다: 수문이 휜 만큼 경계도 휜다(수치는 inst_kaccc.py 의 수문 단면). 물 위 하늘만 부드럽게 섞인다
    RG,f0=1.12,math.radians(-50); sc,zc=-RG*math.cos(f0),.95-RG*math.sin(f0); sg=sc+RG*np.cos(np.maximum(np.arcsin(np.clip((z-zc)/RG,-1,1)),f0)); kw=sm(u,ug-(sg+.10)/12.74-.005,ug-(sg+.10)/12.74+.005); wk=sm(z,2.10,2.02); k=k*(1-wk)+kw*wk; o=c*(1-k[...,None])+sea*k[...,None]; o=o*(1-.35*sm(u,.93,1.0)*(z>2.05))[...,None]
    o=np.clip(o+(np.random.RandomState(1).rand(H,W,1)-.5)/110,0,1); Image.fromarray((o*255+.5).astype('u1')).save(OUT+'kaccc_sky.jpg.part',format='JPEG',quality=94); os.replace(OUT+'kaccc_sky.jpg.part',OUT+'kaccc_sky.jpg')
def foot(d,x,y,a,l,S,v):
    """발자국 하나: 앞볼, 뒤꿈치, 잇는 부분"""
    c,s=math.cos(a),math.sin(a); T=lambda p,q:((x+p*c-q*s)*S,(y+p*s+q*c)*S); L=[]
    for t in np.linspace(0,1,26):
        w=np.interp(t,[0,.06,.18,.42,.62,.80,.93,1],[.018,.029,.034,.024,.036,.046,.036,.014]); off=np.interp(t,[0,.4,.7,1],[0,.006,0,-.010])*l; L.append((t,w,off))
    p=[T((t-.5)*.275,o+w) for t,w,o in L]+[T((t-.5)*.275,o-w) for t,w,o in L[::-1]]; d.polygon(p,fill=int(v*255))
def heat(X0=18.4,X1=35.7,Y0=.6,Y1=11.36,S=230):
    W,H=int((X1-X0)*S),int((Y1-Y0)*S); im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); rng=np.random.RandomState(4)
    def trail(P,v0,v1,st=.62):
        P=np.array(P,'f8'); t=np.linspace(0,1,len(P)); q=np.linspace(0,1,400); C=np.stack([np.interp(q,t,P[:,0]),np.interp(q,t,P[:,1])],-1)
        for _ in range(60): C[1:-1]=(C[:-2]+C[2:]+2*C[1:-1])/4
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]); n=int(L[-1]/st)
        for i in range(n+1):
            s=i*st; p=np.array([np.interp(s,L,C[:,k]) for k in(0,1)]); g=np.array([np.interp(min(s+.05,L[-1]),L,C[:,k])-np.interp(max(s-.05,0),L,C[:,k]) for k in(0,1)]); a=math.atan2(g[1],g[0]); l=1 if i%2 else -1; p=p+np.array([-math.sin(a),math.cos(a)])*l*.095; foot(d,p[0]-X0,p[1]-Y0,a+l*.12+rng.uniform(-.05,.05),l,S,v0+(v1-v0)*i/max(n,1))
    trail([(22.0,11.3),(23.4,9.9),(25.0,8.5),(26.4,7.3)],.62,1.); trail([(28.6,11.3),(27.6,10.2),(26.6,8.9),(26.2,8.0)],.55,.95); trail([(19.4,9.4),(21.6,8.6),(23.6,8.1),(25.6,7.9)],.55,.9)
    im2=Image.new('L',(W,H)); e=ImageDraw.Draw(im2); q=np.linspace(0,1,200); C=np.stack([np.interp(q,[0,.4,.75,1],[30.2,29.3,28.35,27.68]),np.interp(q,[0,.4,.75,1],[11.3,10.35,9.78,9.15])],-1)
    for _ in range(300): C[1:-1]=(C[:-2]+C[2:]+2*C[1:-1])/4
    g=np.gradient(C,axis=0); g/=np.linalg.norm(g,axis=1)[:,None]
    for sd in(-1,1): e.line([tuple((c+np.array([-h[1],h[0]])*sd*.28-[X0,Y0])*S) for c,h in zip(C,g)],fill=150,width=int(.035*S))
    a=np.maximum(np.asarray(im.filter(ImageFilter.GaussianBlur(4)),'f4'),np.asarray(im2.filter(ImageFilter.GaussianBlur(5)),'f4')); b=np.asarray(im.filter(ImageFilter.GaussianBlur(26)),'f4'); o=np.clip(a*.92+b*.55,0,255)[::-1]; Image.fromarray(o.astype('u1')).save(OUT+'kaccc_heat.png')
if __name__=='__main__':
    for k in(sys.argv[1:] or['sky','heat']): globals()[k](); print(k)
