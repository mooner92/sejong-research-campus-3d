"""한국교통연구원 화면 그림(전부 계산으로 만든 가상의 도시·교통 흐름. 실제 지도·수치 아님)
koti_city: 광역 통행 흐름(비스듬한 야경 + 기종점 곡선) / koti_drive: 자율주행 주행 장면 원통 파노라마 / koti_rail: 속도 터널 / koti_dash1~3: 책상 화면"""
import math,random,sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
R='/srv/campus/'; O=R+'data/tex/'
TEAL=np.array([.10,.86,.80]); AMB=np.array([1.,.58,.16]); WHT=np.array([1.,.93,.84])
def gb(a,r):
    """0..1 배열 가우시안 흐림"""
    m=max(a.max(),1e-6); im=Image.fromarray((np.clip(a/m,0,1)*65535).astype('i4').astype('uint16')) if False else Image.fromarray((a/m).astype('f4')); k=max(1,int(r//4))
    if k>1: s=im.resize((max(1,im.width//k),max(1,im.height//k)),Image.BOX); b=fblur(np.asarray(s),r/k); return np.asarray(Image.fromarray(b).resize(im.size,Image.BICUBIC))*m
    return fblur(np.asarray(im),r)*m
def fblur(a,s):
    r=max(1,int(3*s)); k=np.exp(-np.arange(-r,r+1)**2/(2*s*s)); k=(k/k.sum()).astype('f4'); o=np.zeros_like(a); p=np.pad(a,((r,r),(0,0)),'edge')
    for i,w in enumerate(k): o+=w*p[i:i+a.shape[0]]
    p=np.pad(o,((0,0),(r,r)),'edge'); o=np.zeros_like(a)
    for i,w in enumerate(k): o+=w*p[:,i:i+a.shape[1]]
    return o
def nz(w,h,s,seed): a=np.random.RandomState(seed).rand(h//s+4,w//s+4).astype('f4'); return np.asarray(Image.fromarray(a).resize((w,h),Image.BICUBIC))
def tone(x): return (np.clip(1-np.exp(-np.clip(x,0,None)*1.25),0,1)**(1/2.0)*255).astype('uint8')
def catm(P,n):
    P=np.asarray(P,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(P)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=P[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.vstack(o+[P[-2][None]])
class Pt:
    """더하기 합성 선 그리기(색 3장을 따로)"""
    def __init__(s,w,h): s.im=[Image.new('L',(w,h)) for _ in range(3)]; s.acc=np.zeros((h,w,3),'f4')
    def line(s,p,c,w,a=1.):
        for i in range(3): ImageDraw.Draw(s.im[i]).line([tuple(q) for q in p],fill=int(255*min(1,c[i]*a)),width=w,joint='curve')
    def dot(s,x,y,r,c,a=1.):
        for i in range(3): ImageDraw.Draw(s.im[i]).ellipse((x-r,y-r,x+r,y+r),fill=int(255*min(1,c[i]*a)))
    def flush(s,g=1.):
        s.acc+=np.stack([np.asarray(i,'f4')/255 for i in s.im],-1)*g; w,h=s.im[0].size; s.im=[Image.new('L',(w,h)) for _ in range(3)]
# ---------------- 도로망 지도 ----------------
def netmap(S=4096,seed=7):
    r=random.Random(seed); C=[(S*.50,S*.46,1.),(S*.27,S*.36,.62),(S*.74,S*.33,.66),(S*.33,S*.70,.55),(S*.70,S*.68,.6),(S*.52,S*.86,.4),(S*.12,S*.58,.4),(S*.90,S*.52,.42),(S*.50,S*.12,.4)]
    dx=(nz(S,S,700,1)-.5)*420; dy=(nz(S,S,700,2)-.5)*420
    def wp(p): p=np.asarray(p,float); i=np.clip(p.astype(int),0,S-1); return p+np.stack([dx[i[:,1],i[:,0]],dy[i[:,1],i[:,0]]],-1)
    den=np.zeros((S,S),'f4'); yy,xx=np.mgrid[0:S,0:S].astype('f4')
    for x,y,k in C: den=np.maximum(den,k*np.exp(-(((xx-x)**2+(yy-y)**2)/(2*(S*.085*(.6+k))**2))))
    riv=catm([(-50,S*.60),(S*.18,S*.50),(S*.36,S*.545),(S*.50,S*.40),(S*.66,S*.47),(S*.82,S*.42),(S+50,S*.24)],60)
    L=Pt(S,S)
    for ang,st in((.28,34),(-1.29,40),(.95,150),(-.4,170)):          # 촘촘한 생활도로(방향이 다른 두 격자)
        c,s=math.cos(ang),math.sin(ang)
        for o in range(-S,S,st):
            t=np.linspace(-S*.75,S*.75,150); p=np.stack([S/2+t*c-o*s,S/2+t*s+o*c],-1); p=p[(p>0).all(1)&(p<S-1).all(1)]
            if len(p)<3: continue
            q=wp(p); d=den[np.clip(q[:,1].astype(int),0,S-1),np.clip(q[:,0].astype(int),0,S-1)]
            for i in range(len(q)-1):
                if d[i]>r.uniform(.10,.34): L.line(q[i:i+2],AMB*.88+WHT*.12 if (o//st)%3 else TEAL,3,.25+.75*d[i])
    L.flush(.8)
    for x,y,k in C:                                                    # 방사·순환 간선
        for j in range(3+int(k*4)):
            a=j*2*math.pi/(3+int(k*4))+r.random(); p=[(x+math.cos(a+.12*math.sin(t*3+j))*t*S*.17*(.6+k),y+math.sin(a+.12*math.sin(t*3+j))*t*S*.17*(.6+k)) for t in np.linspace(.03,1,40)]; L.line(wp(p),AMB,5,.75)
        for q in(.3,.62,1.): p=[(x+math.cos(a)*q*S*.12*(.6+k),y+math.sin(a)*q*S*.12*(.6+k)) for a in np.linspace(0,2*math.pi,90)]; L.line(wp(p),AMB if q<.9 else TEAL,5 if q<.9 else 7,.8)
    L.flush(1.); E=[]
    for i,a in enumerate(C):                                           # 도시를 잇는 고속도로
        for b in sorted(C[i+1:],key=lambda c:math.dist(c[:2],a[:2]))[:3]:
            m=((a[0]+b[0])/2+r.uniform(-1,1)*S*.05,(a[1]+b[1])/2+r.uniform(-1,1)*S*.05); p=catm([a[:2],m,b[:2]],60); E.append(p); L.line(p,TEAL,9,.95)
    L.flush(1.)
    for p in E:
        for _ in range(60): i=r.randrange(2,len(p)-3); L.line(p[i:i+2],WHT,5,1.)
    L.flush(1.1); a=L.acc; m=Image.new('L',(S,S)); ImageDraw.Draw(m).line([tuple(q) for q in riv],fill=255,width=int(S*.022),joint='curve'); m=np.asarray(m.filter(ImageFilter.GaussianBlur(3)),'f4')[...,None]/255
    keep=(a.max(-1,keepdims=True)>.7)*1.; a=a*(1-m*(1-keep*.9)); base=np.array([.003,.007,.010])*(1+den[...,None]*5)*(1-m)+np.array([.001,.010,.018])*m
    return a+base,C
def city(out='koti_city.jpg',W=3960,H=1060):
    a,C=netmap(); S=a.shape[0]; g=np.stack([gb(a[...,i],14) for i in range(3)],-1); a=a*1.15+g*1.6; lv=[a]
    for _ in range(6): b=lv[-1]; lv.append(b.reshape(b.shape[0]//2,2,b.shape[1]//2,2,3).mean((1,3)))
    cz,f=1500.,W*.56; hz=H*.17; cx=S*.5; cy=S*.93+cz*.62*f/(H-hz)-260                      # 비스듬히 내려다봄
    y,x=np.mgrid[0:H,0:W].astype('f4'); dv=(y-hz)/f; du=(x-W/2)/f; t=np.where(dv>1e-3,cz*.62/np.maximum(dv,1e-3),1e6); px=cx+du*t; py=cy-t+260; pix=t/f; im=np.zeros((H,W,3),'f4'); l=np.clip(np.log2(np.maximum(pix,1)),0,6)
    for k in range(7):
        w=np.clip(1-np.abs(l-k),0,1); b=lv[k]; n=b.shape[0]; mir=lambda q:(n-3)-np.abs(np.mod(q,2*(n-3))-(n-3))+1; ix=mir(px/2**k); iy=mir(py/2**k); ok=(w>0)&(dv>0)&(t<4e4); i0,j0=ix[ok].astype(int),iy[ok].astype(int); u,v=(ix[ok]-i0)[:,None],(iy[ok]-j0)[:,None]
        im[ok]+=w[ok][:,None]*((b[j0,i0]*(1-u)+b[j0,i0+1]*u)*(1-v)+(b[j0+1,i0]*(1-u)+b[j0+1,i0+1]*u)*v)*(.8+.22*k)
    fog=np.exp(-np.clip(t-2000,0,1e5)/7000)[...,None]; gl=(np.array([.95,.46,.16])*.42+np.array([.03,.144,.18])); gnd=(dv>0)[...,None]; im=(im*fog*2.0+(gl*.55*np.exp(-np.maximum(dv,0)*95)[...,None]+np.array([.004,.030,.045]))*(1-fog))*gnd     # 지평선에만 노을이 남는다
    up=np.clip((hz-y)/hz,0,1)[...,None]; im+=(y<=hz)[...,None]*(gl*.55*np.exp(-up*13)+np.array([.03,.20,.27])*.55*np.exp(-up*4.)+np.array([.002,.012,.024]))
    L=Pt(W,H); pr=lambda X,Y,Z:(lambda T:(W/2+(X-cx)*f/T,hz+(cz*.62-Z)*f/T))(cy+260-Y); r=random.Random(3)     # 기종점 곡선
    for i,a_ in enumerate(C):
        for b_ in C[i+1:]:
            if r.random()<.12: continue
            d=math.dist(a_[:2],b_[:2]); q=[pr(a_[0]+(b_[0]-a_[0])*t_,a_[1]+(b_[1]-a_[1])*t_,math.sin(math.pi*t_)*d*.20) for t_ in np.linspace(0,1,90)]; k=a_[2]*b_[2]; c=TEAL if (i+int(b_[0]))%3 else AMB; L.line(q,c,2+int(9*k),.55+.4*k)
    for X,Y,k in C:
        for j in range(26): a0=r.random()*6.3; q=r.random()**.7*S*.07*(.5+k); X_,Y_=X+q*math.cos(a0),Y+q*math.sin(a0); h=r.uniform(20,230)*k; L.line([pr(X_,Y_,0),pr(X_,Y_,h)],TEAL*.6+WHT*.4 if j%3 else AMB,4,.8)
        x_,y_=pr(X,Y,0); L.dot(x_,y_,7+9*k,WHT,1.)
    L.flush(1.); g=np.stack([gb(L.acc[...,i],9)+gb(L.acc[...,i],34)*.9 for i in range(3)],-1); im+=L.acc*2.2+g*1.1; Image.fromarray(film(im,.30,.006)).save(O+out,quality=94); print(out)
# ---------------- 자율주행 파노라마 (광선 추적 상자 도시) ----------------
ARC=183.; RAD=5.1; Z0,Z1,EYE=.28,3.28,1.6
def film(x,ex=1.,ped=.004):
    """사진 같은 대비의 톤커브"""
    x=np.clip(x*ex-ped,0,None); x=1-np.exp(-x*1.7); x=x**(1/2.2); x=np.clip(x*x*(3-2*x)*.45+x*.55,0,1); return (x**1.4*255).astype('uint8')      # 화면으로 다시 찍힐 것을 고려해 대비를 높임
def drive(out='koti_drive.jpg',W=7200,sky=None):
    """해 질 녘 도심 간선도로: 광선 추적한 건물·젖은 노면 위에 라이다 점구름, 인지 상자, 계획 경로를 겹친다"""
    A0=math.radians(ARC); H=int(W*(Z1-Z0)/(A0*RAD)); az=(np.arange(W)+.5)/W*A0-A0/2; el=((1-(np.arange(H)+.5)/H)*(Z1-Z0)+Z0-EYE)/RAD; r=random.Random(11); B=[]
    for s in(-1,1):
        x=-60
        while x<900:
            w=r.uniform(20,40); d=r.uniform(20,34); h=r.choice([26,34,46,60,85,125])*r.uniform(.8,1.2)*(1 if x>40 else .75); y0=30+r.uniform(0,7)
            if not(112<x<140 or 330<x<356): B.append((x,x+w,s*y0,s*(y0+d),h,r.randrange(4)))
            if r.random()<.7: B.append((x+4,x+w-3,s*(y0+d+16),s*(y0+d+44),h*r.uniform(1.2,2.),r.randrange(4)))
            x+=w+r.uniform(3,14)
        B+=[(-70,-12,s*74,s*100,58,1),(-4,44,s*78,s*104,82,3)]                                      # 옆길 틈으로 보이는 뒷블록
    def trace(ey,EL,AZ,ox=0.,shade=True):
        """x=ox, 눈높이 ey 에서 방위 AZ(열), 기울기 EL(행) 광선 → 색, 수평거리"""
        h,w=len(EL),len(AZ); ca,sa=np.cos(AZ),np.sin(AZ); col=np.zeros((h,w,3),'f4') if shade else None; dep=np.full((h,w),1e9,'f4')
        for bi,(x0,x1,y0,y1,hh,kd) in enumerate(B):
            x0,x1=x0-ox,x1-ox; ya,yb=min(y0,y1),max(y0,y1); a=[math.atan2(-y,x) for x in(x0,x1) for y in(ya,yb)]; i0,i1=np.searchsorted(AZ,[min(a),max(a)])
            if i1-i0<2: continue
            dx,dy=ca[i0:i1],-sa[i0:i1]
            with np.errstate(all='ignore'): tx0,tx1=x0/dx,x1/dx; ty0,ty1=ya/dy,yb/dy
            tn=np.maximum(np.minimum(tx0,tx1),np.minimum(ty0,ty1)); tf=np.minimum(np.maximum(tx0,tx1),np.maximum(ty0,ty1)); ok=(tn<tf)&(tn>.5)
            if not ok.any(): continue
            z=ey+EL[:,None]*tn[None]; hit=ok[None]&(z<hh)&(z>0)&(tn[None]<dep[:,i0:i1]); dd=dep[:,i0:i1]; dd[hit]=np.broadcast_to(tn[None],dd.shape)[hit]
            if not shade: continue
            face=np.minimum(tx0,tx1)>=np.minimum(ty0,ty1); u=np.where(face,tn*dy,tn*dx+ox); fw,fh=[(1.55,3.7),(1.3,3.9),(2.6,3.5),(1.8,3.6)][kd]; U=u/fw; V=z/fh; cu=np.floor(U).astype(int); cv=np.floor(V).astype(int); g=cu//r.choice([2,3,4]); hs=lambda q:(np.sin(q)*43758.5453)%1
            rm=hs(g[None]*12.9898+cv*78.233+bi*37.7); on=hs(cv*3.1+bi*7.7); lit=(rm<np.where(on<.30,.75,.16))*(.35+.65*hs(rm*91.7+cu[None]*.31)); fu,fv=(U-np.floor(U))[None],V-cv; px=np.maximum(tn*A0/w,.01); aa=lambda f,lo,hi,s:np.clip((f-lo)/s+.5,0,1)*np.clip((hi-f)/s+.5,0,1); su=np.clip(px/fw,.01,.6)[None]; sv=np.clip(px/fh,.01,.6)[None]
            win=aa(fu,*[(.16,.84),(.05,.95),(.10,.90),(.22,.78)][kd],su)*aa(fv,*[(.24,.84),(.07,.93),(.28,.90),(.18,.92)][kd],sv); inn=.45+.75*np.clip(fv,0,1)**3+.5*aa(fv,.78,.84,sv); wc=np.where((hs(rm*57.3)<.74)[...,None],np.array([1.,.62,.28]),np.array([.60,.86,.95])); wall=np.array([[.016,.019,.023],[.007,.012,.016],[.026,.024,.022],[.012,.013,.015]][kd])*np.where(face,1.3,.9)[None,:,None]; rf=np.clip(z/110,0,1); glass=np.array([.012,.040,.055])*(.5+1.6*rf)[...,None]+np.array([.30,.14,.05])*(np.where(face,.05,.16)[None]*rf)[...,None]
            c=wall*(1-win[...,None])+win[...,None]*(glass+wc*(lit*inn)[...,None]*.62)
            sg=hs(np.floor(u/7.)*3.3+bi); lob=(z<5.4)&(sg>.35)[None]; mu=aa((u/1.75)%1,.04,.96,np.clip(px/1.75,.01,.5)); sh=np.array([1.,.66,.34])*(1-(sg>.8)[:,None]*.5)+np.array([.2,.7,.8])*(sg>.8)[:,None]*.6; c=np.where((lob&(z>.5)&(z<4.4))[...,None],(sh[None]*(mu*(.22+.55*sg))[None,:,None])*(.45+.8*np.clip(z/4.4,0,1)**2)[...,None],np.where(lob[...,None],wall*1.5,c)); c=np.where(((z>4.55)&(z<4.9))[...,None]&(sg>.6)[None,:,None],sh[None]*1.1,c)
            if kd in(1,3): c=np.where((z>hh-.9)[...,None],(TEAL if kd==1 else AMB)*.9,c)
            f=np.exp(-tn/330)[None,:,None]; c=c*f+np.array([.20,.13,.10])*(1-f); q=col[:,i0:i1]; q[hit]=np.broadcast_to(c,q.shape)[hit]
        m=dep>1e8
        if shade and m.any():
            e=np.clip(EL,0,None)[:,None]; k=np.exp(-(AZ/.8)**2)[None]; sk=0.
            if sky is not None: Hs,Ws,_=sky.shape; su=((AZ/(2*math.pi)+.5)*Ws).astype(int)%Ws; sv=np.clip((np.arctan(np.clip(EL,.012,None))/(math.pi/2)*Hs*1.9).astype(int),0,Hs-1); sk=sky[sv][:,su]*np.array([.9,.62,.55])
            c=(np.array([1.,.42,.12])*(np.exp(-e*16)*k)[...,None]*.95+np.array([.75,.25,.18])*(np.exp(-e*6)*k)[...,None]*.30+np.array([.012,.075,.125])*(np.exp(-e*1.6))[...,None]*np.ones((1,w,1)))+sk*.10; col[m]=c[m].astype('f4')
        return col,dep
    im,dep=trace(EYE,el,az); k=np.where(el<0)[0]; ref,_=trace(-EYE,np.abs(el[k])+.002,az); gd=EYE/np.maximum(-el[k],1e-4); ca,sa=np.cos(az),np.sin(az); X=gd[:,None]*ca[None]; Y=-gd[:,None]*sa[None]; n=nz(W,len(k),max(2,int(W/1800)),1); u=W/7200
    bl=np.stack([gb(ref[...,i],5*u)*.4+gb(ref[...,i],26*u)*.6 for i in range(3)],-1); fr=(.14+.8*np.exp(-np.abs(el[k])*8))[:,None,None]*(.55+.9*n[...,None]); road=np.array([.010,.012,.014])*(.7+.6*n[...,None])+bl*fr*np.where(np.abs(Y)<16,1.,.35)[...,None]
    px=gd[:,None]*A0/W*1.2; ln=lambda y0,w:np.clip((w/2-np.abs(Y-y0))/np.maximum(px,.02)+.5,0,1); dash=((X%14)<6)*1.; fd=np.exp(-gd/200)[:,None]
    for y0 in(-10.5,-7.,-3.5,3.5,7.,10.5): road+=(ln(y0,.15)*dash*fd)[...,None]*np.array([.42,.44,.44])
    for y0 in(-14,14): road+=(ln(y0,.18)*fd)[...,None]*np.array([.4,.4,.38])
    road+=((ln(-.2,.13)+ln(.2,.13))*fd)[...,None]*np.array([.62,.33,.05]); z=(np.abs(X-21)<2.)&(np.abs(Y)<13.5)&((Y%1.1)<.55); road+=z[...,None]*.17; road+=((np.abs(Y)>15.6)[...,None])*np.array([.020,.016,.012])
    g=dep[k]>gd[:,None]; a=im[k]; a[g]=road[g].astype('f4'); im[k]=a; full=dep.copy(); q=full[k]; q[g]=np.broadcast_to(gd[:,None],q.shape)[g]; full[k]=q
    PX=lambda x,y,z_:((math.atan2(-y,x)/A0+.5)*W,(1-((z_-EYE)/math.hypot(x,y)*RAD+EYE-Z0)/(Z1-Z0))*H)
    # 가로수: 잎 덩어리를 점으로 찍어 상점 불빛을 가린다
    T_=Image.new('RGB',(W,H)); Q=Image.new('L',(W,H)); d1,d2=ImageDraw.Draw(T_),ImageDraw.Draw(Q)
    for x in sorted(np.arange(5,300,8.5),reverse=True):
        for s in(-1,1):
            tx,ty=x+r.uniform(-1,1),s*(19+r.uniform(-.6,.6)); D=math.hypot(tx,ty); d1.line([PX(tx,ty,0),PX(tx,ty,4.4)],fill=(20,18,16),width=max(1,int(.22/D/A0*W))); d2.line([PX(tx,ty,0),PX(tx,ty,4.4)],fill=255,width=max(1,int(.22/D/A0*W)))
            bb=[(tx+r.uniform(-1.3,1.3),ty+r.uniform(-1.3,1.3),r.uniform(4.6,7.6),r.uniform(.8,1.5)) for _ in range(9)]
            for _ in range(int(3400/max(1,D/22))):
                a0,a1,q=r.random()*6.3,r.uniform(-1,1),r.random()**.35; e=math.sqrt(1-a1*a1); bx_=r.choice(bb); px_,py_,pz_=bx_[0]+bx_[3]*q*e*math.cos(a0),bx_[1]+bx_[3]*q*e*math.sin(a0),bx_[2]+bx_[3]*.8*q*a1; X_,Y_=PX(px_,py_,pz_); w=.085/D/A0*W*r.uniform(.6,1.3); l=max(0,.30+.55*(-a1)+.35*(5.6-pz_)/2)*r.uniform(.2,1.); c=(int(18+98*l),int(26+76*l),int(20+30*l)); d1.ellipse((X_-w,Y_-w*.8,X_+w,Y_+w*.8),fill=c); d2.ellipse((X_-w,Y_-w*.8,X_+w,Y_+w*.8),fill=235)
    m=np.asarray(Q,'f4')[...,None]/255; im=im*(1-m)+(np.asarray(T_,'f4')/255)**2.2*.55*m
    # 라이다 점구름: 도로를 따라 여러 지점에서 스캔한 점을 지금 시점으로 투영
    P=np.zeros((H,W,3),'f4'); rs=np.random.RandomState(3)
    for ox in(-14.,9.,30.,56.,92.,140.):
        AZ=np.linspace(-math.pi*.999,math.pi*.999,3400); EL=np.tan(np.radians(np.concatenate([np.linspace(-24,2,46),np.linspace(2.6,58,150)]))); _,D=trace(2.2,EL,AZ,ox,False); E_=np.where(EL<0,2.2/np.maximum(-EL,1e-6),1e9)[:,None]; D=np.minimum(D,E_); ok=(D<170)&(rs.rand(*D.shape)<.8); D=D+rs.normal(0,.03,D.shape); gx=ox+D*np.cos(AZ)[None]; gy=-D*np.sin(AZ)[None]; gz=np.clip(2.2+D*EL[:,None],0,None); R_=np.hypot(gx,gy); a=np.arctan2(-gy,gx); ix=((a/A0+.5)*W).astype(int); iy=((1-((gz-EYE)/np.maximum(R_,.1)*RAD+EYE-Z0)/(Z1-Z0))*H).astype(int); ok&=(ix>1)&(ix<W-3)&(iy>1)&(iy<H-3)&(R_>5); ix,iy,R_,gz=ix[ok],iy[ok],R_[ok],gz[ok]; v=R_<full[iy,ix]*1.02+.4; ix,iy,R_,gz=ix[v],iy[v],R_[v],gz[v]
        t=np.clip(gz/38,0,1)[:,None]; c=np.where(t<.5,AMB*(1-t*2)*.8+TEAL*(t*2),TEAL*(2-t*2)+np.array([.35,.55,1.])*(t*2-1)); c=np.where(gz[:,None]<.25,TEAL*.5,c)*(.95*np.exp(-R_/120))[:,None]; w=(W>5000)+1
        for oy in range(w):
            for ox_ in range(w): np.maximum.at(P,(iy+oy,ix+ox_),c.astype('f4'))
    im=im+P*.80
    L=Pt(W,H); lw=lambda w:max(1,int(round(w*u)))
    def seg(p,q,c,w,a=1.): L.line([PX(*(np.array(p)+(np.array(q)-np.array(p))*t)) for t in np.linspace(0,1,14)],c,lw(w),a)
    pa=[(x,1.75+2.6*(1-math.cos(min(1,max(0,(x-24)/60))*math.pi))/2) for x in np.linspace(6.4,150,160)]; w=2.1        # 계획 경로: 화살 무늬가 흐르는 띠
    for j in range(len(pa)-2):
        (x0,y0),(x1,y1)=pa[j],pa[j+1]; k_=.10+.26*((x0%5)<1.6); poly=[PX(x0,y0-w/2,0),PX(x0+.7,y0,0),PX(x0,y0+w/2,0),PX(x1,y1+w/2,0),PX(x1+.7,y1,0),PX(x1,y1-w/2,0)]
        for i in range(3): ImageDraw.Draw(L.im[i]).polygon(poly,fill=int(255*TEAL[i]*k_*math.exp(-x0/90)))
    L.flush(1.); [L.line([PX(x,yy+s*w/2,0) for x,yy in pa],c_,lw(5),.95) for s in(-1,1) for c_ in(TEAL,)]; L.flush(1.)
    T=[(28,5.2,1),(44,1.8,1),(58,8.8,1),(76,5.3,1),(96,1.8,1),(118,8.7,1),(31,-5.2,0),(42,-9,0),(52,-1.9,0),(70,-5.4,0),(88,-9,0),(108,-2,0),(135,-5,0)]; cars=[]
    for x,y,s in sorted(T,reverse=True):
        l,w,h=4.6,1.86,1.45; yi=y-w/2 if y>0 else y+w/2; body=[[PX(x,y+a*w/2,z_) for a,z_ in((-1,.25),(1,.25),(1,.85),(.96,.95),(.72,1.42),(-.72,1.42),(-.96,.95),(-1,.85))],[PX(X_,yi,z_) for X_,z_ in((x,.25),(x+l,.25),(x+l,.8),(x+l*.75,1.0),(x+l*.55,1.42),(x+l*.12,1.42),(x,.9))]]; ys=[int(p[1]) for q in body for p in q]; xs=[int(p[0]) for q in body for p in q]; bx=(max(0,min(xs)-6),max(0,min(ys)-6),min(W,max(xs)+6),min(H,max(ys)+6)); sub=im[bx[1]:bx[3],bx[0]:bx[2]]
        def pm(p): m=Image.new('L',(bx[2]-bx[0],bx[3]-bx[1])); ImageDraw.Draw(m).polygon([(a-bx[0],b-bx[1]) for a,b in p],fill=255); return np.asarray(m.filter(ImageFilter.GaussianBlur(1)),'f4')[...,None]/255
        for P_,c in((body[1],(.010,.013,.016)),(body[0],(.018,.021,.025))): m=pm(P_); sub[:]=sub*(1-m)+np.array(c)*m*np.linspace(2.2,.6,sub.shape[0])[:,None,None]
        m=pm([PX(x,y+a*w/2*.74,z_) for a,z_ in((-1,.98),(1,.98),(.88,1.36),(-.88,1.36))]); sub[:]=sub*(1-m)+np.array([.05,.07,.08])*m; c=np.array([1.,.06,.03]) if s else np.array([1.,.90,.76])
        if s: seg((x,y-w*.44,.86),(x,y+w*.44,.86),c,max(3,130/x),1.)
        for a in(-.38,.38): X_,Y_=PX(x,y+a*w,.70); L.dot(X_,Y_,max(2,(150 if s else 200)/x*u),c)
        cars.append((x,y,s))
    L.flush(1.4)
    for x,y,s in cars:
        l,w,h=4.8,2.05,1.65; c=TEAL if s else AMB; v=[(x+i*l,y+(j-.5)*w,k_*h) for i in(0,1) for j in(0,1) for k_ in(0,1)]
        for a in range(8):
            for b in(1,2,4):
                if not a&b: seg(v[a],v[a|b],c,3.2 if x<60 else 2.2,.8)
    for s in(-1,1):
        for x in range(10,400,20): X_,Y_=PX(x,s*15.0,8.4); seg((x,s*16.4,0),(x,s*16.4,8.3),np.array([.03,.035,.04]),max(2,70/x)); L.dot(X_,Y_,max(1.5,60/x*u),WHT)
    L.flush(1.2); g=np.stack([gb(np.minimum(L.acc[...,i],2)+np.clip(im[...,i]-.5,0,2)*.5,7*u)*.8+gb(np.minimum(L.acc[...,i],2)+np.clip(im[...,i]-.5,0,2)*.5,40*u)*.9 for i in range(3)],-1); im=im+L.acc*1.1+g*.8; im*=1+.02*np.random.RandomState(9).randn(H,W,1)
    Image.fromarray(film(im,.92,.006)).save(O+out,quality=94); print(out,W,H)
def skyimg():
    """CC0 노을 하늘(Poly Haven) 위쪽 반구 → 선형 배열"""
    import bpy
    p=R+'assets/ph/hdri/qwantani_dusk_2_puresky.hdr'; i=bpy.data.images.load(p); W,H=i.size; a=np.empty(W*H*4,'f4'); i.pixels.foreach_get(a); a=a.reshape(H,W,4)[H//2:,:,:3]; u=int(np.argmax(np.minimum(a,8).sum((0,2)))); a=np.roll(a,W//2-u,1); return np.minimum(a/np.percentile(a,97),2.)
def rail(out='koti_rail.jpg',W=3000,H=1560):
    """터널을 뚫고 나오는 속도선. 소실점은 열차 축"""
    r=np.random.RandomState(5); cx,cy=W*.5,H*.60; y,x=np.mgrid[0:H,0:W].astype('f4'); dx,dy=(x-cx)/H,(y-cy)/H; a=np.arctan2(dy,dx); d=np.hypot(dx,dy)+1e-4; im=np.zeros((H,W,3),'f4'); n=1500
    for k in range(3):
        s=r.rand(n)**5; s[r.rand(n)<.45]*=.15; o=r.rand(n)*6; q=((a/(2*math.pi)+.5)*n); i=q.astype(int)%n; f=q-np.floor(q); lg=np.log(d); w=(np.sin(lg*(2.2+k)+o[i])*.5+.5)**2; c=np.where((r.rand(n)<.34)[i][...,None],AMB,np.where((r.rand(n)<.6)[i][...,None],TEAL,WHT)); im+=c*(s[i]*w*np.clip(1-np.abs(f*2-1),0,1)*np.clip(d*2.6,0,1))[...,None]*1.6
    for q in(.10,.17,.28,.46,.76,1.22): e=np.exp(-((((np.abs(dx))**4+(np.abs(dy)/.95)**4)**.25-q)/(.002+q*.006))**2); im+=(TEAL*.6+WHT*.4)*(e*.9)[...,None]
    im+=np.array([1.,.86,.66])*np.exp(-(d/.085)**2)[...,None]*2.4+np.array([.1,.42,.44])*np.exp(-d*4)[...,None]*.4+np.array([.002,.006,.008]); g=np.stack([gb(im[...,i],16) for i in range(3)],-1); Image.fromarray(film(im*.9+g*.5,.55,.016)).save(O+out,quality=93); print(out)
# ---------------- 책상 화면 ----------------
def dash():
    W,H=1600,670; bg=np.broadcast_to(np.array([.003,.006,.009]),(H,W,3)).astype('f4').copy(); a,_=netmap(2048,9); m=np.asarray(Image.fromarray(tone(a[500:500+858,0:2048]*1.5)).resize((W,H),Image.LANCZOS)); im=Image.fromarray(m); d=ImageDraw.Draw(im,'RGBA')
    d.rounded_rectangle((28,28,360,300),14,fill=(8,18,24,225)); r=random.Random(4)
    for i in range(14): v=r.uniform(30,190); d.rounded_rectangle((52+i*21,270-v,66+i*21,270),4,fill=(26,220,204,255) if i%5 else (255,150,50,255))
    im.save(O+'koti_dash1.png')
    im=Image.fromarray(tone(bg)); d=ImageDraw.Draw(im,'RGBA'); r=random.Random(8)            # 시공간 궤적도: 뒤로 번지는 정체 충격파
    for i in range(0,W,100): d.line((i,0,i,H),fill=(80,120,130,40))
    for i in range(0,H,84): d.line((0,i,W,i),fill=(80,120,130,40))
    for k in range(-60,150):
        t,x,p=k*13.,0.,[]; v0=r.uniform(.9,1.1)
        while x<H and t<W+40:
            s=sum(math.exp(-(((t-t0)-(X0-x)*1.15)/w)**2)*(x<X0) for t0,X0,w in((430,600,70),(980,640,110))); s=min(s,1); v=1.75*v0*(1-.93*s); x+=v*3; t+=3; p.append((t,H-x,s))
        for a_,b_ in zip(p,p[1:]): s=a_[2]; d.line((*a_[:2],*b_[:2]),fill=(int(26+229*s),int(220-80*s),int(204-160*s),235),width=3)
    im.save(O+'koti_dash2.png')
    im=Image.fromarray(tone(bg)); d=ImageDraw.Draw(im,'RGBA'); r=random.Random(2)             # 교통량-밀도 관계 + 시간대 파형
    for i in range(1400): k=r.random(); q=(4*k*(1-k))**.9*(1 if k<.45 else .82)+r.gauss(0,.045); X_,Y_=60+k*640,H-60-q*480; d.ellipse((X_-4,Y_-4,X_+4,Y_+4),fill=(26,220,204,170) if k<.45 else (255,150,50,170))
    d.line((60,H-60,710,H-60),fill=(190,210,214,180),width=3); d.line((60,60,60,H-60),fill=(190,210,214,180),width=3)
    for j in range(3):
        y0=200+j*200; p=[(790+i*7.6,y0-(90*math.exp(-((i-24)/9)**2)+110*math.exp(-((i-70)/12)**2)+r.uniform(0,10))*(.6+.2*j)) for i in range(100)]; c=[(26,220,204),(255,150,50),(200,225,228)][j]; d.polygon(p+[(p[-1][0],y0),(p[0][0],y0)],fill=(*c,60)); d.line(p,fill=(*c,255),width=4)
    im.save(O+'koti_dash3.png'); print('dash')
def finish(L,out,base,g1=5,g2=22):
    L.flush(1.); g=np.stack([gb(L.acc[...,i],g1)*.9+gb(L.acc[...,i],g2)*.8 for i in range(3)],-1); Image.fromarray(film(base+L.acc*1.5+g,.75,.004)).save(O+out); print(out)
def curve(P,n=160):
    P=[np.array(q,float) for q in P]; Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]; t=np.linspace(0,1,n//(len(P)-1),endpoint=False)[:,None]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o)
def airspace(out='koti_sky.png',W=2880,H=720):
    """접근관제 화면풍: 거리 원, 활주로, 도착·출발 흐름, 항공기 표식(가상의 공역)"""
    L=Pt(W,H); r=random.Random(12); cx,cy=W*.46,H*.54; y,x=np.mgrid[0:H,0:W].astype('f4'); d=np.hypot(x-cx,y-cy); base=(np.array([.004,.020,.028])*np.exp(-d/900)[...,None]+np.array([.002,.005,.009])).astype('f4')
    for k in range(1,9): q=k*165; L.line([(cx+q*math.cos(t),cy+q*math.sin(t)) for t in np.linspace(0,6.2832,260)],TEAL,2,.20)
    for a in range(0,360,15): c,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); L.line([(cx+165*c,cy+165*s_),(cx+1650*c,cy+1650*s_)],TEAL,1,.13)
    for o in(-9,9): L.line([(cx-74,cy+o*1.0-14),(cx+74,cy+o*1.0+14)],WHT,6,.95)
    ax=np.array([math.cos(.187),math.sin(.187)]); L.line([(cx-ax[0]*620,cy-ax[1]*620),(cx-ax[0]*90,cy-ax[1]*90)],WHT,2,.35); C=np.array([cx,cy])
    fl=[]
    for i in range(11): a=math.pi+r.uniform(-1.25,1.25); f=np.array([cx+1500*math.cos(a),cy+700*math.sin(a)]); m_=C-ax*r.uniform(430,640)+np.array([r.uniform(-60,60),r.uniform(-120,120)]); fl.append((curve([f,(f+m_)/2+np.array([0,r.uniform(-90,90)]),m_,C-ax*300,C-ax*90]),TEAL))
    for i in range(9): a=r.uniform(-1.1,1.1); f=np.array([cx+1650*math.cos(a),cy+700*math.sin(a)]); m_=C+ax*r.uniform(320,480)+np.array([0,r.uniform(-90,90)]); fl.append((curve([C+ax*90,C+ax*230,m_,(f+m_)/2+np.array([0,r.uniform(-70,70)]),f]),AMB))
    for i in range(16): a,b=r.uniform(-50,H+50),r.uniform(-50,H+50); fl.append((curve([(-40,a),(W*.33,a*.6+b*.4+r.uniform(-60,60)),(W*.66,a*.3+b*.7+r.uniform(-60,60)),(W+40,b)]),TEAL*.5+WHT*.3))
    used=[]
    for j,(q,c) in enumerate(fl):
        L.line(q,c,3 if j<20 else 2,.55 if j<20 else .28)
        for k in range(3 if j<20 else 2):
            i=r.randrange(8,len(q)-8); t=q[i+3]-q[i]; t=t/max(np.linalg.norm(t),1e-6); n=np.array([-t[1],t[0]]); z=q[i]
            if any(math.hypot(z[0]-u[0],(z[1]-u[1])*2.2)<120 for u in used): continue            # 분리 간격
            used.append(z); L.line([z-t*46,z],c,4,.9); L.line([z+t*11,z-t*8+n*9,z-t*4,z-t*8-n*9,z+t*11],WHT,4,1.); L.line([z+np.array([9,-9]),z+np.array([26,-26]),z+np.array([64,-26])],WHT,2,.55); [L.line([z+np.array([66,-34+h_*9]),z+np.array([66+r.randrange(24,52),-34+h_*9])],c,4,.6) for h_ in range(2)]
    finish(L,out,base)
def hdmap(out='koti_hdmap.png',W=2880,H=720):
    """정밀도로지도 조감: 차로 경계, 인지한 차량 상자, 예측 궤적, 라이다 점"""
    L=Pt(W,H); r=random.Random(5); g=np.random.default_rng(5); lw=30; base=np.zeros((H,W,3),'f4')+np.array([.002,.006,.010],'f4'); cy=H*.52; X=[W*.17,W*.50,W*.82]
    for sd in(-1,1):
        for k in range(1,4):
            segs=[0]+[v for x_ in X for v in(x_-120,x_+120)]+[W]
            for a,b in zip(segs[::2],segs[1::2]):
                if k==3: L.line([(a,cy+sd*k*lw),(b,cy+sd*k*lw)],TEAL,4,.85)
                else: [L.line([(u,cy+sd*k*lw),(min(u+34,b),cy+sd*k*lw)],WHT,3,.5) for u in np.arange(a,b,64)]
        for x_ in X:
            for a,b in((0,cy-120),(cy+120,H)): L.line([(x_+sd*2*lw,a),(x_+sd*2*lw,b)],TEAL,4,.85); [L.line([(x_+sd*lw,u),(x_+sd*lw,min(u+30,b))],WHT,3,.45) for u in np.arange(a,b,56)]
            L.line(curve([(x_+sd*120,cy-3*lw),(x_+sd*75,cy-3*lw-18),(x_+sd*2*lw,cy-120)]),TEAL,4,.85); L.line(curve([(x_+sd*120,cy+3*lw),(x_+sd*75,cy+3*lw+18),(x_+sd*2*lw,cy+120)]),TEAL,4,.85)
            for u in range(-5,6): L.line([(x_+sd*104-10,cy+u*15),(x_+sd*104+10,cy+u*15)],WHT,5,.40)
    [L.line([(a,cy),(b,cy)],AMB,4,.8) for a,b in zip([0]+[x_+120 for x_ in X],[x_-120 for x_ in X]+[W])]
    def car(x,y,a,c,l=46,w=20): q=np.array([(-l/2,-w/2),(l/2,-w/2),(l/2,w/2),(-l/2,w/2),(-l/2,-w/2)]); R_=np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]]); L.line(q@R_+[x,y],c,4,1.); L.line(np.array([(l*.1,-w/2),(l*.1,w/2)])@R_+[x,y],c,3,.8)
    used=[]
    for i in range(60):                                      # 차량과 예측 궤적
        sd=r.choice((-1,1)); y_=cy+sd*(r.choice((.5,1.5,2.5)))*lw; x_=r.uniform(40,W-40)
        if any(abs(u[1]-y_)<5 and abs(u[0]-x_)<170 for u in used) or (sd>0 and abs(x_-X[1])<200): continue
        used.append((x_,y_)); dr=1 if sd>0 else -1; c=TEAL if r.random()<.7 else AMB; car(x_,y_,0,c,46 if r.random()<.85 else 96); e=r.uniform(120,300)
        for o in(-10,0,10): L.line(curve([(x_+dr*30,y_),(x_+dr*(30+e*.5),y_+o*.4),(x_+dr*(30+e),y_+o*2)],60),c,2,.55 if o else .9)
    for x_ in X:
        for i in range(5): sd=r.choice((-1,1)); car(x_+(-1 if i%2 else 1)*(.5+i//2%2)*lw,(60+i*22 if i<3 else cy+90+i*45),math.pi/2,AMB if r.random()<.4 else TEAL)
        if x_==X[1]: car(x_-170,cy+1.5*lw,0,WHT); L.line(curve([(x_-140,cy+1.5*lw),(x_-20,cy+1.3*lw),(x_+.5*lw,cy-40),(x_+.5*lw,cy-220)],90),WHT,7,.9)
    pt=np.zeros((H,W),'f4')                                  # 라이다: 건물 외곽과 동심 스캔선
    for a,b in zip([0]+X,X+[W]):
        for y0,y1 in((cy-330,cy-3*lw-42),(cy+3*lw+42,cy+330)):
            x0=a+110
            while x0<b-150: w_=r.uniform(90,190); x1=min(x0+w_,b-105); n=5200; s_=g.random(n)*2*((x1-x0)+(y1-y0)); wx=x1-x0; wy=y1-y0; px=np.where(s_<wx,x0+s_,np.where(s_<wx+wy,x1,np.where(s_<2*wx+wy,x1-(s_-wx-wy),x0))); py=np.where(s_<wx,y0,np.where(s_<wx+wy,y0+s_-wx,np.where(s_<2*wx+wy,y1,y1-(s_-2*wx-wy)))); px=px+g.normal(0,1.6,n); py=py+g.normal(0,1.6,n); ok=(px>0)&(px<W-1)&(py>0)&(py<H-1); np.add.at(pt,(py[ok].astype(int),px[ok].astype(int)),.5); x0=x1+r.uniform(14,40)
    y,x=np.mgrid[0:H,0:W].astype('f4'); d=np.hypot(x-W*.5+130,y-cy-1.5*lw); ring=(np.abs(np.mod(d,26+d*.012)-3)<1.1)*np.exp(-d/520)*(g.random((H,W))<.6); base+=(np.minimum(pt,2.2)[...,None]*TEAL*.55+ring[...,None]*(TEAL*.7+WHT*.2)*.55).astype('f4'); finish(L,out,base)
if __name__=='__main__':
    w=sys.argv[1:] or['city','drive','rail','dash']
    if 'city' in w: city()
    if 'drive' in w: drive(sky=skyimg(),**({'W':3600,'out':'koti_t.jpg'} if 'test' in w else {}))
    if 'rail' in w: rail()
    if 'dash' in w: dash()
    if 'wall' in w or not sys.argv[1:]: airspace(); hdmap()
