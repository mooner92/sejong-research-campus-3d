"""B동(과학인프라동, 하늘색 상자). 참고 사진(jl_09, jl_10, jl_13, jl_03, jl_04, ext_14, kei_00)을 외곽선에 맞춰 펴서 잰 치수로 만든다
변 번호(facade.edges, 밖에서 보면 s 는 오른쪽으로 늘어남)
  E4 강 쪽 긴 면(55.0) + E5 광장 쪽 면(39.8) = 살짝 꺾인 앞면     E11 뒤쪽 긴 면(88.6)
  E6 광장 끝(18.3): 유리 10.2 + 흰 패널 벽   E7~E10 광장 끝의 패인 모서리   E12·E0~E3 강 쪽 끝: 패널 벽, 움푹한 세로 유리띠, 유리 끝면
앞면 층별 처리: 0층 유리, 1층 왼쪽은 핀·오른쪽은 흰 벽의 창, 2~3층 촘촘한 핀, 4층은 29.5 m 부터 핀, 5층부터 창+흰 패널. 5~7층 꺾이는 자리에 세 층 테라스, 7층 왼쪽에 한 층짜리 틀
뒷면: 8~11층 창(10칸은 앞으로 나온 틀 안), 5~7층 전면 유리, 1~4층 오른쪽은 앞으로 나온 틀 안의 창
열린 층(open_floors): 끝면(E6, E7, E10)과 양쪽 앞 18 m 를 맑은 유리로, 방·속통 없음"""
from lib import *
import facade as K, exterior as X, signs as SG
FH=4.; B='B'; W='kb_wall'; T='kb_trim'; NF=12
put=lambda me,mx,f,k,u=.5,**a:K.put(me,mx,B,f,k,u,**a)
P11=2.9333; W11=1.85; C11=lambda i:1.77+P11*i                     # 뒷면 창 30칸의 중심
C4=lambda k:2.84+3.05*(k-1); C5=lambda k:2.22+3.17*(k-1)          # 앞면 창의 중심(1부터)
def mats():
    K.mats(); K.metal(W,'#d3d3cf',.42,.30,jit=.022,tilt=.010,wave=.004,streak=.05); K.metal(T,'#b9b1a6',.40,.40,jit=.02,tilt=.008,streak=.05)
    K.metal('kb_blue','#97b7c6',.44,.14,jit=.025,tilt=.011,streak=.17,spec=.4); K.metal('kb_fin','#85827d',.36,.45,jit=.03,streak=.04,tilt=.003); K.metal('kb_cap','#b7b8b6',.34,.55,jit=.02,streak=0,tilt=.002,wave=0)
# ---------------------------------------------------------------- 작은 부품
def pan(E,f,a,b,cols=1,zs=K.ZP,m=W,y=0.,k='panel',z=None):
    q=round(b-a,2); c=(a+b)/2; put(K.panels(q,cols,zs,m),E.mx(c,f*FH if z is None else z,y),f,k,E.u(c))
def grid(E,f,a,b,w,zs,m=W,y=0.,z=None,n=None):
    n=n or max(1,round((b-a)/w)); w=(b-a)/n
    for i in range(n): c=a+w*(i+.5); put(K.panels(round(w,2),1,zs,m),E.mx(c,f*FH if z is None else z,y,w/round(w,2)),f,'panel',E.u(c))
def lit(S,s): return K._litat(S,s) or (0,.5)
def bay(E,f,c,w,cols,rows,S,cl,y=0.,k='bay',nv=16,v=None,sx=1.,z=None,**a):
    r=random.Random(f'{f}{E.i}{c:.2f}{rows}'); v=r.randrange(nv) if v is None else v; g='k_clear' if cl(c) else a.pop('glass','k_glass'); a.pop('glass',None)
    return put(K.glazing(w,cols,rows,v,g,**a),E.mx(c,f*FH if z is None else z,y,sx),f,k,E.u(c),lit=lit(S,c))
def run(E,f,s0,s1,mod,rows,S,cl,y=0.,n=None,strips=(),**a):
    """이어지는 유리면: mod 폭 유리를 세 장씩 한 물체로. strips 는 흰 세로판이 붙는 세로선 번호"""
    n=n or max(1,round((s1-s0)/mod)); w=(s1-s0)/n; j=0
    while j<n:
        nc=min(3,n-j); q=round(w*nc,1) or w*nc; c=s0+w*(j+nc/2); bay(E,f,c,q,nc,rows,S,cl,y,sx=w*nc/q,ends='one' if j else 'full',strips=tuple(i for i in range(nc) if j+nc-i in strips),**a); j+=nc
def band(E,z,f,a,b,h=.42,d=.30,m='k_band',seg=3.05): K.put_run(E,f,z,a,b,lambda L,t0,t1:K.band(L,h,d,m,t0,t1),'fin',seg)
def flat(E,z,f,a,b,h=.40,m=W,y=.02,seg=2.9333): K.put_run(E,f,z,a,b,lambda L,t0,t1:K.flatband(L,h,m,t0,t1),'panel',seg,y)
def win4(E,f,c,w,S,cl,d=.40):
    """앞면 왼쪽(E4)의 창: 왼쪽 가장자리와 가운데에만 깊은 핀이 서고 오른쪽은 흰 판이 바로 붙는다"""
    bay(E,f,c,w,2,'win',S,cl,vcap=(.05,.012,'kb_cap'),hcap=(.045,.02,'kb_cap'))
    put(K.cached(('kb_f2',w,d),lambda k:[k.cb(x-.028,x+.028,-.095,d,.38,3.99,'kb_fin',.004) for x in(w/2-.03,0)]),E.mx(c,f*FH),f,'fin',E.u(c))
def cpost(E,f,end,z0,z1,w=.045,d=.012,m='kb_cap'):
    """유리끼리 만나는 모퉁이의 가는 연귀 마감"""
    t=E.t1 if end else E.t0; sg=-1 if end else 1; me=K.cached(('kb_cp',round(t,3),sg,z0,z1,w,m),lambda k:k.ext([(-.16,z0),(d-.003,z0),(d,z0+.004),(d,z1-.004),(d-.003,z1),(-.16,z1)],-w/2,w/2,m,0 if sg>0 else t,t if sg>0 else 0))
    put(me,E.mx((E.L if end else 0)+sg*w/2,f*FH),f,'fin',E.u(E.L if end else 0))
def rail(E,a,b,y,z,f,h=1.1,rails=5,glass=False,seg=4.8):
    n=max(1,round((b-a)/seg)); w=(b-a)/n
    for i in range(n): c=a+w*(i+.5); put(K.railing(round(w,2),h,rails,glass),E.mx(c,z,y),f,'rail',E.u(c))
def bar(L,t,d,back,m,ends=0,seg=1.5):
    """틀의 막대 한 토막: 앞면, 안쪽·바깥쪽 면을 줄눈으로 나눈다. x 길이 방향, z 가운데"""
    def fn(k):
        n=max(1,round(L/seg)); g=.006; D=d-back; k.b(-L/2+.002,L/2-.002,back,d-.03,-t/2+.02,t/2-.02,'k_seal')
        for i in range(n):
            a,c=-L/2+L*i/n+g,-L/2+L*(i+1)/n-g; k.at(); k.cas(a,c,-t/2,t/2,d,m,.02)
            for sg in(1,-1): k.at(Matrix.Translation((0,back+D/2,sg*t/2))@Matrix.Rotation(sg*math.pi/2,4,'X')); k.cas(a,c,-D/2+(.0 if sg<0 else .012),D/2-(.012 if sg<0 else 0),0,m,.018)
        for sg in(1,-1):
            if ends&(1 if sg>0 else 2): k.at(Matrix.Translation((sg*L/2,back+D/2,0))@Matrix.Rotation(-sg*math.pi/2,4,'Z')); k.cas(-D/2+(.012 if sg>0 else 0),D/2-(0 if sg>0 else .012),-t/2+.004,t/2-.004,0,m,.018)
        k.at()
    return K.cached(('kb_bar',round(L,2),t,d,back,m,ends),fn,origin='')
