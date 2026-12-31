"""한국개발연구원(KDI) 본관과 두 날개(서 연구원동, 동 국제정책대학원동), 둘레 마당.  build()
===============================================================================
[좌표]  건물 축에 맞춘 로컬 미터(x 동, y 북, 원점은 본관 남면 가운데 바닥)로 그린다. w2(x,y) 가 월드, loc(X,Y) 가 거꾸로. 축은 8.3도 돌아가 있다
        z=0 은 남쪽 마당(실제 EL 41.5), 월드 높이는 Z0+z. 정문 광장과 대학원 안마당은 +4.7, +4.3 이다(북쪽 정문이 2층)
        외곽선은 시공 배치도를 위성사진에 맞춘 값(ref_KDI/outline.json). LOT 은 이 파일이 덮는 땅(월드 좌표). H(X,Y) 는 월드 좌표의 바닥 높이
[짜임]  본관: 3~6층이 돌 액자 상자로 떠 있고(z 7.8~31.4) 남·북면은 브론즈 유리, 밑은 푸른 회색 돌 기둥과 물러난 유리
        날개: 남·북 바깥 면은 흰 세로 띠와 홈이 1.82 m 마다 번갈아 서고, 윗선(22.8→19.3)과 아랫선(7.8→3.3)이 함께 꺾인다. 끝은 위로 갈수록 바깥으로 기운다
        안마당 면은 흰 벽에 띠창(대학원동은 세로 틈창). 본관과 날개 사이는 3층 유리 연결부, 위가 4층 옥상정원
[추정]  높이는 드론 사진에서 되짚은 값(±0.5~1 m). 본관 서쪽 면과 안마당 아래층의 창 배열, 옥상 설비 배치는 사진에 보이는 만큼만 맞추고 나머지는 지어냈다
        북쪽 주차장은 실제로는 정문보다 낮지만, 배경 지형(산자락)이 그 자리에서 높아 지형을 덮는 비탈로 만들었다
==============================================================================="""
from lib import *
import facade as K, land as L, area, os, glob
b_='KDI'; TH=math.radians(8.3); OX,OY=466.666,-1535.277; C_,S_=math.cos(TH),math.sin(TH); Z0=10.5; CACHE='/srv/render/nb_cache'
def w2(x,y=None): x,y=(x[0],x[1]) if y is None else (x,y); return (OX+C_*x-S_*y,OY+S_*x+C_*y)
def loc(X,Y): a,b=X-OX,Y-OY; return C_*a+S_*b,-S_*a+C_*b
WW=[(-25.7,.1),(-39.1,37.7),(-120.6,59.2),(-125.,43.1),(-58.6,25.5),(-52.5,9.6),(-99.9,-9.2),(-94.,-24.6)]
WE=[(26.,.2),(106.,-29.),(106.7,-11.),(46.,11.1),(51.2,25.7),(93.4,25.7),(93.4,42.6),(41.3,42.4)]
HX=19.2; HY=38.5; ZB,ZT=7.8,31.4                                        # 본관 상자
LOTL=[(-168.,107.),(-168.,45.),(-150.,-46.),(150.,-50.),(172.,-44.),(172.,107.)]
LOT=[w2(*p) for p in LOTL]
_c=w2(-33.,-39.); _t=w2(-.4,0.)
STOP=((*_c,Z0+2.9),(*_t,Z0+13.4),18.5)      # 남서쪽 잔디마당 끝에서: 햇빛 받는 KDI 탑과 떠 있는 상자, 꺾인 두 날개가 양옆으로 뻗는다. 왼쪽 날개의 긴 간판이 잘려 보이지 않는 자리다
PI=math.pi; rr=lambda *a:random.Random('kdi'+'_'.join(map(str,a))); R3=lambda v:round(float(v),3)
def Ed(p,q,i=0): e=K.Edge(w2(*p),w2(*q),b_,0,1,0,0,i); return e
def put(me,mx,k='panel',f=0,u=.5,lit=None,lg=None): return K.put(me,mx,b_,f,k,u,lit,lg)
def fr(x,y,z=0.,rot=0.): X,Y=w2(x,y); return Matrix.Translation((X,Y,Z0+z))@Matrix.Rotation(TH+rot,4,'Z')
# ================================================================ 재질
def mats():
    K.mats(); L.plantmats(); L.hardmats(); m=K.metal
    m('k_kwh','#dcdfe2',.36,.12,jit=.022,tilt=.007,streak=.05); m('k_kgr','#8f9499',.38,.30,jit=.03,tilt=.007,streak=.05); m('k_klg','#b8bbbe',.36,.30,jit=.03,tilt=.008,streak=.06)
    m('k_kfrm','#2e2a26',.36,.5,jit=.05,streak=0,tilt=.002,wave=0); m('k_kcap','#c9cdd0',.34,.5,jit=.03,tilt=.006,streak=.04); m('k_kroof','#a4abaf',.44,.55,jit=.025,tilt=.010,wave=.006,streak=.03); m('k_kblue','#2f5fa0',.4,.2,streak=0)
    K.coated('k_kbrz',.13,(1.,.96,.90),(.62,.56,.44),tilt=.0035,wave=.0035,bow=.010); K.coated('k_kspn',.13,(1.,.95,.88),None,tilt=.0035,wave=.0035,body=(.036,.031,.025)); K.coated('k_kteal',.08,(.8,1.,.97),(.30,.74,.68),tilt=.003,wave=.001)
    L.granite('k_kbls','#878e93','#969ca0',70.,.5,.45,.12,.7); L.granite('k_kstep','#74766f','#8b8c84',60.,.75,.3,.25); L.granite('k_kpl','#b7b4ae','#c4c1ba',90.,.62,dirt=.2); L.woodmat('k_kdeck','#7d6250','#8f7360')
    # 본관 판재: 세로결이 또렷한 밝은 회백색 돌판
    if 'k_klawn' not in M:                                                          # 초여름 한국잔디: 채도가 낮고 자리마다 밀도와 색이 다르다
        q=mat('k_klawn','#56643a',.95,spec=.12); N,p=nt(q); w=N.n('ShaderNodeNewGeometry').outputs['Position']; im=[]
        for sc in(1.7,4.3):
            x=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeMapping',Vector=w,Scale=(1/sc,)*3,Rotation=(0,0,sc)).outputs[0]); x.image=bpy.data.images.load(L.PH+'tex/leafy_grass_diff.jpg',check_existing=True); im.append(N.n('ShaderNodeSeparateColor',i0=x.outputs[0]).outputs[1])
        g=N.math('ADD',N.math('MULTIPLY',im[0],1.0),N.math('MULTIPLY',im[1],.8)); big=N.noise(w,.07,4.,.6); mid=N.noise(w,.45,5.,.65); t=N.math('ADD',g,N.math('MULTIPLY',N.math('SUBTRACT',mid,.5),.34)); c=N.ramp(t,[(.10,'#232d15'),(.40,'#3f5029'),(.68,'#5a693a'),(.95,'#767c4e')]); d=N.math('MULTIPLY',N.ramp(N.math('ADD',N.math('MULTIPLY',big,.7),N.math('MULTIPLY',mid,.3)),[(.44,0.),(.62,1.)]),.30); c=N.mix(d,c,N.ramp(t,[(.12,'#3b371f'),(.5,'#74693f'),(.95,'#998c60')]))
        N.t.links.new(K._vm(N,'MULTIPLY',c,N.ramp(big,[(.3,.70),(.7,.90)])),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.8,Distance=.03,Height=im[0]).outputs[0],p.inputs['Normal']); L.leafmat('l_kturf','#3f5528','#5f7239','#8a9455',.30,.55,.35,jo=.015,big=.24); L.leafmat('l_kmet','#46632a','#64813a','#8ea553',.34,.5)
    if 'k_kstn' not in M:
        q=mat('k_kstn','#d2cec6',.6,spec=.35); N,p=nt(q); h=K._hash(N); o=N.n('ShaderNodeTexCoord').outputs['Object']; v=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=o); v.inputs[1].default_value=(17.,17.,.55); s=K._vm(N,'ADD',v.outputs[0],K._vm(N,'SCALE',N.n('ShaderNodeCombineXYZ',i0=h[0],i1=h[1],i2=h[2]).outputs[0],sc=60.))
        g=N.ramp(N.noise(s,1.,5.,.62),[(.28,.80),(.5,1.),(.74,1.09)]); w=N.ramp(N.noise(N.n('ShaderNodeNewGeometry').outputs['Position'],.23,4.,.6),[(.3,.93),(.7,1.04)]); c=N.mix(h[0],hexc('#d3cfc7'),hexc('#b9b4ab')); N.t.links.new(K._vm(N,'MULTIPLY',K._vm(N,'MULTIPLY',c,g),w),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.25,Distance=.004,Height=N.noise(s,1.4,4.)).outputs[0],p.inputs['Normal'])
        q=M['k_blind'].copy(); q.name='k_kblind'; M['k_kblind']=q; N=NT(q.node_tree); p=q.node_tree.nodes['Principled BSDF']; h=K._hash(N); N.t.links.new(N.mix(h[0],hexc('#d0ceb8'),hexc('#bdb9a2')),p.inputs['Base Color']); q.cycles.emission_sampling='NONE'
        from assets import pbr
        pbr('k_krf','brushed_concrete',5.,rough=1.1,bump=.5,sat=.30,val=1.85,tint='#e4e0d8'); q=mat('k_ksign','#2c3138',.45,.2,emit=.0); I=q.node_tree.nodes['Principled BSDF'].inputs; I['Emission Color'].default_value=(1,1,1,1); I['Emission Strength'].default_value=2.2; q=mat('k_ksigo','#d9552a',.4,0,emit=1.6); mat('k_kgrn','#1f6b4f',.4,.1); mat('k_kflag','#e8e9ea',.8)
        pbr('k_krock','rock_boulder_dry',1.9,rough=1.,bump=2.2,sat=.55,val=.50)
# ================================================================ 판 다각형
def clipp(P,x0,x1,z0,z1): return L.crect(list(P),x0,x1,z0,z1)
def pcas(k,P,y,mt,th=.035,ch=.004,keep=False):
    """볼록 다각형 판 한 장(x,z): 앞면, 깎인 가장자리, 뒤로 접힌 옆면"""
    P=[p for i,p in enumerate(P) if math.dist(p,P[i-1])>1e-3]; n=len(P)
    if n<3: return
    a=L.area2(P)
    if abs(a)<2e-3: return
    if a>0: P=P[::-1]
    Q=[]
    for i in range(n):
        p,q,r=[np.array(P[(i+j)%n]) for j in(-1,0,1)]; u=(q-p)/np.linalg.norm(q-p); v=(r-q)/np.linalg.norm(r-q); nu,nv=np.array([u[1],-u[0]]),np.array([v[1],-v[0]]); m=nu+nv; m=m/max(m@nu,.4); Q.append(tuple(q+m*ch))
    vs=[(x,y,z) for x,z in Q]+[(x,y-ch,z) for x,z in P]+[(x,y-th,z) for x,z in P]
    k.add(vs,[tuple(range(n))]+[(i+n*j+n,(i+1)%n+n*j+n,(i+1)%n+n*j,i+n*j) for j in(0,1) for i in range(n)],mt)
GR=1.36; ZS=[ZB+GR*i for i in range(-7,20)]                              # 가로 줄눈(전체 공통)
def prow(k,P,y,mt,th=.035,zs=ZS,g=.014,mod=None,back=True):
    """다각형을 가로 줄눈과 세로 칸(mod)으로 나눠 판으로 붙인다"""
    x0,x1=min(p[0] for p in P),max(p[0] for p in P); z0,z1=min(p[1] for p in P),max(p[1] for p in P); n=max(1,round((x1-x0)/mod)) if mod else 1
    Z=[z0-1]+[z for z in zs if z0+.12<z<z1-.12]+[z1+1]
    if back: B=[p for p in P]; B=B if L.area2(B)<0 else B[::-1]; k.add([(x,y-.024,z) for x,z in B],[tuple(range(len(B)))],'k_seal')
    for a,c in zip(Z,Z[1:]):
        for i in range(n):
            q=clipp(P,x0+(x1-x0)*i/n+(g/2 if i else -1),x0+(x1-x0)*(i+1)/n-(g/2 if i<n-1 else -1),a+g/2,c-g/2)
            if len(q)>2: pcas(k,q,y,mt,th)
def wallb(k,x0,x1,z0,z1,op,mt,y=0.,mod=1.4,rev=.28,zs=ZS,th=.035,revm=None):
    """구멍 난 판벽. op=[(xa,xb,za,zb)..]: 구멍 둘레의 안쪽 면까지 만든다"""
    Z=sorted({z0,z1}|{z for z in zs if z0+.25<z<z1-.25 and not any(c+.0<z<d and False for _,_,c,d in op)}|{q for _,_,c,d in op for q in(c,d) if z0<q<z1}); Z=[z for i,z in enumerate(Z) if i==0 or z-Z[i-1]>.02]; g=.007
    k.pane(x0,x1,z0,z1,y-.03,'k_seal') if not op else None
    for a,c in zip(Z,Z[1:]):
        m=(a+c)/2; X=[x0]
        for xa,xb,za,zb in sorted(op):
            if za<m<zb: X+=[xa,xb]
        X.append(x1)
        for p,q in zip(X[::2],X[1::2]):
            if q-p<.02: continue
            n=max(1,round((q-p)/mod))
            for i in range(n): u,v=p+(q-p)*i/n,p+(q-p)*(i+1)/n; k.cas(u+(g if i else 0),v-(g if i<n-1 else 0),a+(g if a>z0 else 0),c-(g if c<z1 else 0),y,mt,th); (k.pane(u,v,a,c,y-.03,'k_seal') if op else None)
    r=revm or mt
    for xa,xb,za,zb in op:
        for x,s in((xa,1),(xb,-1)): k.quad([(x,y-rev,za),(x,y-.004,za),(x,y-.004,zb),(x,y-rev,zb)] if s<0 else [(x,y-.004,za),(x,y-rev,za),(x,y-rev,zb),(x,y-.004,zb)],r)
        k.quad([(xa,y-rev,zb),(xb,y-rev,zb),(xb,y-.004,zb),(xa,y-.004,zb)],r); k.quad([(xb,y-rev,za),(xa,y-rev,za),(xa,y+.02,za),(xb,y+.02,za)],r); k.b(xa,xb,y-.004,y+.02,za-.03,za,r)
def uniq(name,fn,origin='z'): k=K.Kit(); fn(k); return k.mesh('k_kdi_'+name,False,origin)
# ================================================================ 유리
def gl(w,cols,rows,var=0,yg=-.30,mul=.05,cap=.025,blind=.8,opens=.10,glass='k_kbrz',ends=True,hcap=None):
    """브론즈 유리 한 벌: 짙은 갈색 틀, 유리, 스팬드럴(s), 여는 창(o), 베이지 롤블라인드. rows=[(z0,z1,종류)..]"""
    key=('kgl',R3(w),cols,tuple((R3(a),R3(b),t) for a,b,t in rows),var,yg,mul,cap,blind,opens,glass,ends)
    def fn(k):
        r=random.Random(repr(key)); X=[-w/2+w*i/cols for i in range(cols+1)]; Z=[rows[0][0]]+[q[1] for q in rows]; z0,z1=Z[0],Z[-1]; h=mul/2; F='k_kfrm'
        for i,x in enumerate(X):
            if i==cols and not ends: continue
            a,c=(x,x+mul) if i==0 and ends else (x-mul,x) if i==cols else (x-h,x+h); k.cb(a,c,yg-.10,yg+cap,z0,z1,F,.004)
        for j,z in enumerate(Z): a,c=(z,z+mul) if j==0 else (z-mul,z) if j==len(Z)-1 else (z-h,z+h); k.cb(-w/2,w/2,yg-.09,yg+cap-.006,a,c,F,.004)
        op={(i,j) for i in range(cols) for j,q in enumerate(rows) if q[2]=='o' and r.random()<opens}; V=[q for q in rows if q[2]=='v']; H=None
        for i in range(cols):
            a,b=X[i]+h,X[i+1]-h
            for j,(z,q,t) in enumerate(rows):
                c,d=z+h,q-h
                if (i,j) in op:
                    k.at(Matrix.Translation((0,yg+.02,d))@Matrix.Rotation(-math.radians(r.choice([16,22,28])),4,'X')@Matrix.Translation((0,0,-d))); k.ring(a+.004,b-.004,c+.004,d-.004,.045,-.03,.012,'k_klg'); k.pane(a+.045,b-.045,c+.045,d-.045,0.,glass); k.at(); k.pane(a,b,c,d,yg-.09,'k_dark'); continue
                k.pane(a,b,c,d,yg,'k_kspn' if t=='s' else glass)
                if t=='s': k.pane(a,b,c,d,yg-.08,'k_dark')
                if t=='o': k.ring(a+.01,b-.01,c+.01,d-.01,.03,yg-.03,yg+.010,F)
            if V:
                if H is None or r.random()<.45: H=0 if r.random()>blind else r.choice([1,1,1,1,1,.92,.8,.6,.4,.2])
                if H: zt,zb=V[-1][1]-h,V[0][0]; zb=zt-(zt-zb)*H; k.pane(a+.012,b-.012,zb,zt,yg-.13,'k_kblind'); k.cb(a+.012,b-.012,yg-.142,yg-.118,zb-.02,zb,'k_mull',.003)
    return K.cached(key,fn)
def glrun(E,s0,s1,rows,mod=1.5,nc=3,y=0.,yg=-.30,f=0,R=None,nv=10,k='bay',**a):
    """유리면을 nc 칸씩 나눠 놓는다"""
    n=max(1,round((s1-s0)/mod)); w=(s1-s0)/n; j=0; r=rr('g',R3(s0),f,R3(E.L),R3(E.p0[0]))
    while j<n: m=min(nc,n-j); c=s0+w*(j+m/2); q=round(w*m,2); put(gl(q,m,rows,r.randrange(nv),yg,**a),E.mx(c,Z0,y,w*m/q),k,f,.5,K._litat(R or [],c) or (0,.5)); j+=m
def rooms(E,f,s0,s1,z,y=-.45,depth=5.4,seed=0,kinds=('open','cell','meet','lib','exec','lounge','lab','store'),prob=.62): return K.rooms(E,f,s0,s1,y,None,prob,depth,kinds,seed,Z0+z,False)
# ================================================================ 날개: 흰 띠와 홈
P_=1.82; GW=1.0; DG=.30
def ramp(q,*k): return float(np.interp(q,[a for a,_ in k],[b for _,b in k]))
def bayshape(w,zb,zt,gw,wins,gm,deep):
    """띠 하나와 홈 하나. 로컬 +x 는 왼쪽. zb=(왼, 가운데왼, 가운데오, 오른) 아랫선, zt 윗선. 홈이 가운데, 띠는 양옆 반쪽이 아니라 오른쪽에 하나"""
    pass
