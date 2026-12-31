"""한국개발연구원(KDI) 내부에 쓰는 그림과 지형: 검은 화강석, 새벽 수평선, 북쪽 산악 지형(지어낸 땅). python tex_kdi.py [stone|dawn|terr]
지형: 하천 침식 계산으로 능선과 골짜기를 깎는다(실제 지형이 아니다). 결과는 data/tex/kdi_terr.npz(높이, 강, 불빛 자리)와 kdi_terr_*.png"""
import os,math,random,sys,ctypes,subprocess,tempfile
import numpy as np
OUT='/srv/campus/data/tex/'
# ---------------- 촬영 창의 길: 세 줄을 훑고 불이 꺼진 채 처음 자리로 돌아간다. s: 이야기 시각(초), T=12
TX0,TX1,TY0,TY1=40.0,47.2,4.2,10.5; FX,FY=2.4,2.1; GO,END_,BACK,SCAN_T=.15,8.75,11.75,12.
def _path():
    xa,xb=TX0+FX/2,TX1-FX/2; Y=[TY1-FY*(i+.5) for i in range(3)]; r=.42; P=[(xb,Y[0])]
    def arc(cx,cy,a0,a1): P.extend((cx+r*math.cos(a),cy+r*math.sin(a)) for a in np.linspace(a0,a1,13))
    arc(xa+r,Y[0]-r,math.pi/2,math.pi); arc(xa+r,Y[1]+r,-math.pi,-math.pi/2); arc(xb-r,Y[1]-r,math.pi/2,0); arc(xb-r,Y[2]+r,0,-math.pi/2); P.append((xa,Y[2])); P=np.array(P); w=np.interp((P[1:,1]+P[:-1,1])/2,[Y[2],Y[0]],[.84,1.20]); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)*w)]); return P,L          # 가까운 줄은 조금 천천히
P_,L_=_path()
def ramp(u,k=.10):
    """처음과 끝만 천천히(가속 구간 k)인 0→1"""
    u=min(max(u,0.),1.); v=1/(1-k)
    if u<k: return v*(u*u/(2*k)+0) if k else u
    if u>1-k: w=1-u; return 1-v*w*w/(2*k)
    return v*(u-k/2)
def scan(s):
    """빛 머리의 자리(x,y)와 밝기 0..1"""
    s=s%SCAN_T; sm=lambda u:(lambda u:u*u*(3-2*u))(min(max(u,0.),1.))
    if s<=END_: l=ramp((s-GO)/(END_-GO),.07)*L_[-1]; p=(float(np.interp(l,L_,P_[:,0])),float(np.interp(l,L_,P_[:,1])))
    else: k=ramp((s-END_-.15)/(BACK-END_-.15),.18); a,b=P_[-1],P_[0]; p=(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)
    return p,sm(s/.45)*(1-sm((s-END_+.05)/.55))
def passed(x,y):
    """그 자리를 촬영 창이 다 지나간 시각"""
    t=0.; last=.6
    for s in np.arange(0,END_+.6,.02):
        (px,py),_=scan(s)
        if abs(px-x)<FX/2+.02 and abs(py-y)<FY/2+.02: last=s
    return last
# ---------------- 도구
def fnoise(h,w,beta,seed,lo=0.,hi=1e9):
    """이어지는(타일) 무늬 잡음: 파워 스펙트럼 1/f^beta"""
    r=np.random.default_rng(seed); f=np.hypot(np.fft.fftfreq(h)[:,None]*h,np.fft.rfftfreq(w)[None]*w); a=np.where(f>0,f+1e-9,1)**(-beta/2); a[(f<lo)|(f>hi)]=0; q=np.fft.irfft2(np.fft.rfft2(r.standard_normal((h,w)))*a,s=(h,w)); return (q-q.mean())/q.std()
def blur(a,s,pad=True):
    n=int(s*4)+1 if pad else 0; b=np.pad(a,n,'reflect') if n else a; h,w=b.shape; g=np.exp(-2*(math.pi*s)**2*(np.fft.fftfreq(h)[:,None]**2+np.fft.rfftfreq(w)[None]**2)); b=np.fft.irfft2(np.fft.rfft2(b)*g,s=(h,w)); return b[n:-n,n:-n] if n else b