def bars(E,s0,s1,z0,z1,f,t,d,m=T,back=0.,vert=False,seg=6.):
    """긴 틀 막대를 토막 내어 놓는다"""
    a,b=(z0,z1) if vert else (s0,s1); n=max(1,round((b-a)/seg)); w=(b-a)/n; th=round((s1-s0) if vert else (z1-z0),3); R=Matrix.Rotation(math.pi/2,4,'Y')
    for i in range(n):
        c=a+w*(i+.5); me=bar(w,th,d,back,m,(i==0)+2*(i==n-1))
        if vert: put(me,E.mx((s0+s1)/2,c)@R,max(f,min(11,int(c//FH))),'panel',E.u((s0+s1)/2))
        else: put(me,E.mx(c,(z0+z1)/2),f,'panel',E.u(c))
def frame(E,s0,s1,z0,z1,f,t=.5,d=.9,m=T,back=0.,tb=None):
    tb=tb or t; bars(E,s0,s1,z0,z0+tb,f,tb,d,m,back); bars(E,s0,s1,z1-t,z1,min(11,int(z1//FH)),t,d,m,back)
    for a in(s0,s1-t): bars(E,a,a+t,z0+tb,z1-t,f,t,d-.004,m,back,True,FH)
def mbar(h,d,back,m,L,t0,t1,seg=1.3):
    """꺾이는 자리에서 연귀로 만나는 가로 막대(테라스 테두리·보)"""
    pr=[(back,0),(d-.005,0),(d,.005),(d,h-.005),(d-.005,h),(back,h)]
    return K.cached(('kb_mbar',round(L,3),h,d,back,m,round(t0,3),round(t1,3)),lambda k:k.ext(pr,-L/2+.005*(not t0),L/2-.005*(not t1),m,t0,t1))
def jamb(h,w,d,m,rows,back=0.):
    """세로 기둥 판: 앞면과 두 옆면(깊이 d). x 가운데, z=0 바닥"""
    def fn(k):
        k.b(-w/2+.02,w/2-.02,back+.001,d-.03,0,h,'k_seal'); z=0; i=0; D=d-back
        while z<h-.02:
            q=min(h,z+rows[i%len(rows)]); q=h if h-q<.35 else q; k.at(); k.cas(-w/2,w/2,z+.005,q-.005,d,m,.02)
            for sg in(1,-1): k.at(Matrix.Translation((sg*w/2,back+D/2,0))@Matrix.Rotation(-sg*math.pi/2,4,'Z')); k.cas(-D/2+(.012 if sg>0 else 0),D/2-(0 if sg>0 else .012),z+.005,q-.005,0,m,.018)
            z=q; i+=1
        k.at()
    return K.cached(('kb_jamb',round(h,2),round(w,2),d,m,tuple(rows),back),fn)
def lining(w,z0,z1,d,m=W):
    """깊은 창의 옆면·위아래 면"""
    def fn(k):
        for sg in(-1,1): a,b=sorted((sg*w/2,sg*(w/2+.03))); k.b(a,b,-d,-.012,z0-.03,z1+.03,m)
        k.b(-w/2,w/2,-d,-.012,z1,z1+.03,m); k.add([(-w/2,-d,z0),(w/2,-d,z0),(w/2,.02,z0-.03),(-w/2,.02,z0-.03),(-w/2,.02,z0-.045),(w/2,.02,z0-.045)],[(3,2,1,0),(4,5,2,3)],'k_flash')
    return K.cached(('kb_lin',w,z0,z1,d,m),fn)
SW=[(.32,.86,'f'),(.86,1.36,'o'),(1.36,2.98,'v')]                 # 1층 흰 벽의 창
LB=[(.04,.95,'f'),(.95,1.98,'v'),(1.98,3.02,'f')]                 # 0층 유리
OP=dict(vcap=(.05,.055,'kb_cap'),hcap=(.045,.04,'kb_cap'),opens=0,blinds=0)      # 열린 층 끝면
# ---------------------------------------------------------------- 층
def build(open_floors=()):
    mats(); P=X.footprints()[B]; EE=K.edges(P,B); op=set(open_floors); E0,E1,E2,E3,E4,E5,E6,E7,E8,E9,E10,E11,E12=EE; L4,L5,L6=E4.L,E5.L,E6.L
    E11.c0=E11.c1=False; E3.c0=False; E12.c0=E12.c1=False; E6.c1=False; E7.c0=False; no=lambda c:False
    slabs(P,EE,op)
    for f in range(NF):
        z=f*FH; o=f in op; r=random.Random(100+f); R=lambda E,a,b,**k:[] if o else K.rooms(E,f,a,b,**k)
        ter=f in(5,6,7)
        # ---- 앞면 왼쪽(E4)과 강 쪽 유리 끝(E3)
        S3=R(E3,0,E3.L,prob=.72,kinds=('open','open','meet','lounge')) if f else []; S4=R(E4,0,(52.4 if ter else L4-.9)) if f else []
        if f:
            base=-.9 if f==1 else None; pan(E3,f,0,.95,1,[(base or 0)+(.40 if base is None else 0),1.36,2.98,3.98])
            run(E3,f,.95,E3.L,1.05,'cw',S3,no,yg=-.02,vcap=None,hcap=(.05,.045,'kb_cap'),butt=True,opens=.04,blinds=.3,base=base); run(E4,f,0,.76,.76,'cw',S3,no,yg=-.02,vcap=None,hcap=(.05,.045,'kb_cap'),butt=True,opens=0,blinds=0,base=base)
            for E,a,b in((E2,0,E2.L),(E3,0,E3.L)): band(E,z-.02 if f>1 else 3.08,f,a,b)
        if f==1:                                                      # 1층: 왼쪽은 핀이 아래까지, 오른쪽은 흰 벽의 창
            run(E4,1,.80,22.17,1.0176,'cw',S4,no,vcap=(.055,.40,'kb_fin'),opens=.04,base=-.9); band(E4,3.08,1,0,22.17,.17,.30)
            wall1(E4,1,22.17,L4,[(C4(k),1.62) for k in range(8,18)]+[(L4-.75,1.18)],S4,no)
        elif f in(2,3): run(E4,f,.80,L4,1.0223,'cw',S4,no,vcap=(.055,.40,'kb_fin'),opens=.05); band(E4,z-.02,f,0,L4)
        elif f>=4:
            ks=range(1,10) if f==4 else [1]+list(range(7,18)) if f==7 else range(1,18); w=1.62
            for k in ks: win4(E4,f,C4(k),w,S4,no)
            pan(E4,f,.76,C4(1)-w/2,1)
            for k in range(1,17):                                      # 창 사이 흰 패널
                a,b=C4(k)+w/2,C4(k+1)-w/2
                if f==4 and k>8: break
                if f==7 and k in(1,6): (pan(E4,f,a,5.2,2) if k==1 else pan(E4,f,19.65,b,1)); continue
                if f==7 and k<6: continue
                pan(E4,f,a,b,2)
            if f==4: pan(E4,4,C4(9)+w/2,29.48,1); run(E4,4,29.48,L4,1.02,'cw',S4,no,vcap=(.055,.40,'kb_fin'),opens=.05)
            if f>=8: pan(E4,f,C4(17)+w/2,L4-1.2,2); win4(E4,f,L4-.6,1.2,S4,no)
            for a,b in([(0,L4)] if f==4 else [(0,52.45)] if f in(5,6) else [(0,5.15),(19.7,52.45)] if f==7 else [(0,5.15),(19.7,52.45)] if f==8 else [(0,L4)]): band(E4,z-.02,f,a,b)
        # ---- 앞면 오른쪽(E5): 창 다섯 칸, 세로 테, 푸른 유리면
        s5=4.5 if ter else .9; S5=(R(E5,s5,18.4) if f else [])+(R(E5,19.2,L5) if f>1 else []); c5=lambda c:o and c>L5-18.
        if f==1: wall1(E5,1,0,18.52,[(C5(k),1.66) for k in range(1,6)],S5,no)
        elif f in(2,3,4): run(E5,f,0,18.08,1.0635,'cw',S5,no,vcap=(.055,.26,'kb_fin'),opens=.05); pan(E5,f,18.08,18.52,1); band(E5,z-.02,f,0,18.55)
        elif f==5: run(E5,5,4.45,18.08,.974,'cw',S5,no,yg=-.05,vcap=(.045,.02,'kb_cap'),hcap=(.045,.02,'kb_cap'),opens=.03); pan(E5,5,18.08,18.52,1); band(E5,z-.02,5,4.45,18.55)
        elif f>5:
            w=1.66; ks=range(2,6) if f<8 else range(1,6)
            for k in ks: bay(E5,f,C5(k),w,2,'win',S5,no,vcap=(.05,.03,'kb_cap'),hcap=(.045,.025,'kb_cap'),opens=.12)
            for k in ks: (pan(E5,f,C5(k)+w/2,C5(k+1)-w/2,2) if k<5 else pan(E5,f,C5(5)+w/2,18.52,3))
            if f>=8: pan(E5,f,0,C5(1)-w/2,1)
            band(E5,z-.02,f,0 if f>8 else 4.45,18.55)
        if f>1:
            STR={11:(1,4),10:(2,6,9,12,15),9:(1,4,7,9),8:(2,6,9,13,15),7:(1,4,7,10,14),6:(2,6),5:(1,4,7,11,14),4:(2,6,9,12,14),3:(1,4,7,10,14),2:(2,6,9,12,15)}[f]
            ST6={11:(7,),10:(2,4,6),9:(5,7),8:(1,4,6),7:(3,6),6:(6,),5:(1,3,6),4:(6,),3:(1,4,6),2:(2,4,6)}[f]; kw=dict(yg=-.02,vcap=None,hcap=(.05,.055,'kb_cap'),butt=True,opens=.05,top=4. if f==11 else None,base=.06 if f==2 else None,glass='k_glassd')
            run(E5,f,19.08,L5,1.218,'flush',S5,c5,n=17,strips=STR,**kw)
            S6=R(E6,0,10.2); c6=lambda c:o
            if o:                                                     # 열린 층: 흰 패널 벽 자리까지 맑은 유리
                q={**kw,'opens':0,'blinds':0}; run(E6,f,0,10.2,1.275,'flush',S6,c6,n=8,strips=ST6,**q); run(E6,f,10.2,L6,1.156,'flush',S6,c6,n=7,**{**q,'top':3.98,'base':.04}); flat(E6,z+3.96,f,10.2,L6,.42,W,.03); [cpost(E,f,e,.04,3.98) for E,e in((E6,1),(E7,0),(E10,0),(E10,1))]
            else:
                run(E6,f,0,10.2,1.275,'flush',S6,no,n=8,strips=ST6,**kw); pwall6(E6,f)
        else: pwall6(E6,f)
        if f>1: [cpost(E,f,q,.06 if f==2 else .38,4. if f==11 else 4.38) for E,q in((E5,1),(E6,0))]
        if f: [cpost(E,f,q,-.9 if f==1 else .38,3.98) for E,q in((E3,1),(E4,0))]
        # ---- 광장 끝의 패인 모서리(E7~E10)
        if o: run(E7,f,0,E7.L,1.085,'cw',[],lambda c:True,**OP); flat(E7,z-.02,f,0,E7.L,.40)
        else:
            sw=R(E7,.3,3.5,depth=3.4,kinds=('corr',),col=False); a,b=1.28,2.46; bay(E7,f,(a+b)/2,b-a,2,'win',sw,no,yg=-.16,vcap=(.045,-.05,'kb_cap'),hcap=(.045,-.06,'kb_cap'),opens=.12)
            put(lining(1.18,.40,3.98,.17),E7.mx(1.87,z),f,'panel',E7.u(1.87)); grid(E7,f,0,a,1.28,[0,1.33,2.67,4.]); grid(E7,f,b,E7.L,1.35,[0,1.33,2.67,4.]); pan(E7,f,a,b,1,[0,.40])
        S8=R(E8,0,E8.L,kinds=('corr',),col=False,depth=3.4); run(E8,f,0,E8.L,1.1,[(0,.86,'s'),(.86,1.36,'o'),(1.36,2.98,'v'),(2.98,4.,'s')],S8,lambda c:o,yg=-.05,vcap=(.05,.02,'kb_cap'),hcap=(.045,.015,'kb_cap'),opens=0); K.edge_run(E9,f,'panel',bandon=False,mat=W,zs=[0,1.33,2.67,4.])
        if o: run(E10,f,.0,E10.L,1.205,'cw',[],lambda c:True,**OP); K.ledge(E10,f)
        elif f==0: K.edge_run(E10,f,'panel',bandon=False,mat=W,zs=[0,1.33,2.67,4.])
        else: K.edge_run(E10,f,'panel',mat=W,period=1.03)
        # ---- 강 쪽 끝: 패널 벽(E12), 옆면(E0), 움푹한 세로 유리띠(E1)
        if f>=2: K.edge_run(E12,f,'panel',mat=W,period=1.07); K.edge_run(E0,f,'panel',mat=W,period=1.0); (pan(E2,f,0,E2.L,1) if f>1 else None)
        elif f==1:
            S=R(E12,.3,7.4,depth=5.); run(E12,1,0,7.4,1.057,'cw',S,no,vcap=(.055,.10,'kb_fin'),base=-.9,opens=.03,blinds=.3); pan(E12,1,7.4,E12.L,1,[-.9,.8,2.4,4.]); K.ledge(E12,2); grid(E0,1,0,E0.L,1.,[-.9,.8,2.4,4.]); pan(E2,1,0,E2.L,1,[-.9,.8,2.4,4.])
        if f: S=R(E1,.1,E1.L-.1,kinds=('corr','lounge'),col=False,depth=3.4,prob=.7); run(E1,f,0,E1.L,.9725,[(-.9 if f==1 else 0,.86,'s'),(.86,1.36,'o'),(1.36,2.98,'v'),(2.98,4.,'s')],S,no,yg=-.05,vcap=(.05,.03,'kb_cap'),hcap=(.045,.02,'kb_cap'),opens=.02,blinds=0)
        back(E11,f,o,R)
    ground(P,EE); terrace(E4,E5); boxes(E5,E6)
    # 7층 왼쪽의 한 층짜리 틀: 안쪽 유리는 깊이 들어가 있다
    q=[K._lit1(*K.lights(B,7,f'fr{i}',.75)) for i in range(3)]; S=[(5+5*i,10+5*i,q[i]) for i in range(3)]; frame(E4,5.12,19.72,27.75,32.25,7,.48,1.0,T); run(E4,7,5.60,19.24,1.05,'cw',S,no,y=.16,vcap=(.055,.34,'kb_fin'),opens=.05,base=.24,top=3.78)
    strip=jamb(3.98,.55,.24,T,[1.36,1.62,1.0])                        # 창 면과 유리면 사이의 세로 테
    for f in range(NF): put(strip,E5.mx(18.80,f*FH+.01),f,'panel',E5.u(18.8))
    roof(P,EE)
def pwall6(E,f):
    """광장 끝의 흰 패널 벽: 넓은 판에 작은 창 몇 개"""
    a,b=10.2,E.L; n=7; w=(b-a)/n; wi={8:(1,3,5),3:(1,3)}.get(f,())
    for i in range(n):
        s=a+w*(i+.5)
        if i in wi:
            pan(E,f,s-w/2,s+w/2,1,[0,.95]); pan(E,f,s-w/2,s+w/2,1,[3.05,4.]); q=.96; e=(w-q)/2; [pan(E,f,x-e/2,x+e/2,1,[.95,3.05]) for x in(s-w/2+e/2,s+w/2-e/2)]
            bay(E,f,s,q,1,[(.95,1.48,'o'),(1.48,3.05,'v')],[],lambda c:False,yg=-.14,vcap=None,opens=.6); put(lining(q,.95,3.05,.15),E.mx(s,f*FH),f,'panel',E.u(s)); put(K.room('store',3.2,i%3,3.),E.mx(s,f*FH,0,.5),f,'room',E.u(s),lit=(.02,.5))
        else: put(K.panels(round(w,2),1,[0,1.33,2.67,4.],W),E.mx(s,f*FH,0,w/round(w,2)),f,'panel',E.u(s))
def wall1(E,f,a,b,C,S,cl):
    """1층 흰 패널 벽에 깊이 들어간 창. 아래에 가는 띠와 0층 위 흰 판"""
    X_=[a]
    for c,w in C: X_+=[c-w/2,c+w/2]; bay(E,f,c,w,2,SW,S,cl,yg=-.30,vcap=(.05,-.02,'kb_fin'),hcap=(.045,-.24,'kb_cap'),opens=.12); put(lining(round(w,2),.32,2.98,.31),E.mx(c,f*FH),f,'panel',E.u(c))
    X_.append(b)
    for p,q in zip(X_[::2],X_[1::2]):
        if q-p>.06: pan(E,f,p,q,2 if q-p>1.2 else 1,[.10,1.65,2.98])
    grid(E,f,a,b,1.52,[2.98,3.98]); grid(E,f,a,b,1.52,[-.92,.0]); band(E,f*FH-.02,f,a,b,.16,.14); 
    for i in range(len(C)): c,w=C[i]; pan(E,f,c-w/2,c+w/2,1,[.10,.29])
def back(E,f,o,R):
    """뒷면(E11)"""
    z=f*FH; L=E.L; cl=lambda c:o and c<18.; S=(R(E,.2,L) if f>1 else R(E,.2,24.) if f==1 else []); A,Bz=5.72,35.95; LF=24.55; w=W11
    def seg(i,y): put(K.cached(('kb_dash',),lambda k:k.ext([(-.02,0),(.155,0),(.16,.005),(.16,.185),(.15,.19),(-.02,.19)],-.52,.52,'k_band')),E.mx(C11(i)+P11/2,z+.04,y),f,'fin',E.u(C11(i)))
    def wins(i0,i1,y,base=None,slots=False,edge=(True,True)):
        """창 i0..i1-1 과 그 사이 흰 패널 한 장, 판 위의 짧은 짙은 띠"""
        for i in range(i0,i1):
            c=C11(i)
            if slots:
                for e in(-1,1): bay(E,f,c+e*.60,.65,1,'win',S,cl,y,vcap=(.04,.03,'kb_cap'),hcap=(.045,.025,'kb_cap'),opens=.10)
                pan(E,f,c-.275,c+.275,1,y=y)
            else: bay(E,f,c,w,2,'win',S,cl,y,vcap=(.05,.03,'kb_cap'),hcap=(.045,.025,'kb_cap'),opens=.16,base=base)
            if i<i1-1: pan(E,f,c+w/2,c+P11-w/2,1,y=y,zs=[-.35,1.36,2.98,3.98] if base else K.ZP); seg(i,y)
    flat(E,z-.02,f,0,L,.44,W,.02) if f in(9,10,11) else None
    if f>=8:
        fl=f==11; e=(P11-w)/2
        pan(E,f,0,C11(0)-w/2,1); wins(0,2,0,slots=fl); pan(E,f,C11(1)+w/2,A+.05,1) if A-C11(1)-w/2>.03 else None
        wins(12,30,0,slots=fl); pan(E,f,C11(29)+w/2,L,1); seg(0,0)
        # 앞으로 나온 틀 안의 열 칸
        wins(2,12,.72,base=-.36 if f==8 else None); [pan(E,f,a,b,1,y=.72,zs=[-.36,1.36,2.98,3.98] if f==8 else K.ZP) for a,b in((A+.5-.02,C11(2)-w/2),(C11(11)+w/2,Bz-.48))]
        if f>8: flat(E,z-.02,f,A+.5,Bz-.5,.44,W,.74)
        else: flat(E,z-.02,f,0,A,.44,W,.02); flat(E,z-.02,f,Bz,L,.44,W,.02)
        if f==8: frame(E,A,Bz,31.3,48.3,8,.5,.92,T,0.,.32)
    elif f>=5 or f in(3,4):
        b=L-1.2 if f>=5 else LF; n=round((b-1.)/.98)
        run(E,f,1.,b,.98,'cw',S,cl,n=n,yg=-.06,vcap=(.07,.05,'kb_cap'),hcap=(.05,.035,'kb_cap'),opens=.05); pan(E,f,0,1.,1,[.17,1.36,2.68,4.]); K.ledge(E,f,s0=0.,s1=1.); flat(E,z-.02,f,1.,b,.38,'kb_cap',.04)
        if f>=5: pan(E,f,b,L,1,[.17,1.36,2.68,4.]); K.ledge(E,f,s0=b,s1=L)
    if f in(1,2):
        wins(0,8,0); pan(E,f,0,C11(0)-w/2,1); pan(E,f,C11(7)+w/2,LF+.02,1); flat(E,z-.02,f,0,LF,.44,W,.02)
    if 1<=f<=4:                                                       # 아래쪽 앞으로 나온 틀
        q=L-.45; wins(9,30,.72); pan(E,f,LF+.55,C11(9)-w/2,1,y=.72); pan(E,f,C11(29)+w/2,q-.5,1,y=.72) if q-.5-C11(29)-w/2>.05 else None; flat(E,z-.02,f,LF+.55,q-.5,.44,W,.74)
        if f==1: frame(E,LF,q,3.55,20.75,1,.55,.92,T,0.,.45); pan(E,1,q,L,1,[.17,1.36,2.68,4.]); 
        else: pan(E,f,q,L,1,[.17,1.36,2.68,4.])
        K.ledge(E,f,s0=q,s1=L)
def slabs(P,EE,op):
    E4,E5,E6=EE[4],EE[5],EE[6]; d=-3.75; F=(E4.p(E4.L,d)+E5.p(0,d))/2; n4=list(map(tuple,(E4.p(52.9),E4.p(52.9,d),F,E5.p(4.,d),E5.p(4.)))); i=4; PT=[tuple(p) for p in P]; j=PT.index(min(PT,key=lambda p:np.hypot(*(np.array(p)-E4.p(E4.L))))); PN=PT[:j]+n4+PT[j+1:]
    H=[tuple(p) for p in(EE[12].p(0),EE[3].p(0),E4.p0,E5.p0,E6.p0,E6.p1,EE[11].p0)]; H0=[tuple(p) for p in(EE[12].p(0),EE[3].p(0),E4.p0,E5.p0,E5.p(22.),EE[11].p(14.))]
    for f in range(NF):
        o=f in op; s=K.slab(PN if f in(6,7) else P,f*FH,B,f,.24,.33 if o else .35)
        if not o: K.core(H0 if f<2 else H,B,f,7.6)
def boxes(E5,E6,d5=.85,d6=.6,bk=-.25,m='kb_blue'):
    """모서리를 감싸는 하늘색 상자 네 개. 판 하나가 물체 하나"""
    L=E5.L; g=.007; RX=Matrix.Rotation(-math.pi/2,4,'X'); H=[1.24,1.22,1.63,.93]; pn=lambda a,c:K.cached(('kb_bx',round(a,2),round(c,2)),lambda k:k.cas(-a/2,a/2,-c/2,c/2,0,m,.03,.005))
    for f,s5,s6,z0,hh in((11,24.55,9.4,42.95,H[:3]+[.73]),(9,30.6,4.4,34.98,H),(6,26.35,7.,23.05,H),(4,38.1,7.05,15.1,H)):
        h=sum(hh); n5=max(1,round((L+d6-s5)/1.22)); n6=max(1,round((s6+d5)/1.2)); a5,a6=(L+d6-s5)/n5,(s6+d5)/n6; q=lambda me,mx,u:put(me,mx,f,'box',u); u5,u6=E5.u,E6.u
        q(K.cached(('kb_bc',f),lambda k:k.b(-(L-s5+.3)/2+.05,(L-s5+.3)/2-.05,bk,d5-.05,.05,h-.05,'k_seal'),origin=''),E5.mx((s5+L+.3)/2,z0),u5(s5)); q(K.cached(('kb_bd',f),lambda k:k.b(-(s6+d5-.06)/2+.05,(s6+d5-.06)/2-.05,bk,d6-.05,.05,h-.05,'k_seal'),origin=''),E6.mx((s6-d5+.06)/2,z0),u6(s6))
        z=z0
        for t in hh:
            for i in range(n5): s=s5+a5*(i+.5); q(pn(a5-2*g,t-2*g),E5.mx(s,z+t/2,d5),u5(s))
            for i in range(n6): s=-d5+a6*(i+.5); q(pn(a6-2*g,t-2*g),E6.mx(s,z+t/2,d6),u6(max(s,0)))
            e=K._side(E5,s5,bk,d5-.036,True); q(pn(e.L-2*g,t-2*g),e.mx(e.L/2,z+t/2),u5(s5)); e=K._side(E6,s6,bk,d6-.036,False); q(pn(e.L-2*g,t-2*g),e.mx(e.L/2,z+t/2),u6(s6)); z+=t
        for zz,R in((z0,RX),(z0+h,RX.inverted())):
            for i in range(n5): s=s5+a5*(i+.5); q(pn(a5-2*g,d5-.036-bk-2*g),E5.mx(s,zz,bk+(d5-.036-bk)/2)@R,u5(s))
            m6=max(1,round((s6+bk)/1.2)); w6=(s6+bk)/m6                  # 모서리 칸은 앞면 쪽 판이 덮는다
            for i in range(m6): s=-bk+w6*(i+.5); q(pn(w6-2*g,d6-.036-bk-2*g),E6.mx(s,zz,bk+(d6-.036-bk)/2)@R,u6(s))
    put(SG.letter('B'),E5.mx(L+d6-2.,44.32,d5),11,'box',E5.u(L-1.4))                 # 맨 위 상자 광장 쪽 면 오른쪽 끝의 붉은 B
def terrace(E4,E5,a=52.45,b=4.45,z0=19.95,z1=32.45,D=3.7,t=.5):
    """꺾이는 자리에 세 층을 파낸 테라스: 테두리, 기둥 하나, 층마다 보, 맨 아래만 난간, 뒤는 유리벽"""
    L=E4.L; d=.17; m=T; k5=E5.u(2.); hz=lambda z,h,y1,y0,A,C,f,k='panel':(K.put_run(E4,f,z,A,L,lambda q,t0,t1:mbar(h,y1,y0,m,q,t0,t1),k,1.27),K.put_run(E5,f,z,0,C,lambda q,t0,t1:mbar(h,y1,y0,m,q,t0,t1),k,1.27))
    hz(z0,t,d,-.6,a,b,5); hz(z1-t,t,d,-.6,a,b,7)
    for z,f in((23.3,6),(27.3,7)): hz(z,.78,-.03,-.62,a+t,b-t-.1,f,'slab')
    h=z1-z0-2*t
    for E,s in((E4,a+t/2),(E5,b-t/2)):
        for i in range(3): put(jamb(round(h/3,3),t,d,m,[1.3],-.6),E.mx(s,z0+t+h/3*i),5+i,'panel',E.u(s))
    zf=z0+t; zc=z1-t; put(K.column(.96,h,base=0,mat=m,row=1.35),E5.mx(1.32,zf,-.33-.12),5,'col',k5)
    # 옆벽, 바닥, 천장
    for e in(K._side(E4,a+t,-D,-.6,False),K._side(E5,b-t,-D,-.6,True)):
        for i in range(3): put(K.panels(round(e.L,2),2,[0,1.35,2.7,round(h/3,3)],m),e.mx(e.L/2,zf+h/3*i),5+i,'panel',k5)
    for E,p,q,dz in((E4,a+t,L+.35,0),(E5,-.35,b-t,.004)): w=q-p; put(K.floor_tiles(round(w,2),D),E.mx((p+q)/2,zf-dz,-D/2-.1),5,'slab',k5); put(K.soffit(round(w,2),D,'k_sof',lamps=2),E.mx((p+q)/2,zc-.02+dz,-D/2-.1),7,'soffit',k5,lg='city')
    # 뒤 유리벽과 방
    Sb=[K._lit1(*K.lights(B,5+i,'terB',.95)) for i in range(3)]; rs=[(.04,.86,'f'),(.86,2.55,'v'),(2.55,3.2,'f'),(3.2,3.98,'s')]
    for i in range(3):
        f=5+i; l=(max(Sb[i][0],.6),.35)
        for E,p,q in((E4,a+t,L-.45),(E5,.45,b-t)):
            e=E.sub(p,q,-D); e.c0=e.c1=False; w=e.L; put(K.glazing(round(w,2),max(2,round(w/1.15)),rs,i,vcap=(.05,.05,'kb_cap'),blinds=0,opens=0,base=.04),e.mx(w/2,f*FH+(.35 if i==0 else 0)),f,'bay',k5,lit=l); put(K.room('lounge' if i!=1 else 'corr',3.2,i,3.4),e.mx(w/2,f*FH,0,w/3.2),f,'room',k5,lit=l)
        put(jamb(3.98,1.1,.1,m,[1.3],-.3),E5.mx(0,f*FH+.01,-D-.05),f,'panel',k5)
    for E,p,q in((E4,a+t,L-.05),(E5,.05,.82),(E5,1.82,b-t)): put(K.railing(round(q-p,2),1.1,6),E.mx((p+q)/2,zf,-.22),5,'rail',k5)
    F=K.furniture(); [put(F[j],E5.mx(s,zf,y),5,'rail',k5) for j,s,y in((2,2.8,-2.4),(0,-1.,-2.9))]
def ground(P,EE):
    """0층과 광장 쪽 필로티"""
    E0,E1,E2,E3,E4,E5,E6,E7,E8,E9,E10,E11,E12=EE; no=lambda c:False; L5,L6=E5.L,E6.L; kw=dict(yg=-.02,vcap=(.06,.05,'kb_cap'),hcap=(.05,.045,'kb_cap'),blinds=0,opens=0); H=3.04
    lob=lambda E,a,b,y,S,**q:run(E,0,a,b,1.82,LB,S,no,y,**kw,**q); rm=lambda E,a,b,y,**q:K.rooms(E,0,a,b,y,kinds=('lounge','corr','open','lib','pantry'),prob=.85,**q)
    # 앞면: 유리는 흰 벽보다 .25 들어간다
    S=rm(E4,3.5,E4.L-.6,-.25); lob(E4,3.5,E4.L-.02,-.25,S); S=rm(E5,.6,18.5,-.25); lob(E5,.02,18.52,-.25,S)
    [grid(E4,0,a,b,1.52,[0,1.3,2.6,H],z=0.) for a,b in((1.2,3.5),)]; K.put_run(E4,0,H,3.5,E4.L,lambda q,a,b:K.soffit(q,.36,W,lamps=0),'soffit',6.4,-.17); K.put_run(E5,0,H,0,18.5,lambda q,a,b:K.soffit(q,.36,W,lamps=0),'soffit',6.4,-.17)
    # 강 쪽 끝: 유리를 1.6 m 물리고 모서리에 네모 기둥
    for E,a,b in((E12,0,E12.L-1.6),(E3,1.6,E3.L-1.6)): S=rm(E,a+.3,b-.3,-1.6,depth=4.); lob(E,a,b,-1.6,S); K.put_soffit(E,0,E.L,-1.6,0,3.09,0,W,1)
    K.put_soffit(E4,1.6,3.5,-1.6,0,3.092,0,W,1); K.put_soffit(E1,-1.6,E1.L+1.6,-1.6,0,3.086,0,W,1); e=K._side(E4,3.5,-1.6,0,True); grid(e,0,0,e.L,1.6,[0,1.3,2.6,H],z=0.)
    lob(E1,-1.6,E1.L+1.6,-1.6,[(-9,9,(1.1,.4))]); put(K.room('lounge',6.4,1,3.4),E1.mx(E1.L/2,0,-1.6),0,'room',E1.u(1.),lit=(1.1,.4)); [grid(E,0,a,b,1.,[0,1.3,2.6,H],W,-1.6,0.) for E,a,b in((E0,1.6,3.61),(E2,-1.6,-.81))]
    for E,s in((E12,.45),(E12,E12.L-.45),(E3,.45),(E3,E3.L-.45)): put(K.column(.86,3.1,base=.42,mat=W),E.mx(s,0,-.45),0,'col',E.u(s))
    # 광장 끝 모서리: 유리 상자를 받치는 기둥과 물러난 로비(1층 높이가 데크와 만난다)
    y5,y6=-4.2,-7.6; zt=7.32
    for E,a,b in((E5,19.08,L5),(E6,0,10.2)): K.put_run(E,1,zt,a,b,lambda q,t0,t1:mbar(.72,.12,-.4,W,q,t0,t1),'panel',1.52)
    K.put_soffit(E5,19.08,L5,y5,-.3,zt,1,'k_sof',2); K.put_soffit(E6,-y5,10.2,y6,-.3,zt+.004,1,'k_sof',2)
    f1=[(4.04+a,4.04+b,t) for a,b,t in((0,.5,'f'),(.5,2.4,'v'),(2.4,3.3,'f'))]; A=E5.sub(19.08,L5+y6,y5); C=E6.sub(-y5,10.2,y6)
    for e,n in((A,'a'),(C,'c')):
        e.c0=e.c1=False; e.t0=e.t1=0; ds=[] if n=='a' else [3.]; x=0
        S=K.rooms(e,1,.1,e.L-.1,kinds=('lounge','lib','corr'),lit=(1.15,.45),col=False)
        cut=[(0,ds[0]-1.8),(ds[0]+1.8,e.L)] if ds else [(0,e.L)]
        for p,q in cut: run(e,1,p,q,1.5,[(.04,.5,'f'),(.5,2.4,'v'),(2.4,3.3,'f')],S,no,glass='k_clear',**kw)
        for d in ds: put(K.door(3.6,2.4,H=3.3),e.mx(d,4.),1,'bay',e.u(d))
    for e in(K._side(E5,19.08,y5,-.05,False),K._side(E6,10.2,y6,-.05,True)): grid(e,1,0,e.L,1.4,[0,1.1,2.2,3.3],z=4.)
    for E,s in((E5,20.2),(E5,29.6),(E5,L5-.75),(E6,9.4)): put(K.column(.95,3.28,base=.3,mat=W,row=1.5),E.mx(s,4.04,-.75),1,'col',E.u(s))
    put(K.floor_tiles(20.6,4.2,t=.9),E5.mx(29.4,4.02,-2.1),1,'slab',.5); put(K.floor_tiles(5.9,7.5,t=.9),E6.mx(7.2,4.021,-3.8),1,'slab',.5)
    for i in range(4): put(K.cached(('kb_link',),lambda k:(k.cb(-2.48,2.48,0,.96,-.16,0,'k_flash',.006),[k.cb(-2.48+.62*j+.004,-2.48+.62*(j+1)-.004,.004,.95,-.05,.002,'k_pave',.003) for j in range(8)])),E5.mx(22.3+4.96*i,4.02),1,'slab',.5)       # 데크와 잇는 바닥판
    for a,b in((.35,8.85),): rail(E6,a,b,-.16,4.02,1,1.1,5,True,2.84)
    grid(E5,0,19.08,L5,1.52,[0,1.3,2.6,3.92]); grid(E6,0,0,10.2,1.4571,[H,3.92]); S=rm(E6,.8,10.,-.1,depth=4.); [grid(E6,0,a,b,1.,[0,1.3,2.6,H]) for a,b in((0,1.0),(9.2,10.2))]; [lob(E6,a,b,-.1,S) for a,b in((1.,3.3),(6.9,9.2))]; put(K.door(3.6,2.4,H=3.0),E6.mx(5.1,0,-.05),0,'bay',.5); K.canopy(E6,5.1,6.4,2.6,3.1,0,W,2,.36)
    put(K.room('corr',3.2,1,3.4),E6.mx(5.1,0,-.05,3.6/3.2),0,'room',.5,lit=(1.1,.45)); band(E5,3.90,0,19.08,L5,.17,.08,W); band(E6,3.90,0,0,10.2,.17,.08,W)
    # 뒷면 0층: 왼쪽은 유리와 흰 기둥, 출입구. 오른쪽은 틀 아래로 물러난 유리와 기둥
    S=rm(E11,.3,24.4,-.1)
    for i in range(8): c=C11(i); (lob(E11,c-W11/2,c+W11/2,-.1,S) if i!=4 else None); pan(E11,0,c+W11/2,c+P11-W11/2 if i<7 else 24.6,1,[0,1.3,2.6,H])
    pan(E11,0,0,C11(0)-W11/2,1,[0,1.3,2.6,H]); grid(E11,0,0,24.55,1.4667,[H,3.98]); c=C11(4); put(K.door(1.85,2.4,H=3.0),E11.mx(c,0,-.05),0,'bay',E11.u(c)); K.canopy(E11,c,4.4,2.2,3.06,0,W,0,.34)
    S=rm(E11,24.8,E11.L-8.4,-1.7); lob(E11,24.55,E11.L-1.62,-1.7,S); K.put_soffit(E11,24.55,E11.L,-1.7,.0,3.56,0,'k_sof',1); K.put_run(E11,0,H,24.55,E11.L-1.62,lambda q,a,b:K.panels(round(q,3),2,[0,.5],W),'panel',3.05,-1.7); e=K._side(E11,24.55,-1.7,0,False); grid(e,0,0,e.L,1.7,[0,1.3,2.6,3.55],z=0.)
    for i in range(9,31,3): s=min(C11(i)+P11/2,E11.L-.5); put(K.column(.8,3.55,base=.42,mat=W),E11.mx(s,0,-.42),0,'col',E11.u(s))
# ---------------------------------------------------------------- 옥상
def parapet(E,z,h0,h1,m=W,seg=3.05,s0=0.,s1=None):
    """높이가 h0 에서 h1 로 변하는 난간벽: 판 두 단, 위 덮개, 안쪽 면"""
    s1=E.L if s1 is None else s1; n=max(1,round((s1-s0)/seg)); w=(s1-s0)/n
    for i in range(n):
        a,b=[h0+(h1-h0)*(i+j)/n for j in(0,1)]; t1=E.t0 if i==0 and s0<.01 else 0; t0=E.t1 if i==n-1 and s1>E.L-.01 else 0; c=s0+w*(i+.5)
        def fn(k):
            g=.009; N=max(1,round(w/1.05)); rows=[0,.5,1.] if max(a,b)>1.4 else [0,1.]
            k.pane(-w/2,w/2,.02,.98,-.018,'k_seal')
            for q in range(N):
                for y0,y1 in zip(rows,rows[1:]): k.cas(-w/2+w*q/N+g,-w/2+w*(q+1)/N-g,y0+.006,y1-.006,0,m,.035)
            k.ext([(-.34,0),(-.16,0),(-.16,.99),(-.34,.99)],-w/2,w/2,'k_conc',t0,t1); n0=len(k.v)
            f=lambda x:b+(a-b)*(x+w/2)/w                              # 로컬 +x 가 변의 시작 쪽
            k.v=[(x,y,z_*f(x)) for x,y,z_ in k.v]
            k.ext([(-.36,-.08),(-.35,-.08),(-.35,-.004),(.012,-.004),(.012,-.09),(.022,-.09),(.026,-.086),(.026,.03),(.02,.036),(-.352,.014),(-.36,.006)],-w/2+.004*(not t0),w/2-.004*(not t1),'kb_cap',t0,t1); k.v=k.v[:n0]+[(x,y,z_+f(x)) for x,y,z_ in k.v[n0:]]
        put(K.cached(('kb_par',round(w,3),round(a,3),round(b,3),round(t0,3),round(t1,3)),fn),E.mx(c,z),12,'roof',E.u(c))
def wedge(E,s0,s1,z,ha,hb,f=12,y=-.6,p=.16,m='k_steel'):
    """태양광 차양 밑의 가로 루버: 위가 지붕 기울기를 따라 잘린다. ha,hb 는 양끝 높이"""
    n=max(1,round((s1-s0)/2.1)); w=(s1-s0)/n
    for i in range(n):
        a,b=ha+(hb-ha)*i/n,ha+(hb-ha)*(i+1)/n
        def fn(k):
            for j in range(int(max(a,b)/p)):
                zz=.1+j*p; x0,x1=-w/2,w/2                             # +x 가 시작 쪽(높이 a)
                if zz>min(a,b)-.05:
                    if zz>max(a,b)-.08: break
                    q=(zz-b)/(a-b)*w-w/2
                    if a>b: x0=q
                    else: x1=q
                k.add([(x0,-.02,zz+.07),(x1,-.02,zz+.07),(x1,.05,zz),(x0,.05,zz),(x0,-.026,zz+.055),(x1,-.026,zz+.055),(x1,.044,zz-.012),(x0,.044,zz-.012)],[(0,3,2,1),(4,5,6,7),(3,7,6,2)],m)
            k.b(-.04,.04,-.13,-.03,0,(a+b)/2-.05,m)
        c=s0+w*(i+.5); put(K.cached(('kb_wd',round(w,2),round(a,2),round(b,2)),fn),E.mx(c,z,y),f,'roof',E.u(c))
def darkpv():
    """이 동의 태양광 모듈만 하늘이 덜 비치는 짙은 남색으로 바꾼다(항공사진 색)"""
    m=mat('kb_pv','#0b0f1a',.34,.0,spec=.12); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); ln=lambda a,k,w:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('MULTIPLY',a,k)),.5)),.5-w)
    g=N.math('MAXIMUM',ln(q.outputs[0],1.,.012),ln(q.outputs[1],1.,.012)); N.t.links.new(N.mix(g,N.mix(K._hash(N)[0],hexc('#0a0e19'),hexc('#121726')),hexc('#2c3340')),p.inputs['Base Color'])
    for k,me in K.CA.items():
        if k[0]=='pvt' and k[1:] in{(4.2,3.5,8.8),(4.2,4.6,8.8),(5.,3.3,5.),(4.2,3.3,5.),(4.,3.3,5.)}:
            for i,q in enumerate(me.materials):
                if q and q.name=='k_pv': me.materials[i]=m
def roof(P,EE):
    E0,E1,E2,E3,E4,E5,E6,E7,E8,E9,E10,E11,E12=EE; z=48.; zr=48.14; t9=math.tan(math.radians(8.8)); L4,L11=E4.L,E11.L
    for E,a,b in((E2,0,E2.L),(E3,0,E3.L),(E4,0,L4),(E5,0,18.55)): band(E,z-.02,12,a,b)
    for E,a,b in((E2,1.25,1.25),(E3,1.25,1.25),(E4,1.25,2.3),(E5,2.3,2.3),(E6,2.3,2.3),(E7,2.3,2.3),(E12,1.25,1.25),(E0,.7,.7),(E1,.7,.7),(E8,.7,.7),(E9,.7,.7),(E10,.7,.7)): parapet(E,z,a,b)
    parapet(E11,z,2.2,2.2,s1=44.); parapet(E11,z,2.2,1.25,s0=44.); [K.ledge(E,12) for E in(E12,E0,E10)]; flat(E11,z-.03,12,0,L11,.10,'k_band',.02)
    for E,a,b,h in((E3,.3,E3.L-.3,1.25),(E4,.4,26.,1.3),(E12,.3,E12.L-.3,1.25),(E11,66.,L11-.4,1.3),(E10,.3,E10.L-.3,.7),(E1,0,E1.L,.7)): rail(E,a,b,-.24,z+h,12,.75,2,seg=4.)
    K.slab(P,z-.21,B,12,.3,.35,'k_roof'); r=random.Random(5)
    # 앞쪽 초화 화단과 데크길
    for E,s0,s1 in((E4,3.,L4-1.2),(E5,1.2,24.)):
        n=round((s1-s0)/6); w=(s1-s0)/n
        for i in range(n): put(K.cached(('kb_sed',round(w,2)),lambda k:(k.cb(-w/2+.01,w/2-.01,-4.6,-1.,0,.14,'k_galv',.006),k.b(-w/2+.04,w/2-.04,-4.57,-1.03,.1,.19,'k_sedum')),origin=''),E.mx(s0+w*(i+.5),zr),12,'roof',E.u(s0+w*(i+.5)))
        for q in range(4): K.put(K.furniture()[1 if q%2 else 0],E.mx(s0+4+q*(s1-s0-8)/3,zr+.08,-5.6),B,12,'rail',E.u(s0))
        [put(K.cached(('kb_dk',round(w,2)),lambda k:[k.cb(-w/2+.004,w/2-.004,-1.3+j*.145,-1.3+j*.145+.138,.03,.07,'k_deck',.004) for j in range(18)]+[k.b(-w/2,w/2,-1.28,1.3,0,.03,'k_dark')],origin=''),E.mx(s0+w*(i+.5),zr,-6.3),12,'roof',E.u(s0)) for i in range(n)]
        for i in range(int((s1-s0)//10)): put(K.mast(3.),E.mx(s0+6+i*14,z+2.1,-.25),12,'roof',E.u(s0)) if s0+6+i*14<s1 else None
    [put(K.mast(3.),E.mx(s,z+2.1,-.25),12,'roof',E.u(s)) for E,s in((E5,28.),(E11,2.),(E11,48.),(E11,86.))]
    # 광장 끝 차양: 앞면 쪽이 낮고 뒷면 쪽으로 오르는 한 판의 태양광, 밑은 가로 루버
    yd=E6.d; F=lambda s,y,zz:Matrix.Translation((*E6.p(s,y),zz))@Matrix(((E6.n[0],yd[0],0,0),(E6.n[1],yd[1],0,0),(0,0,1,0),(0,0,0,1)))
    K.pv(F(.7,-9.2,zr),2,5,B,12,8.8,2.35,(4.2,3.5),.5); K.pv(F(.7+17.3,-13.8,zr),2,2,B,12,8.8,2.35+17.3*t9,(4.2,4.6),.5)
    hs=lambda s:2.35+(s-.7)*t9-.2-.05
    wedge(E6,2.2,17.6,zr,hs(2.2),hs(17.6),y=-.75); wedge(E7,.7,E7.L-.5,zr,hs(17.7),hs(17.7),y=-.75); wedge(E10,.3,E10.L-.5,zr,hs(20.6),hs(26.9),y=-.75); wedge(E11,.8,8.6,zr,hs(26.9),hs(26.9),y=-.75)
    # 기계실과 그 위 차양 (E11 방향 축)
    q=lambda s,d:tuple(E11.p(s,-d))
    for s0,s1,h in((21.,31.,3.9),(39.,64.,4.4)):
        Q=[q(s0,9.4),q(s1,9.4),q(s1,18.6),q(s0,18.6)]; ee=K.edges(Q,B)
        for e in ee:
            e.u0=e.u1=.5; k=round(e.L/1.2); grid(e,12,0,e.L,1.2,[0,1.45,2.9,h],W,0.,zr); K.put_run(e,12,zr+h,0,e.L,lambda l,a,b:K.flatband(l,.14,'kb_cap',a,b),'roof',4.8,.02)
        K.slab(Q,zr+h-.05,B,12,.05,.12,'k_roof'); e=max(ee,key=lambda e:-e.n@E11.n)
        for s in(e.L*.3,e.L*.72): put(vent_g(),e.mx(s,zr+1.2,.0),12,'roof',.5)
        dn=min(ee,key=lambda e:-e.n@E11.n); put(vent_g(),dn.mx(dn.L*.4,zr+1.4,0),12,'roof',.5)
    # 긴 태양광: 뒤쪽이 높다. 로컬 +y=뒤쪽(E11 바깥)
    V=lambda s,d,zz:Matrix.Translation((*E11.p(s,-d),zz))@Matrix(((-E11.d[0],E11.n[0],0,0),(-E11.d[1],E11.n[1],0,0),(0,0,1,0),(0,0,0,1)))
    K.pv(V(31.2,18.9,zr+3.9),2,3,B,12,5.,1.0,(5.,3.3),.5); K.pv(V(64.4,18.9,zr+4.4),6,3,B,12,5.,.5,(4.2,3.3),.5); K.pv(V(39.2,18.9,zr),2,3,B,12,5.,4.9,(4.,3.3),.5)
    # 뒤쪽 설비: 가림 루버와 냉각탑
    a,b,d0,d1=17.6,50.2,2.6,8.6; Q=[q(a,d0),q(b,d0),q(b,d1),q(a,d1)]
    for e in K.edges(Q,B):
        if e.n@E11.n>.5 or abs(e.n@E11.n)<.5: K.screen(e,zr,4.1,12,3.26,mat='k_steel')
    from ccb.assets import kit_roof as KR
    def gear(name,s,d,/,rot=0,seed=0,**k):
        for p in KR._parts(name,seed,k): put(p.mesh,Matrix.Translation((*E11.p(s,-d),zr))@Matrix.Rotation(math.atan2(E11.d[1],E11.d[0])+rot,4,'Z')@Matrix(p.m.tolist()),12,'roof',E11.u(s))
    for i,s in enumerate((22.5,27.6,34.5,39.6)): gear('cooling_tower',s,5.6,0,i%2,w=4.2,d=4.2,h=3.0,hoops=False)
    for s in(45.,47.6): gear('condenser',s,5.4)
    def pipes(k):
        for j,(y,rr) in enumerate(((0,.13),(.34,.13),(.62,.07))):
            k.rod((-9.5,y,.42),(9.5,y,.42),rr,M['k_galv'],12); [k.b(x-.03,x+.03,y-rr-.05,y+rr+.05,0,.42-rr,'k_steel') for x in np.arange(-9,9.1,2.25)]
        for x in(-7.5,-2.5,4.5,8.): k.rod((x,0,.42),(x,-1.2,.42),.09,M['k_galv'],10); k.rod((x+.5,.34,.42),(x+.5,-1.2,.42),.09,M['k_galv'],10); k.cyl((x,-.6,.42),.03,.3,M['k_steel'],8); k.lathe((x,-.6,.72),[(.10,0),(.115,.012),(.10,.024),(.085,.012),(.10,0)],M['k_steel'],16)
    put(K.cached(('kb_pipe',),pipes,True,''),E11.mx(31.,zr,-8.75),12,'roof',E11.u(31.))
    for s,d in((56.,5.),(61.,5.),(69.,8.),(74.,11.)): gear('rtu',s,d,math.pi/2)
    for s,d in((53.,13.6),(70.,14.),(79.,8.)): put(K.vent(),Matrix.Translation((*E11.p(s,-d),zr))@Matrix.Rotation(math.atan2(E11.d[1],E11.d[0]),4,'Z'),12,'roof',E11.u(s))
    darkpv()
def vent_g():
    """기계실 벽의 환기 그릴"""
    def fn(k): k.ring(-.8,.8,-.02,1.32,.05,-.02,.05,'k_steel'); k.pane(-.76,.76,.02,1.28,.003,'k_dark'); [k.add([(-.75,.0,.1+i*.1),(.75,.0,.1+i*.1),(.75,.045,.05+i*.1),(-.75,.045,.05+i*.1)],[(0,3,2,1),(0,1,2,3)],'k_steel') for i in range(12)]
    return K.cached(('kb_vg',),fn)