def poly(E,f,Q,y,mt,k='panel',th=.035,mod=None,back=True,zs=ZS):
    """변 위의 (s,z) 다각형 한 장(고유 메시). 줄눈으로 나눈다"""
    c=(min(p[0] for p in Q)+max(p[0] for p in Q))/2; put(uniq('poly',lambda q:prow(q,[(-(s-c),z) for s,z in Q],y,mt,th,zs,mod=mod,back=back)),E.mx(c,Z0),k,f)
class Face:
    """날개의 바깥 면. q 는 본관 쪽 끝에서 잰 거리, T(q) 윗선, B(q) 아랫선, W(q) 그 자리의 창 목록, inn: q=s 인가"""
    def __init__(s,E,inn,T,B,W,gm,L0,L1,q0=1.2,skip=(),n=None): s.E,s.inn,s.T,s.B,s.W,s.gm,s.L0,s.L1,s.q0,s.skip=E,inn,T,B,W,gm,L0,L1,q0,skip; s.L=E.L; s.n=n or int((E.L-.2-q0-GW/2)/P_)+1
    def S(s,q): return q if s.inn else s.L-q
    def cell(s,qa,qb,y,mt,zc=None,th=.035):
        """[qa,qb] 의 세로 조각을 아랫선·윗선으로 잘라 (x,z) 다각형들로"""
        pass
def stripe(F,f0=2):
    """흰 띠와 홈을 한 칸씩. 홈 안의 창은 층마다 따로 놓아 방의 불빛을 받는다"""
    E,T,B=F.E,F.T,F.B; sg=-1 if F.inn else 1; RM={}
    def shape(ws,wb,za,zc,ta,tc,key,wins,gm):
        def fn(k):
            # 띠: x = sg*(q-qc), qc 는 홈 가운데
            q0,q1,q2=-GW/2,GW/2,GW/2+wb; zb=lambda q:za+(zc-za)*(q-q0)/(q2-q0); zt=lambda q:ta+(tc-ta)*(q-q0)/(q2-q0); P=[(sg*q1,zb(q1)),(sg*q2,zb(q2)),(sg*q2,zt(q2)),(sg*q1,zt(q1))]; prow(k,P,0.,'k_kwh',DG+.06)
            Z=[None]+[v for w in wins for v in w[:2]]+[None]; G=[(sg*q0,zb(q0)),(sg*q1,zb(q1)),(sg*q1,zt(q1)),(sg*q0,zt(q0))]; x0,x1=sorted((sg*q0,sg*q1))
            for a,c in zip(Z[::2],Z[1::2]):
                q=clipp(G,x0-1,x1+1,-99 if a is None else a,99 if c is None else c)
                if len(q)>2 and abs(L.area2(q))>.05: prow(k,q,-DG,gm,.035)
            for a,c in((q0,q2),):                                           # 아래로 보이는 밑면
                p=[(sg*a,-.012,zb(a)),(sg*c,-.012,zb(c)),(sg*c,-1.15,zb(c)),(sg*a,-1.15,zb(a))]; k.add(p,[(0,1,2,3) if sg<0 else (3,2,1,0)],'k_klg')
        return K.cached(('kbay',sg,R3(wb),R3(za),R3(zc),R3(ta),R3(tc),tuple((R3(a),R3(b)) for a,b,*_ in wins),gm),fn)
    for i in range(F.n):
        q=F.q0+P_*i; qa,qb=q-GW/2,q+P_-GW/2
        if i==F.n-1: qb=q+GW/2+.42
        if any(qa<b-.05 and qb>a+.05 for a,b in F.skip): continue
        za,zc,ta,tc=B(qa),B(qb),T(qa),T(qb); lo,hi=max(B(qa),B(q+GW/2)),min(T(qa),T(q+GW/2)); W=[w for w in F.W(q,i) if w[0]>=lo+.02 and w[1]<=hi-.3]; s=F.S(q)
        put(shape(0,qb-q-GW/2,za,zc,ta,tc,0,W,F.gm),E.mx(s,Z0),'panel',f0)
        for a,b,rows,fl,zr in W:
            if zr is None: put(louv(GW,b-a),E.mx(s,Z0+a,-DG),'panel',fl); continue
            if fl not in RM:
                qs=[F.q0+P_*j for j in range(F.n) if any(w[3]==fl for w in F.W(F.q0+P_*j,j))]; a0,a1=sorted((F.S(max(.6,min(qs)-1)),F.S(min(F.L-.6,max(qs)+1)))); RM[fl]=rooms(E,fl,max(a0,.3),min(a1,E.L-.3),zr,-.55)
            put(gl(GW,1,rows,rr('w',i,fl,R3(E.L)).randrange(14),-DG-.05,blind=.86,opens=.13),E.mx(s,Z0),'bay',fl,.5,K._litat(RM[fl],s) or (0,.5))
    # 양 끝: 기운 선까지 흰 판으로 채운다
    qe=F.q0-GW/2; q9=F.q0+P_*(F.n-1)+GW/2+.42
    for q,Lf,sd in((qe,F.L0,-1),(q9,F.L1,1)):
        base=0. if sd<0 else F.L; zs_=sorted({B(q),T(q)}); z0,z1=zs_; Q=[(F.S(q),z0),(F.S(base+sd*Lf(z0)),z0),(F.S(base+sd*Lf(z1)),z1),(F.S(q),z1)]; poly(E,f0,Q,0.,'k_kwh' if F.gm=='k_kwh' or sd<0 and False else F.gm if sd else 'k_kwh',th=.36,mod=1.5)
def louv(w,h):
    def fn(k): k.ring(-w/2,w/2,0,h,.04,-.12,.0,'k_kgr'); k.pane(-w/2,w/2,0,h,-.12,'k_dark'); [k.add([(-w/2+.04,-.09,z+.05),(w/2-.04,-.09,z+.05),(w/2-.04,-.01,z),(-w/2+.04,-.01,z)],[(0,3,2,1),(0,1,2,3)],'k_kgr') for z in np.arange(.05,h-.08,.10)]
    return K.cached(('klv',R3(w),R3(h)),fn,origin='')
U1=[(9.2,10.35,'o'),(10.35,12.9,'v'),(12.9,13.45,'s')]; U2=[(13.45,14.25,'s'),(14.25,15.35,'o'),(15.35,17.7,'v')]; U5=[(18.4,19.15,'o'),(19.15,20.8,'v')]; U0=[(5.4,6.05,'o'),(6.05,7.5,'v')]; UB=[(4.62,5.6,'f'),(5.6,7.35,'v')]
def coping(E,pts,w=.55,mt='k_kcap',y=.03):
    """윗선을 따라가는 덮개. pts [(s,z)..]"""
    for (a,z0),(c,z1) in zip(pts,pts[1:]):
        n=max(1,round(abs(c-a)/3.)); 
        for i in range(n):
            s0,s1=a+(c-a)*i/n,a+(c-a)*(i+1)/n; h0,h1=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n; m=(s0+s1)/2; hw=(s1-s0)/2-.003; dz=R3((h1-h0)/2)
            def fn(k):
                pr=[(y-w,-.05),(y-w,.035),(y-.008,.055),(y,.048),(y,-.06),(y-.012,-.06),(y-.012,-.01),(y-w+.012,-.01)]; n_=len(pr); vs=[(-sx*hw,p,z+sx*dz) for sx in(-1,1) for p,z in pr]; k.add(vs,[(i_,(i_+1)%n_,(i_+1)%n_+n_,i_+n_) for i_ in range(n_)] ,mt)
            put(K.cached(('kcop',R3(hw),dz,w,mt,y),fn,origin=''),E.mx(m,Z0+(h0+h1)/2),'roof',5)
def backwall(E,pts,z0,y=-.52,mt='k_kwh'):
    """옥상 쪽에서 보이는 난간벽 뒷면"""
    c=(pts[0][0]+pts[-1][0])/2; Q=[(-(s-c),z) for s,z in pts]+[(-(pts[-1][0]-c),z0),(-(pts[0][0]-c),z0)]
    def fn(k):
        k.at(Matrix.Rotation(PI,4,'Z'))
        for (a,h0),(b,h1) in zip(pts,pts[1:]):
            n=max(1,round((b-a)/3.))
            for i in range(n): u,v=a+(b-a)*i/n,a+(b-a)*(i+1)/n; hu,hv=h0+(h1-h0)*i/n,h0+(h1-h0)*(i+1)/n; pcas(k,[(u-c+.006,z0),(v-c-.006,z0),(v-c-.006,hv),(u-c+.006,hu)],-y,mt,.05)
        k.at()
    put(uniq('bk',fn),E.mx(c,Z0),'roof',5)
def lean(E,off,Fs,z0,z1,f,mt,openz=None,legs=(.8,4.2,.8,4.2),hole=(),mod=1.6,capw=2.6,deck=18.3):
    """바깥으로 기운 끝면. off(z) 는 기운 거리, Fs=(왼쪽 면의 변, 끝인지) 와 (오른쪽..) 으로 모서리를 맞춘다. openz 가 있으면 그 아래를 파낸다"""
    def corner(Fa,atend,z): d=Fa.d if atend else -Fa.d; l=off(z)/float(d@E.n); q=(Fa.p1 if atend else Fa.p0)+d*l; return float((q-E.p0)@E.d)
    o0,o1=off(z0),off(z1); ang=math.atan2(o1-o0,z1-z0); hyp=math.hypot(o1-o0,z1-z0); c=E.L/2; mx=E.mx(c,Z0+z0,o0)@Matrix.Rotation(-ang,4,'X'); v=lambda z:(z-z0)/(z1-z0)*hyp; A=lambda z:corner(*Fs[0],z); Bq=lambda z:corner(*Fs[1],z); X=lambda s:-(s-c); zs=[v(z) for z in ZS]
    def fn(k):
        if openz is None: prow(k,[(X(A(z0)),0),(X(Bq(z0)),0),(X(Bq(z1)),hyp),(X(A(z1)),hyp)],0.,mt,.05,zs,mod=mod); return
        a,b_0,c_,d_=legs; vo=v(openz); ya=[(X(A(openz)),vo),(X(Bq(openz)),vo),(X(Bq(z1)),hyp),(X(A(z1)),hyp)]; prow(k,ya,0.,mt,.05,zs,mod=mod)
        l0,l1=(A(z0)+a,0),(A(openz)+b_0,vo); r0,r1=(Bq(z0)-c_,0),(Bq(openz)-d_,vo)
        prow(k,[(X(A(z0)),0),(X(l0[0]),0),(X(l1[0]),vo),(X(A(openz)),vo)],0.,mt,.05,zs,mod=1.8); prow(k,[(X(r0[0]),0),(X(Bq(z0)),0),(X(Bq(openz)),vo),(X(r1[0]),vo)],0.,mt,.05,zs,mod=1.8)
        Ri=Matrix.Rotation(ang,4,'X')                                             # 안쪽 되꺾임: 벽까지 수평으로
        def bk(p): q=Vector((X(p[0]),0,p[1])); w=Ri.inverted()@q if False else q; h=Matrix.Rotation(-ang,3,'X')@q; h2=Vector((h.x,-(o0),h.z)); return tuple(q),tuple(Matrix.Rotation(ang,3,'X')@h2)
        for p,q in((l0,l1),(l1,r1),(r1,r0)): a_,b__=bk(p); c__,d__=bk(q); k.add([a_,c__,d__,b__],[(0,1,2,3),(3,2,1,0)],'k_klg')
    put(uniq('lean',fn),mx,'panel',f)
    # 넓은 덮개
    n=max(1,round((Bq(z1)-A(z1))/1.6)); s0,s1=A(z1),Bq(z1); w=(s1-s0)/n; me=K.cached(('klcap',R3(w),capw),lambda k:[k.cas(-w/2+.004,w/2-.004,0,capw,0,'k_kcap',.05,.006),k.cb(w/2-.02,w/2+.02,-.004,.035,0,capw,'k_kcap',.004)],origin='')
    for i in range(n): put(me,E.mx(s0+w*(i+.5),Z0+z1+.02,o1+.03)@Matrix.Rotation(PI/2,4,'X'),'roof',5)
    put(uniq('lcb',lambda k:[k.cas((s0-c)+w*i+.004,(s0-c)+w*(i+1)-.004,deck,z1,0,'k_kwh',.05) for i in range(n)]),E.mx(c,Z0,o1-capw)@Matrix.Rotation(PI,4,'Z'),'roof',5)
    put(uniq('lcf',lambda k:k.b(-(s1-s0)/2+1.5,(s1-s0)/2-1.5,-1.2,o1-capw+.06,deck-.3,deck+.018,'k_krf')),E.mx((s0+s1)/2,Z0),'roof',5)      # 기운 벽과 옥상 사이 바닥
    return A,Bq
# ================================================================ 날개의 아래층과 안마당 면
def cols(E,ss,z0,z1,w=.5,d=.55,y=-.02,mt='k_kwh',f=0):
    for s in ss: z=z1(s) if callable(z1) else z1; h=R3(z-z0); put(K.cached(('kcl',w,d,h,mt),lambda k:[k.cb(-w/2,w/2,-d,0,GR*i+.004,min(h,GR*(i+1))-.004,mt,.006) for i in range(math.ceil(h/GR-.05))],origin=''),E.mx(s,Z0+z0,y),'col',f)
def wall(E,s0,s1,z0,z1,op=(),mt='k_kwh',y=0.,f=1,mod=1.4,seg=9.,rev=.28,zs=ZS,k='panel'):
    """판벽 한 구간. op 는 (s0,s1,z0,z1) 구멍 목록. seg 마다 물체를 나눈다"""
    cut=[s0]; 
    while s1-cut[-1]>seg*1.4:
        c=cut[-1]+seg
        for a,b,*_ in sorted(op):
            if a-.05<c<b+.05: c=b+.12 if b+.12<s1-.5 else c
        cut.append(c)
    cut.append(s1)
    for a,b in zip(cut,cut[1:]):
        c=(a+b)/2; O_=[(-(q[1]-c),-(q[0]-c),q[2],q[3]) for q in op if q[0]>a-.05 and q[1]<b+.05]; put(uniq('wall',lambda q:wallb(q,-(b-c),-(a-c),z0,z1,O_,mt,y,mod,rev,zs)),E.mx(c,Z0),k,f)
def ribbon(E,s0,s1,z0,z1,n,f,cw=.45,R=None,yg=-.28,mod=1.15,rows=None,zr=None,wood=None):
    """띠창: n 칸, 칸 사이 폭 cw 의 흰 기둥. 벽에는 구멍 목록을 돌려준다"""
    w=(s1-s0)/n; O_=[(s0+w*i+cw/2,s0+w*(i+1)-cw/2,z0,z1) for i in range(n)]; rows=rows or [(z0,z0+.72,'o'),(z0+.72,z1,'v')]; R=R or (rooms(E,f,max(s0,.4),min(s1,E.L-.4),(z0-.45) if zr is None else zr,-.45,seed=int(z0*10)))
    for a,b,*_ in O_: glrun(E,a,b,rows,mod,4,0.,yg,f,R)
    return O_