st=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
# ---------------- 검은 화강석(2048px = 1.6 m)
def stone():
    from PIL import Image
    n=2048; a=fnoise(n,n,1.2,1,90,520); b=fnoise(n,n,1.,2,160,900); c=fnoise(n,n,2.2,3,3,60); d=fnoise(n,n,.6,4,260,1000); k=np.zeros((n,n,3)); g=np.array([15.,16,19])
    k+=g*(1+.25*c[...,None]); m=st(a,.55,1.0)[...,None]; k=k*(1-m)+np.array([34.,36,41])*m*(1+.2*c[...,None]); m=st(b+a*.35,1.75,2.15)[...,None]; k=k*(1-m)+np.array([74.,76,82])*m; m=st(d+.25*b,3.05,3.35)[...,None]; k=k*(1-m)+np.array([186.,152,96])*m; m=st(-a,.9,1.5)[...,None]; k*=1-.55*m
    Image.fromarray(np.clip(k,0,255).astype('uint8')).save(OUT+'kdi_gran.jpg',quality=93); print('화강석',k.mean())
# ---------------- 새벽 수평선(전망)
def dawn():
    from PIL import Image
    h,w=1100,3400; v=np.linspace(1,0,h)[:,None]; u=np.linspace(0,1,w)[None]; hz=.235                       # v=0 아래
    S=[(0,(255,196,112)),(.025,(250,176,104)),(.075,(214,142,104)),(.16,(136,110,122)),(.30,(66,80,122)),(.52,(28,46,92)),(.765,(12,24,58))]; y=np.clip(v-hz,0,1); sky=np.stack([np.interp(y,[a for a,_ in S],[c[i] for _,c in S]) for i in range(3)],-1)*np.ones((1,w,1))
    sun=np.exp(-((u-.40)/.24)**2); sky*=(.50+.62*sun)[...,None]; q=fnoise(h,w,2.6,5,2,300); q=blur(np.roll(q,0),2); 
    band=np.zeros((h,w))
    for i,(c,a,sd) in enumerate(((.05,.30,.008),(.095,.22,.014),(.17,.16,.022),(.27,.10,.035))): f=np.interp(np.arange(w),np.linspace(0,w,40),np.random.default_rng(i).standard_normal(40)); f=np.convolve(np.pad(f,200,'edge'),np.ones(401)/401,'valid')*.012; band+=a*np.exp(-((v-hz-c-f[None])/sd)**2)*np.clip(.6+.5*q,0,1.4)
    sky=sky*(1-band[...,None]*.55)+np.array([92,84,110.])*band[...,None]*.30*(.5+.7*sun)[...,None]
    dp=np.clip(hz-v,0,1)/hz; sea=np.stack([np.interp(dp,[0,.08,.3,1],[c[i] for c in((150,118,96),(74,74,98),(26,40,78),(9,17,40))]) for i in range(3)],-1)*np.ones((1,w,1)); r=fnoise(h,w,1.6,9,4,900); r=blur(r,1.2); rr=np.repeat(r[:,::12],12,1)[:,:w]; k=np.convolve(np.ones(24)/24,[1]); rr=np.apply_along_axis(lambda z:np.convolve(np.pad(z,24,'edge'),np.ones(49)/49,'valid'),1,rr); sea*=(.62+.55*sun)[...,None]; gl=st(rr,.25,1.5)*np.exp(-((u-.40)/(.03+.13*dp))**2)*(1-.55*dp); sea+=np.array([255,186,112.])*gl[...,None]*.85
    m=st(v,hz-.0015,hz+.0015)[...,None]; o=sky*m+sea*(1-m); o+=np.random.default_rng(3).uniform(-1.2,1.2,o.shape); Image.fromarray(np.clip(o,0,255).astype('uint8')).save(OUT+'kdi_dawn.jpg',quality=95); print('새벽')
# ---------------- 산악 지형
C_=r'''
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float h;int i;}N; static N*H; static int n;
static void push(float h,int i){int k=n++;while(k){int p=(k-1)/2;if(H[p].h<=h)break;H[k]=H[p];k=p;}H[k].h=h;H[k].i=i;}
static N pop(){N r=H[0],l=H[--n];int k=0;for(;;){int c=2*k+1;if(c>=n)break;if(c+1<n&&H[c+1].h<H[c].h)c++;if(H[c].h>=l.h)break;H[k]=H[c];k=c;}H[k]=l;return r;}
/* 물길 침식: 바다(sea) 에서 거슬러 올라가며 받는 칸을 정하고(웅덩이는 넘쳐흐른다), 암시적으로 깎는다 */
void erode(float*h,const float*U,const float*kn,const unsigned char*sea,float*A,int*rec,int W,int Ht,int it,float K,float m,float D,float talus){
 int S=W*Ht;H=malloc(sizeof(N)*(S*2+8));int*ord=malloc(S*4);unsigned char*seen=malloc(S);float*t=malloc(S*4);int*pos=malloc(S*4);int dx[8]={1,-1,0,0,1,1,-1,-1},dy[8]={0,0,1,-1,1,-1,1,-1};float dl[8]={1,1,1,1,1.41421356f,1.41421356f,1.41421356f,1.41421356f};
 for(int q=0;q<it;q++){
  for(int i=0;i<S;i++)if(!sea[i])h[i]+=U[i];
  memset(seen,0,S);n=0;int c=0;for(int i=0;i<S;i++)if(sea[i]){rec[i]=i;seen[i]=1;push(h[i],i);}
  while(n){N p=pop();pos[p.i]=c;ord[c++]=p.i;int x=p.i%W,y=p.i/W;for(int k=0;k<8;k++){int a=x+dx[k],b=y+dy[k];if(a<0||b<0||a>=W||b>=Ht)continue;int j=b*W+a;if(seen[j])continue;seen[j]=1;rec[j]=p.i;push(h[j]>p.h?h[j]:p.h+1e-5f,j);}}
  /* 가장 가파른 이웃으로 */
  for(int i=0;i<S;i++)if(!sea[i]){int x=i%W,y=i/W;float bs=0;int bj=-1;for(int k=0;k<8;k++){int a=x+dx[k],b=y+dy[k];if(a<0||b<0||a>=W||b>=Ht)continue;int j=b*W+a;float s=(h[i]-h[j])/dl[k];if(s>bs&&pos[j]<pos[i]){bs=s;bj=j;}}if(bj>=0&&h[rec[i]]<h[i])rec[i]=bj;}
  for(int i=0;i<S;i++)A[i]=1;for(int k=c-1;k>=0;k--){int i=ord[k];if(rec[i]!=i)A[rec[i]]+=A[i];}
  for(int k=0;k<c;k++){int i=ord[k],r=rec[i];if(r==i)continue;int d=abs(i%W-r%W)+abs(i/W-r/W);float L=d>1?1.41421356f:1;float f=K*kn[i]*powf(A[i],m)/L;float v=(h[i]+f*h[r])/(1+f);if(v<h[i])h[i]=v;{float tl=talus*(.55+.45*kn[i]);if((h[i]-h[r])/L>tl)h[i]=h[r]+tl*L;}}
  memcpy(t,h,S*4);for(int y=1;y<Ht-1;y++)for(int x=1;x<W-1;x++){int i=y*W+x;if(!sea[i])h[i]=t[i]+D*(t[i-1]+t[i+1]+t[i-W]+t[i+W]-4*t[i]);}
 }
 free(H);free(ord);free(seen);free(t);free(pos);}
'''
def terr():
    from PIL import Image
    d=tempfile.mkdtemp(); open(d+'/e.c','w').write(C_); subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',d+'/e.so',d+'/e.c','-lm'],check=True); E=ctypes.CDLL(d+'/e.so'); q=100; W,Hh=int(round((TX1-TX0)*q)),int(round((TY1-TY0)*q)); f=lambda a,t:a.ctypes.data_as(ctypes.POINTER(t))
    x=(np.arange(W)+.5)/W; y=(np.arange(Hh)+.5)/Hh; 
    def fit(a,n): return a[:n[0],:n[1]]
    def up(a,k):                                                                                            # 부드럽게 k 배로 늘리기
        H0,W0=a.shape; yi=(np.arange(H0*k)+.5)/k-.5; xi=(np.arange(W0*k)+.5)/k-.5; b=np.stack([np.interp(yi,np.arange(H0),a[:,i]) for i in range(W0)],1); b=np.stack([np.interp(xi,np.arange(W0),b[j]) for j in range(H0*k)],0); return blur(b,k*.5)
    def run(h,U,sea,it,K,D,ta,seed):
        hh,ww=h.shape; kn=np.exp(.38*fit(fnoise(1024,1024,1.6,seed,12,400),(hh,ww))+.25*np.random.default_rng(seed).standard_normal((hh,ww))).clip(.3,3).astype('f4').copy(); h=h.astype('f4').copy(); U=U.astype('f4').copy(); s=sea.astype('u1').copy(); A=np.zeros((hh,ww),'f4'); rec=np.zeros((hh,ww),'i4'); g=ctypes.c_float
        E.erode(f(h,g),f(U,g),f(kn,g),f(s,ctypes.c_ubyte),f(A,g),f(rec,ctypes.c_int),ww,hh,it,g(K),g(.46),g(D),g(ta)); return h,A,rec
    k3=3; W3,H3=W//k3,Hh//k3; X3,Y3=np.meshgrid((np.arange(W3)+.5)/W3,(np.arange(H3)+.5)/H3)                # x: 멀어지는 쪽, y=1 이 통로 쪽(가까운 쪽)
    n1=fit(fnoise(512,512,3.2,21,2,40),(H3,W3)); cl=X3*.56+(1-Y3)*.52+.040*n1; sea3=cl<.185
    C=np.array(VALLEY); tt=np.linspace(0,1,len(C)); t_=np.linspace(0,1,200); C=np.stack([np.interp(t_,tt,C[:,i]) for i in(0,1)],1); C=np.stack([np.convolve(np.pad(C[:,i],15,'edge'),np.ones(31)/31,'valid') for i in(0,1)],1); dv=np.min(np.hypot(X3[...,None]*W3/H3-C[:,0]*W3/H3,Y3[...,None]-C[:,1]),-1)
    U=st(cl,.19,.80)**1.1*(1+.30*fit(fnoise(512,512,3.,33,2,24),(H3,W3)))*(1-.72*np.exp(-(dv/.062)**2)); U=np.clip(U,.03,None)*.34
    h=cl*60+np.random.default_rng(2).random((H3,W3))*2+dv*25; h[sea3]=0; h,A,rec=run(h,U,sea3,700,.034,.17,1.25,5); print('성긴 침식',h.max(),A.max()/A.size)
    h=up(h*k3,k3); X,Y=np.meshgrid(x,y); sea=up(sea3*1.,k3)>.5; h=np.maximum(h,.05)+(fit(fnoise(1024,1024,2.2,8,30,300),(Hh,W))*1.1); h[sea]=0; h[~sea]=np.maximum(h[~sea],.05); h,A,rec=run(h,up(U,k3),sea,46,.0165,.16,1.35,6)
    print('침식',h.max(),'가장 큰 유역',A.max()/A.size); h=h/np.percentile(h,99.9); h=HMAX*np.clip(h,0,1.15)**1.02
    # 큰 강: 유역이 넓은 물길을 따라 골짜기 바닥을 넓힌다
    A[sea]=0; riv=A>2600; js,is_=np.where(riv); h0=h.copy(); ws=[]
    for j,i in zip(js,is_):
        w=1.0+4.6*min(1,(A[j,i]/60000.))**.5; r=int(w*3.2+4); ja,jb,ia,ib=max(0,j-r),min(Hh,j+r+1),max(0,i-r),min(W,i+r+1); dd=np.hypot(np.arange(ja,jb)[:,None]-j,np.arange(ia,ib)[None]-i); v=h0[j,i]-.012+.0105*np.maximum(0,dd-w)**1.25; h[ja:jb,ia:ib]=np.minimum(h[ja:jb,ia:ib],v)
    wat=np.zeros((Hh,W)); 
    for j,i in zip(js,is_):
        w=.5+2.4*min(1,(A[j,i]/60000.))**.5; r=int(w+2); ja,jb,ia,ib=max(0,j-r),min(Hh,j+r+1),max(0,i-r),min(W,i+r+1); dd=np.hypot(np.arange(ja,jb)[:,None]-j,np.arange(ia,ib)[None]-i); wat[ja:jb,ia:ib]=np.maximum(wat[ja:jb,ia:ib],np.clip(w+.5-dd,0,1))
    # 본류를 바다에서 거슬러 오른다
    R=rec.ravel(); Af=A.ravel(); don={}; ss=sea.ravel(); cur=int(Af.argmax()); down=[]
    for a in np.where(riv.ravel())[0]: don.setdefault(int(R[a]),[]).append(int(a))
    while not ss[cur] and R[cur]!=cur: down.append(cur); cur=int(R[cur])
    path=down[::-1]; cur=down[0]
    while cur in don:
        c=[a for a in don[cur] if a!=cur]
        if not c: break
        cur=max(c,key=lambda a:Af[a]); path.append(cur)
    P=np.array([(a%W,a//W) for a in path if a>=0],float); print('본류 길이',len(P),'시작',P[0],'끝',P[-1])
    # 댐: 본류 중간. 위쪽 골짜기에 물이 찬다
    at=lambda p:h[int(np.clip(p[1],0,Hh-1)),int(np.clip(p[0],0,W-1))]; best=None
    for k in range(int(len(P)*DAM[0]),int(len(P)*DAM[1])):
        a=P[k]; t=P[min(len(P)-1,k+16)]-P[max(0,k-16)]; t/=np.linalg.norm(t); nn=np.array([-t[1],t[0]]); z0=at(a); top=z0+DTOP; ext=[]
        for sg in(1,-1):
            l=0
            while l<90 and at(a+nn*sg*l)<top: l+=1
            ext.append(l+3)
        c=abs(sum(ext)-52)+.6*abs(ext[0]-ext[1])+14*t[1]
        if best is None or c<best[0]: best=(c,a,t,nn,z0,top,ext)
    _,a,t,nn,z0,top,ext=best
    JJ,II=np.mgrid[0:Hh,0:W]; al=(II-a[0])*t[0]+(JJ-a[1])*t[1]; ac=(II-a[0])*nn[0]+(JJ-a[1])*nn[1]; wall=(np.abs(al)<1.8)&(ac<ext[0]+2)&(ac>-ext[1]-2); lev=top-.03; st_=[(int(a[1]+t[1]*4),int(a[0]+t[0]*4))]; res=np.zeros((Hh,W),bool)
    while st_:
        j,i=st_.pop()
        if j<0 or i<0 or j>=Hh or i>=W or res[j,i] or wall[j,i] or h[j,i]>=lev or al[j,i]<-2: continue
        res[j,i]=True; st_+=[(j+1,i),(j-1,i),(j,i+1),(j,i-1)]
    print('댐',a,'폭',ext,'높이',z0,top,'저수지 칸',res.sum()); h[res]=lev; wat=np.maximum(wat,blur(res*1.,.8)*res)
    # 간척지: 바닷가의 곧은 둑과 네모난 논
    cx,cy,PU,PV,dg=POLD; ang=math.radians(dg); u=((X*W-cx*W)*math.cos(ang)+(Y*Hh-cy*Hh)*math.sin(ang))/q; v=(-(X*W-cx*W)*math.sin(ang)+(Y*Hh-cy*Hh)*math.cos(ang))/q; low=h<.085; cut=PV-.16*st(u,-.2,PU)-.05*np.sin(u*3.1); ins=(np.abs(u)<PU)&(v>-PV)&(v<cut); pol=ins&low; ru=np.floor(v/.115); uu_=u+.07*(ru%2)+.03*np.sin(ru*2.1); gu,gv=np.abs((uu_/.20)%1-.5)*.20,np.abs((v/.115)%1-.5)*.115; can=np.abs(np.abs(u-.10)-.0)<.011
    edge=((np.abs(v-cut)<.012)&(np.abs(u)<PU+.012)|((np.abs(np.abs(u)-PU)<.012)&(v<cut+.012)&(v>-PV)))&low; bund=((.10-gu<.0045)|(.0575-gv<.004))&~can; par=(np.sin(np.floor(uu_/.20)*12.9898+ru*78.233)*43758.5453)%1
    h[pol]=.007; h[pol&bund]=.0105; h[pol&can]=.003; h[edge]=.020; sea2=sea&~pol&~edge; h[sea2]=0.; wat[pol|edge]=0; wat[pol&can]=1.
    # 굴곡: 튀어나온 능선은 손때로 닳아 놋쇠빛이 난다
    cv=(h-blur(h,2.2))*90+(h-blur(h,7))*26+(h-blur(h,22))*5; cv[sea2|res]=0; bur=st(cv,.35,2.1); bur=np.where(pol,.05+.26*par**2,bur); bur=np.maximum(bur,(pol&bund)*.40); bur=np.maximum(bur,edge*.95); rgb=np.stack([bur,np.clip(np.maximum(wat,sea2*1.),0,1),st(-cv,.2,2.)],-1); 
    # 사람 사는 자리: 강가의 완만한 곳
    gy,gx=np.gradient(h); sl=blur(np.hypot(gx,gy)*q,2); rn=random.Random(7); near=blur(riv*1.,16); ok=(sl<.30)&~sea2&~res&(h>.03)&(h<.95)&~ins&(wat<.1); score=near/near.max()+.15; js,is_=np.where(ok); V=[]; c=list(range(len(js))); rn.shuffle(c); dam=np.array(a)
    for b in c:
        j,i=js[b],is_[b]
        if not(24<i<W-24 and 24<j<Hh-24) or rn.random()>score[j,i]: continue
        if all(math.hypot(i-o[0],j-o[1])>(52 if h[j,i]<.5 else 40) for o in V) and math.hypot(i-dam[0],j-dam[1])>26: V.append((i,j))
        if len(V)>=NV: break
    V=np.array(V,float); fl=[i for i in range(len(V)) if h[int(V[i,1]),int(V[i,0])]<.42]; pp=[P[int(len(P)*z)] for z in FAC]; F=[]
    for z in pp:                                                                                            # 공장: 본류 가까운 평지
        dd=np.hypot(II-z[0],JJ-z[1]); g=np.where(ok&(dd>9),dd+sl*60,1e9); j,i=np.unravel_index(g.argmin(),g.shape); F.append((i,j)); V=np.array([o for o in V if math.hypot(o[0]-i,o[1]-j)>34])
    F=np.array(F,float); print('마을',len(V),'공장',len(F))
    L=[]                                                                                                   # 불빛: x,y,세기,반지름,시각,종류
    w_=lambda i,j:(TX0+(i+.5)/q,TY0+(j+.5)/q)
    for (i,j) in V:
        n=rn.choice([3,4,4,5,6,8]); t0=passed(*w_(i,j)); 
        for m in range(n):
            for _ in range(40):
                r,b=abs(rn.gauss(0,7.5)),rn.random()*6.283; ii,jj=i+r*math.cos(b),j+r*math.sin(b)
                if 3<ii<W-3 and 3<jj<Hh-3 and wat[int(jj),int(ii)]<.1 and sl[int(jj),int(ii)]<.6: L.append((ii,jj,rn.uniform(.45,1.),rn.uniform(2.2,3.6),t0,0)); break
    for (i,j) in F:
        t0=passed(*w_(i,j)); [L.append((i+a_,j+b_,1.,4.2,t0,1)) for a_,b_ in((-6,3),(0,-4),(6,2),(1,6),(-3,-7))]
    t0=passed(*w_(*a)); [L.append((*(a-t*2.5+nn*(ext[0]-4-(ext[0]+ext[1]-8)*m/6)),.9,2.6,t0,2)) for m in range(7)]
    c_,s_=math.cos(ang),math.sin(ang)
    for uu in np.linspace(-PU*.92,PU*.92,6):
        vv=PV-.16*float(st(uu,-.2,PU))-.05*math.sin(uu*3.1)
        ii,jj=(cx*W+(uu*c_-vv*s_)*q,cy*Hh+(uu*s_+vv*c_)*q)
        if 2<ii<W-2 and 2<jj<Hh-2: L.append((ii,jj,.8,2.4,passed(*w_(ii,jj)),3))
    L=np.array(L); I_=np.zeros((Hh,W)); Tm=np.full((Hh,W),1e9); Ts=np.zeros((Hh,W))
    for ii,jj,s_,r,t0,kd in L:
        dd=np.hypot(II-ii,JJ-jj); I_+=s_*(np.exp(-(dd/r)**2)+.20*np.exp(-(dd/(r*3.2))**2)); m=dd<Tm; Tm[m]=dd[m]; Ts[m]=t0
    Image.fromarray(np.clip(rgb*255,0,255).astype('uint8')).save(OUT+'kdi_terr_m.png'); Image.fromarray(np.stack([np.clip(I_*200,0,255),Ts/SCAN_T*255,np.clip(np.maximum(pol*1.,(1-st(sl,.05,.22))*(1-st(h,.10,.30))),0,1)*255],-1).astype('uint8')).save(OUT+'kdi_terr_l.png')
    np.savez_compressed(OUT+'kdi_terr.npz',h=h.astype('f4'),L=L,F=F,V=V,dam=np.array([*a,*t,ext[0],ext[1],z0,top]),pol=np.array([cx*W,cy*Hh,ang,PU,PV]),res=res,sea=sea2)
    # 미리 보기: 비스듬한 빛
    l=np.array([-.55,.35,.55]); nx,ny=-gx*q,-gy*q; nz=np.ones_like(nx); k=np.clip((nx*l[0]+ny*l[1]+nz*l[2])/np.sqrt(nx**2+ny**2+1)/np.linalg.norm(l),0,1); im=np.stack([k*150+rgb[...,0]*90,k*150+rgb[...,0]*60,k*160],-1); im[rgb[...,1]>.5]=(20,40,90); im+=np.stack([I_,I_*.6,I_*.2],-1)*200; Image.fromarray(np.clip(im,0,255).astype('uint8')).save('/tmp/campus/nb/in_KDI/terr.png')
DAM,DTOP,POLD,NV,FAC,HMAX=(.22,.62),.17,(.215,.685,.86,.36,-42+180),34,(.10,.18,.75),1.62
VALLEY=((.20,.74),(.33,.66),(.42,.50),(.55,.46),(.66,.34),(.80,.26))
# ---------------- 내려다본 흑백 사진 열두 장: 같은 지형에서 촬영 창이 지나는 차례로 댐·간척지·공장·마을·강을 찍는다(지어낸 땅)
SATN=12; SATW,SATH=1.08,.945                                                                         # 장수, 사진 한 장이 덮는 지형(m)
def satsec(k): return .78+k*(8.45-.78)/(SATN-1)                                                      # k 번째 사진을 찍는 이야기 시각
def sat(out=None):
    from PIL import Image,ImageDraw,ImageFilter
    D=np.load(OUT+'kdi_terr.npz'); h=D['h'].astype('f4'); ny,nx=h.shape; q=100; S=6; W,H=nx*S,ny*S; up=lambda a,m=Image.BICUBIC:np.asarray(Image.fromarray(a.astype('f4')).resize((W,H),m),'f4'); ms=np.asarray(Image.open(OUT+'kdi_terr_m.png').convert('RGB'),'f4')/255; wat=np.clip(up(ms[...,1]),0,1); hu=up(h)
    f=lambda b,s,lo,hi:fnoise(4096,4608,b,s,lo,hi)[:H,:W].astype('f4'); n1=f(1.6,41,40,900); n2=f(.7,42,420,1500); n3=f(2.4,43,3,90); gy,gx=np.gradient(up(h)); sl=blur(np.hypot(gx,gy)*q*S,4); gy,gx=np.gradient(hu+.0016*n1+.0011*n2*st(sl,.12,.5)); k=q*S
    l=np.array([.62,-.50,.60]); l/=np.linalg.norm(l); sh=np.clip((-gx*k*l[0]-gy*k*l[1]+l[2])/np.sqrt((gx*k)**2+(gy*k)**2+1),0,1)
    low=(1-st(sl,.10,.34))*(1-st(hu,.16,.46))*(1-wat); X,Y=np.meshgrid(np.arange(W,dtype='f4')/k,np.arange(H,dtype='f4')/k)
    a=np.full((H,W),.17,'f4')+.045*n3+.035*n2                                                       # 숲
    th=.5+.35*np.sin(X*1.1)+.2*np.cos(Y*1.7); u,v=X*np.cos(th)+Y*np.sin(th),-X*np.sin(th)+Y*np.cos(th); iu=np.floor(u/.075); iv=np.floor(v/.034+.5*(iu%2)); par=(np.sin(iu*12.99+iv*78.23)*43758.55)%1; eu,ev=np.abs((u/.075)%1-.5),np.abs((v/.034+.5*(iu%2))%1-.5); bund=np.maximum(st(eu,.455,.485),st(ev,.42,.47)); fld=.34+.30*par+.02*n2; fld=fld*(1-bund)+.72*bund; a=a*(1-low)+fld*low      # 밭
    cx,cy,ang,PU,PV=D['pol']; uu=((X*q-cx)*math.cos(ang)+(Y*q-cy)*math.sin(ang))/q; vv=(-(X*q-cx)*math.sin(ang)+(Y*q-cy)*math.cos(ang))/q; cut=PV-.16*st(uu,-.2,PU)-.05*np.sin(uu*3.1); ins=(np.abs(uu)<PU)&(vv>-PV)&(vv<cut)&(hu<.085); iu,iv=np.floor(uu/.10),np.floor(vv/.0575); par=(np.sin(iu*12.9898+iv*78.233)*43758.5453)%1; eu,ev=np.abs((uu/.10)%1-.5),np.abs((vv/.0575)%1-.5); b=np.maximum(st(eu,.465,.485),st(ev,.44,.47)); p=.30+.38*par+.02*n2; p=p*(1-b)+.80*b; edge=((np.abs(vv-cut)<.014)&(np.abs(uu)<PU+.014)|((np.abs(np.abs(uu)-PU)<.012)&(vv<cut+.012)&(vv>-PV)))&(hu<.085); a=np.where(ins,p,a); wat=np.where(ins|edge,0,wat); a=np.where(edge,.92,a)      # 간척지
    im=a*(.30+1.05*sh); sea=.055+.012*n3+.010*n2; shore=np.clip(blur(wat,5)-wat,0,1); im=im*(1-wat)+sea*wat+shore*.30
    I_=Image.fromarray(np.clip(im*255,0,255).astype('uint8')); d=ImageDraw.Draw(I_); r=random.Random(3); P=lambda i,j:((i+.5)*S,(j+.5)*S)
    def rect(i,j,w,hh,an,c,dr=d): cc,s_=math.cos(an),math.sin(an); x,y=P(i,j); dr.polygon([(x+(u_*w*cc-v_*hh*s_)*S/2,y+(u_*w*s_+v_*hh*cc)*S/2) for u_,v_ in((-1,-1),(1,-1),(1,1),(-1,1))],fill=c)
    V=D['V']; T_={0}                                                                                # 길: 마을을 가까운 것끼리 잇는다
    while len(T_)<len(V):
        i,j=min(((i,j) for i in T_ for j in range(len(V)) if j not in T_),key=lambda e:math.hypot(*(V[e[0]]-V[e[1]]))); T_.add(j)
        if math.hypot(*(V[i]-V[j]))>150: continue
        A,B=V[i],V[j]; m=(A+B)/2+np.array([-(B-A)[1],(B-A)[0]])*r.uniform(-.16,.16); d.line([P(*(A*(1-t)**2+2*m*t*(1-t)+B*t*t)) for t in np.linspace(0,1,24)],fill=176,width=4)
    for i,j in V:
        an=r.random()*3
        for _ in range(26):
            a_,b_=r.gauss(0,8.5),r.gauss(0,5.0); ii,jj=i+a_*math.cos(an)-b_*math.sin(an),j+a_*math.sin(an)+b_*math.cos(an)
            if not(2<ii<nx-2 and 2<jj<ny-2) or wat[int(jj*S),int(ii*S)]>.2: continue
            w,hh=r.uniform(1.7,3.0),r.uniform(1.1,1.7); rect(ii-.7,jj+.6,w,hh,an,16); rect(ii,jj,w,hh,an+r.choice([0,0,1.57]),r.randint(190,250))
    for i,j in D['F']:
        an=.4; rect(i,j,34,24,an,122); [rect(i+q_*math.cos(an)*1.-6*math.sin(an)*e_-1.2,j+q_*math.sin(an)+6*math.cos(an)*e_+1.0,9 if e_>0 else 13,6.5,an,18) for q_ in(-10,1,11) for e_ in(-1,1)]
        for q_ in(-10,1,11):
            for e_ in(-1,1): ii,jj=i+q_*math.cos(an)-6*math.sin(an)*e_,j+q_*math.sin(an)+6*math.cos(an)*e_; rect(ii,jj,9 if e_>0 else 13,6.5,an,232); [rect(ii+z*math.cos(an),jj+z*math.sin(an),.5,6.5,an,168) for z in(-3,-1,1,3)]
        for z in(-15.5,15.5): x,y=P(i+z*math.cos(an),j+z*math.sin(an)); d.line([(x,y),(x-60,y+48)],fill=24,width=5); d.ellipse([x-6,y-6,x+6,y+6],fill=245)
    ax,ay,tx,ty,e0,e1,z0,top=D['dam']; nn=np.array([-ty,tx]); tt=np.array([tx,ty]); mid,hf=(e0-e1)/2,(e0+e1)/2; bow=lambda s_:3.0*(1-((s_-mid)/hf)**2); A=np.array([ax,ay]); K=np.linspace(-e1,e0,33); d.polygon([P(*(A+nn*s_+tt*(bow(s_)-1.0))) for s_ in K]+[P(*(A+nn*s_+tt*(bow(s_)-6.4))) for s_ in K[::-1]],fill=150); d.line([P(*(A+nn*s_+tt*bow(s_))) for s_ in K],fill=250,width=13); [d.line([P(*(A+nn*s_+tt*(bow(s_)-1.4))),P(*(A+nn*s_+tt*(bow(s_)-6.2)))],fill=226,width=4) for s_ in np.linspace(mid-hf*.55,mid+hf*.55,9)]
    big=np.asarray(I_.filter(ImageFilter.GaussianBlur(1.1)),'f4'); Z=Image.new('L',(4*640,3*560)); cand=[(float(ax),float(ay),9.),(float(cx),float(cy)-14,8.)]+[(float(i),float(j),6.) for i,j in D['F']]+[(float(i),float(j),2.+2.*(1-min(1,h[int(j),int(i)]/.6))) for i,j in V]; C=[]; used=[]
    for k_ in range(SATN):                                                                          # 창이 지나는 차례마다 그 창 안에서 가장 볼 만한 자리
        (px,py),_=scan(satsec(k_)); pi,pj=(px-TX0)*q,(py-TY0)*q; hw,hv=SATW*q/2,SATH*q/2; ok=[c for c in cand if abs(c[0]-pi)<FX*q/2-8 and abs(c[1]-pj)<FY*q/2-8 and all(math.hypot(c[0]-o[0],c[1]-o[1])>58 for o in used)]; c=max(ok,key=lambda c:c[2]) if ok else (pi,pj,0); used.append(c); x,y=np.clip(c[0],hw+1,nx-hw-1),np.clip(c[1],hv+1,ny-hv-1); C.append((x/q+TX0,y/q+TY0))
        t=big[int((y-hv)*S):int((y+hv)*S),int((x-hw)*S):int((x+hw)*S)][:,::-1]; lo,hi=np.percentile(t,(1.5,99.2)); t=np.clip((t-lo)/(hi-lo+18),0,1)**.80; t=t*235+8+np.random.default_rng(k_).normal(0,5,t.shape); Z.paste(Image.fromarray(np.clip(t,0,255).astype('uint8')).resize((640,560),Image.LANCZOS),(k_%4*640,k_//4*560))
    Z.save((out or OUT)+'kdi_sat.jpg',quality=93); print('위성 사진',[(round(a,2),round(b,2)) for a,b in C]); return C
if __name__=='__main__': [globals()[k]() for k in(sys.argv[1:] or ['stone','dawn','terr'])]