# ================================================================ 날개 두 채
def wing(side):
    """side 'W' 연구원동, 'E' 대학원동"""
    west=side=='W'; P=WW if west else WE; n=8; EE=[Ed(P[i],P[(i+1)%n],i) for i in range(n)]
    if west: eS,eN,eI,eA,eCA,eK,eCB,eZ=EE[7],EE[1],EE[0],EE[2],EE[3],EE[4],EE[5],EE[6]      # eA 북쪽 팔 끝, eCA 북쪽 팔 안마당 면, eK 이음 면, eCB 남쪽 팔 안마당 면, eZ 남쪽 팔 끝
    else: eS,eN,eI,eA,eCA,eK,eCB,eZ=EE[0],EE[6],EE[7],EE[5],EE[4],EE[3],EE[2],EE[1]
    inS,inN=(not west),west; T=lambda q:ramp(q,(12,22.8),(40,19.3)); oi=lambda z:3.*max(z-ZB,0)/15.; zl=3.3 if west else 4.55; oo=lambda z:.5+3.5*(z-zl)/(19.3-zl)
    LI=lambda Fa,atend,E_,o:(lambda z:o(z)/float((Fa.d if atend else -Fa.d)@E_.n))
    # --- 바깥 면
    if west:
        BS=lambda q:ramp(q,(34,ZB),(43,3.3)) if q<63.6 else ZB; BN=lambda q:ramp(q,(36,ZB),(45,3.5))
        def WS(q,i): w=[(9.2,13.45,U1,2,8.6),(13.45,17.7,U2,3,13.75)]; return ([(5.4,7.5,U0,1,4.9)] if 43.5<q<63 else [])+w+([(18.4,20.8,U5,4,17.95)] if i<6 else [])
        def WN(q,i): return ([(5.4,7.5,U0,1,4.9)] if q>46 else [])+[(9.2,13.45,U1,2,8.6),(13.45,17.7,U2,3,13.75)]+([(18.4,20.8,U5,4,17.95)] if 7<=i<9 and False else [])
        FS=Face(eS,False,T,BS,WS,'k_kwh',LI(eS,True,eI,oi),LI(eS,False,eZ,oo),1.25); FN=Face(eN,True,T,BN,WN,'k_kgr',LI(eN,False,eI,oi),LI(eN,True,eA,oo),1.25)
    else:
        BS=lambda q:ramp(q,(33,ZB),(42,3.3)) if q<75.2 else 7.9; BN=lambda q:ZB if q<13.2 else 4.55
        def WS(q,i): return ([(5.4,7.5,U0,1,4.9)] if 43<q<75 else [])+[(9.2,13.45,U1,2,8.6),(13.45,17.7,U2,3,13.75)]
        def WN(q,i): return ([(4.62,7.35,UB,1,4.3)] if q>13.6 else [])+([(9.4,12.6,None,2,None),(14.,17.2,None,3,None)] if i<2 else [(9.2,13.45,U1,2,8.6),(13.45,17.7,U2,3,13.75)])
        FS=Face(eS,True,T,BS,WS,'k_kwh',LI(eS,False,eI,oi),LI(eS,True,eZ,oo),1.2,skip=[(30.4,32.9)]); FN=Face(eN,False,T,BN,WN,'k_kgr',LI(eN,True,eI,oi),LI(eN,False,eA,oo),1.2)
    for F in(FS,FN):
        stripe(F); l0,l1=F.L0(22.8),F.L1(19.3); pts=sorted([(F.S(-l0),22.8),(F.S(12.),22.8),(F.S(40.),19.3),(F.S(F.L+l1),19.3)]); coping(F.E,pts); q=[(F.S(-l0+2.55),22.8),(F.S(12.),22.8),(F.S(40.),19.3),(F.S(F.L+l1-.6),19.3)]; backwall(F.E,sorted(q),18.3)
    # --- 기운 끝면
    fs=((eS,west),(eN,not west)) if west else ((eN,True),(eS,False))
    lean(eI,oi,fs if west else fs,ZB,22.8,3,'k_klg',17.9,(.7,3.6,.9,4.4) if west else (.9,4.4,.7,3.6))
    if west: lean(eA,oo,((eN,True),(eCA,False)),zl,19.3,2,'k_kgr',capw=.6); lean(eZ,oo,((eCB,True),(eS,False)),zl,19.3,2,'k_klg',capw=.6)
    else: lean(eA,oo,((eCA,True),(eN,False)),zl,19.3,2,'k_kgr',capw=.6); lean(eZ,oo,((eS,True),(eCB,False)),zl,19.3,2,'k_klg',capw=.6)
    # 안쪽 기운 면 뒤의 벽: 작은 세로 창
    Li=eI.L; N=lambda t:t if not west else Li-t; ops=[]                       # t 는 북쪽 끝에서 잰 거리
    for z in(1.4,5.9,10.4,14.9):
        for t in(3.2,6.6)+((12.,) if z>8 else ()): a=N(t); ops.append((a-.42,a+.42,z,z+2.1))
        if z>8: a=N(Li-5.); ops.append((a-.42,a+.42,z,z+2.1))
    wall(eI,.02,Li-.02,0,19.,ops,'k_klg',-.02,1); R=[(0,Li,(.6,.5))]
    for i,(a,b,c,d) in enumerate(ops): glrun(eI,a,b,[(c,c+.6,'o'),(c+.6,d,'v')],.9,1,0.,-.3,int(c/4.5),[(a,b,(rr(side,i).choice([0,0,.8,1.]),.5))])
    # --- 바깥 면 아래층
    yb=-.95
    if west:
        s=lambda q:eS.L-q; two=[(.05,.95,'f'),(.95,2.95,'v'),(2.95,3.5,'s'),(3.5,4.65,'s'),(4.65,5.55,'o'),(5.55,7.75,'v')]
        for a,b,z in((.2,42.8,7.8),(64.2,72.4,7.8)): R=rooms(eS,0,s(b)+.2,s(a)-.2,-.35,yb-.15,seed=1); R2=rooms(eS,1,s(b)+.2,s(a)-.2,4.25,yb-.15,seed=2); glrun(eS,s(b),s(a),two[:3]+[(3.5,3.55,'s')],1.46,5,yb,0.,0,R,blind=.75); glrun(eS,s(b),s(a),[(3.55,4.65,'s'),(4.65,5.55,'o'),(5.55,7.8,'v')],1.46,5,yb,0.,1,R2,blind=.8)
        R=rooms(eS,0,s(64.),s(43.),-.35,yb-.15,seed=3); glrun(eS,s(64.2),s(42.8),[(.35,1.15,'o'),(1.15,3.3,'v')],1.46,5,yb,0.,0,R); wall(eS,s(64.2),s(42.8),-.4,.35,(),'k_kwh',yb+.06,0)
        cols(eS,[s(q) for q in np.arange(.35,72.9,7.25)],-.4,lambda t:min(BS(s(t)-.3),BS(s(t)+.3))+.05); wall(eS,s(43.4),s(42.6),0,ZB,(),'k_kwh',yb+.08,0); wall(eS,s(64.4),s(63.6),0,ZB,(),'k_kwh',-.05,0)
        # 북면
        R=rooms(eN,1,8.6,36.,4.6,yb-.2,seed=4); R0=rooms(eN,0,.6,8.4,-.35,yb-.15,seed=5); glrun(eN,.2,8.4,two[:3]+[(3.5,3.55,'s')],1.37,3,yb,0.,0,R0); glrun(eN,.2,8.4,[(3.55,4.65,'s'),(4.65,5.55,'o'),(5.55,7.8,'v')],1.37,3,yb,0.,1,R0)
        glrun(eN,8.5,40.5,[(5.4,6.1,'o'),(6.1,7.8,'v')],1.46,5,yb,0.,1,R); sl=[(a-.28,a+.28,1.5,3.7) for a in np.arange(13.,34.,3.3)]+[(a+.92-.28,a+.92+.28,1.5,3.7) for a in np.arange(13.,34.,3.3)]; wall(eN,8.5,45.4,-.6,5.35,sl,'k_kbls',yb+.25,0,mod=1.2,rev=.2); [glrun(eN,a,b,[(c,d,'v')],.6,1,yb+.25,-.2,0,[(0,99,(.5,.4))]) for a,b,c,d in sl]
        cols(eN,[.35]+list(np.arange(8.4,36.,7.3)),-.5,ZB); R=rooms(eN,0,45.5,83.6,.45,yb-.15,seed=6); glrun(eN,45.4,62.8,[(.95,1.6,'o'),(1.6,3.5,'v')],1.46,5,yb,0.,0,R); wall(eN,45.4,62.9,-.8,.95,(),'k_kwh',yb+.06,0); glrun(eN,62.8,84.,[(2.5,3.5,'v')],1.46,5,yb,0.,0,R); wall(eN,62.9,84.2,-.8,2.5,(),'k_kwh',yb+.06,0); cols(eN,np.arange(45.7,84.5,7.3),-.8,3.55); wall(eN,40.4,45.4,5.3,ZB,(),'k_kwh',yb+.02,1)
        ends=((eA,0),(eZ,0))
    else:
        thin=[(.42,.9,'f')]; op=[(8.4,14.9,4.15,4.62),(15.7,22.2,4.15,4.62)]; wall(eS,0.,30.2,-.4,4.85,op,'k_kbls',yb+.3,0,mod=1.2,rev=.2); [glrun(eS,a,b,[(c,d,'f')],1.6,4,yb+.3,-.2,0,[(0,99,(.7,.5))]) for a,b,c,d in op]
        R=rooms(eS,1,.4,30.,4.6,yb-.2,seed=1); glrun(eS,.2,30.2,[(5.0,5.75,'o'),(5.75,7.8,'v')],1.46,5,yb,0.,1,R); cols(eS,np.arange(.35,30.,7.3),4.85,ZB); wall(eS,.0,30.2,4.7,5.02,(),'k_kwh',yb+.32,0)
        gz_=[(4.7,6.4,'s'),(6.4,8.6,'v'),(8.6,9.4,'s'),(9.4,11.,'v'),(11.,13.,'v'),(13.,13.8,'s'),(13.8,16.5,'v')]; put(gl(2.5,2,gz_,3,-.55,blind=0,opens=0),E_mx(eS,31.65),'bay',2,.5,(.9,.4)); [put(uniq('slt',lambda k:k.quad([(0,-.55,4.7),(0,0,4.7),(0,0,16.5),(0,-.55,16.5)],'k_kwh')),eS.mx(t,Z0),'panel',2) for t in(30.4,32.9)]
        poly(eS,3,[(30.4,16.5),(32.9,16.5),(32.9,T(32.9)),(30.4,T(30.4))],0.,'k_kwh',mod=1.25); K.rooms(eS,2,29.,34.4,-.7,(.9,.4),None,3.4,('corr',),9,Z0+8.4,False)
        gar=[(30.75,33.75,-.4,4.35),(34.25,37.25,-.4,4.35)]; wall(eS,30.2,37.7,-.4,4.85,gar,'k_kbls',.02,0,mod=1.2,rev=1.3); [put(uniq('gar',lambda k:[k.cb(-1.5,1.5,-1.32,-1.27,.42*i-.38,.42*i+.03,'k_klg',.01) for i in range(6,11)]+[k.pane(-1.5,1.5,-.4,4.4,-5.5,'k_dark')]),eS.mx((a+b)/2,Z0),'panel',0) for a,b,*_ in gar]
        poly(eS,1,[(33.,4.85),(37.7,4.85),(37.7,5.5),(33.,7.75)],-.35,'k_kwh'); wall(eS,37.7,75.3,-.6,5.4,(),'k_kwh',-.33,0); wall(eS,37.7,41.5,5.4,7.6,(),'k_kwh',-.34,0); R=rooms(eS,1,75.5,85.2,3.4,yb-.15,seed=4); glrun(eS,75.3,85.3,[(3.9,4.7,'o'),(4.7,7.9,'v')],1.46,5,yb,0.,1,R); wall(eS,75.3,85.4,1.5,3.9,(),'k_kwh',yb+.08,0)
        s=lambda q:eN.L-q; wall(eN,s(6.4),eN.L,3.6,ZB,[(s(5.2),s(4.2),4.6,7.5)],'k_klg',-.4,1,rev=.1); put(louv(1.,2.9),E_mx(eN,s(4.7),4.6,-.45),'panel',1); wall(eN,.02,s(13.2),3.6,4.6,(),'k_kwh',-.34,1)
        for q in(6.4,13.2): put(uniq('ent',lambda k:k.b(-.03,.03,-4.4,-.02,4.3,7.8,'k_kbls')),eN.mx(s(q),Z0),'panel',1)      # 파인 출입구
        glrun(eN,s(13.2),s(6.4),[(4.32,6.7,'f'),(6.7,7.8,'f')],1.36,5,-4.3,0.,1,[(0,99,(1.1,.45))],blind=0,opens=0,glass='k_clear'); put(K.door(3.6,2.4,2,0,3.45),E_mx(eN,s(9.8),4.33,-4.15),'bay',1,.5,(1.,.5)); K.put_soffit(eN,s(13.2),s(6.4),-4.4,-.02,Z0+7.79,1,'k_sof',2); K.rooms(eN,1,s(13.),s(6.6),-4.5,(1.1,.45),None,5.4,('lounge',),3,Z0+4.0,False)
        ends=((eA,4.2),(eZ,3.6))
    for e,g in ends: wall(e,.02,e.L-.02,g-.6,zl+.3,(),'k_klg',-.3,0)
    # --- 안마당 면
    cz=19.3
    def court(E,rib,slits=(),z0=0.,f=1,La=None,Lb=None,extra=()):
        """rib=[(s0,s1,z0,z1,칸수,층)..]  slits=[(s0,s1,z0,z1,간격,층,폭)..]"""
        O_=list(extra)
        for a,b,c,d,m,fl in rib: O_+=ribbon(E,a,b,c,d,m,fl)
        for a,b,c,d,p,fl,w in slits:
            m=max(1,round((b-a)/p)); g=(b-a)/m; R=rooms(E,fl,max(a,.4),min(b,E.L-.4),c-.45,-.45,seed=7) if d-c>1.6 and b-a>4 else [(0,99,(.5,.4))]; h=d-c; rows=[(c,c+.7,'o'),(c+.7,d,'v')] if h<3 else [(c,c+.9,'o'),(c+.9,c+h*.62,'v'),(c+h*.62,d,'s')]
            for i in range(m): t=a+g*(i+.5); O_.append((t-w/2,t+w/2,c,d)); put(gl(R3(w),1,rows,rr(side,t).randrange(8),-.28,opens=.1),E.mx(t,Z0),'bay',fl,.5,K._litat(R,t) or (0,.5))
        wall(E,0.,E.L,z0,cz,O_,'k_kwh',0.,f)
        for (Lf,sd) in((La,-1),(Lb,1)):
            if Lf: base=0. if sd<0 else E.L; poly(E,2,[(base,zl),(base+sd*Lf(zl),zl),(base+sd*Lf(cz),cz),(base,cz)],0.,'k_kwh',th=.3,mod=1.5)
        l0,l1=(La(cz) if La else 0),(Lb(cz) if Lb else 0); coping(E,[(-l0,cz),(E.L+l1,cz)]); backwall(E,[(.5 if not La else -l0+.6,cz),(E.L-.5 if not Lb else E.L+l1-.6,cz)],18.3)
    LA=lambda Fa,atend,e:LI(Fa,atend,e,oo)
    if west:
        st=(41.,43.6); L3=eCA.L; r3=lambda c,d,fl:[(1.2,40.6,c,d,8,fl),(44.,L3-1.,c,d,5,fl)]
        court(eCA,r3(14.3,16.8,3)+[(1.2,40.6,9.9,12.4,8,2),(44.,L3-1.,9.9,12.4,5,2)]+r3(5.5,8.,1),[(2.,39.,1.3,3.4,1.75,0,.55),(46.,L3-3.,1.3,3.4,1.75,0,.55)],-.3,La=LA(eCA,False,eA),extra=[(*st,.2,17.6)])
        put(gl(2.6,2,[(.2,2.6,'v'),(2.6,3.4,'s'),(3.4,5.4,'v'),(5.4,7.6,'v'),(7.6,8.4,'s'),(8.4,10.6,'v'),(10.6,12.4,'v'),(12.4,13.2,'s'),(13.2,15.4,'v'),(15.4,17.6,'v')],1,-.28,blind=0,opens=0),eCA.mx(42.3,Z0),'bay',1,.5,(.8,.4)); K.rooms(eCA,2,39.7,44.9,-.6,(.8,.4),None,3.4,('corr',),8,Z0+8.,False)
        L5=eCB.L; court(eCB,[(1.,L5-1.,14.3,16.8,10,3),(1.,L5-1.,9.9,12.4,10,2),(1.,L5-1.,5.5,8.,10,1)],[(2.,L5-2.,1.3,3.4,1.75,0,.55)],-.3,Lb=LA(eCB,True,eZ))
        court(eK,[(.8,eK.L-.8,14.3,16.8,3,3),(.8,eK.L-.8,9.9,12.4,3,2),(.8,eK.L-.8,5.5,8.,3,1),(.8,eK.L-.8,.3,3.6,3,0)],(),-.3)
    else:
        L4=eCA.L; court(eCA,[(1.,28.,13.2,16.8,5,3),(1.,L4-1.,8.6,11.7,7,2),(1.,L4-14.,4.5,7.4,5,1)],[(28.6,L4-.6,12.8,16.8,1.8,3,.75),(L4-13.,L4-1.,4.9,6.6,1.6,1,.6)],3.8,Lb=LA(eCA,True,eA))
        L2=eCB.L; court(eCB,[(1.,L2-13.,8.5,11.5,9,2),(1.,L2-13.,4.5,7.3,9,1)],[(1.,L2-14.,12.8,16.8,1.8,3,.75),(L2-12.6,L2-9.6,12.8,16.8,1.5,3,.75),(L2-3.6,L2-.6,12.8,16.8,1.5,3,.75),(L2-12.,L2-1.,8.5,11.5,2.2,2,.75)],3.8,La=LA(eCB,False,eZ),extra=[(L2-9.,L2-4.2,13.4,17.)])
        put(uniq('nook',lambda k:[k.b(-2.4,2.4,-2.,-1.95,13.4,17.,'k_kblue'),k.b(-2.4,2.4,-2.,-.03,13.32,13.4,'k_klg'),k.b(-2.4,2.4,-2.,-.03,17.,17.05,'k_klg')]),eCB.mx(L2-6.6,Z0),'panel',3); put(K.railing(4.7,1.0,4),eCB.mx(L2-6.6,Z0+13.4,-.15),'rail',3)
        court(eK,[(.8,eK.L-.8,13.2,16.8,2,3),(.8,eK.L-.8,8.6,11.7,2,2),(.6,eK.L-.6,4.35,7.6,3,1)],(),3.8)
    # --- 속통, 옥상
    for e,a,b in((eS,3.,eS.L-3.),(eN,3.,eN.L-3.)): put(uniq('core',lambda k:k.b(-(b-a)/2,(b-a)/2,-9.6,-7.2,-.3,18.,'k_dark')),e.mx((a+b)/2,Z0),'core',2)
    put(uniq('core',lambda k:k.b(-Li/2+4,Li/2-4,-11.,-6.,-.3,18.,'k_dark')),eI.mx(Li/2,Z0),'core',2)
    P=insetp(P,.50); c=np.mean(P,0); q=K.Kit(); Q=[tuple(np.array(p)-c) for p in P]; tris=[(0,1,4,5),(1,2,3,4),(0,5,6,7)] if west else [(0,1,2,3),(0,3,4,7),(4,5,6,7)]
    q.add([(x,y,zz) for zz in(0.,-.5) for x,y in Q],list(tris)+[(i+8,i,(i+1)%8,(i+1)%8+8) for i in range(8)],'k_krf'); put(q.mesh('k_kdi_deck',origin=''),fr(c[0],c[1],18.32),'roof',5)
    wingroof(west,eS,eN,eI,eCA,eCB,FS,FN)
    signs(west,FS,FN)
def insetp(P,m):
    """오목한 다각형도 되는 안쪽 띄우기(변을 m 만큼 안으로 민 직선의 교점)"""
    n=len(P); s_=1 if L.area2(P)>0 else -1; o=[]
    for i in range(n):
        a,b,c=[np.array(P[(i+j)%n],float) for j in(-1,0,1)]; u,v=(b-a)/np.linalg.norm(b-a),(c-b)/np.linalg.norm(c-b); nu,nv=np.array([-u[1],u[0]])*s_,np.array([-v[1],v[0]])*s_; q=nu+nv; o.append(tuple(b+q*m/max(q@nu,.3)))
    return o
def E_mx(E,s,z=0.,y=0.): return E.mx(s,Z0+z,y)
# ================================================================ 옥상 설비
def box(k,x0,x1,y0,y1,z0,z1,mt='k_kwh',top='k_krf',mod=1.6):
    """판으로 싼 옥탑 상자(두께 있는 난간 포함)"""
    for (a,b,c,d) in((x0,x1,y0,0),(x0,x1,y1,1),(y0,y1,x0,2),(y0,y1,x1,3)):
        k.at({0:Matrix.Translation(((a+b)/2,c,0))@Matrix.Rotation(PI,4,'Z'),1:Matrix.Translation(((a+b)/2,c,0)),2:Matrix.Translation((c,(a+b)/2,0))@Matrix.Rotation(PI/2,4,'Z'),3:Matrix.Translation((c,(a+b)/2,0))@Matrix.Rotation(-PI/2,4,'Z')}[d]); n=max(1,round((b-a)/mod)); w=(b-a)/n; nz=max(1,round((z1-z0)/1.4))
        for i in range(n):
            for j in range(nz): k.cas(-(b-a)/2+w*i+.005,-(b-a)/2+w*(i+1)-.005,z0+(z1-z0)*j/nz+.005,z0+(z1-z0)*(j+1)/nz-.005,0,mt,.04)
    k.at(); k.b(x0+.03,x1-.03,y0+.03,y1-.03,z0,z1-.5,top)
    for a,b,c,d in((x0,x1,y0,y0+.22),(x0,x1,y1-.22,y1),(x0,x0+.22,y0+.22,y1-.22),(x1-.22,x1,y0+.22,y1-.22)): k.cb(a-.01,b+.01,c-.01,d+.01,z1-.5,z1+.04,'k_kcap',.008)
def pvt(n=6,tilt=11.,rows=2):
    """낮은 태양광 판대: 세로로 선 모듈 n x rows. 원점은 아래쪽 앞 모서리 가운데, +y 가 높다"""
    mw,mh=1.02,1.62; W=n*mw; D=rows*mh
    def fn(k):
        k.at(Matrix.Translation((0,0,.45))@Matrix.Rotation(math.radians(tilt),4,'X'))
        for i in range(n):
            for j in range(rows): a,c,p,q=-W/2+i*mw+.008,-W/2+(i+1)*mw-.008,j*mh+.008,(j+1)*mh-.008; k.cb(a,c,p,q,0,.036,'k_pvf',.002); k.quad([(a+.02,p+.02,.0368),(c-.02,p+.02,.0368),(c-.02,q-.02,.0368),(a+.02,q-.02,.0368)],'k_pv',[(0,0),(6,0),(6,10),(0,10)])
        for y in np.linspace(.4,D-.4,rows*2): k.b(-W/2,W/2,y-.03,y+.03,-.07,-.002,'k_galv')
        k.at()
        for x in(-W/2+.7,0,W/2-.7):
            for y in(.35,D*math.cos(math.radians(tilt))-.35): k.b(x-.04,x+.04,y-.04,y+.04,0,.42+y*math.tan(math.radians(tilt)),'k_galv'); k.b(x-.2,x+.2,y-.2,y+.2,0,.14,'k_conc')
    return K.cached(('kpv',n,tilt,rows),fn,origin='')
def ctower():
    """둥근 냉각탑"""
    def fn(k):
        for a in range(6): x,y=1.2*math.cos(a*PI/3),1.2*math.sin(a*PI/3); k.rod((x,y,0),(x,y,.7),.05,M['k_galv'],8)
        k.lathe((0,0,.6),[(1.25,0),(1.55,.35),(1.62,.36),(1.62,1.5),(1.55,1.52),(1.22,2.15),(1.05,2.3),(1.05,2.62),(1.10,2.64),(.98,2.64),(.98,2.2),(.0,2.2)],M['k_kwh'],36); [k.lathe((0,0,.96+.09*i),[(1.60,0),(1.66,.02),(1.60,.05)],M['k_klg'],36) for i in range(12)]
        for a in range(5): k.at(Matrix.Rotation(a*PI*.4,4,'Z')@Matrix.Translation((0,0,3.0))@Matrix.Rotation(.35,4,'X')); k.b(.1,.94,-.11,.11,-.006,.006,'k_galv')
        k.at(); k.cyl((0,0,2.9),.14,.25,M['k_dark'],14); [k.b(-1.05,1.05,q-.02,q+.02,3.2,3.23,'k_galv') for q in(-.5,0,.5)]
    return K.cached(('kct',),fn,True,'')
def rtu(w=2.2,d=1.2,h=1.5):
    def fn(k):
        k.cb(-w/2,w/2,-d/2,d/2,.12,h,'k_kwh',.02); k.b(-w/2+.05,w/2-.05,-d/2+.05,d/2-.05,0,.12,'k_steel')
        for s in(-1,1):
            for i in range(9): z=.35+i*.1; k.add([(-w/2+.1,s*(d/2+.004),z+.06),(w/2-.1,s*(d/2+.004),z+.06),(w/2-.1,s*(d/2+.03),z),(-w/2+.1,s*(d/2+.03),z)],[(0,1,2,3),(3,2,1,0)],'k_galv')
        n=max(1,round(w/1.1)); [k.lathe((-w/2+w*(i+.5)/n,0,h),[(.44,0),(.46,.12),(.42,.12),(.40,.02),(.0,.02)],M['k_dark'],22) for i in range(n)]
    return K.cached(('krtu',w,d,h),fn,origin='')
def dish(r=1.1):
    def fn(k):
        k.cyl((0,0,0),.07,.9,M['k_galv'],10); k.b(-.4,.4,-.4,.4,0,.1,'k_conc'); k.at(Matrix.Translation((0,0,1.15))@Matrix.Rotation(math.radians(48),4,'X')); k.lathe((0,0,0),[(r*q,.42*r*q*q) for q in(0.001,.25,.5,.75,.9,1.)]+[(r*1.01,.42*r+.02),(r*.99,.42*r+.03)]+[(r*q,.42*r*q*q+.03) for q in(.9,.75,.5,.25,.001)],M['k_kwh'],32); k.rod((0,0,.03),(0,0,r*.75),.02,M['k_galv'],6); k.cyl((0,0,r*.72),.07,.14,M['k_klg'],10); [k.rod((r*.8*math.cos(a),r*.8*math.sin(a),.28*r),(0,0,r*.74),.012,M['k_galv'],5) for a in(.5,2.6,4.7)]; k.at()
    return K.cached(('kdish',r),fn,True,'')
def wingroof(west,eS,eN,eI,eCA,eCB,FS,FN):
    dz=18.34; Li=eI.L; y0=eI.p; r=rr('roof',west)
    put(uniq('pent',lambda k:[box(k,-Li/2+3.,Li/2-3.,-13.,-3.2,dz,22.1),box(k,-Li/2+13.,Li/2-22.,-12.4,-3.8,22.0,23.4)]),eI.mx(Li/2,Z0),'roof',5)
    for t,y,rot in((8.,-14.4,0),(12.,-14.4,0),(16.5,-14.4,0)): put(rtu(),eI.mx(t if west else Li-t,Z0+dz,y),'roof',5)
    M_=lambda F,q,y:F.E.mx(F.S(q),Z0+dz,-y)@Matrix.Rotation(0 if F is FS else 0,4,'Z')
    # 태양광: 남쪽을 보게 눕힌다. 남면(+y 바깥=남) 에서는 뒤로 갈수록 높다
    def arr(E,s0,s1,ys,south): 
        n=int((s1-s0)/6.3)
        for i in range(n):
            for y in ys: s=s0+3.15+6.3*i; put(pvt(),E.mx(s,Z0+dz,-y)@(Matrix.Rotation(PI,4,'Z') if south else Matrix()),'pv',5)
    if west: arr(eS,2.5,eS.L-25.,(1.3,4.7,8.1,11.5),True); arr(eCA,2.5,eCA.L-6.,(1.2,4.6,8.),True); arr(eCA,2.5,eCA.L-24.,(11.4,),True)
    else: arr(eCA,3.,24.,(1.2,4.6,8.),True); [put(ctower(),eN.mx(eN.L-t,Z0+dz,-4.2),'roof',5) for t in(13.5,17.4,21.3,25.2)]; put(uniq('shed',lambda k:[k.cas(-9.+1.5*i,-9.+1.5*(i+1)-.01,0,4.4,0,'k_kroof',.05) for i in range(12)]),eCA.mx(33.,Z0+dz+2.7,-4.6)@Matrix.Rotation(-PI/2+.06,4,'X'),'roof',5)
    hut=K.cached(('khut',),lambda k:box(k,-2.6,2.6,-1.9,1.9,0,2.5,'k_kwh'),origin=''); F=((eN,33.),(eS,eS.L-24.)) if west else ((eS,52.),(eS,74.))
    for e,s in F: put(hut,e.mx(s,Z0+dz,-(5.5 if west else 8.)),'roof',5)
    if west:
        put(uniq('wend',lambda k:box(k,-2.7,2.7,-7.8,-1.0,dz,20.5,'k_kwh','k_kroof')),eS.mx(-.7,Z0),'roof',5)                                              # 남쪽 팔 서쪽 끝의 옥상 상자
        for i in range(26): put(rtu(1.1,.8,1.15),eCB.mx(3.+1.45*(i%9),Z0+dz,-(2.+1.35*(i//9))),'roof',5)                     # 옥상 모서리에 모아 놓은 실외기
    for e in(eS,eN):
        for s in np.arange(8.,e.L-4,9.): put(K.cached(('drain',),lambda k:k.lathe((0,0,0),[(.16,0),(.16,.015),(.12,.02),(.10,.09),(.03,.11),(.001,.11)],M['k_flash'],16),True,''),e.mx(s,Z0+dz,-1.0),'roof',5)
    for t in(6.,Li-7.): put(K.mast(3.4),eI.mx(t,Z0+22.1,-4.),'roof',5)
# ================================================================ 간판
_TX={}
def text(s,size,font='NanumSquareRoundEB',ext=.03,mt='k_ksign'):
    key=(s,size,font,mt)
    if key in _TX and _TX[key].name in bpy.data.meshes: return _TX[key]
    c=bpy.data.curves.new('kt','FONT'); c.body=s; c.size=size; c.extrude=ext; c.align_x='LEFT'; p='/usr/share/fonts/truetype/nanum/'; f=next(q for q in(p+font+'.ttf',p+'NanumSquareRoundB.ttf',p+'NanumGothicBold.ttf',p+'NanumGothic.ttf') if os.path.exists(q)); c.font=bpy.data.fonts.load(f,check_existing=True); c.resolution_u=4
    o=bpy.data.objects.new('kt',c); me=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(M[mt]); me.name='k_kdi_t'; _TX[key]=me; return me
def onwall(E,s,z,y): return E.mx(s,Z0+z,y)@Matrix.Rotation(PI,4,'Z')@Matrix.Rotation(PI/2,4,'X')      # 밖에서 보아 오른쪽으로 읽히게
def logo(E,s,z,y,h,f=5):
    """KDI 글자와 모서리 표. s 는 왼쪽 끝, h 글자 높이"""
    put(text('KDI',h*1.38),onwall(E,s,z,y+.045),'panel',f,lg='city'); w=max(v.co.x for v in text('KDI',h*1.38).vertices); t=h*.10; a=h*.36; k=K.Kit(); X=lambda q:-q
    for (x0,x1,z0,z1),m in(((w-a+.22*h,w+.22*h,h*1.10,h*1.10+t),'k_ksigo'),((w+.22*h-t,w+.22*h,h*1.10-a,h*1.10),'k_ksigo'),((-.22*h,-.22*h+a,-.16*h,-.16*h+t),'k_ksign'),((-.22*h,-.22*h+t,-.16*h+t,-.16*h+a),'k_ksign')): k.b(-x1,-x0,.015,.075,z0,z1,m)
    put(k.mesh('k_kdi_mk',origin=''),E.mx(s,Z0+z,y),'panel',f,lg='city'); return w
def signs(west,FS,FN):
    if west:
        for F,q in((FS,11.6),(FN,2.4)):
            s=min(F.S(q),F.S(q+13)) if F is FS else F.S(q); h=1.55; w=logo(F.E,s,18.4,.02,h,4); put(text('한국개발연구원',1.22),onwall(F.E,s+w+.85,18.98,.05),'panel',4,lg='city'); put(text('Korea Development Institute',.52),onwall(F.E,s+w+.85,18.32,.05),'panel',4,lg='city')
    else:
        for F,q in((FS,.6),(FN,11.4)):
            s=F.S(q); k=K.Kit(); k.at(Matrix.Rotation(-PI/2,4,'X')); k.lathe((0,0,0),[(0,.10),(.62,.10),(.66,.12),(.70,.12),(.70,.18),(.0,.18)],M['k_kgrn'],40); k.lathe((0,0,.18),[(.60,0),(.64,.02),(.57,.02),(.60,0)],M['k_kwh'],40); k.add([(0,.42,.20),(.42,0,.20),(0,-.42,.20),(-.42,0,.20)],[(0,1,2,3),(3,2,1,0)],'k_kwh'); k.at(); me=k.mesh('k_kdi_emb',True,'')
            put(me,F.E.mx(s+1.,Z0+19.7,.02),'panel',4,lg='city'); put(text('KDI SCHOOL',1.15),onwall(F.E,s+2.1,19.3,.05),'panel',4,lg='city')
# ================================================================ 본관
def stone(E,Q,op,f,y=0.,top=None,seed=0):
    """본관 액자: 줄마다 폭이 다른 세로결 판이 벽돌처럼 엇갈린다. Q=(s0,s1,z0,z1), op 는 비우는 네모들"""
    s0,s1,z0,z1=Q; c=(s0+s1)/2; r=rr('st',seed); Z=[z0+GR*i for i in range(int((z1-z0)/GR)+1)]; Z=Z if z1-Z[-1]>.3 else Z[:-1]; Z=sorted(set([R3(z) for z in Z]+[R3(z1)]+[R3(q) for o in op for q in o[2:4] if z0<q<z1])); Z=[z for i,z in enumerate(Z) if i==0 or z-Z[i-1]>.03]; CH=9.; G={}
    for a,b in zip(Z,Z[1:]):
        m=(a+b)/2; X=[s0]
        for o in sorted(op):
            if o[2]<m<o[3]: X+=[o[0],o[1]]
        X.append(s1)
        for p,q in zip(X[::2],X[1::2]):
            x=p
            while x<q-.02:
                w=r.choice([.42,.55,.55,.7,.9]); n=q if q-(x+w)<.30 else x+w; k=G.setdefault((int((x-s0)//CH),int((a-z0)//12)),K.Kit()); g=.005; k.cas(-(n-c)+g,-(x-c)-g,a+g,b-g,y+r.choice([0,0,.003,.006]),'k_kstn',.03,.003); k.pane(-(n-c),-(x-c),a,b,y-.02,'k_seal'); x=n
    for i,(k_,k) in enumerate(G.items()): put(k.mesh(f'k_kdi_st',origin=''),E.mx(c,Z0),'panel',f)
    k=K.Kit(); d=.5
    for a,b,p,q in op:                                                          # 구멍 안쪽 면(가장자리에 닿은 변은 뺀다)
        for x,s in((a,1),(b,-1)):
            if s0+.01<x<s1-.01: X=-(x-c); k.quad([(X,y-.004,p),(X,y-d,p),(X,y-d,q),(X,y-.004,q)] if s<0 else [(X,y-d,p),(X,y-.004,p),(X,y-.004,q),(X,y-d,q)],'k_kstn')
        if q<z1-.01: k.quad([(-(b-c),y-d,q),(-(a-c),y-d,q),(-(a-c),y-.004,q),(-(b-c),y-.004,q)],'k_kstn')
        if p>z0+.01: k.quad([(-(a-c),y-d,p),(-(b-c),y-d,p),(-(b-c),y-.004,p),(-(a-c),y-.004,p)],'k_kstn')
    if k.f: put(k.mesh('k_kdi_rv',origin=''),E.mx(c,Z0),'panel',f)
CWA=[(9.9,10.95,'o'),(10.95,12.85,'v'),(12.85,13.75,'s'),(13.75,14.9,'f')]; CWB=[(14.9,16.5,'s'),(16.5,18.2,'s'),(18.2,18.95,'o'),(18.95,21.8,'v')]; CWC=[(21.8,23.6,'s'),(23.6,24.35,'o'),(24.35,26.1,'v'),(26.1,27.7,'v')]
def hull():
    S=Ed((-HX,0),(HX,0)); N=Ed((HX,HY),(-HX,HY)); Ea=Ed((HX,0),(HX,HY)); We=Ed((-HX,HY),(-HX,0)); W=2*HX
    for E,(a,b),(n0,n1),(r0,r1),sd in((S,(8.4,34.4),(32.,34.4),(8.2,13.6),1),(N,(4.0,30.),(4.0,6.4),(24.8,30.2),2)):
        op=[(a,b,9.9,27.7),(n0,n1,ZB,9.9),(r0,r1,28.3,ZT)]; stone(E,(0,W,ZB,ZT),op,4,seed=sd)
        for rows,f,z in((CWA,2,9.5),(CWB,4,17.8),(CWC,5,23.2)): R=rooms(E,f,a,b,z,-.95,6.,seed=sd,kinds=('lib','open','meet','lounge','talk') if f!=5 else('meet','talk','lounge','open')); glrun(E,a,b,rows,1.5294,5,0.,-.5,f,R,blind=.94 if sd==1 else .60,opens=.05,mul=.06,cap=.05)
        glrun(E,n0,n1,[(ZB,9.9,'f')],1.2,2,0.,-.5,2,[(0,99,(.5,.4))],blind=0); K.put_soffit(E,.0,W,-(4.7 if sd==1 else 9.5),-.01,Z0+ZB,1,'k_klg',1)
        put(uniq('cr',lambda k:k.b(-(b-a)/2,(b-a)/2,-9.,-8.,9.9,28.,'k_dark')),E.mx((a+b)/2,Z0),'core',3)
        for p in(0,W): put(uniq('ed',lambda k:k.b(-.02,.02,-.03,.012,ZB,ZT,'k_kstn')),E.mx(p,Z0),'panel',4)
    # 옆면: 작은 세로 창
    def side(E,wins,sd):
        op=[(y-.45,y+.45,z,z+2.2) for y,z in wins]; stone(E,(0,HY,ZB,ZT),op,4,seed=sd)
        for i,(a,b,c,d) in enumerate(op): put(gl(.9,1,[(c,c+.6,'o'),(c+.6,d,'v')],i%6,-.32,opens=.06),E.mx((a+b)/2,Z0),'bay',int(c//4.5),.5,(rr('sd',i,sd).choice([0,0,.7,1.]),.5)); put(uniq('bk',lambda k:k.pane(-.5,.5,c,d,-1.2,'k_blind')),E.mx((a+b)/2,Z0),'room',3,.5,(.3,.4))
    nn=[36.4-2.05*i for i in range(5)]; side(Ea,[(y,23.6) for y in nn]+[(1.6,26.2)]+[(y,18.6) for y in nn]+[(1.6+2.05*i,18.6) for i in range(10)]+[(y,z) for z in(14.1,10.) for y in nn[:3]]+[(22.4,14.1),(24.6,14.1)],3)
    side(We,[(HY-y,z) for y in nn[:2] for z in(24.4,19.4,14.4,10.)]+[(HY-6.,19.4),(HY-8.,19.4)],4)
    # 지붕: 동쪽 큰 금속 지붕, 한 단 낮은 띠, 서쪽 탑
    x1,x2=-11.,-5.6
    def rf(k):
        n=round((HX-.45-x2)/.62); w=(HX-.45-x2)/n
        for i in range(n): a=x2+w*i; k.b(a,a+w,.45,HY-.45,30.45,30.62,'k_kroof'); k.cb(a-.018,a+.018,.45,HY-.45,30.62,30.67,'k_kroof',.004)
        for q in np.arange(6.4,HY-3,6.4): k.b(x2,HX-.45,q-.012,q+.012,30.618,30.628,'k_kcap')
        def cap(a,b,c,d,z0,z1=ZT+.03):
            """난간벽의 금속 안벽과 두겁. 바깥면이 돌판(y 0~.006)과 같은 평면에 있으면 돌판 사이로 회색이 비쳐 깨져 보이므로 3 cm 들이고, 맨 위 6 cm 만 2 cm 내민다"""
            f=lambda q:(a+(q if a==-HX else 0),b-(q if b==HX else 0),c+(q if c==0 else 0),d-(q if d==HY else 0)); k.cb(*f(.035),z0,z1-.055,'k_kcap',.004); k.cb(*f(-.02),z1-.06,z1,'k_kcap',.008)
        for q in((x2,HX,0,.45),(x2,HX,HY-.45,HY),(HX-.45,HX,.45,HY-.45),(x2,x2+.35,.45,HY-.45)): cap(*q,30.4)
        k.b(-HX+.3,x2,.5,HY-.5,27.5,27.95,'k_krf')                                              # 낮은 띠 바닥
        k.at(Matrix.Translation((x2,0,0))@Matrix.Rotation(PI/2,4,'Z')); [k.cas(.5+2.68*i,.5+2.68*(i+1)-.01,27.95+1.2*j,27.95+1.2*(j+1)-.01,0,'k_klg',.04) for i in range(14) for j in(0,1,2)]; k.at()
        for a,b,mt in((22.,HY,'k_krf'),(9.,22.,'k_kroof')): k.b(-HX+.3,x1,a+.3,b-.3,28.,(30.6 if mt=='k_krf' else 29.6),mt)
        k.at(Matrix.Translation((x1,0,0))@Matrix.Rotation(-PI/2,4,'Z')); [k.cas(-HY+.3+2.7*i,-HY+.3+2.7*(i+1)-.01,27.95+1.15*j,27.95+1.15*(j+1)-.01,0,'k_klg',.04) for i in range(14) for j in(0,1,2) if not(16.5>=HY-(2.7*i)>=9. and j==2)]; k.at()
        for a,b,c,d in((-HX,-HX+.4,0,HY),(-HX+.4,x1,0,.4),(-HX+.4,x1,HY-.4,HY),(x1-.3,x1,.4,9.),(x1-.3,x1,22.,HY-.4),(-HX+.4,x1-.3,8.7,9.),(-HX+.4,x1-.3,22.,22.3)): cap(a,b,c,d,30.)
        cap(x1,x2,0,.4,27.6,28.36); cap(x1,x2,HY-.4,HY,27.6,28.36)
        k.b(-HX+.4,x1-.3,.4,8.7,28.,28.05,'k_krf'); k.quad([(-HX+.4,.4,28.),(-HX+.4,8.7,28.),(-HX+.4,8.7,30.),(-HX+.4,.4,30.)],'k_klg'); k.quad([(x1-.3,8.7,28.),(x1-.3,.4,28.),(x1-.3,.4,30.),(x1-.3,8.7,30.)],'k_klg'); k.quad([(x1-.3,.4,28.),(-HX+.4,.4,28.),(-HX+.4,.4,30.),(x1-.3,.4,30.)],'k_klg'); k.quad([(-HX+.4,8.7,28.),(x1-.3,8.7,28.),(x1-.3,8.7,30.),(-HX+.4,8.7,30.)],'k_klg')
    put(uniq('hroof',rf,''),fr(0,0,0),'roof',6)
    for x,y,s in((-15.2,33.,1.),(-13.4,29.4,1.15),(-17.,28.2,.8)): put(dish(),fr(x,y,30.6,.5)@Matrix.Scale(s,4),'roof',6)
    put(K.mast(5.),fr(-14.,35.6,30.6),'roof',6); [put(rtu(2.4,1.5,1.7),fr(-15.2,y,28.05),'roof',6) for y in(2.6,5.8)]; [put(rtu(1.2,.8,1.1),fr(-9.6,y,27.95,PI/2),'roof',6) for y in(12.,14.,16.,24.,26.)]; [put(rtu(1.6,.9,1.),fr(x,15.,29.62),'roof',6) for x in(-17.,-14.)]
    # 간판
    logo(S,1.5,28.15,.02,1.95); logo(N,31.7,28.15,.02,1.95)
    # 아래층: 남쪽 기둥과 물러난 유리
    cl=lambda h:K.cached(('kbc',h),lambda k:[k.cb(-.42,.42,-.42,.42,1.3*i+.004,min(h,1.3*(i+1))-.004,'k_kbls',.008) for i in range(math.ceil(h/1.3))],origin='')
    for x in(-18.75,-11.2,-3.7,3.85,11.3,18.75): put(cl(ZB),fr(x,.62),'col',0)
    B=Ed((-HX,4.7),(3.6,4.7)); R=rooms(B,0,.3,B.L-.2,-.35,-.25,5.,seed=1,kinds=('lounge','open','meet')); R2=rooms(B,1,.3,B.L-.2,4.35,-.25,5.,seed=2,kinds=('lounge','lib')); glrun(B,0,B.L,[(.05,.9,'f'),(.9,3.2,'v'),(3.2,3.9,'s')],1.5,5,0.,0.,0,R,blind=.3); glrun(B,0,B.L,[(3.9,4.9,'s'),(4.9,7.,'v'),(7.,ZB,'f')],1.5,5,0.,0.,1,R2,blind=.35)
    F=Ed((3.6,.1),(HX,.1)); G=Ed((3.6,4.7),(3.6,.1)); H_=Ed((HX,.1),(HX,4.7)); R=rooms(F,0,.3,F.L-.3,-.35,-.25,4.2,seed=3,kinds=('lounge','open'))
    for e in(F,G,H_): glrun(e,0,e.L,[(.05,.9,'f'),(.9,3.2,'v')],1.5,5,0.,0.,0,R if e is F else [(0,99,(.8,.4))],blind=.2)
    put(uniq('fas',lambda k:[k.cb(3.2+2.72*i+.005,3.2+2.72*(i+1)-.005,-.62,-.55,3.2,5.1,'k_kwh',.01) for i in range(6)]+[k.b(3.2,19.5,-.55,4.7,3.2,3.35,'k_klg'),k.b(3.2,19.5,-.5,4.7,4.85,5.0,'k_kpl'),k.cb(3.2,3.27,-.55,4.7,3.2,5.1,'k_kwh',.01),k.cb(19.45,19.52,-.55,4.7,3.2,5.1,'k_kwh',.01)],''),fr(0,0),'panel',0)
    k=K.Kit(); [k.cb(3.4+1.33*i-.02,3.4+1.33*i+.02,-.42,-.38,5.,6.05,'k_kblue',.004) for i in range(13)]; [k.rod((3.4,-.4,z),(19.36,-.4,z),r_,M['k_kblue'],8) for z,r_ in((6.08,.03),(5.72,.012),(5.42,.012),(5.18,.012))]; put(k.mesh('k_kdi_rl',origin=''),fr(0,0),'rail',1)
    T=Ed((3.6,4.7),(HX,4.7)); R=rooms(T,1,.3,T.L-.3,4.6,-.2,5.,seed=4,kinds=('lounge',)); glrun(T,0,T.L,[(5.05,7.1,'v'),(7.1,ZB,'f')],1.5,5,0.,0.,1,R,blind=.2)
    # 유리 바람막이 출입구
    V=Ed((-9.4,1.6),(-5.6,1.6)); [glrun(e,0,e.L,[(.05,2.45,'f'),(2.45,3.,'f')],1.3,3,0.,0.,0,[(0,99,(1.1,.5))],blind=0,opens=0,glass='k_clear') for e in(Ed((-9.4,4.7),(-9.4,1.6)),Ed((-5.6,1.6),(-5.6,4.7)))]; put(K.door(3.8,2.4,2,0,3.0),E_mx(V,1.9,.02,.08),'bay',0,.5,(1.,.5)); put(uniq('ves',lambda k:[k.cb(-9.65,-5.35,1.3,4.7,3.,3.28,'k_klg',.02),k.b(-9.4,-5.6,1.7,4.7,2.96,3.,'k_kwh'),k.b(-9.4,-5.6,1.7,4.6,.0,.03,'k_dark')],''),fr(0,0),'panel',0)
    # 북쪽 정문: 처마 아래 돌벽과 물러난 유리
    for x in(-18.75,-3.7,18.75): put(cl(3.1),fr(x,HY-.6,4.7),'col',1)
    E2=Ed((HX,HY-.3),(-HX,HY-.3)); [wall(E2,HX-b,HX-a,4.7,ZB,(),'k_kbls',0.,1,mod=1.2) for a,b in((3.,11.8),(-11.6,-8.4))]; [put(uniq('bs',lambda k:k.b(a,b,HY-.75,HY-.36,4.7,ZB,'k_kbls'),''),fr(0,0),'panel',1) for a,b in((3.,11.8),(-11.6,-8.4))]
    E3=Ed((HX,29.),(-HX,29.)); R=[(0,99,(1.1,.45))]; K.rooms(E3,1,.5,38.,-.3,(1.1,.45),None,6.,('lounge','corr','lounge'),3,Z0+4.35,False); [glrun(E3,a,b,[(4.72,6.9,'f'),(6.9,ZB,'f')],1.45,5,0.,0.,1,R,blind=0,opens=0) for a,b in((0,12.2),(26.2,38.4))]; [put(K.door(3.6,2.3,2,0,3.05),E_mx(E3,s,4.72,.1),'bay',1,.5,(1.1,.45)) for s in(14.2,24.2)]
    def rev(k):                                                                 # 회전문
        k.lathe((0,0,0),[(1.75,2.35),(1.78,2.36),(1.78,3.05),(0,3.05)],M['k_kfrm'],36); k.lathe((0,0,0),[(0,.012),(1.7,.012)],M['k_dark'],30)
        for a in range(4): k.at(Matrix.Rotation(a*PI/2+.4,4,'Z')); k.ring(.03,1.55,.03,2.3,.05,-.02,.02,'k_kfrm'); k.pane(.08,1.5,.08,2.25,0,'k_clear')
        for s in(0,PI):
            for i in range(6): a=s-.95+i*.38; p,q=[(1.75*math.cos(t),1.75*math.sin(t)) for t in(a,a+.38)]; k.at(); k.quad([(*p,.03),(*q,.03),(*q,2.34),(*p,2.34)],'k_clear'); k.rod((*p,0),(*p,2.36),.025,M['k_kfrm'],8)
    put(K.cached(('krev',),rev,origin=''),fr(0,29.4,4.72),'bay',1); glrun(E3,16.2,17.4,[(4.72,6.9,'f'),(6.9,ZB,'f')],1.2,1,0.,0.,1,R,blind=0); glrun(E3,21.,22.2,[(4.72,6.9,'f'),(6.9,ZB,'f')],1.2,1,0.,0.,1,R,blind=0)
    # 상자 바닥과 광장 아래
    put(uniq('bot',lambda k:k.b(-HX+.3,HX-.3,4.75,28.95,ZB-.02,ZB+.1,'k_klg'),''),fr(0,0),'slab',2)
def links():
    """본관과 날개 사이의 3층 유리 연결부와 4층 옥상정원"""
    rows=lambda z0:[[(z0,z0+.9,'f'),(z0+.9,z0+3.1,'v'),(z0+3.1,z0+4.7,'s')],[(4.7,5.6,'o'),(5.6,8.,'v'),(8.,9.5,'s')],[(9.5,10.4,'o'),(10.4,12.9,'v'),(12.9,14.35,'s')]]
    for west,a,b,c,d in((1,-36.2,-HX,-27.4,-HX),(0,HX,36.6,HX,27.6)):
        N=Ed((b,29.),(a,29.)); S=Ed((c,4.75),(d,4.75))
        for E,sd in((N,1),(S,2)):
            for f,rw in enumerate(rows(.05)): R=rooms(E,f,.3,E.L-.3,(-.35,4.35,9.2)[f],-.25,5.4,seed=sd,kinds=('open','meet','corr','lounge')); glrun(E,0,E.L,rw,1.7,3,0.,0.,f,R,blind=.4,opens=.05,mul=.06,cap=.05)
            wall(E,0,E.L,14.3,15.3,(),'k_kfrm',.06,3,mod=1.7,zs=[]); coping(E,[(0,15.32),(E.L,15.32)],.45,y=.1)
        if west: put(uniq('vp',lambda k:[k.cas(-.79,.79,z,z+2.05,.055,'k_klg',.05) for z in(1.,5.7,10.5)]),S.mx(2.46,Z0),'panel',2)
        P=[(c+(1 if west else 0),4.8),(d,4.8),(b if west else 36.6,28.95),(a+.6,28.95)] if west else [(c,4.8),(d-.6,4.8),(b-.8,28.95),(HX,28.95)]; P=[(-28.,4.8),(-HX,4.8),(-HX,28.95),(-36.4,28.95)] if west else [(HX,4.8),(27.8,4.8),(36.4,28.95),(HX,28.95)]
        cx,cy=np.mean(P,0); k=K.Kit(); k.prism([(x-cx,y-cy) for x,y in P],0,.3,M['k_krf']); put(k.mesh('k_kdi_lk',origin=''),fr(cx,cy,14.0),'roof',3); k=K.Kit(); k.prism([(x-cx,y-cy) for x,y in P],-.1,13.8,M['k_dark']); me=k.mesh('k_kdi_lkc',origin=''); put(me,fr(cx,cy,.0)@Matrix.Diagonal((.55,.45,1,1)),'core',1)
        # 옥상정원
        with frame(lambda x,y:14.3,0):
            if west: pv([(-35.,28.),(-20.,28.),(-20.,12.),(-29.6,12.)],lambda S,T,I,J,r:np.where(r.rand(len(S))<.3,'M','L'),.4,.6,.5,z=.03,drop=False); L.bed([(-28.,11.6),(-20.,11.6),(-20.,6.),(-26.4,6.)],'azalea',.8,z=.12,red=.5); [pp(L.tableset(),x,y,.03,x) for x,y in((-31.5,25.5),(-27.5,25.2),(-23.,25.6),(-31.,20.5),(-26.6,20.2),(-22.6,20.6))]; pp(K.cached(('kpv2',),lambda k:[k.cb(-2.6,2.6,-1.6,1.6,2.6,2.78,'k_klg',.02)]+[k.cb(x-.06,x+.06,y-.06,y+.06,0,2.6,'k_kfrm',.005) for x in(-2.3,2.3) for y in(-1.3,1.3)]+[k.b(-2.3,2.3,1.2,1.28,0,2.5,'k_deck')],origin=''),-31.,14.6,.03,.3)
            else: pv([(20.,28.),(35.2,28.),(29.8,12.),(20.,12.)],lambda S,T,I,J,r:np.full(len(S),'B'),.14,1.8,.5,z=.05,drop=False); L.bed([(20.2,11.6),(29.2,11.6),(27.6,6.),(20.2,6.)],'azalea',.8,z=.12); L.bed([(21.,26.),(24.5,27.4),(25.,23.),(22.,21.)],'lirio',.5,z=.12); [pp(L.flatbench(),x,y,.05,r) for x,y,r in((28.,24.,.3),(31.,20.,1.2),(26.,16.,.1))]; pp(K.cached(('kshd',),lambda k:[k.cb(-3.,3.,-2.,2.,2.5,2.62,'k_kfrm',.02)]+[k.b(-3.+.4*i,-2.9+.4*i,-2.2,2.2,2.62,2.72,'k_deck') for i in range(16)]+[k.cb(x-.07,x+.07,y-.07,y+.07,0,2.5,'k_kfrm',.005) for x in(-2.7,2.7) for y in(-1.7,1.7)],origin=''),24.6,14.4,.05,0)
# ================================================================ 땅
_EV=None
def env():
    """배경 땅과 길을 덮는 데 필요한 높이(로컬 z, 2 m 칸). 길 모양 파일이 있으면 그 높이까지 읽는다"""
    global _EV
    if _EV is not None: return _EV
    xs=np.arange(-190,192.1,2.); ys=np.arange(-64,118.1,2.); g=sorted(glob.glob('/srv/render/sur_cache/road/geo_*.npz'),key=os.path.getmtime); tag=f'{int(os.path.getmtime(g[-1]))}' if g else 'none'; p=f'{CACHE}/kdi_env_{tag}_3.npz'
    if os.path.exists(p): z=np.load(p); _EV=(xs,ys,z['D'],z['R']); return _EV
    D=np.array([[area.h(*w2(x,y)) for x in xs] for y in ys])-Z0; R=np.full(D.shape,-99.)
    if g:
        V=np.load(g[-1])['r_V']; x,y=loc(V[:,0],V[:,1]); m=(x>-190)&(x<191)&(y>-64)&(y<117); i=((x[m]+191)/2).astype(int); j=((y[m]+65)/2).astype(int); np.maximum.at(R,(j,i),V[m,2]-Z0)
    os.makedirs(CACHE,exist_ok=True); np.savez(p,D=D,R=R); _EV=(xs,ys,D,R); return _EV
def bil(A,x,y):
    xs,ys,*_=env(); fx=np.clip((np.asarray(x,float)-xs[0])/2,0,len(xs)-1.001); fy=np.clip((np.asarray(y,float)-ys[0])/2,0,len(ys)-1.001); i,j=fx.astype(int),fy.astype(int); u,v=fx-i,fy-j; return A[j,i]*(1-u)*(1-v)+A[j,i+1]*u*(1-v)+A[j+1,i]*(1-u)*v+A[j+1,i+1]*u*v
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
_PF=None
def Pn(x,y):
    """북쪽 주차장·차로의 매끈한 비탈: 길과 땅을 모두 덮는 가장 낮은 이차 곡면"""
    global _PF
    F=lambda x,y:np.stack([1+0*x,x/100,y/100,x*y/1e4,(x/100)**2,(x/100)**2*y/100,(x/100)**3],-1)
    if _PF is None:
        xs,ys,D,R=env(); XX,YY=np.meshgrid(xs,ys); T=np.where(R>-50,R+.05,D+.32); m=(XX>-150)&(XX<170)&(YY>60)&(YY<107)&((R>-50)|(YY>62)); a,t=F(XX[m],YY[m]),T[m]; c=np.linalg.lstsq(a,t,rcond=None)[0]
        for _ in range(12): r=t-a@c; w=np.where(r>0,6.,1.); c=np.linalg.lstsq(a*w[:,None],t*w,rcond=None)[0]
        r=t-a@c; c[0]+=np.percentile(r,99.6)+.10; _PF=c; print('   KDI 주차장 비탈: 가장자리',[round(float(F(np.array(float(p)),np.array(float(q)))@c),2) for p,q in((-140,75),(-60,60),(0,66),(0,105),(60,66),(160,66),(160,105))],'남는 틈',round(float(np.percentile(r,99.6)),2))
    x=np.asarray(x,float); y=np.asarray(y,float); return F(x,y)@_PF
seg=lambda x,x0,y0,x1,y1:y0+(np.asarray(x,float)-x0)*(y1-y0)/(x1-x0)
def yN(x):
    """서쪽 주차장의 남쪽 가장자리"""
    return np.interp(x,[-141,-72,-38],[75.5,59.,57.6])
def G(x,y):
    """바닥 높이(로컬). 건물 안쪽에서 층이 바뀌는 곳은 벽에 가려진다"""
    x=np.asarray(x,float); y=np.asarray(y,float); xs,ys,D,R=env(); P=Pn(x,np.maximum(y,57.)); dn=bil(D,x,y)+.25
    wN=np.interp(x,[-125,-120.6,-39.1,-36],[60.,59.2,37.7,36.])                                             # 연구원동 북면
    a=np.where(x<-19.3,sm(y,wN+3.,yN(x)-2.8),np.where(x<20.,sm(y,42.,60.),sm(y,40.,61.))); toe=np.where(x<-36,np.minimum(P-2.2,3.6),np.where(x<20,P-.2,P-.1)); z=np.where(y>np.where(x<-36,yN(x)-1.4,61.5),P,a*toe)
    e=4.3; ex=sm(x,33.,47.); z=np.where((x>20)&(y>28.5),np.where(y>61.5,P,np.maximum(z,e*ex+(P-e)*sm(y,52.,61.5)*ex)),z)     # 대학원동 북쪽
    ic=np.interp(y,[-30,.2,42.4],[29.,34.,48.]); ax=seg(x,26,8.,106.,-20.); cy=(x>ic)&(y>ax)&(y<44); z=np.where(cy,e,z)                                     # 대학원 안마당
    so=(y<=ax)&(x>20); z=np.where(so,e*sm(x,58.,100.)*np.where(x<107,1,1),z); z=np.where((x>104)&(y<=44),e,z); z=np.where((x>93)&(y>30)&(y<61.5),e+(P-e)*sm(y,46.,61.5),z)
    out=sm(x,150.,171.); z=z*(1-out)+np.maximum(dn+.1,z*0+dn)*out if np.ndim(z) else z
    s=sm(y,-30.,-50.) if False else sm(-y,29.,48.); wst=sm(-x,136.,166.)*(y<70); k=np.maximum(s,wst); z=np.where(y<61,z*(1-k)+(dn+.05)*k,z)
    return np.where(y<np.where(x<-36,yN(x)-1.4,61.5),np.maximum(z,dn-.04),z)
def H(X,Y):
    """월드 좌표의 바닥 높이(사람·차를 놓을 때). 정문 광장과 처마 밑은 광장 높이"""
    x,y=loc(X,Y); return Z0+(4.7 if -HX<x<HX and 29<y<61.6 else float(G(x,y)))
class frame:
    """land.py 의 도구를 이 부지에서 쓴다: 놓는 함수를 바꿔 끼우고 끝나면 되돌린다. hz 는 바닥 높이 함수, dr 은 면을 땅에 맞춰 휘게 할지"""
    def __init__(s,hz=None,dr=1): s.hz,s.dr=hz or G,dr
    def __enter__(s): s.o=(L.P,list(L.TURF),list(L.TREES),list(L.STEPS)); global _HZ,_DR; s.p=(_HZ,_DR); _HZ,_DR=s.hz,s.dr; L.P=pp
    def __exit__(s,*a): global _HZ,_DR; L.P=s.o[0]; L.TURF[:]=s.o[1]; L.TREES[:]=s.o[2]; L.STEPS[:]=s.o[3]; _HZ,_DR=s.p
_HZ,_DR=None,0
def pp(me,s,t,z=0.,rot=0.,k='land',u=None,sc=1.,lg=None,mx=None):
    if lg is None and any(q and q.name.split('.')[0] in('l_lens','l_lampw','l_upl') for q in me.materials): lg='city'
    n=me.name; h=float((_HZ or G)(s,t))
    if _DR and n.startswith(('l_pv','l_flat','l_sw','k_l_sw')):
        c=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); c[:,2]+=np.asarray((_HZ or G)(c[:,0]+s,c[:,1]+t),'f4'); me.vertices.foreach_set('co',c.ravel()); me.update(); h=0.
    m=fr(s,t,h+z,rot)
    if mx is not None: m=m@mx
    if sc!=1: m=m@(Matrix.Scale(sc,4) if not isinstance(sc,tuple) else Matrix.Diagonal((*sc,1)))
    return K.put(me,m,b_,0,k,.5,lg=lg)
_NP=[0]
def pv(*a,z=.05,**k):
    """블록 포장. 부를 때마다 높이를 1.5 mm 씩 달리해 겹친 면이 같은 높이에 놓이지 않게 한다"""
    _NP[0]+=1; L.pave(*a,z=z+(_NP[0]%9)*.0015,**k)
def sheet(poly,mt,dz=0.,cell=2.,chunk=60.,hz=None,skirt=0.,smooth=True):
    """땅을 따라 휘는 면. chunk m 마다 물체 하나"""
    hz=hz or G; poly=L.ccw(poly); A=np.array(poly); a,b=A.min(0),A.max(0)
    for I in range(math.ceil((b[0]-a[0])/chunk)):
        for J in range(math.ceil((b[1]-a[1])/chunk)):
            x0,y0=a+np.array([I,J])*chunk; Q=L.crect(poly,x0,x0+chunk,y0,y0+chunk)
            if len(Q)<3: continue
            q=np.array(Q); lo,hi=q.min(0),q.max(0); v=[];f=[]; i0,i1,j0,j1=int(np.floor(lo[0]/cell)),int(np.ceil(hi[0]/cell)),int(np.floor(lo[1]/cell)),int(np.ceil(hi[1]/cell))
            for i in range(i0,i1):
                for j in range(j0,j1):
                    r=L.crect(Q,i*cell,(i+1)*cell,j*cell,(j+1)*cell)
                    if len(r)>2 and abs(L.area2(r))>1e-3: f.append(tuple(range(len(v),len(v)+len(r)))); v+=r
            if not f: continue
            v=np.array(v); c=v.mean(0); U_,iv=np.unique(np.round(v,3),axis=0,return_inverse=True); iv=iv.ravel(); z=hz(U_[:,0],U_[:,1])+dz; me=bpy.data.meshes.new('k_kdi_sheet'); me.from_pydata(np.c_[U_-c,z].tolist(),[],[t for t in(tuple(dict.fromkeys(iv[list(q_)].tolist())) for q_ in f) if len(t)>2]); me.materials.append(M[mt]); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.update(); put(me,fr(c[0],c[1]),'land')
def tree(kind,x,y,sc=1.,var=None,leaf=None,dz=0.):
    r=rr('t',x,y); v=(2 if leaf else r.randrange(2)) if kind=='maple' else r.randrange(1 if kind in('bloom','bansong') else 2) if var is None else var; pp(cone(v) if kind=='meta' else L.tree(kind,v,leaf),x,y,dz-.05,r.random()*6.28,'tree',sc=sc*r.uniform(.9,1.1))
def cone(var=0):
    """메타세쿼이아: 곧은 줄기에 촘촘히 층진 가지, 가늘고 납작한 깃털 잎"""
    key=('kcone',var)
    if key not in L.CA or L.CA[key].name not in bpy.data.meshes:
        rs=L.rng(40+var); H_=(11.,12.6)[var%2]; V=[];mi=[];g=[]; up=np.array([0,0,1.])
        for i in range(10):
            z0,z1=H_*i/10,H_*(i+1)/10; r0,r1=[.19*(1-z/H_)**.9*(1.35 if z<.1 else 1)+.012 for z in(z0,z1)]; a=np.arange(8)*PI/4; b=a+PI/4; c=lambda t,r,z:np.stack([r*np.cos(t),r*np.sin(t),0*t+z],1); V.append(np.stack([c(a,r0,z0),c(b,r0,z0),c(b,r1,z1),c(a,r1,z1)],1)); mi.append(np.zeros(8,int)); g.append(np.zeros(8))
        z=[1.0]
        while z[-1]<H_-.12: z.append(z[-1]+rs.uniform(.10,.17))
        z=np.repeat(np.array(z),6)+rs.uniform(-.06,.06,6*len(z)); n=len(z); t=np.clip((z-1.)/(H_-1.),0,1); a=rs.rand(n)*2*PI; lump=1+.20*np.sin(a*2+z*1.9+var)+.13*np.sin(a*3-z*3.1); R=(1.95*(1-t)**.80*np.minimum(1,.62+t*3)+.10)*lump*rs.uniform(.70,1.12,n)
        el=rs.uniform(.02,.34,n)+.5*t**3; d=L.unit(np.stack([np.cos(a),np.sin(a),el],1)); sd=np.stack([-np.sin(a),np.cos(a),0*a],1); o=np.stack([0*z,0*z,z],1); w=.011*sd; e=o+d*(R*.82)[:,None]-up*(.08*R*R)[:,None]; V.append(np.stack([o-w,o+w,e+w*.3,e-w*.3],1)); mi.append(np.zeros(n,int)); g.append(np.zeros(n))
        m=np.maximum(4,(R/.036).astype(int)); I=np.repeat(np.arange(n),m); q=(np.concatenate([np.arange(k) for k in m])+rs.rand(len(I)))/m[I]; q=.10+.92*q; P=o[I]+d[I]*(R[I]*q)[:,None]-up*(.10*q*q*R[I]**1.5)[:,None]
        for s_ in(-1,1):
            k=len(I); u=L.unit(sd[I]*s_*.80+d[I]*rs.uniform(.25,.75,k)[:,None]+up*rs.uniform(-.42,.22,k)[:,None]); l=((.13+.13*np.sqrt(np.clip(R[I],0,2)/2))*(1-.50*q)*rs.uniform(.7,1.25,k))[:,None]; v=L.unit(np.cross(u,up+rs.normal(0,.40,(k,3))))*l*.135; V.append(np.stack([P,P+u*l*.45-v,P+u*l-up*l*.10,P+u*l*.45+v],1)); mi.append(np.ones(k,int)); g.append(.55*q+.15*t[I]+.25*rs.rand(k))
        V=np.concatenate(V).reshape(-1,3); L.CA[key]=L.npmesh(f'l_kmeta{var}',V,np.arange(len(V)).reshape(-1,4),np.concatenate(mi),['l_bark2','l_kmet','l_petal'],None,dict(g=np.concatenate(g)))
    return L.CA[key]
def park(kind,v):
    """세워 둔 차 한 대를 메시 하나로(차체+바퀴). 색은 물체 색으로 받는다"""
    key=('kcar',kind,v)
    if key not in K.CA or K.CA[key].name not in bpy.data.meshes:
        import life; V=life._veh(); d=V.make(kind,v); import bmesh; bm=bmesh.new(); ms=[]
        def add(me,mx):
            q=me.copy(); q.transform(mx); off=len(ms); n0=len(bm.faces); ix=np.empty(len(q.polygons),'i4'); q.polygons.foreach_get('material_index',ix); q.polygons.foreach_set('material_index',ix+off); ms.extend(q.materials[:]); bm.from_mesh(q); bpy.data.meshes.remove(q)
        add(d.body,Matrix())
        if d.wheel: add(d.wheel,Matrix.Translation((d.axF,d.track,d.r))); add(d.wheel,Matrix.Translation((d.axF,-d.track,d.r))@Matrix.Rotation(PI,4,'Z')); add(d.axle,Matrix.Translation((d.axR,0,d.r)))
        me=bpy.data.meshes.new(f'k_kcar_{kind}{v}'); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]; K.CA[key]=me
    return K.CA[key]
def car(x,y,rot,r,z=0.):
    import life; kd=r.choice(['ksedan']*5+['ksuv']*5+['kev']*3); v=r.randrange(2); c,m=life.PAINT[r.choice(['white']*7+['pearl']*3+['black']*4+['dark']*3+['gray']*4+['silver']*3+['navy']*2+['blue','red','mint'])]; e=1.; gx=(float(G(x+e,y))-float(G(x-e,y)))/2; gy=(float(G(x,y+e))-float(G(x,y-e)))/2; q=Vector((0,0,1)).rotation_difference(Vector((-gx,-gy,1)).normalized()).to_matrix().to_4x4()
    X,Y=w2(x,y); o=put(park(kd,v),Matrix.Translation((X,Y,Z0+float(G(x,y))+z))@Matrix.Rotation(TH,4,'Z')@q@Matrix.Rotation(rot+(PI if r.random()<.35 else 0)+r.uniform(-.02,.02),4,'Z'),'car',0,lg='parked'); o.color=(*c,0.); o['metal']=m; o['dirt']=r.uniform(0,.2)
def lines(S,dz=.055,w=.12,mt='l_line'):
    """땅을 따라가는 도색 선들. S [(x0,y0,x1,y1[,폭])..]"""
    V=[];F=[]
    for q in S:
        a,b=np.array(q[:2],float),np.array(q[2:4],float); d=b-a; l=np.linalg.norm(d); n=np.array([-d[1],d[0]])/l*(q[4] if len(q)>4 else w)/2; m=max(1,math.ceil(l/2.))
        for i in range(m):
            p,r=a+d*i/m,a+d*(i+1)/m; P=np.array([p-n,r-n,r+n,p+n]); z=G(P[:,0],P[:,1])+dz; F.append(tuple(range(len(V),len(V)+4))); V+=[(*p_,z_) for p_,z_ in zip(P,z)]
    me=bpy.data.meshes.new('k_kdi_line'); me.from_pydata(V,[],F); me.materials.append(M[mt]); put(me,fr(0,0),'land')
def curb(path,closed=True,h=.13,mt='l_gl'): L.sweep(path,L.CURB(.16,h),mt,.05,1.6,closed,run=24)
def island(poly,trees=(),kind='zelkova',r=1.,bush=True):
    """주차장 화단"""
    p=L.rnd(poly,r,4); sheet(p,'k_klawn',.14,1.5); curb(p,h=.18); [tree(kind if i%3 else 'maple',x,y,.8 if kind=='zelkova' else 1.,dz=.1,leaf='l_leafr' if i%3==0 else None) for i,(x,y) in enumerate(trees)]
def ground():
    lot=LOTL; L.PCOL.update({k:np.array(hexc(v)[:3]) for k,v in dict(p='#575756',q='#6a6967',d='#363737',w='#b3b0a8').items()})
    # 바탕: 잔디. 부지 가장자리는 배경 땅 아래로 내려간다
    sheet(lot,'k_klawn',0.,2.,80.)
    sk=lambda x,y:G(x,y)-3.; E_=[]; Q=L.ccw(lot)
    for i in range(len(Q)):
        a,b=np.array(Q[i]),np.array(Q[(i+1)%len(Q)]); n=max(1,round(np.linalg.norm(b-a)/2)); E_+=[tuple(a+(b-a)*j/n) for j in range(n)]
    e=np.array(E_); z=G(e[:,0],e[:,1]); c=e.mean(0); o_=e+(e-c)/np.linalg.norm(e-c,axis=1)[:,None]*2.5; m=len(e); me=bpy.data.meshes.new('k_kdi_skirt'); me.from_pydata(np.r_[np.c_[e,z],np.c_[o_,z-2.4]].tolist(),[],[(i+m,(i+1)%m+m,(i+1)%m,i) for i in range(m)]); me.materials.append(M['k_klawn']); put(me,fr(0,0),'land')
    # --- 남쪽 앞마당: 본관 앞 줄무늬 포장
    pl_=lambda S,T,I,J,r:np.where(r.rand(len(S))<.10,'q','p'); r0=rr('ap'); wd=[]; 
    while sum(q[0] for q in wd)<70: i=len(wd); wd.append((r0.choice([.6,.9,1.2,1.8]),'w') if i%3==2 else (r0.choice([1.8,2.4,3.0,3.6]),r0.choice('dppdq')))
    ed=np.cumsum([0]+[q[0] for q in wd])-34; cl=np.array([q[1] for q in wd]); star=lambda S,T,I,J,r:(lambda b:np.where((b=='d')&(r.rand(len(S))<.05),'w',np.where((b=='p')&(r.rand(len(S))<.06),'q',b)))(cl[np.clip(np.searchsorted(ed,S,'right')-1,0,len(cl)-1)])
    pv([(-25.6,4.6),(-25.6,-8.7),(27.4,-8.7),(27.4,4.6)],star,.3,.6,.5,z=.05,patch=36.,drop=False)
    def strip(E,s0,s1,y0,y1,col=None,ang=None,dz=.05):
        P=[loc(*E.p(s,y)) for s,y in((s0,y0),(s1,y0),(s1,y1),(s0,y1))]; a=math.atan2(P[1][1]-P[0][1],P[1][0]-P[0][0]); pv(P,col or (lambda S,T,I,J,r:np.where(J%9==0,'d',np.where(r.rand(len(S))<.12,'q','p'))),.6,.3,0.,a+PI/2 if ang is None else ang,z=dz,patch=36.,drop=False); return P
    eS,eE=Ed(WW[7],WW[0]),Ed(WE[0],WE[1]); pv([(-25.6,-8.8),(-25.6,-2.9),(-28.53,-4.43),(-26.86,-9.04)],pl_,.3,.6,.5,z=.05,drop=False); pv([(27.4,-8.8),(30.5,-9.32),(32.63,-3.5),(27.4,-2.2)],pl_,.3,.6,.5,z=.05,drop=False)
    dot=lambda S,T,I,J,r:np.where(r.rand(len(S))<.08,'w','d')
    # 건물을 따라 가는 길: 연구원동 남면 밖 3.2~8.4 m, 대학원동 남면 밖
    a=strip(eS,-14.,eS.L-4.2,3.3,8.2); strip(eS,34.,50.,8.2,11.8,dot); strip(eE,7.5,39.,1.2,7.4,lambda S,T,I,J,r:np.where(J%15==0,'d',np.where(r.rand(len(S))<.10,'p','q'))); strip(eE,8.,34.,7.4,10.4,dot); strip(eE,39.,104.,4.2,8.6)
    for E,s0,s1,y in((eS,-14.,34.,8.3),(eS,50.,eS.L-4.2,8.3),(eS,34.,50.,11.9),(eS,-14.,eS.L-4.2,3.2),(eE,8.,34.,10.5),(eE,39.,104.,8.7),(eE,39.,104.,4.1)): L.sweep([loc(*E.p(s,y)) for s in(s0,s1)],L.CURB(.14,.08),'l_gl',.04,1.2)
    L.sweep([(-26.86,-9.1),(-25.,-8.8),(27.4,-8.8),(30.4,-9.36)],L.CURB(.14,.08),'l_gl',.04,1.2)
    r=rr('sh')
    for E,ss,y in((eS,np.arange(1.,66.,7.2),1.8),(eE,np.arange(42.,82.,6.6),2.4)):
        for s in ss: x,y_=loc(*E.p(s,y+r.uniform(-.4,.4))); ball(x,y_,r.uniform(.75,1.0)); r.random()<.4 and tree('maple',*loc(*E.p(s+3.4,y)),.8,leaf='l_leafr' if r.random()<.6 else None)
    for x,y in((-36.,-14.4),(-29.,-11.6),(-20.,-10.4),(-10.5,-10.3),(-1.,-10.6),(8.5,-10.4),(18.,-10.3),(29.,-10.6),(38.,-14.),(47.,-17.6)): ball(x,y,r.uniform(1.05,1.25))
    for E,ss,y in((eS,(6.,17.,27.),10.6),(eE,(44.,56.,68.,80.),11.)): [tree('fringe',*loc(*E.p(s,y)),.95) for s in ss]
    for x,y,q in((-5.,-31.,.9),(13.,-29.,.85),(39.5,-25.5,.85),(64.,-31.,.9),(-66.,-34.,.85),(30.,-31.,1.)): tree('zelkova',x,y,q)
    [tree('maple',x,y,.8,leaf='l_leafr') for x,y in((-18.,-16.5),(24.,-16.5),(-33.,-19.))]
    # 남쪽 경계의 메타세쿼이아와 숲띠
    sx,sy=loc(*STOP[0][:2]); tx,ty=loc(*STOP[1][:2]); va=math.atan2(ty-sy,tx-sx); hf=math.atan(18/STOP[2])+math.radians(4)
    def clear(x,y,m=7.0):                                                        # 대표 구도의 화면 앞을 가리지 않는 자리
        a=math.atan2(y-sy,x-sx)-va; a=(a+PI)%(2*PI)-PI; return math.dist((x,y),(sx,sy))>m and (abs(a)>hf or math.dist((x,y),(sx,sy))>75)
    for y0,x0,dx in((-40.6,-146.,4.7),(-44.4,-143.6,4.7)):
        for x in np.arange(x0,146.,dx):
            q=(x+r.uniform(-1.1,1.1),y0+r.uniform(-1.2,1.2)); k=r.random()
            if clear(*q) and k<.93: tree('meta' if k<.74 else 'pine' if k<.83 else 'zelkova',*q,r.uniform(.72,1.1) if k<.74 else r.uniform(.6,.85))
    for x in np.arange(-146.,146.,2.6):
        q=(x+r.uniform(-1,1),-42.6+r.uniform(-1.8,1.8)); clear(*q,2.2) and r.random()<.8 and pp(L.plant('azalea' if r.random()<.85 else 'azaler',r.randrange(3),.55,.62),*q,-.05,r.random()*6,'tree',sc=r.uniform(1.1,1.9))
    for _ in range(26): x,y=r.uniform(64.,146.),r.uniform(-42.,-31.); tree(r.choice(['zelkova','pine','maple','fringe']),x,y,r.uniform(.6,.95))
    for x,y in((-36.6,-16.4),(-62.,-25.3),(3.,-10.6),(43.,-17.)): pp(L.lamp(6.,1),x,y,0,r.random()*6)
    turf_south(); stones([(9.,-9.6),(10.,-20.),(27.,-24.),(27.,-44.),(38.,-56.)]); stones([(-9.,-9.6),(-10.,-17.),(-16.,-25.),(-30.,-27.5),(-41.,-33.5),(-55.,-43.)],5)
    for E,ss,y in((eS,np.arange(4.,66.,8.),3.0),(eE,np.arange(12.,100.,8.),3.7)): [pp(L.bollard(),*loc(*E.p(s,y)),.03) for s in ss]
    for x in np.arange(-22.,27.,8.): pp(L.bollard(),x,-9.2,.03)
def turf():
    """land.py 의 풀잎 판을 이 부지의 잔디 색으로 바꾼 것"""
    if 'kturf' not in L.CA or L.CA['kturf'].name not in bpy.data.meshes: me=L.plant('turf',0,3.).copy(); me.name='l_kturf'; me.materials[0]=M['l_kturf']; L.CA['kturf']=me
    return L.CA['kturf']
def stones(path,seed=3):
    """잔디밭을 가로지르는 디딤돌"""
    r=rr('sto',seed); Q=[np.array(p,float) for p in path]; t=np.linspace(0,1,200); n=len(Q)-1; C=[sum(math.comb(n,i)*(1-u)**(n-i)*u**i*Q[i] for i in range(n+1)) for u in t]; k=K.Kit(); acc=0.; nx=0.; c0=C[0]
    for a,b in zip(C,C[1:]):
        acc+=float(np.linalg.norm(b-a))
        if acc<nx: continue
        nx=acc+r.uniform(.62,.74); d=(b-a)/np.linalg.norm(b-a); g=math.atan2(d[1],d[0]); m=r.randrange(5,8); w,h=r.uniform(.24,.31),r.uniform(.36,.46); c=b+np.array([-d[1],d[0]])*r.uniform(-.06,.06); z=float(G(*c)); P=[(w*math.cos(q),h*math.sin(q)) for q in[(i+r.uniform(-.22,.22))*2*PI/m for i in range(m)]]; P=[(c[0]-c0[0]+x*math.cos(g)-y*math.sin(g),c[1]-c0[1]+x*math.sin(g)+y*math.cos(g)) for x,y in P]; e=[tuple(np.mean(P,0)+(np.array(p)-np.mean(P,0))*.95) for p in P]
        k.add([(x,y,z-.1) for x,y in P]+[(x,y,z+.050) for x,y in P]+[(x,y,z+.060) for x,y in e],[(i+m*j,(i+1)%m+m*j,(i+1)%m+m*(j+1),i+m*(j+1)) for j in(0,1) for i in range(m)]+[tuple(range(2*m,3*m))],'k_kstep')
    put(k.mesh('k_kdi_step',origin=''),fr(c0[0],c0[1]),'land')
def lawnS():
    """남쪽 잔디마당의 테두리(길 바깥)"""
    eS,eE=Ed(WW[7],WW[0]),Ed(WE[0],WE[1]); q=lambda E,s,y:loc(*E.p(s,y)); L_=eS.L
    return [q(eS,-13.,8.45),q(eS,33.9,8.45),q(eS,33.9,12.05),q(eS,50.1,12.05),q(eS,50.1,8.45),q(eS,L_-4.2,8.45),(-25.,-9.),(27.4,-9.),(30.4,-9.55),q(eE,8.,10.65),q(eE,34.1,10.65),q(eE,39.,8.85),q(eE,103.,8.85),(112.,-46.),(-104.,-46.)]
def within(P,x,y):
    x,y=np.asarray(x,float),np.asarray(y,float); c=np.zeros(x.shape,bool)
    for (a,b),(p,q) in zip(P,P[1:]+P[:1]):
        if b!=q: c^=((b>y)!=(q>y))&(x<(p-a)*(y-b)/(q-b)+a)
    return c
def turf_south():
    """남쪽 잔디마당 전체에 풀잎 판을 깐다. 먼 곳은 6 m, 대표 구도 가까이는 3 m, 가장자리는 1.5 m 칸(판 하나를 함께 쓴다)"""
    r=rr('tn'); P=lawnS(); sx,sy=loc(*STOP[0][:2]); u=(np.arange(5)+.5)/5
    def rec(x,y,S):
        a,b=np.meshgrid(x+u*S,y+u*S); k=within(P,a,b).mean(); cx,cy=x+S/2,y+S/2; d=math.dist((cx,cy),(sx,sy)); lim=1.5 if d<38 else 3.
        if k==0 or S<=3 and cy<-39.5 and d>22: return                              # 숲띠 밑은 바탕 잔디만
        if k==1 and (S<=3 or d>30 and cy>-26): 
            e=S/3; gx=(float(G(cx+e,cy))-float(G(cx-e,cy)))/2/e; gy=(float(G(cx,cy+e))-float(G(cx,cy-e)))/2/e; z=sum(float(G(cx+p*S/2,cy+q*S/2)) for p in(-1,1) for q in(-1,1))/4*.5+float(G(cx,cy))*.5-float(G(cx,cy)); t=S/3
            pp(turf(),cx,cy,z,0.,mx=Vector((0,0,1)).rotation_difference(Vector((-gx,-gy,1)).normalized()).to_matrix().to_4x4()@Matrix.Rotation(r.randrange(4)*PI/2,4,'Z')@Matrix.Diagonal((1.07*t,1.07*t,(1.,1.,1.45)[int(S>=3)+int(S>=6)],1))); return
        if S/2>=lim: [rec(x+p*S/2,y+q*S/2,S/2) for p in(0,1) for q in(0,1)]
    for i in range(-18,20):
        for j in range(-8,0): rec(i*6.,j*6.,6.)
def ball(x,y,s):
    """둥글게 다듬은 주목"""
    key=('kball',)
    if key not in L.CA or L.CA[key].name not in bpy.data.meshes:
        rs=L.rng(5); n=4200; d=L.unit(rs.normal(0,1,(n,3))); d[:,2]=np.abs(d[:,2])*1.0-.25*(rs.rand(n)<.3); d=L.unit(d); P=d*np.array([1.,1.,1.05])*(1+.05*np.sin(d[:,:1]*9+d[:,1:2]*7))+np.array([0,0,.35]); V,F,g=L.rosettes(P,d,rs,4,.14); V2,F2=[],[]
        nl,nh=20,8; t=np.linspace(0,2*PI,nl,endpoint=False); z=np.linspace(-.3,1,nh)
        for j in range(nh):
            q=math.sqrt(max(1-z[j]**2,0))*.94; V2+=[(q*math.cos(a),q*math.sin(a),z[j]*.98+.35) for a in t]
        F2=[(j*nl+i,j*nl+(i+1)%nl,(j+1)*nl+(i+1)%nl,(j+1)*nl+i) for j in range(nh-1) for i in range(nl)]; L.CA[key]=L.npmesh('l_kball',np.r_[V2,V],np.r_[np.array(F2),F+len(V2)],np.r_[np.ones(len(F2),int),np.zeros(len(F),int)],['l_hedge','l_core'],None,dict(g=np.r_[np.zeros(len(F2)),g]))
    pp(L.CA[key],x,y,-.1,x*3,'tree',sc=s)
def folk():
    """마당과 정문의 사람 몇(멈춘 모습)"""
    try: import life
    except Exception as e: print('사람 없이',e); return
    ks=(('m2',3,'walk'),('f1',9,'walk'),('m1',14,'walk'),('f3',5,'walk'),('m4',18,'walk'),('f2',11,'walk'),('m8',0,'talk'),('f4',2,'hear'),('m3',4,'talk'),('f6',0,'call')); ME={}
    for x,y,a,i in((-8.,-4.5,-80,0),(-7.1,-4.2,-84,1),(12.,-5.6,175,2),(24.6,-24.,118,4),(-33.,-9.6,205,3),(-34.,-10.1,205,4),(35.5,-9.4,-30,5),(21.,-3.,100,3),(-3.,52.,-95,2),(-2.1,52.5,-95,5),(9.,56.,-100,0),(56.8,53.5,-110,1),(58.,54.4,-105,4),
      (-.6,-6.6,10,6),(.5,-6.4,190,7),(-.1,-5.6,-90,8),(25.6,-24.7,116,1),(17.2,-14.6,-52,0),(16.6,-6.8,60,9),(-21.5,-7.2,15,4),(-52.,-15.2,20,2),(-50.9,-14.6,22,5),(44.5,-11.4,160,3)):
        k,f,c=ks[i]; me=ME.get((k,c)) or ME.setdefault((k,c),life.person(k,c,min(f,len(life.data(k)['c_'+c])-1),f'k_kpp_{k}_{c}')); z=4.72 if abs(x)<19 and 29<y<61.6 else float(G(x,y))+.06; o=put(me,fr(x,y,z,math.radians(a)),'person'); r=rr('pp',x); life.dress(o,**{**life.LOOK.get(k,{}),**({} if i%2 or c!='walk' else dict(c_top=r.choice(['#e8eaec','#6f88ad','#3a465f','#b9a78c','#8fa0b5'])))})
def plaza():
    """정문 광장, 회차로, 진입로"""
    z=4.7; x0,x1,y1=-19.05,19.05,61.6; Z=lambda x,y:4.7+0*np.asarray(x,float)
    with frame(Z,0):
        def col(S,T,I,J,r): b=np.array(list('LLMLLDLLMLLLMDLL'))[np.floor((T-29)/.6).astype(int)%16]; return np.where((np.abs(S+9.5)<6.5)&(T>44)&(np.floor((T-44)/1.9).astype(int)%2==0)&(np.floor((T-44)/.6).astype(int)%3==0),'B',b)
        c=(0.,65.3); ring=L.arc(*c,9.6,196,344,16); P=[(x0,28.9),(x1,28.9),(x1,y1),(ring[-1][0],y1)]+[p for p in ring[::-1] if p[1]<y1-.2]+[(ring[0][0],y1),(x0,y1)]; pv(P,col,.6,.3,0,0,z=.02,drop=False,patch=36.)
        put(uniq('plz',lambda k:k.b(x0,x1,28.6,y1+.0,-.5,4.69,'k_kpl') if False else k.prism([(x0,28.6),(x1,28.6),(x1,y1),(x0,y1)],-.5,4.70,M['k_kbls']),''),fr(0,0),'land'); L.curb([p for p in ring],.16,.02,closed=False,z=.02)
        for x,s in((x0,1),(x1,-1)): put(uniq('prl',lambda k:[k.cb(x-.17,x+.17,38.+1.96*i+.004,38.+1.96*(i+1)-.004,4.70,5.05,'k_kpl',.01) for i in range(12)],''),fr(0,0),'land'); [pp(K.cached(('kgr',),lambda k:[k.pane(-.93,.93,.12,1.05,0.,'k_rail'),k.back(-.93,.93,.12,1.05,-.012,'k_rail'),k.cb(-.96,.96,-.03,.03,1.05,1.10,'k_sus',.004)]+[k.cb(q-.02,q+.02,-.02,.02,0,1.05,'k_sus',.003) for q in(-.94,.94)],origin=''),x,39.+1.96*i,.35,PI/2) for i in range(11)]
        # 깃대와 긴 화분대
        put(uniq('fbs',lambda k:[k.cb(-.9,.9,48.2,54.4,4.72,4.86,'l_gd',.02)],''),fr(6.2,0),'land')
        for i,(y,c_) in enumerate(((49.,'k_kflag'),(51.3,'k_kflag'),(53.6,'k_kflag'))): pp(flag(i),6.2,y,.16,.4)
        for x,y in((-8.5,46.),(-8.5,50.),(-8.5,54.)): pp(L.flatbench(),x,y,.02,PI/2)
        [pp(L.bollard(),x,60.6,.02) for x in(-17.,-13.5,13.5,17.)]
    # 회차로 섬
    with frame(): 
        isl=L.arc(0,65.3,5.0,0,360,28)[:-1]; sheet(isl,'k_klawn',.32,1.); curb(isl,h=.36); [tree('pine',x,y+65.3,sc,v,dz=.3) for x,y,sc,v in((-1.6,.6,1.25,1),(1.5,1.3,1.35,0),(.3,-1.5,1.15,1),(2.3,-1.,1.05,0),(-2.4,-1.4,1.,0))]; L.bed(L.arc(0,65.3,4.4,0,360,20)[:-1],'azalea',.95,z=.34,edge=False,soil=False,m=.4)
def flag(i):
    def fn(k):
        k.lathe((0,0,0),[(.09,0),(.09,.05),(.055,.08),(.035,8.6),(.0,8.62)],M['k_sus'],14); k.sph((0,0,8.68),.06,M['k_sus'],10); n=10; V=[]
        for a in range(n+1):
            for b in range(5): t=a/n; q=b/4; V.append((.04+t*.55-.10*q*t,.10*math.sin(t*7+i+q*1.4)*(.3+t),8.45-q*1.05-t*t*.95*(1-.25*q)))
        k.add(V,[(a*5+b,a*5+b+1,(a+1)*5+b+1,(a+1)*5+b) for a in range(n) for b in range(4)],'k_kflag')
    return K.cached(('kflag',i),fn,True,'')
def canopy(path,w=3.,z=3.0):
    """청록 유리 지붕 통로: 회색 둥근 기둥, 가로보, 유리 판"""
    for (a,b) in zip(path,path[1:]):
        a,b=np.array(a,float),np.array(b,float); l=np.linalg.norm(b-a); n=max(1,round(l/3.)); g=math.atan2(b[1]-a[1],b[0]-a[0]); me=K.cached(('kcan',w,z),lambda k:[k.pane(-1.46,1.46,0,0,0,'k_kteal') if False else k.quad([(-1.47,-w/2+.03,z+.20),(1.47,-w/2+.03,z+.20),(1.47,w/2-.03,z+.20),(-1.47,w/2-.03,z+.20)],'k_kteal')]+[k.cb(-1.5,1.5,y-.04,y+.04,z+.02,z+.18,'k_kgr',.006) for y in(-w/2+.05,w/2-.05)]+[k.cb(x-.035,x+.035,-w/2,w/2,z+.06,z+.18,'k_kgr',.005) for x in(-1.46,-.5,.5,1.46)]+[k.rod((-1.46,s*(w/2-.25),0),(-1.46,s*(w/2-.25),z+.05),.07,M['k_klg'],14) for s in(-1,1)],True,'')
        h=np.array([float(G(*(a+(b-a)*i/n))) for i in range(n+1)]); h=np.interp(np.arange(n+1),[0,n],[h[0],h[-1]])*.7+h*.3; h=np.maximum(h,np.array([float(G(*(a+(b-a)*i/n))) for i in range(n+1)])-.15)
        for i in range(n): c=a+(b-a)*(i+.5)/n; sh=Matrix(); sh[2][0]=(h[i+1]-h[i])/3.; pp(me,c[0],c[1],(h[i]+h[i+1])/2-float(G(*c)),g,'roof',sc=(l/n/3,1,1),mx=sh)
def north():
    """북쪽: 진입로, 주차장, 태양광 주차 지붕, 낮은 뜰"""
    r=rr('n'); Y0=62.; TOPY=106.5; asph=[(-141.,76.),(-72.,59.6),(-38.,58.4),(-20.,58.6),(-19.2,61.6),(19.2,61.6),(20.,60.),(168.,60.),(168.,TOPY),(-141.,TOPY)]; sheet(asph,'l_asph',.05,2.,60.)
    # 진입로 양옆 보도와 화단
    for s in(-1,1):
        xa,xb=sorted((s*8.6,s*13.2)); q=[(xa,75.),(xb,75.),(xb,106.4),(xa,106.4)]; sheet(q,'k_klawn',.16,1.5); pv([(xa+.3 if s>0 else xb-2.4,75.2),(xa+2.4 if s>0 else xb-.3,75.2),(xa+2.4 if s>0 else xb-.3,106.3),(xa+.3 if s>0 else xb-2.4,106.3)],lambda S,T,I,J,r:np.where(r.rand(len(S))<.15,'M','L'),.3,.6,.5,z=.18,drop=False); curb(q,h=.18)
        for i in range(6): tree('maple',s*12.2,77.5+5.2*i,1.05,leaf='l_leafr',dz=.12)
        q=[(xb if s>0 else xa-14.5,76.),(xb+14.5 if s>0 else xa,76.),(xb+14.5 if s>0 else xa,106.),(xb if s>0 else xa-14.5,106.)]; sheet(q,'k_klawn',.15,2.); curb(q,h=.18); [tree(r.choice(['pine','pine','zelkova']),q[0][0]+r.uniform(2,12.5),r.uniform(79,104),r.uniform(1.,1.3),dz=.1) for _ in range(11)]
    md=L.rnd([(-1.1,77.),(1.1,77.),(1.1,95.),(-1.1,95.)],1.,5); sheet(md,'k_klawn',.18,1.); curb(md,h=.2); L.hedge([(0,79),(0,93)],.8,.6,z=.16)
    S=[(0,y,0,y+2.6,.14) for y in np.arange(97.,105.,5.)]+[(s*4.4,y,s*4.4,y+2.5,.12) for s in(-1,1) for y in np.arange(78.,105.,5.)]; lines(S); lines([(x,64.6,x,68.,.42) for x in ()] + [(-26.5+.9*i,62.4,-26.5+.9*i,66.2,.45) for i in range(0)]+[(s*21.5,62.6+.95*i,s*24.6,62.6+.95*i,.45) for s in(-1,1) for i in range(8)])
    # 주차 구획: 섬을 사이에 두고 마주 세운다. (섬 중심 x, 아래 y, 위 y)
    st=[]; W5=5.; B=2.45
    def double(cx,ya,yb,hw=1.3,trees=True):
        p=[(cx-hw,ya),(cx+hw,ya),(cx+hw,yb),(cx-hw,yb)]; island(p,[(cx,y) for y in np.arange(ya+2.4,yb-1,6.4)] if trees else ()); n=int((yb-ya-1.)/B)
        for s in(-1,1):
            for i in range(n): st.append((cx+s*(hw+W5/2+.1),ya+.6+B*(i+.5),0. if s<0 else PI)); lines_.append((cx+s*(hw+.1),ya+.6+B*i,cx+s*(hw+W5),ya+.6+B*i))
            lines_.append((cx+s*(hw+.1),ya+.6+B*n,cx+s*(hw+W5),ya+.6+B*n))
    lines_=[]
    for cx,ya,yb in((-124.,84.,95.),(-106.5,81.,95.),(-89.,77.5,95.),(-71.5,73.5,95.),(-54.,73.,95.),(45.,71.,95.)): double(cx,ya,yb)
    def rowx(xa,xb,y,rot):
        n=int((xb-xa)/B)
        for i in range(n): st.append((xa+B*(i+.5),y,rot))
        for i in range(n+1): lines_.append((xa+B*i,y-2.5,xa+B*i,y+2.5))
    rowx(-138.,-35.,103.6,PI/2); rowx(29.,61.,103.6,PI/2); rowx(94.,165.,103.6,PI/2); [rowx(100.,160.,y,q) for y,q in((92.6,-PI/2),(87.4,PI/2),(76.4,-PI/2),(71.2,PI/2))]; rowx(108.,150.,62.8,PI/2)
    for s_ in(-1,1):                                                             # 솔밭 화단에 붙여 세우는 줄
        for i in range(9): st.append((s_*30.5,78.4+B*(i+.5),0. if s_<0 else PI)); lines_.append((s_*27.9,78.4+B*i,s_*33.,78.4+B*i))
    for y in(90.,73.8): 
        for xa in(98.6,160.4): island([(xa-1.2,y-5.4),(xa+1.2,y-5.4),(xa+1.2,y+5.4),(xa-1.2,y+5.4)],[(xa,y-2),(xa,y+2.4)])
    ang=math.atan2(59.6-76.,69.); d=np.array([math.cos(ang),math.sin(ang)]); n_=np.array([-d[1],d[0]]); o=np.array([-139.,76.8])                                      # 서쪽 주차장의 남쪽 비스듬한 줄
    for i in range(26):
        if i%9==8: continue
        c=o+d*(B*(i+.5)+1.)+n_*2.7; st.append((c[0],c[1],ang+PI/2)); q=o+d*(B*i+1.); lines_.append((*q,*(q+n_*5.)))
    lines(lines_)
    for x,y,a in st:
        if r.random()<.95: car(x+r.uniform(-.1,.1),y+r.uniform(-.1,.1),a,r,.05)
    # 초록 사이 땅(동쪽 두 주차장 사이)
    q=[(66.,70.),(90.,70.),(90.,106.),(66.,106.)]; sheet(q,'k_klawn',.15,2.); curb(q,h=.18); [tree(k,x,y,s,leaf=l,dz=.1) for k,x,y,s,l in(('maple',69,75,1.2,'l_leafr'),('maple',72,84,1.2,'l_leafr'),('maple',70,96,1.1,'l_leafr'),('zelkova',86,78,.9,None),('maple',87,90,1.2,'l_leafr'),('zelkova',85,101,.9,None))]
    def solar(xa,xb,y,w=5.6):
        """태양광 주차 지붕"""
        n=round((xb-xa)/6.12); me=K.cached(('ksol',w),lambda k:solarf(k,w),origin='')
        for i in range(n): c=xa+6.12*(i+.5); pp(me,c,y,0.,0,'pv')
    solar(-138.,-35.,103.4); solar(33.,58.,103.4); solar(100.,161.,89.9,10.6)
    # 청록 유리 통로
    canopy([(80.,106.),(66.4,66.),(52.,54.5),(51.4,43.5)]); canopy([(66.4,66.4),(90.,66.4)])
    # 낮은 뜰: 광장 양옆(자연석과 나무)
    for s in(-1,1):
        pv([(s*20.,29.4),(s*20.,38.),(s*30.,38.),(s*33.,29.4)] if s>0 else [(-20.,29.4),(-33.,29.4),(-32.,38.),(-20.,38.)],lambda S,T,I,J,r:np.where(r.rand(len(S))<.3,'M','G'),.45,.9,.5,z=.05,drop=False)
        for i in range(17): x=s*r.uniform(20.6,36.); y=r.uniform(41.,57.); sc=r.uniform(.45,1.1); pp(L.rock(i%5,mt='k_krock'),x,y,-.12*sc,r.random()*6,sc=sc)
        for _ in range(20): pp(L.plant(r.choice(['azalea','azalea','azaler']),r.randrange(3),.55,.62 if False else .56),s*r.uniform(20.5,37.),r.uniform(40.,58.),0,r.random()*6,'tree')
        [tree(k,s*x,y,sc,leaf=l) for k,x,y,sc,l in(('maple',23.,44.,1.1,'l_leafr'),('pine',27.,50.,1.1,None),('pine',31.,46.,1.,None),('zelkova',34.,54.,.8,None),('maple',24.,54.,1.1,None))]
    # 연구원동 북쪽 비탈: 돌쌓기, 산책로, 나무
    eN=Ed(WW[1],WW[2]); X=np.arange(-139.,-37.,2.3)
    for i,x in enumerate(X):
        y=float(yN(x))-1.6
        for j in range(2): zt=float(G(x,y+1.2)); zb=float(G(x,y-1.2)); pp(L.rock((i*3+j)%5,mt='k_krock'),x+r.uniform(-.3,.3)+j*.8,y+.2-j*.5,0,r.random()*6,sc=(1.5,1.1,max(.7,(zt-zb)*.55)) ,mx=Matrix.Translation((0,0,.4+j*-.3)))
    for s in np.arange(3.,82.,6.2): x,y=loc(*eN.p(s,4.6+r.uniform(-1,1))); tree(r.choice(['maple','zelkova','fringe','maple']),x,y,r.uniform(.6,.85),leaf=None); 
    for s in np.arange(6.,80.,2.6): x,y=loc(*eN.p(s,1.7)); pp(L.plant('azalea',r.randrange(3),.55,.62),x,y,0,r.random()*6,'tree',sc=r.uniform(.9,1.3))
def solarf(k,w):
    W=6.12; rows=round(w/1.62); t=math.radians(6)
    k.at(Matrix.Translation((0,0,2.75))@Matrix.Rotation(t,4,'X')); D=rows*1.62
    for i in range(6):
        for j in range(rows): a,c,p,q=-W/2+i*1.02+.008,-W/2+(i+1)*1.02-.008,-D/2+j*1.62+.008,-D/2+(j+1)*1.62-.008; k.cb(a,c,p,q,.2,.236,'k_pvf',.002); k.quad([(a+.02,p+.02,.2368),(c-.02,p+.02,.2368),(c-.02,q-.02,.2368),(a+.02,q-.02,.2368)],'k_pv',[(0,0),(6,0),(6,10),(0,10)])
    for y in np.arange(-D/2+.4,D/2,1.35): k.b(-W/2,W/2,y-.03,y+.03,.10,.2,'k_galv')
    k.b(-.1,.1,-D/2+.2,D/2-.2,-.12,.10,'k_galv'); k.at()
    for y in((-1.4,) if w<7 else(-1.8,1.8)): k.rod((0,y,0),(0,y,2.72),.10,M['k_galv'],14); k.b(-.3,.3,y-.3,y+.3,0,.25,'k_conc')
def courts():
    """두 안마당"""
    r=rr('c'); eA,eB=Ed(WW[3],WW[4]),Ed(WW[5],WW[6]); st=lambda S,T,I,J,r:np.where(r.rand(len(S))<.12,'L','G')
    a=math.atan2(eA.d[1]*C_-eA.d[0]*S_,eA.d[0]*C_+eA.d[1]*S_); q=lambda E,s,y:loc(*E.p(s,y))
    for y0,y1,s1 in((2.6,7.2,64.),(9.6,11.4,57.),(13.4,15.2,52.)): pv([q(eA,s,y) for s,y in((1.,y0),(s1,y0),(s1,y1),(1.,y1))],st,.6,.3,.5,a+PI/2,z=.05,drop=False,patch=36.)
    pv([q(eA,s,y) for s,y in((-4.,17.5),(28.,17.5),(28.,22.5),(-4.,22.5))],lambda S,T,I,J,r:np.full(len(S),'B'),.16,2.4,.5,a+PI/2,z=.08,drop=False,patch=36.)
    for y,ss in((8.4,np.arange(3.,56.,5.4)),(12.4,np.arange(5.,50.,5.4))): [tree('fringe',*q(eA,s,y),.72) for s in ss]
    pv([q(eB,s,y) for s,y in((1.,2.4),(48.,2.4),(48.,6.4),(1.,6.4))],st,.6,.3,.5,z=.05,drop=False,patch=36.); c=(-128.,18.); pv(L.arc(*c,7.,0,360,28)[:-1],lambda S,T,I,J,r:np.where(np.hypot(S-c[0],T-c[1])<2.2,'D','L'),.3,.3,.5,z=.05,drop=False); [pp(L.tableset(),c[0]+4.6*math.cos(t),c[1]+4.6*math.sin(t),.05,t) for t in(0.4,1.6,2.9,4.1,5.4)]; tree('zelkova',*c,.9)
    for _ in range(26): x,y=r.uniform(-148.,-131.),r.uniform(-30.,66.); (tree(r.choice(['zelkova','fringe','maple','pine','ginkgo_'][:4]),x,y,r.uniform(.65,1.),leaf=None) if math.dist((x,y),c)>9 else None)
    [tree(k,x,y,s) for k,x,y,s in(('zelkova',-104.,8.,.9),('maple',-96.,14.,1.),('pine',-112.,-2.,1.),('zelkova',-84.,12.,.7),('maple',-74.,14.,.9))]
    for E,y in((eA,1.2),(eB,1.2)):
        for s in np.arange(2.,E.L-2,2.2): x,y_=loc(*E.p(s,y)); pp(L.plant('azalea' if r.random()<.75 else 'lirio',r.randrange(3),*((.55,.62) if True else ())) if r.random()<.75 else L.plant('lirio',r.randrange(3),.4),x,y_,0,r.random()*6,'tree',sc=r.uniform(.8,1.1))
    # 동쪽: 돌 포장 마당, 오각형 화단, 줄무늬 포장 광장과 긴 화단
    pv([(47.,11.6),(52.,25.),(104.,25.),(104.,-9.2)],lambda S,T,I,J,r:np.where(np.floor((S+T*.35)/2.7).astype(int)%4==0,'W',np.where(np.floor((S+T*.35)/2.7).astype(int)%4==2,'M','L')),.6,.6,.5,0,z=.05,drop=False,patch=36.); pt=[(80.,21.),(76.,8.),(88.,2.5),(101.,2.5),(101.,21.)]
    with frame(lambda x,y:4.3+0*np.asarray(x,float),0): sheet(L.rnd(pt,1.5),'k_klawn',.20,2.,hz=lambda x,y:4.3+0*x); L.curb(L.rnd(pt,1.5),.2,.22,z=.05)
    for i in range(3): R_=(2.2,4.6,6.6)[i]; p=[(91.+R_*math.cos(t),11.5+R_*math.sin(t)) for t in np.linspace(-2.2,1.9,6)]; L.hedge(p,.5,.7,z=.18,seed=i)
    tree('maple',91.,11.5,1.4,leaf='l_leafr',dz=.15); [tree('zelkova',x,y,.8,dz=.1) for x,y in((82.,17.),(97.,17.5))]
    pv([(108.,20.),(146.,20.),(146.,-14.),(108.,-14.)],lambda S,T,I,J,r:np.where(np.floor((T+20)/1.5).astype(int)%5==0,'W',np.where(np.floor((T+20)/1.5).astype(int)%5<3,'G','M')),.6,.6,.5,0,z=.05,drop=False,patch=36.)
    for y in(17.,8.5,-.5,-9.): q_=[(112.,y-1.9),(124.,y-1.9),(124.,y+1.9),(112.,y+1.9)]; L.sweep(q_,[(-.12,-.1),(.12,-.1),(.12,.45),(-.12,.45)],'l_gl',.05,1.2,True); L.bed(q_,'azalea',.85,z=.38,edge=False,red=.3); pp(K.cached(('kdk',),lambda k:[k.cb(-4.5+.146*i,-4.5+.146*i+.138,-1.9,1.9,.40,.44,'k_kdeck',.004) for i in range(62)]+[k.b(-4.4,4.4,-1.8,1.8,0,.4,'k_dark')],origin=''),130.,y,.05)
    pv([(94.8,45.),(94.8,27.),(100.,27.),(100.,45.)],st,.6,.6,.5,z=.05,drop=False); [tree(k,x,y,s,leaf=l) for k,x,y,s,l in(('pine',118.,36.,1.3,None),('pine',121.,38.5,1.2,None),('pine',119.,40.,1.1,None),('pine',139.,37.,1.3,None),('pine',142.,39.,1.1,None),('maple',108.,30.,1.1,'l_leafr'),('zelkova',150.,28.,1.,None),('zelkova',152.,4.,1.,None),('fringe',151.,-14.,1.,None))]
    # 대학원동 북면 앞: 줄무늬 포장, 나무, 표석
    pv([(47.,42.7),(54.8,42.7),(63.5,61.),(53.,61.)],lambda S,T,I,J,r:np.where(np.floor(T/1.1).astype(int)%3==0,'W',np.where(np.floor(T/1.1).astype(int)%3==1,'M','D')),.6,.3,.5,0,z=.05,drop=False,patch=10.); pv([(63.6,56.),(92.,56.),(92.,60.5),(63.6,60.5)],st,.6,.3,.5,z=.05,drop=False,patch=36.)
    for x in np.arange(60.,92.,5.2): tree('fringe' if int(x)%2 else 'zelkova',x,50.6+r.uniform(-1,1),.72)
    [pp(L.plant('azalea',r.randrange(3),.55,.62),x,44.6+r.uniform(-.5,.5),0,r.random()*6,'tree') for x in np.arange(57.,93.,1.4)]; pp(K.cached(('kst',),lambda k:[k.cb(-1.1,1.1,-.16,.16,0,1.35,'l_gl',.02),k.cb(-.7,1.35,.2,.46,0,1.6,'l_gd',.02),k.cb(-1.5,1.6,-.5,.7,-.1,.12,'l_gd',.02)],origin=''),45.6,54.,.05,-.35); X,Y=w2(45.6,54.); put(text('KDI SCHOOL',.34,ext=.012,mt='k_kgrn'),fr(45.6,54.,float(G(45.6,54.))+.75,-.35+PI)@Matrix.Translation((-1.02,.17,0))@Matrix.Rotation(PI/2,4,'X')@Matrix.Rotation(0,4,'Z'),'land')
# ================================================================ 조립
JOIN=('k_kbay','k_kcop','k_klcap','k_drain','k_kgr','k_kcl','k_kcan','l_sw','k_l_sw','k_kdi_bk','k_kdi_st','k_kdi_rv','k_kdi_ed','k_kdi_poly','k_krtu','k_rail','k_kpv2','k_kbc','k_mast','k_khut','k_kdi_core','k_kdi_mk','k_ksol','k_kpv','k_kdi_wall','k_soff','l_boll','l_flatb','l_tab','k_klv','k_kdi_gar','k_kdi_cr','k_kdi_bs')
def join(c,cell=45.):
    """서로 붙어 있는 작은 부품을 구역마다 한 물체로 합친다(물체 수를 줄인다). 모양과 재질은 그대로다"""
    G_={}
    for o in list(c.objects):
        if o.type!='MESH' or not o.data.name.startswith(JOIN) or o.get('lg') or 'tc' in o.data.attributes: continue
        x,y=loc(*o.matrix_world.translation[:2]); G_.setdefault((o['k'],int(o['f']),int(x//cell),int(y//cell)),[]).append(o)
    for (k,f,_,_),O_ in G_.items():
        if len(O_)<3: continue
        base=O_[0].matrix_world.copy(); inv=base.inverted(); mats=[]; co=[];li=[];sz=[];mi=[];uv=[];sm_=[]; n=0
        for o in O_:
            me=o.data; m=np.array(inv@o.matrix_world); nv,nl,np_=len(me.vertices),len(me.loops),len(me.polygons); a=np.empty(nv*3,'f4'); me.vertices.foreach_get('co',a); co.append(a.reshape(-1,3)@m[:3,:3].T+m[:3,3]); a=np.empty(nl,'i4'); me.loops.foreach_get('vertex_index',a); li.append(a+n); n+=nv
            a=np.empty(np_,'i4'); me.polygons.foreach_get('loop_total',a); sz.append(a.copy()); me.polygons.foreach_get('material_index',a); mp=[]
            for q in me.materials:
                if q not in mats: mats.append(q)
                mp.append(mats.index(q))
            mi.append(np.array(mp or [0],'i4')[np.minimum(a,max(len(mp)-1,0))]); b=np.zeros(np_,bool); me.polygons.foreach_get('use_smooth',b); sm_.append(b); u=np.zeros(nl*2,'f4')
            if me.uv_layers: me.uv_layers[0].data.foreach_get('uv',u)
            uv.append(u)
        me=bpy.data.meshes.new('k_kdi_join'); V=np.concatenate(co); Lp=np.concatenate(li); Z=np.concatenate(sz); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(len(Lp)); me.loops.foreach_set('vertex_index',Lp); me.polygons.add(len(Z)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(Z)[:-1]].astype('i4')); [me.materials.append(q) for q in mats]; me.polygons.foreach_set('material_index',np.concatenate(mi)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(uv)); me.polygons.foreach_set('use_smooth',np.concatenate(sm_)); me.update(calc_edges=True)
        if me.polygons and np.concatenate(sm_).any(): me.set_sharp_from_angle(angle=math.radians(38))
        bpy.data.batch_remove(O_)                                                 # 하나씩 지우면 전체 장면에서 아주 느리다
        put(me,base,k,f)
def setup():
    global Z0,_EV,_PF
    if area.Hg is None: area.ground()
    s=next(q for q in area.SITES if q['id']=='KDI'); Z0=s['z']+.35; _EV=_PF=None
PARTS=dict(hull=hull,links=links,west=lambda:wing('W'),east=lambda:wing('E'),ground=ground,plaza=plaza,north=north,courts=courts,folk=folk)
def build(open_floors=(),parts=None):
    import time; mats(); setup(); ps=(os.environ.get('KDI') or parts or ','.join(PARTS)); ps=ps.split(',') if isinstance(ps,str) else ps; c=bpy.data.collections.get('T_'+b_) or bpy.data.collections.new('T_'+b_); K.CO[b_]=c; sc=bpy.context.scene.collection.children
    if c.name in sc: sc.unlink(c)
    for p in ps:
        t=time.time()
        with frame(): PARTS[p]()
        print('   kdi',p,round(time.time()-t,1),'초',len(c.objects),flush=True)
    if bpy.data.objects.get('TestGround'):                                     # 시험 렌더: 배경 땅이 없으면 둘레 지형을 대신 깐다
        v=np.arange(-600,601,15.); XX,YY=np.meshgrid(v,v); q=[w2(x,y) for x,y in zip(XX.ravel(),YY.ravel())]; n=len(v); me=bpy.data.meshes.new('KdiGround'); me.from_pydata([(*p,area.h(*p)-.25) for p in q],[],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]); me.materials.append(M['k_klawn']); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); sc_=bpy.data.objects.new('KdiGround',me); bpy.context.scene.collection.objects.link(sc_)
    join(c); sc.link(c); O_=c.objects; U_={o.data.name:len(o.data.polygons) for o in O_ if o.type=='MESH'}; print('KDI 물체',len(O_),'메시',len(U_),'면',sum(U_.values()),flush=True)
