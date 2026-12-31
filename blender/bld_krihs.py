"""국토연구원(KRIHS) 세종청사 외부와 둘레 바깥 공간.  build()   STOP=(카메라, 시선, 렌즈)
===============================================================================
[좌표] 이 파일 안에서는 (u,v,z). u=남서→북동(긴 방향, 0..78.4), v=북서(시청대로)→남동(정문 광장), z=북서쪽 1층 바닥(부지 높이 Z0)에서 잰 높이. W(u,v) 가 월드로 바꾼다
[덩어리] 사진(ref_KRIHS 01~07)과 위성사진을 외곽선에 맞춰 잰 값
  기단 3개 층: 1층 z 0(북서쪽 땅), 2층 z 5.0(남동 광장), 3층 z 9.3(기단 옥상 마당·중정 바닥)
  업무동 두 개(4~7층): 창 바닥 z=ZF+4.1k, 맨 아래 띠 13.5~14.8, 맨 위 띠 30.75~32.35. 북서동 v 9~21(북동쪽 u 55~78 은 4층이 비어 테라스), 남동동 v 36.6~49.6
  북쪽 돌 상자 u 38~73.85, v -7.5~9, z 4.1~15.1   간판 상자 u 59~73.85, v 51.1 까지 앞으로, z 8.7~23.2   남쪽 낮은 돌출부 u 0~23.9, v 49.6~71
  창 한 칸 3.3 m = 돌 기둥벽 1.15 + 창 2.15(좁은 여닫이창 .68 | 세로 날 | 넓은 고정창). 좁은 창은 언제나 남서쪽
[바깥] 땅 높이는 S(u,v)(이 파일의 z). 남동 광장은 5.0 에서 도로 쪽으로 5.2% 오르고, 남서쪽은 잔디 비탈, 북서쪽은 평평한 앞마당과 계단
[다른 부품이 쓸 것] LOT 이 파일의 땅이 덮는 범위(월드 좌표. 배경의 나무·풀·주차장 길은 이 안을 비운다)   cam(u,v,z) 이 파일의 좌표로 준 카메라 자리   KR=sbar,site 처럼 환경변수를 주면 그 부분만 만든다
[줄눈과 색] 흰 판재(kr_white)는 통줄눈 1.1 m, 돌은 반 장 어긋난 1.2 m. 줄눈은 6 mm. 띠(희다) > 기둥벽 > 돌 상자 차례로 어둡다(사진 01·02)
[배경 나무] clear_lot() 이 먼저 놓인 sur_wood 의 나무 가운데 LOT 안에 선 것을 치운다. 그래서 sur_wood 뒤에 build() 를 부른다
[추정으로 만든 것] 북서쪽 계단과 비탈(실제는 길이 거의 평평하게 이어진다. 지형 자료의 높이 차 8 m 를 잇느라 넣었다), 로비 안 배치, 중정 북동쪽, 옥상 설비, 1~3층 옆벽 창의 자리, 화분과 차
==============================================================================="""
from lib import *
import facade as K, land as L, exterior as X, area, os
B='KRIHS'; CACHE='/srv/render/nb_cache/krihs'
_F=next(s for s in area.SITES if s['id']=='KRIHS'); _P=[np.array(p,float) for p in _F['footprint'][0]]
P1=_P[1]; UX=(_P[0]-_P[1])/np.linalg.norm(_P[0]-_P[1]); VX=np.array([UX[1],-UX[0]]); FR=Matrix(((UX[0],-VX[0],0,P1[0]),(UX[1],-VX[1],0,P1[1]),(0,0,1,0),(0,0,0,1)))
Z0=2.32; ZF=14.8; FP=4.1; HW=3.65; ZB=13.5; ZT=30.75; ZR=31.2; ZP=5.; Z3=9.3; YB=.42      # YB 띠의 돌출
fl=lambda k:ZF+FP*k
def W(u,v): p=P1+UX*u+VX*v; return float(p[0]),float(p[1])
def at(u,v,z,rot=0.): return FR@Matrix.Translation((u,-v,z+Z0))@Matrix.Rotation(rot,4,'Z')      # 로컬 +x=u, +y=-v(북서)
def put(me,mx,f=0,k='panel',u=.5,**a): return K.put(me,mx,B,f,k,u,**a)
def eput(me,E,s,z,f,k='panel',y=0.,sx=1.,**a): return K.put(me,E.mx(s,z+Z0,y,sx),B,f,k,E.u(s),**a)
def SE(v,u0,u1): return K.Edge(W(u0,v),W(u1,v),B)          # 남동을 보는 면. s=u-u0
def NW(v,u0,u1): return K.Edge(W(u1,v),W(u0,v),B)          # 북서를 보는 면. s=u1-u
def NE(u,v0,v1): return K.Edge(W(u,v1),W(u,v0),B)          # 북동을 보는 면. s=v1-v
def SW(u,v0,v1): return K.Edge(W(u,v0),W(u,v1),B)          # 남서를 보는 면. s=v-v0
def box(u0,u1,v0,v1): return K.edges([W(u0,v0),W(u0,v1),W(u1,v1),W(u1,v0)],B)      # 네 변: 0 남서, 1 남동, 2 북동, 3 북서
def rect(u0,u1,v0,v1): return [(u0,-v1),(u1,-v1),(u1,-v0),(u0,-v0)]                  # land 함수용 (s,t)
# ---------------------------------------------------------------- 재질
def mats():
    if 'kr_white' in M:
        try: M['kr_white'].name
        except ReferenceError: [M.pop(q) for q in list(M) if q[:3]=='kr_' or q[:2]=='l_']
    K.mats(); L.plantmats(); L.hardmats(); m=K.metal
    m('kr_white','#d4d5d6',.46,.10,jit=.012,tilt=.006,wave=.002,streak=.07,spec=.4); m('kr_fin','#7f868c',.34,.6,jit=.03,streak=.05,tilt=.003); m('kr_dmet','#4a4a4e',.40,.45,jit=.04,tilt=.008,streak=.05); m('kr_sofd','#5b5b5c',.42,.4,jit=.04,tilt=.008,streak=0); m('kr_gmul','#56625e',.36,.5,jit=.03,streak=0)
    mat('kr_seal','#55575a',.8); L.granite('kr_pier','#a5a7a9','#acaeb0',46.,.62,.35,.08,.35); L.granite('kr_dst','#86888a','#909294',40.,.60,.38,.13,.42); L.granite('kr_box','#8c8e91','#96989b',40.,.60,.38,.10,.42); L.granite('kr_lst','#b2b4b5','#bcbebf',46.,.62,.35,.12,.42); L.granite('kr_colc','#b3a996','#beb5a3',22.,.8,.25,.10,.35); L.granite('kr_pen','#9a9b9c','#a4a5a6',42.,.62,.35,.10,.42)
    K.coated('kr_ggl',.15,(.70,.93,.86),(.36,.50,.44)); K.coated('kr_gspan',.15,(.70,.93,.86),None,body=(.014,.030,.026)); L.woodmat('kr_deck','#7a432c','#8c5236',.6,(1.4,26.,26.)); L.woodmat('kr_deckv','#7a432c','#8c5236',.6,(26.,1.4,26.))
    if 'kr_lawn' not in M:                                       # 잔디: land.py 의 잔디를 조금 마르고 얼룩진 색으로
        q=M['l_lawn'].copy(); q.name='kr_lawn'; M['kr_lawn']=q; N,p=nt(q); c=p.inputs['Base Color'].links[0].from_socket; w=N.n('ShaderNodeNewGeometry').outputs['Position']; k=N.ramp(N.math('ADD',N.math('MULTIPLY',N.noise(w,.11,5.,.62),.65),N.math('MULTIPLY',N.noise(w,.9,4.,.6),.35)),[(.36,0.),(.62,1.)])
        c=N.n('ShaderNodeHueSaturation',Hue=.503,Saturation=.74,Value=.86,Color=c).outputs[0]; N.t.links.new(N.mix(N.math('MULTIPLY',k,.34),c,hexc('#5f6438')),p.inputs['Base Color'])
        q=M['k_sedum'].copy(); q.name='kr_sed'; M['kr_sed']=q; N,p=nt(q); c=p.inputs['Base Color'].links[0].from_socket; w=N.n('ShaderNodeNewGeometry').outputs['Position']; k=N.ramp(N.noise(w,.7,5.,.65),[(.38,.25),(.62,.8)]); N.t.links.new(N.mix(k,c,N.mix(N.noise(w,3.,3.),hexc('#4d5a2c'),hexc('#6e7340'))),p.inputs['Base Color'])
    if 'kr_sign' not in M:
        mat('kr_sign','#eeeeea',.35,emit=2.2); q=mat('kr_logo','#86bf3a',.3,emit=1.2); N,p=nt(q); z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Generated']).outputs; c=N.ramp(N.math('ADD',N.math('MULTIPLY',z[1],.7),N.math('MULTIPLY',z[0],.3)),[(.15,'#3f8f2a'),(.55,'#7fbf35'),(.95,'#c3dc4a')]); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(c,p.inputs['Emission Color'])
        mat('kr_voff','#c4cace',.12,spec=.6); mat('kr_vtail','#5e1013',.18,spec=.6); mat('kr_vind','#8a5418',.2,spec=.6); mat('kr_line','#d8d8d2',.7); mat('kr_roofl','#b9b3a7',.85); mat('kr_gblock','#85867d',.85); q=mat('kr_tube','#ffe6c0',.4,emit=1.); N,p=nt(q); c=N.n('ShaderNodeLightPath').outputs['Is Camera Ray']; N.t.links.new(N.math('ADD',90.,N.math('MULTIPLY',c,5.-90.)),p.inputs['Emission Strength'])
# ---------------------------------------------------------------- 벽 부품
def slabp(k,x0,x1,z0,z1,y,m,ch=.003):
    q=lambda e,yy:[(x1-e,yy,z0+e),(x0+e,yy,z0+e),(x0+e,yy,z1-e),(x1-e,yy,z1-e)]
    k.add(q(ch,y)+q(0,y-ch*2.2),[(0,1,2,3)]+[(i+4,(i+1)%4+4,(i+1)%4,i) for i in range(4)],m)
def wall(E,s0,s1,z0,z1,f,holes=(),mt='kr_dst',ch=.6,pw=1.5,y=0.,dep=.30,seed=0,k='panel',back='k_dark',rev=None):
    """돌·판재 벽: 한 장씩 나뉜 판(줄눈 10 mm), 구멍(holes=[(s0,s1,z0,z1)])과 그 옆면. z 는 이 파일의 높이"""
    n=max(1,round((z1-z0)/ch)); Z=[z0+(z1-z0)*i/n for i in range(n+1)]
    for h in holes:
        for q in h[2:4]:
            if not z0+.02<q<z1-.02: continue
            i=min(range(1,len(Z)-1),key=lambda i:abs(Z[i]-q)) if len(Z)>2 else 0
            if i and abs(Z[i]-q)<ch*.42 and not any(abs(Z[i]-w)<1e-6 for g in holes for w in g[2:4]): Z[i]=q
            elif not any(abs(w-q)<1e-4 for w in Z): Z=sorted(Z+[q])
    c=(s0+s1)/2; kt=K.Kit(); r=random.Random(f'{E.p0[0]:.1f}{s0:.1f}{z0:.1f}{seed}'); g=.0028; stack=mt=='kr_white'; pw=1.1 if stack else 1.2 if pw==1.5 else pw
    for j,(a,b) in enumerate(zip(Z,Z[1:])):
        if b-a<.012: continue
        zm=(a+b)/2; H=sorted((h[0],h[1]) for h in holes if h[2]<zm<h[3]); I=[]; x=s0
        for p,q in H:
            if p-x>.02: I.append((x,p))
            x=max(x,q)
        if s1-x>.02: I.append((x,s1))
        for p,q in I:
            kt.pane(-(q-c),-(p-c),a,b,y-.016,'kr_seal'); cu=[p]; o=s0+(0. if stack else (j%2)*.5*pw)
            t=o+pw*math.floor((p-o)/pw)+pw
            while t<q-.02:
                if t-cu[-1]>.3 and q-t>.3: cu.append(t)
                t+=pw
            cu.append(q)
            for t0,t1 in zip(cu,cu[1:]): slabp(kt,-(t1-c)+g,-(t0-c)-g,a+g,b-g,y,mt)
    for h in holes:                                                                       # 구멍 옆면
        a,b,p,q=-(h[1]-c),-(h[0]-c),h[2],h[3]; rm=rev or mt; d=h[4] if len(h)>4 else dep
        for v in(((a,y,p),(a,y-d,p),(a,y-d,q),(a,y,q)),((b,y-d,p),(b,y,p),(b,y,q),(b,y-d,q)),((a,y-d,q),(b,y-d,q),(b,y,q),(a,y,q)),((a,y,p),(b,y,p),(b,y-d,p),(a,y-d,p))): kt.quad(list(v),rm)
    me=kt.mesh('kr_wall',origin=''); return put(me,E.mx(c,Z0),f,k,E.u(c))
def slab(u0,u1,v0,v1,z0,z1,mt='k_conc',mt2=None,f=0,k='slab'):
    q=K.Kit(); q.prism(rect(u0-(u0+u1)/2,u1-(u0+u1)/2,v0-(v0+v1)/2,v1-(v0+v1)/2),0,z1-z0,M[mt],M[mt2 or mt]); return put(q.mesh('kr_slab',origin=''),at((u0+u1)/2,(v0+v1)/2,z0),f,k)
def solid(u0,u1,v0,v1,z0,z1,f=0): return slab(u0,u1,v0,v1,z0,min(z1,ZR-.45),'k_dark',None,f,'core')
def deck(u0,u1,v0,v1,z,f,along='u',w=.145,l=2.4):
    """붉은 목재 데크: 널 한 장씩"""
    def fn(k,a,b,sw):
        n=max(1,round(b/w)); m=max(1,round(a/l)); r=random.Random(int(a*10)+int(b*10))
        for i in range(n):
            o=(i%2)*.5*a/m; xs=[-a/2]+[-a/2+a*(j+.5*(i%2))/m for j in range(0 if i%2 else 1,m)]+[a/2]
            for p,q in zip(xs,xs[1:]):
                y0,y1=-b/2+b*i/n+.003,-b/2+b*(i+1)/n-.003
                if sw: k.b(y0,y1,p+.002,q-.002,-.03,0,'kr_deckv')
                else: k.b(p+.002,q-.002,y0,y1,-.03,0,'kr_deck')
        (k.b(-b/2,b/2,-a/2,a/2,-.2,-.035,'k_dark') if sw else k.b(-a/2,a/2,-b/2,b/2,-.2,-.035,'k_dark'))
    U,V=u1-u0,v1-v0; a,b=(U,V) if along=='u' else (V,U); n=max(1,round(a/12.)); s=round(a/n,2)
    for i in range(n):
        me=K.cached(('kr_deck',s,round(b,2),along),lambda k:fn(k,s,b,along!='u'),origin=''); c=(i+.5)*a/n; put(me,at(u0+c if along=='u' else (u0+u1)/2,(v0+v1)/2 if along=='u' else v0+c,z),f,'roof')
def green(u0,u1,v0,v1,z,f,h=.22,shrub=0,seed=0,mt='kr_lawn'):
    """옥상 화단: 금속 테, 흙, 잔디"""
    a,b=u1-u0,v1-v0; q=K.Kit()
    for x0,x1,y0,y1 in((-a/2,a/2,-b/2,-b/2+.06),(-a/2,a/2,b/2-.06,b/2),(-a/2,-a/2+.06,-b/2+.06,b/2-.06),(a/2-.06,a/2,-b/2+.06,b/2-.06)): q.cb(x0,x1,y0,y1,0,h,'k_flash',.006)
    nx,ny=max(1,round(a/2)),max(1,round(b/2)); r=random.Random(seed+int(a*10)); Hh=[[h-.04+(r.uniform(0,.05) if 0<i<nx and 0<j<ny else 0) for j in range(ny+1)] for i in range(nx+1)]; X0,Y0=-a/2+.06,-b/2+.06; A,Bb=a-.12,b-.12
    q.add([(X0+A*i/nx,Y0+Bb*j/ny,Hh[i][j]) for i in range(nx+1) for j in range(ny+1)],[(i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1) for i in range(nx) for j in range(ny)],mt); put(q.mesh('kr_green',origin=''),at((u0+u1)/2,(v0+v1)/2,z),f,'roof')
    for _ in range(shrub): put(L.plant('azalea',r.randrange(2),.55,.62),at(r.uniform(u0+.7,u1-.7),r.uniform(v0+.7,v1-.7),z+h-.05,r.random()*6)@Matrix.Scale(r.uniform(.7,1.15),4),f,'tree')
def rcol(h,r=.5):
    """둥근 노출콘크리트 기둥: 거푸집 이음 고리"""
    def fn(k):
        n=max(1,round(h/1.2)); k.lathe((0,0,0),[(r,-.1)]+[q for i in range(1,n) for q in((r,h*i/n-.012),(r-.006,h*i/n-.006),(r-.006,h*i/n+.006),(r,h*i/n+.012))]+[(r,h)],M['kr_colc'],36)
    return K.cached(('kr_col',round(h,2),r),fn,True,'')
def text(body,size,ext=.05,font='/usr/share/fonts/truetype/nanum/NanumSquare_acB.ttf',mt='kr_sign',off=0.):
    key=('kr_txt',body,size,ext,font)
    if key not in K.CA or K.CA[key].name not in bpy.data.meshes:
        cu=bpy.data.curves.new('kr_txt','FONT'); cu.body=body; cu.font=bpy.data.fonts.load(font,check_existing=True); cu.size=size; cu.align_x='LEFT'; cu.extrude=ext/2; cu.resolution_u=3; cu.space_character=1.04; cu.offset=off; o=bpy.data.objects.new('kr_txt',cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(M[mt]); K.CA[key]=me
    return K.CA[key]
TX=Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))        # 글자 평면 → 벽(밖에서 바로 읽힌다)
def logo(r,d=.10):
    """연두색 둥근 마크: 위에서 안으로 휘어 들어온 틈"""
    def fn(k):
        P=[(r*math.sin(a),r*math.cos(a)) for a in np.linspace(math.radians(24),math.radians(352),46)]+[(r*(-.10-.02*math.sin(t*3.1)),r*(.99-.80*t)) for t in np.linspace(.12,1,6)]+[(r*(.02+.36*t**1.6),r*(.12+.80*t)) for t in np.linspace(0,.95,7)]
        n=len(P); k.add([(x,y,0) for x,y in P]+[(x,y,d*.6) for x,y in P]+[(x*.93,y*.93,d) for x,y in P],[tuple(range(2*n,3*n))]+[(i+j*n,(i+1)%n+j*n,(i+1)%n+(j+1)*n,i+(j+1)*n) for j in(0,1) for i in range(n)],'kr_logo')
    return K.cached(('kr_logo',r,d),fn,False,'')
def sign(E,s,z,size,f,y=0.,lr=.62):
    """KRIHS (마크) 국토연구원. s 는 왼쪽 끝"""
    a=text('KRIHS',size,.08,off=.004*size); b=text('국토연구원',size*.92,.08,off=.004*size); w=lambda me:max(v.co.x for v in me.vertices)
    put(a,E.mx(s,z+Z0,y+.09)@TX,f,'light',lg='city'); x=s+w(a)+size*.18+size*lr; put(logo(size*lr),E.mx(x,z+Z0+size*.36,y+.05)@TX,f,'light',lg='city'); x+=size*(lr+.18); put(b,E.mx(x,z+Z0-.0,y+.09)@TX,f,'light',lg='city'); return x+w(b)
# ---------------------------------------------------------------- 업무동 외벽
def bay(var,mir,w=3.3,ww=2.15,h=HW,pier=True):
    """창 한 칸: 좁은 여닫이창 | 세로 날 | 넓은 고정창, 그리고 +x 쪽 돌 기둥벽. mir=True 면 좁은 창이 -x 쪽"""
    def fn(k):
        r=random.Random(f'krbay{var}{mir}'); sg=-1 if mir else 1; yg=-.24; hw=ww/2; xf=sg*(hw-.70); zt=h-.80; T=lambda a,b:(min(a,b),max(a,b))
        n0,n1=T(xf+sg*.03,sg*hw); w0,w1=T(-sg*hw,xf-sg*.03); hb=r.choice([0,0,0,.18,.3,.45,.6,1.]); hn=hb if r.random()<.7 else r.choice([0,.3,.6]); op=var%4==1
        for x0,x1,zs in((w0,w1,[(0,zt,'v'),(zt,h,'f')]),(n0,n1,[(0,.62,'o'),(.62,zt,'v'),(zt,h,'f')])):
            k.b(x0,x1,yg-.10,yg-.02,0,.05,'k_frame'); k.b(x0,x1,yg-.10,yg-.02,h-.05,h,'k_frame')
            for x in(x0,x1-.045): k.cb(x,x+.045,yg-.10,yg+.025,0,h,'k_frame',.003)
            for z,q,t in zs:
                if z>0: k.cb(x0+.045,x1-.045,yg-.09,yg+.02,z-.022,z+.022,'k_frame',.003)
                a,b,c,d=x0+.045,x1-.045,max(z+.022,.05),min(q-.022,h-.05)
                if t=='o':
                    if op:
                        k.at(Matrix.Translation((0,yg+.02,d))@Matrix.Rotation(-math.radians(r.choice([16,22,28])),4,'X')@Matrix.Translation((0,0,-d))); k.ring(a+.004,b-.004,c+.004,d-.004,.045,-.035,.014,'k_frame'); k.pane(a+.045,b-.045,c+.045,d-.045,0.,'k_glass'); k.back(a+.045,b-.045,c+.045,d-.045,-.02,'k_dark'); k.at(); k.pane(a,b,c,d,yg-.12,'k_dark'); continue
                    k.ring(a,b,c,d,.04,yg-.03,yg+.018,'k_frame',.002); k.pane(a+.04,b-.04,c+.04,d-.04,yg,'k_glass')
                else: k.pane(a,b,c,d,yg,'k_glass')
            H_=hb if x1-x0>1 else hn
            if H_: zb=h-.05-(h-.1)*H_; k.pane(x0+.05,x1-.05,zb,h-.05,yg-.15,'k_blind'); k.cb(x0+.05,x1-.05,yg-.165,yg-.14,zb-.025,zb,'k_mull',.004)
        k.cb(xf-.034,xf+.034,yg-.05,.31,.0,h,'kr_fin',.004); k.cb(-hw,hw,yg+.02,.0,-.005,.022,'k_alu2',.004)
        if pier: piers(k,hw,w-hw,h)
    return K.cached(('kr_bay',var,mir,round(w,2),pier),fn)
def piers(k,x0,x1,h,n=6):
    k.b(x0+.02,x1-.02,-.26,-.02,0,h,'kr_seal'); [k.cas(x0+.002,x1-.002,h*i/n+.003,h*(i+1)/n-.003,0.,'kr_pier',.255,.003) for i in range(n)]
def pierM(w,h=HW): return K.cached(('kr_pier',round(w,3),h),lambda k:piers(k,-w/2,w/2,h))
def midband(E,s0,s1,z,f,y=0.,h=FP-HW):
    pr=[(-.28,0),(YB-.10,0),(YB-.10,.016),(YB-.07,.016),(YB-.07,0),(YB-.005,0),(YB,.005),(YB,h-.012),(YB-.008,h-.004),(-.28,h+.004)]
    fn=lambda Lq,a,b:K.cached(('kr_mid',round(Lq,3),h,round(a,3),round(b,3)),lambda k:k.ext(pr,-Lq/2+.004*(not a),Lq/2-.004*(not b),'kr_white',a,b)); K.put_run(E,f,z+Z0,s0,s1,fn,'fin',6.6,y)
def bigband(E,s0,s1,z0,z1,rows,f,y=0.,top=False,both=(None,None)):
    """두꺼운 띠: 흰 판을 두세 단으로 붙인 것. 모서리에서는 돌출만큼 더 나간다"""
    c0=(E.c0 and s0<.01) if both[0] is None else both[0]; c1=(E.c1 and s1>E.L-.01) if both[1] is None else both[1]; a,b=s0-(YB+y)*c0,s1+(YB+y)*c1; h=z1-z0; n=max(1,round((b-a)/3.3)); w=(b-a)/n; q=round(w,2)
    def fn(k):
        k.b(-q/2+.034,q/2-.034,-.26,YB-.03,.01,h-.01,'kr_seal'); k.b(-q/2+.002,q/2-.002,-.30,-.255,.0,h-.01,'kr_lst'); k.b(-q/2+.002,q/2-.002,-.30,YB-.002,-.0,.006,'kr_white')
        for j in range(rows):
            xs=[-q/2,-q/4,0,q/4,q/2]
            for x0,x1 in zip(xs,xs[1:]): k.cas(x0+.003,x1-.003,h*j/rows+.003,h*(j+1)/rows-.003,YB,'kr_white',.03,.004)
        if not top: k.ext([(-.3,h-.012),(YB-.002,h-.012),(YB-.002,h-.004),(-.3,h+.004)],-q/2+.002,q/2-.002,'kr_white')
        else: k.ext([(-.31,h-.02),(YB+.012,h-.02),(YB+.012,h-.05),(YB+.022,h-.05),(YB+.026,h+.028),(YB+.02,h+.034),(-.31,h+.005)],-q/2+.002,q/2-.002,'k_alu2')
    me=K.cached(('kr_big',q,round(h,2),rows,top),fn,origin='')
    for i in range(n): eput(me,E,a+w*(i+.5),z0,f,'roof' if top else 'panel',y,w/q)
def bays(E,s0,n,w,k,mir,f,z=None,skip=(),e0=None,e1=None,R=(),seed=0):
    """창 n 칸을 s0 부터 폭 w 로. e0,e1: 양 끝 기둥벽이 닿는 자리(s). R: 뒤 방의 불빛 목록"""
    z=fl(k) if z is None else z; r=random.Random(f'{E.p0[0]:.0f}{s0:.1f}{k}{seed}'); q=.575*w/3.3
    for i in range(n):
        if i in skip: continue
        c=s0+w*(i+.5); eput(bay(r.randrange(8),mir,pier=i>0),E,c,z,f,'bay',0.,w/3.3,lit=K._litat(R,c) or (0,.5))
    if e0 is not None: eput(pierM(s0+q-e0),E,(e0+s0+q)/2,z,f)
    if e1 is not None: a=s0+w*n-q; eput(pierM(e1-a),E,(a+e1)/2,z,f)
def room_run(E,s0,s1,z,f,kinds=None,seed=0,prob=None,zs=1.15,y=0.,ends=(1,1),ys=1.):
    """유리 뒤 방. ends=1 인 쪽 끝 방은 바깥 옆면을 연다(끝면 창에서도 안이 보인다)"""
    r,p=K.lights(B,f,f'{E.p0[0]:.0f}{E.p0[1]:.0f}{s0:.1f}{seed}',prob); n=max(1,round((s1-s0)/6.4)); w=(s1-s0)/n; nom=min((3.2,4.8,6.4,8.),key=lambda q:abs(q-w)); KS=list(kinds or('open','cell','meet','lib','exec','lounge','vacant')); WW=[K.ROOMS[k][2] for k in KS]; out=[]; prev=None; l0=(0,.5)
    for i in range(n):
        kd=r.choices(KS,WW)[0]; q=K._lit1(r,p) if not(kd==prev and r.random()<.6) else l0; l0=q; prev=kd; c=s0+w*(i+.5); e0=i==0 and ends[0]; e1=i==n-1 and ends[1]
        put(K.room(kd,nom,r.randrange(3),None,bool(e0 or e1)),E.mx(c,z+Z0-.38*zs,y)@Matrix.Diagonal(((-1 if e0 else 1)*w/nom,ys,zs,1)),f,'room',E.u(c),lit=q)
        out.append((c-w/2-(1 if i==0 else 0),c+w/2+(1 if i==n-1 else 0),q))
    return out
def lip(u0,u1,v0,v1,z,f=3): slab(u0,u1,v0,v1,z+.004,z+.09,'kr_white',None,f,'panel')      # 앞으로 나온 흰 벽의 밑면
def side(E,s,y0,y1,right,z0,z1,f,mt='kr_white',ch=.5):
    e=K._side(E,s,y0,y1,right); return wall(e,0,e.L,z0,z1,f,mt=mt,ch=ch,pw=1.65)
ROWC=[(0,.95,'s'),(.95,3.05,'v'),(3.05,FP,'s')]
def swap(me,a,b):
    for i,m in enumerate(me.materials):
        if m and m.name==M[a].name: me.materials[i]=M[b]
    return me
def cwall(E,s0,s1,z,rows,f,glass='kr_ggl',span='kr_gspan',cap='kr_gmul',w=1.5,y=0.,R=(),blinds=.25,vd=.05,opens=.03,seed=0,nv=2):
    """커튼월 한 층. rows 는 그 층 바닥 기준"""
    n=max(1,round((s1-s0)/w)); g=(s1-s0)/n; r=random.Random(f'{E.p0[0]:.0f}{z:.1f}{seed}'); j=0
    while j<n:
        nc=min(3,n-j); c=s0+g*(j+nc/2); q=round(g*nc,2); me=swap(K.glazing(q,nc,rows,r.randrange(nv),glass,yg=-.08,vcap=(.055,vd,cap),hcap=(.05,.03,cap),ends='one' if j else 'full',blinds=blinds,opens=opens),'k_span',span) ; eput(me,E,c,z,f,'bay',y,g*nc/q,lit=K._litat(R,c) or (0,.5)); j+=nc
def soff(u0,u1,v0,v1,z,f,mt='kr_sofd',lamps=1,seg=6.5):
    n=max(1,round((u1-u0)/seg)); w=(u1-u0)/n; m=max(1,round((v1-v0)/6.5)); d=(v1-v0)/m
    for i in range(n):
        for j in range(m): put(K.soffit(w,d,mt,max(1,round(w/1.65)),max(1,round(d/1.1)),lamps=lamps),at(u0+w*(i+.5),v0+d*(j+.5),z),f,'soffit',lg='city')
def slit(E,s,z,w,h,f,lit=(0,.5),y=-.25,var=0,rows=None,cols=1):
    eput(K.glazing(round(w,2),cols,rows or [(0,.55,'f'),(.55,h,'v')],var,'k_glass',yg=y,vcap=None,hcap=None,blinds=.3,opens=0),E,s,z,f,'bay',lit=lit)
# ---------------------------------------------------------------- 업무동 둘
def bar_end(E,first,ks,f0,R=None,sq=False):
    """끝면: 바깥 모서리 쪽 창 두 칸, 나머지는 띠와 이어진 흰 틀 벽. first=True 면 바깥 모서리가 s=0 쪽"""
    L_=E.L; a,b=(8.2,L_+YB) if first else (-YB,L_-8.2); z0,z1=fl(ks[0]),ZT; H=[]
    if sq: c=(a+b)/2; H=[(c-.65,c+.65,fl(k)+1.25,fl(k)+2.45) for k in ks]
    wall(E,a,b,z0,z1,f0+1,H,'kr_white',.5,1.65,YB,dep=.55); [slit(E,(h[0]+h[1])/2,h[2],1.3,1.2,f0,(0,.5) if i%2 else (.8,.5),y=YB-.5,rows=[(0,1.2,'v')]) for i,h in enumerate(H)]
    side(E,8.2 if first else L_-8.2,-.02,YB,first,z0,z1,f0+1)
    for k in ks:
        bays(E,.975 if first else L_-7.575,2,3.3,k,not first,3+k,e0=0. if first else L_-8.2,e1=8.2 if first else L_,R=[(0,L_,(.9,.55) if (k*7+f0)%3 else (0,.5))])
        if k<3: midband(E,0. if first else L_-8.2,8.2 if first else L_,fl(k)+HW,3+k)
    bigband(E,0,L_,z0-1.3,z0,2,3+ks[0]); bigband(E,0,L_,ZT,ZT+1.6,3,7,top=True)
def sbar():
    e=box(0,78.4,36.6,49.6); s_,E,n_,q_=e
    for k in range(4):
        R=room_run(E,.3,78.1,fl(k),3+k); bays(E,1.25,23,3.3,k,False,3+k,skip=(18,19,20,21) if k<2 else (),e0=0.,e1=E.L,R=R)
        if k<3: midband(E,0,E.L,fl(k)+HW,3+k)
    bigband(E,0,E.L,ZB,ZF,2,3); bigband(E,0,E.L,ZT,ZT+1.6,3,7,top=True)
    bar_end(n_,True,(0,1,2,3),3); bar_end(s_,False,(0,1,2,3),3,sq=True)
    # 중정 쪽: 짙은 녹색 유리, 양 끝은 흰 벽
    u0,u1=17.5,57.; a,b=78.4-u1,78.4-u0
    for k in range(-1,4):
        z=fl(k) if k>=0 else Z3; rows=ROWC if k>=0 else [(0,.5,'s'),(.5,3.2,'v'),(3.2,ZF-Z3,'s')]; R=room_run(q_,a+.1,b-.1,z,3+k,('corr','cell','pantry','lounge') if k>=0 else ('corr',),5,ends=(0,0),ys=1. if k>=0 else .35); cwall(q_,a,b,z,rows,3+k,R=R)
    bigband(q_,0,E.L,ZT,ZT+1.6,3,7,top=True); H=[(1.6,2.9,fl(k)+1.25,fl(k)+2.45) for k in range(4)]; wall(q_,-YB,78.4-73.5,ZB,ZT,3,[],'kr_white',.5,1.65,YB); wall(q_,78.4-14,78.4+YB,ZB,ZT,3,[(q0+66.6,q1+66.6,c,d) for q0,q1,c,d in H],'kr_white',.5,1.65,YB,dep=.55)
    [slit(q_,68.85,h[2],1.3,1.2,3,(.7,.6) if i==1 else (0,.5),y=YB-.5,rows=[(0,1.2,'v')]) for i,h in enumerate(H)]
    solid(6.8,71.5,43.0-.25,43.2,ZF,ZR); [slab(.3,78.1,36.9,49.3,fl(k)-.32,fl(k)-.02,'k_conc',None,3+k) for k in range(4)]; slab(.05,78.35,36.65,49.55,ZR-.4,ZR,'k_roof',None,7,'roof')
    soff(0,78.4,36.6,49.6,ZB,3); lip(73.5,78.4+YB-.01,36.6-YB+.01,36.62,ZB); lip(-YB+.01,14.,36.6-YB+.01,36.62,ZB)
NS=(56.1,64.2)                                                  # 유리 홈(북서면의 s)
def nbar():
    e=box(0,78.4,9,21); s_,q_,n_,E=e; a,b=NS; L_=E.L
    for k in range(4):
        R=room_run(E,.3 if k else 23.7,a-.1 if k else L_-.3,fl(k),3+k,ends=(1,0) if k else (1,1)); f=3+k
        if k: R+=room_run(E,b+.1,L_-.3,fl(k),f,ends=(0,1),seed=2)
        if k: bays(E,.85,17,3.25,k,True,f,e0=0.,e1=a,R=R); bays(E,64.25,4,3.3,k,True,f,e0=b,e1=L_,R=R)
        else: bays(E,23.6,10,3.25,k,True,f,e0=23.4,e1=57.445,R=R); bays(E,56.87,2,3.3,k,True,f,R=R); bays(E,64.25,4,3.3,k,True,f,e0=62.895,e1=L_,R=R)
        if k==0: midband(E,0,L_,fl(0)+HW,f)
        elif k<3: midband(E,0,a,fl(k)+HW,f); midband(E,b,L_,fl(k)+HW,f)
    zb=fl(1)-1.3; bigband(E,23.4,L_,ZB,ZF,2,3,both=(False,True)); bigband(E,0,23.4,zb,fl(1),2,4,both=(True,False)); side(E,23.4,-2,YB,True,ZB,zb,3); bigband(E,0,a,ZT,ZT+1.6,3,7,top=True,both=(True,False)); bigband(E,b,L_,ZT,ZT+1.6,3,7,top=True,both=(False,True))
    bar_end(s_,True,(0,1,2,3),3); bar_end(n_,False,(1,2,3),3)
    # 홈: 양 옆벽, 뒤 유리, 앞으로 나온 유리 상자
    side(E,a,-2.5,.0,False,fl(1),ZT+1.6,4,'kr_pier',.6); side(E,b,-2.5,.0,True,fl(1),ZT+1.6,4,'kr_pier',.6); g=E.sub(a,b,-2.5)
    for k in(1,2,3): R=room_run(g,.1,g.L-.1,fl(k),3+k,('lounge','corr'),1,ends=(0,0)); cwall(g,0,g.L,fl(k),[(0,.5,'s'),(.5,1.3,'v'),(1.3,2.1,'v'),(2.1,2.9,'v'),(2.9,3.5,'v'),(3.5,FP if k<3 else 5.2,'s')],3+k,'k_glass','k_span','k_mull',1.35,R=R)
    x0,x1,y1=55.8,63.,1.75; z0,z1=fl(1)-.35,fl(3)+2.05; rows=[(0,.4,'s'),(.4,2.1,'v'),(2.1,3.9,'v'),(3.9,4.3,'s'),(4.3,6.2,'v'),(6.2,8.0,'v'),(8.0,8.4,'s'),(8.4,z1-z0,'v')]; fr=E.sub(x0,x1,y1); cwall(fr,0,fr.L,z0,rows,5,'k_glass','k_span','k_mull',1.44,R=[(0,9,(.8,.6))],blinds=0,opens=0)
    for sd,s in((True,x0),(False,x1)): w=K._side(E,s,-2.5 if not sd else 0.,y1,sd); cwall(w,0,w.L,z0,rows,5,'k_glass','k_span','k_mull',1.44,R=[(0,9,(.8,.6))],blinds=0,opens=0)
    u0,u1=78.4-x1,78.4-x0; soff(u0-.02,u1+.02,9-y1-.02,11.5,z0-.02,4,'k_alu2',0); slab(u0-.05,u1+.05,9-y1-.06,11.5,z1,z1+.22,'k_alu2',None,6,'roof')
    for k in(1,2,3): slab(u0+.15,u1-.15,9-y1+.15,11.4,fl(k)-.3,fl(k),'k_white','k_conc',3+k)
    for i in range(3): put(K.furniture()[2],at(u0+1.4+i*2.2,8.9,fl(1+i%3)),4+i%3,'rail')
    # 중정 쪽
    for k in range(-1,4):
        z=fl(k) if k>=0 else Z3; rows=ROWC if k>=0 else [(0,.5,'s'),(.5,3.2,'v'),(3.2,ZF-Z3,'s')]; R=room_run(q_,17.7,57.4,z,3+k,('corr','cell','pantry','lounge'),6,ends=(0,0)); cwall(q_,17.5,57.6,z,rows,3+k,R=R)
    H=[(66.,67.3,fl(k)+1.25,fl(k)+2.45) for k in(1,2,3)]+[(72.6,73.9,fl(k)+1.25,fl(k)+2.45) for k in(1,2,3)]; wall(q_,63.5,78.4+YB,zb,ZT,4,H,'kr_white',.5,1.65,YB,dep=.55); [slit(q_,(h[0]+h[1])/2,h[2],1.3,1.2,4,(.8,.5) if i in(1,5) else (0,.5),y=YB-.5,rows=[(0,1.2,'v')]) for i,h in enumerate(H)]; wall(q_,-YB,5,ZB,ZT,3,[],'kr_white',.5,1.65,YB)
    bigband(q_,0,L_,ZT,ZT+1.6,3,7,top=True)
    solid(6.8,53.,14.9,15.15,ZF,fl(1)); solid(6.8,71.5,14.9,15.15,fl(1),ZR); [slab(.3,78.1 if k else 55,9.3 if not k else 11.6,20.7,fl(k)-.32,fl(k)-.02,'k_conc',None,3+k) for k in range(4)]; slab(.05,14.2,9.05,20.95,ZR-.4,ZR,'k_roof',None,7,'roof'); slab(22.3,78.35,9.05,20.95,ZR-.4,ZR,'k_roof',None,7,'roof'); slab(14.2,22.3,11.45,20.95,ZR-.4,ZR,'k_roof',None,7,'roof')
    soff(0,55,9,21,ZB,3); soff(55,78.4,9,21,zb,4); lip(63.5,78.4+YB-.01,20.98,21.+YB-.01,zb,4); lip(-YB+.01,5.,20.98,21.+YB-.01,ZB)
    # 4층 테라스 쪽 끝(북동을 보는 유리)과 기둥
    t=NE(55,9.,21); cwall(t,0,12,ZF-.7,[(0,.6,'s'),(.6,3.0,'v'),(3.0,3.5,'s')],3,'k_glassd','k_span','k_frame',1.5,R=room_run(t,.1,11.9,ZF-.6,3,('lounge',),3,ends=(0,0)))
    for u in(57.4,66.6,75.0):
        for v in(10.6,19.4): put(rcol(zb-14.1),at(u,v,14.1),3,'col')
# ---------------------------------------------------------------- 기단, 돌 상자, 로비
def lobby(w,D,H,kind):
    """두 층 높이 로비 한 토막: 베이지 돌 바닥, 흰 금속 천장과 촘촘한 매입등, 나무 난간벽, 계단, 소파"""
    key=('kr_lob',round(w,1),D,H,kind)
    if key not in K.CA or K.CA[key].name not in bpy.data.meshes:
        q=K.RoomKit(w,D,H,random.Random(kind)); q.z0=0.; n,m=round(w/1.2),round(D/1.2); h=w/2
        q.grid((-h,0,0),(0,D,0),(w,0,0),m,n,'#cfc6b6'); q.grid((-h,0,H),(w,0,0),(0,D,0),n,m,'#eeece8'); q.grid((-h,D,0),(0,0,H),(w,0,0),6,n,'#8f8d8b' if kind%2 else '#b7aa96')
        for i in range(round(w/1.9)):
            for j in range(4): x=-h+w*(i+.5)/round(w/1.9); d=D*(j+.5)/4; q.lamp(x-.09,x+.09,d-.09,d+.09,k=3.2)
        q.bx(-h,h,D-3.2,D-.1,H*.50,H*.50+.28,'#e6e2da'); q.bx(-h,h,D-3.3,D-3.2,H*.50-.25,H*.50+.95,'#b98f63'); q.bx(-h,h,D-3.27,D-3.25,H*.5+.95,H*.5+1.35,'#c9d6d2')       # 위층 나무 난간벽
        for i in range(round(w/.3)): x=-h+.15+i*.3; q.bx(x-.015,x+.015,D-3.32,D-3.3,H*.5-.25,H*.5+.95,'#8a6640')
        for x in(-w*.28,w*.28):                                                              # 굵은 둥근 기둥(팔각)
            P_=[(x+.45*math.cos(a),D*.45+.45*math.sin(a)) for a in np.linspace(0,2*math.pi,13)]
            for (a,b),(c,d) in zip(P_,P_[1:]): q.q([(c,d,0),(a,b,0),(a,b,H),(c,d,H)],'#b9ad98')
        if kind%3==0:
            for i in range(20): q.bx(-3.,0.,2.2+i*.34,2.2+(i+1)*.34,0,(i+1)*H*.5/20,'#d8d2c6'); q.bx(0.05,2.6,2.2+i*.34,2.2+(i+1)*.34,0,(i+1)*H*.5/20,'#a87f55')
            [q.plant(2.2,2.6+i*1.4,1.,.35+i*.75) for i in range(4)]
        elif kind%3==1:
            q.bx(-2.6,2.6,D-4.6,D-4.,0,1.1,'#b98f63'); q.bx(-2.7,2.7,D-4.7,D-3.95,1.1,1.16,'#3a3a3c'); [q.man(x,D-3.6) for x in(-1.2,.9)]; q.bx(-1.9,1.9,3.0,3.8,.2,.44,'#9aa0a4'); q.bx(-1.9,1.9,3.7,3.95,.2,.85,'#84898d'); q.bx(2.6,3.4,2.6,3.4,.2,.45,'#a8b64a'); q.plant(-3.6,2.,2.2); q.plant(3.9,1.4,1.9); q.man(.4,2.2)
        else: q.bx(-2.4,2.4,D-4.,D-3.7,0,H*.46,'#5b5d60'); [q.bx(-2.2+i*.9,-1.5+i*.9,D-4.02,D-4.0,.6+(i%2)*.4,2.4,'#cfe0ea',1.2) for i in range(5)]; q.bx(1.2,3.6,2.4,3.2,.2,.44,'#7b3b36'); q.bx(-3.6,-2.6,2.6,3.6,.68,.72,'#8d7a66'); q.plant(-4.4,1.6,2.); q.man(-1.4,2.8); q.man(2.8,4.4)
        sv,K.BAKE=K.BAKE,CACHE+'/rooms'
        try: K.CA[key]=q.room(f'kr_lobby_{kind}')
        finally: K.BAKE=sv
    return K.CA[key]
def lobbies(E,s0,s1,z,D,H,f,lit=(1.3,.42),k0=0):
    n=max(1,round((s1-s0)/11.7)); w=(s1-s0)/n
    for i in range(n): put(lobby(w,D,H,(k0+i)%6),E.mx(s0+w*(i+.5),z+Z0+.02,.2),f,'room',E.u(s0),lit=lit)
def podium():
    D='kr_dst'
    # 북서 정면: 두 층 유리, 위 돌 띠, 남서 끝 돌벽
    E=NW(0,0,38); L_=38.; wall(E,34.,L_,-1,8.5,0,mt=D); wall(E,-.02,L_,8.5,11.2,1,mt=D,ch=.68); rows=[(0,.45,'f'),(.45,2.35,'v'),(2.35,4.25,'v'),(4.25,4.65,'s'),(4.65,6.5,'v'),(6.5,8.5,'v')]; DO=(9.2,12.8)
    cwall(E,0,DO[0],0,rows,0,'k_glass','k_span','k_mull',1.5,R=[(0,99,(1.,.45))],blinds=0,opens=0); cwall(E,DO[1],34,0,rows,0,'k_glass','k_span','k_mull',1.5,R=[(0,99,(1.,.45))],blinds=0,opens=0); cwall(E,DO[0],DO[1],4.,[(0,.25,'s'),(.25,2.5,'v'),(2.5,4.5,'v')],0,'k_glass','k_span','k_mull',1.2,R=[(0,99,(1.,.45))],blinds=0,opens=0,seed=1)
    lobbies(E,0,34,0.,9.,8.2,0); portal(E,11.,3.6,2.6,0.,0)
    # 남서 옆벽(기단과 남쪽 돌출부)
    E=SW(0,0,67.6); H=[(3.2,3.9,5.8,8.6),(5.6,6.3,5.8,8.6),(3.2,3.9,1.2,3.9),(8.0,8.7,1.2,3.9),(14.,14.7,5.8,8.6),(17.4,18.1,5.8,8.6),(20.8,21.5,5.8,8.6),(24.2,24.9,1.2,3.9),(27.6,28.3,1.2,3.9),(31.,31.7,5.8,8.6),(34.4,35.1,5.8,8.6),(38.5,46.,1.4,3.6),(52.,52.7,5.4,8.2),(54.6,55.3,5.4,8.2),(57.2,57.9,5.4,8.2),(59.8,60.5,5.4,8.2)]
    wall(E,0,49.6,-1,11.2,0,[h for h in H if h[1]<49.6],D); wall(E,49.6,67.6,-1,10.4,0,[h for h in H if h[0]>49.6],D); hole_win(E,H,1)
    # 북동 옆벽: s = 51.1 - v
    E=NE(73.85,-7.5,51.1); U=[2.6,5.0,7.4,11.9,13.4,16.4,19.4,21.4,23.5,25.7,27.9,30.2,32.6]; H=[(s-.36,s+.36,10.7,13.2) for s in U]+[(36.,40.4,10.9,13.2),(43.,44.2,10.9,13.2),(48.,49.2,10.9,13.2)]; H2=[(s-.36,s+.36,6.5,9.1) for s in(16.4,19.4,21.4,25.7,27.9,32.6,35.2,37.8,40.4)]; H3=[(s-.36,s+.36,1.3,3.9) for s in(27.9,30.2,32.6,37.8,40.4,43.)]
    wall(E,0,1.5,8.7,23.2,3,mt='kr_box'); wall(E,1.5,14.5,8.7,ZB,2,[h for h in H if h[1]<14.5],D); wall(E,10.1,14.5,-1,8.7,1,mt=D); wall(E,14.5,49.1,-1,15.1,1,[h for h in H if 14.5<h[0] and h[1]<49]+H2+H3,D); wall(E,49.1,58.6,4.1,15.1,1,[(51.5,52.7,10.9,13.2)],D); hole_win(E,H+[(51.5,52.7,10.9,13.2)],2); hole_win(E,H2,1); hole_win(E,H3,0)
    # 북쪽 돌 상자: 테 안쪽이 1.6 m 파이고 그 안에 큰 유리
    E=NW(-7.5,38,73.85); L_=E.L; t,tb,tt=2.3,1.5,2.4; z0,z1=4.1,15.1; wall(E,0,L_,z0,z1,1,[(t,L_-t,z0+tb,z1-tt,1.6)],D); g=E.sub(t,L_-t,-1.6); h=z1-tt-z0-tb
    R=room_run(g,.1,g.L-.1,z0+tb+.1,1,('lib','lounge','open'),4,ends=(0,0)); cwall(g,0,g.L,z0+tb,[(0,1.3,'v'),(1.3,3.2,'v'),(3.2,3.7,'s'),(3.7,5.4,'v'),(5.4,h,'v')],1,'k_glass','k_span','k_mull',1.5,R=R,blinds=0,opens=0); lobbies(g,0,g.L,z0+tb-.02,8.,h,1,(.85,.5),1)
    E=SW(38,-7.5,0.); wall(E,0,7.5,z0,z1,1,[(3.4,4.5,10.9,12.6)],D); hole_win(E,[(3.4,4.5,10.9,12.6)],2); E=SW(38,0,9.); wall(E,0,9.,10.9,z1,2,[(1.2,2.3,11.6,12.9),(4.2,5.3,11.6,12.9)],D); hole_win(E,[(1.2,2.3,11.6,12.9),(4.2,5.3,11.6,12.9)],2)
    soff(38,73.85,-7.5,2.0,z0,1,'kr_sofd',2); E=NW(2.0,38,73.85); cwall(E,0,E.L,0,[(0,.4,'f'),(.4,2.6,'v'),(2.6,z0,'v')],0,'k_glassd','k_span','k_frame',1.5,R=[(0,99,(.9,.5))],blinds=0,opens=0); room_run(E,.1,E.L-.1,0.,0,('lounge','pantry','meet'),7,ends=(0,0)); [put(rcol(z0+.1,.42),at(u,-5.4,0),0,'col') for u in(41.5,51.2,60.9,70.4)]
    # 기단 옥상 마당
    slab(.2,38,.3,10.9,9.2,9.9,'k_roof',None,2,'roof'); slab(.2,17.5,10.9,45,9.0,9.6,'k_roof',None,2,'roof'); slab(.2,23.8,45,49.5,9.0,9.6,'k_roof',None,2,'roof'); slab(38,73.7,-7.2,21.,13.6,14.05,'k_roof',None,3,'roof'); slab(57.,73.7,21.,36.6,13.6,14.05,'k_roof',None,3,'roof')
    for E,a,b,z in((NW(0,0,38),0,38,11.2),(SW(0,0,49.6),0,49.6,11.2),(NE(73.85,-7.5,36.6),0,44.1,15.1),(NW(-7.5,38,73.85),0,35.85,15.1),(SW(38,-7.5,9),0,16.5,15.1)): cope(E,a,b,z,2 if z<12 else 3)
    deck(1.2,37.2,.7,3.4,10.0,2); green(3,15.5,3.8,8.2,9.95,2,.3,9,1); green(17,36.5,3.8,8.2,9.95,2,.3,14,2); deck(38.6,73.2,-6.9,-2.6,14.15,3); green(39.6,54,-2.1,6.4,14.05,3,.3,10,3); green(58.,72.4,-2.1,6.4,14.05,3,.3,8,4); deck(54.4,57.6,-2.4,20.6,14.15,3,'v'); deck(58,73.2,7.,20.6,14.15,3)
    for u,v,sc in((8,6,.62),(12.5,6,.55),(22,6,.6),(31,6,.62),(44,2,.62),(49.5,2,.7),(62,2,.6),(68,2.4,.68)): put(L.plant('azalea',1,.55,.62) if u in(12.5,31,49.5) else L.tree('fringe',0),at(u,v,10.2 if u<38 else 14.3,u)@Matrix.Scale(2. if u in(12.5,31,49.5) else 1.,4),3,'tree')
    for u in(3,20,41,60): put(K.furniture()[1],at(u,2.8 if u<38 else -4.7,10.0 if u<38 else 14.15),3,'rail')
    # 띠창(3층, 업무동 밑으로 물러난 유리)과 남서쪽 마당 기둥
    E=NW(10.8,6,38); cwall(E,0,E.L,9.9,[(0,.3,'s'),(.3,2.6,'v'),(2.6,3.6,'s')],2,'k_glassd','k_span','k_frame',1.5,R=room_run(E,.1,E.L-.1,9.9,2,('meet','open','lib'),8,ends=(0,0))); E=SW(6,10.8,21); cwall(E,0,E.L,9.9,[(0,.3,'s'),(.3,2.6,'v'),(2.6,3.6,'s')],2,'k_glassd','k_span','k_frame',1.5)
    for u,v in((1.6,10.6),(1.6,19.4),(1.6,38.4),(1.6,48.2),(7.5,48.2),(17.2,48.2)): put(rcol(ZB-9.6),at(u,v,9.6),2,'col')
    E=SE(45,4,23.9); cwall(E,0,E.L,9.6,[(0,.3,'s'),(.3,2.7,'v'),(2.7,3.9,'s')],2,'k_glassd','k_span','k_frame',1.5,R=room_run(E,.1,E.L-.1,9.6,2,('lounge','meet'),9,ends=(0,0))); E=SW(4,37,45); cwall(E,0,E.L,9.6,[(0,.3,'s'),(.3,2.7,'v'),(2.7,3.9,'s')],2,'k_glassd','k_span','k_frame',1.5)
    # 빈 속을 막는 덩어리
    solid(.3,23.6,9.6,49.3,-1,9.2); solid(23.6,59.,9.6,36.5,-1,9.2); solid(24,59,38.02,38.12,ZP-1,ZB,2); solid(59.,73.5,9.6,40.8,-1,9.2); solid(38.3,73.6,8.8,20.6,5.,13.5); solid(57.4,73.6,20.6,36.,5.,13.5); solid(58.9,73.6,37,49.0,ZB-.05,fl(2)-.4,3)
    solid(4.6,23.6,37.2,37.6,9.6,ZB,2)
def hole_win(E,H,f):
    r=random.Random(f'{E.p0[0]:.0f}{f}')
    for h in H:
        w,ht=h[1]-h[0],h[3]-h[2]; lit=(r.choice([.8,.9,1.]),r.choice([.4,.6])) if r.random()<.4 else (0,.5); c=max(1,round(w/1.3)); slit(E,(h[0]+h[1])/2,h[2],w,round(ht,2),f,lit,cols=c,rows=[(0,ht,'v')] if ht<2 else None); nom=3.2
        put(K.room('corr',3.2,r.randrange(3)),E.mx((h[0]+h[1])/2,h[2]+Z0-1.1,-.12)@Matrix.Diagonal((max(w,1.2)/3.2,.5,1.,1)),f,'room',lit=lit)
def cope(E,a,b,z,f,mt='k_alu2'):
    K.put_run(E,f,z+Z0,a,b,lambda Lq,p,q:K.cached(('kr_cop',round(Lq,3),mt,round(p,3),round(q,3)),lambda k:k.ext([(-.36,-.02),(.02,-.02),(.026,-.05),(.034,-.05),(.036,.03),(.03,.036),(-.37,.016),(-.38,-.05),(-.36,-.05)],-Lq/2+.003,Lq/2-.003,mt,p,q)),'roof',6.,0.)
    K.put_run(E,f,z+Z0,a,b,lambda Lq,p,q:K.cached(('kr_pin',round(Lq,3),round(p,3),round(q,3)),lambda k:k.ext([(-.34,-1.25),(-.04,-1.25),(-.04,-.02),(-.34,-.02)],-Lq/2,Lq/2,'kr_lst',p,q)),'roof',6.,0.)
def portal(E,s,w,d,z,f,h=3.5,signed=True):
    """짙은 회색 금속 문틀: 두꺼운 앞테, 밑판 등, 자동문"""
    def fn(k):
        t=.55; W_=w/2+t+.55; k.at()
        for x0,x1 in((-W_,-W_+t),(W_-t,W_)):
            for j in range(3): k.cas(x0,x1,h*j/3+.004,h*(j+1)/3-.004,d,'kr_dmet',.05,.006)
            k.b(x0+.01,x1-.01,-.1,d-.04,0,h,'kr_dmet')
        n=5
        for i in range(n): k.cas(-W_+2*W_*i/n+.004,-W_+2*W_*(i+1)/n-.004,h+.004,h+.72,d,'kr_dmet',.05,.006)
        k.b(-W_+.01,W_-.01,-.1,d-.04,h,h+.71,'kr_dmet'); k.b(-W_+t,W_-t,.1,d-.1,h-.03,h-.0,'kr_sofd')
        for x in(-1.5,-.5,.5,1.5): k.add([(x+.07*math.cos(-6.283*q/12),d*.55+.07*math.sin(-6.283*q/12),h-.034) for q in range(12)],[tuple(range(12))],'k_lamp')
        for x in(-w/2-.27,w/2+.27): k.pane(x-.25,x+.25,.06,h-.05,.0,'k_glass'); k.b(x-.27,x+.27,-.06,.0,0,.06,'k_frame')
    eput(K.cached(('kr_portal',w,d,h),fn,origin=''),E,s,z,f,'panel',lg='city'); eput(K.door(w,2.5,2,0,h-.05),E,s,z,f,'bay',.08)
    if signed: sign(E,s-2.15,z+h+.22,.42,f,d)
def front():
    """남동 정문 쪽: 로비 유리, 기둥, 남쪽 돌출부, 간판 상자"""
    D='kr_dst'; E=SE(44.6,23.9,59.); L_=E.L; rows=[(0,.4,'f'),(.4,2.5,'v'),(2.5,3.9,'v'),(3.9,4.3,'s'),(4.3,5.8,'v'),(5.8,7.3,'v'),(7.3,8.5,'s')]; DO=(15.2,19.6); kw=dict(glass='k_glassd',span='k_span',cap='k_frame',w=1.46,R=[(0,99,(1.05,.42))],blinds=0,opens=0)
    cwall(E,0,DO[0],ZP,rows,1,**kw); cwall(E,DO[1],L_,ZP,rows,1,**kw); cwall(E,DO[0],DO[1],ZP+3.9,[(0,.4,'s'),(.4,1.9,'v'),(1.9,3.4,'v'),(3.4,4.6,'s')],1,**{**kw,'w':1.1}); lobbies(E,0,L_,ZP,6.2,8.2,1,k0=3); portal(E,17.4,3.4,3.2,ZP,1)
    e=E.sub(0,L_); [put(rcol(ZB-ZP,.52),at(u,48.2,ZP),1,'col') for u in(26.9,36.6,46.3,56.)]
    # 간판 상자
    z0,z1=8.7,23.2; E=SE(51.1,59.,73.85); H=[(2.2,12.3,11.5,12.6),(2.2,12.3,16.1,17.2),(2.2,12.3,20.2,21.3)]; wall(E,0,E.L,z0,z1,3,H,'kr_box',.605,1.5,dep=.22); fr=dict(vcap=None,hcap=None,blinds=.0,opens=0)
    for i,(h,li) in enumerate(zip(H,((.85,.6),(.0,.5),(.95,.5)))):
        eput(K.glazing(10.1,6,[(0,1.1,'v')],i,'k_glass',yg=-.16,**fr),E,7.25,h[2],2+i,'bay',lit=li); q=K.Kit(); q.ring(-5.05,5.05,0,1.1,.04,-.2,-.12,'k_alu2'); eput(q.mesh('kr_sfr',origin=''),E,7.25,h[2],2+i); [put(K.room('open' if i!=1 else 'meet',4.8,i),E.mx(2.2+10.1*(j+.5)/2,h[2]+Z0-1.35,.02)@Matrix.Diagonal((1.05,.9,1,1)),2+i,'room',lit=li) for j in(0,1)]
    sign(E,2.2,21.80,1.27,4,0.)
    wall(SW(59.,49.6,51.1),0,1.5,z0,z1,3,mt='kr_box'); wall(SW(59.,41.,49.6),0,8.6,z0,ZB,2,mt=D); slab(59.02,73.83,49.4,51.08,z1-.12,z1-.01,'kr_lst',None,5,'roof'); cope(SE(51.1,59,73.85),0,14.85,z1+.02,5); soff(59,73.85,41,51.1,z0,1,'kr_sofd',1)
    wall(SE(41.,59.,73.85),0,14.85,ZP-1,z0,1,[(9.5,10.5,ZP,ZP+2.2)],'kr_lst'); wall(NE(59.,41.,44.6),0,3.6,ZP,z0,1,mt='kr_dst'); slab(68.5,69.5,40.6,40.75,ZP,ZP+2.2,'kr_dmet',None,1,'panel'); [put(rcol(z0-ZP,.52),at(u,v,ZP),1,'col') for u,v in((64.2,49.7),(72.7,49.7),(72.7,42.6))]
    # 남쪽 낮은 돌출부: 비스듬히 누운 앞벽, 잔디 지붕
    zt=10.4; u1=23.9; wall(NE(u1,45.,67.6),0,22.6,ZP-1,zt,1,mt=D); E=SE(67.6,0,u1); a=math.atan2(3.5,6.4); dz=zt+.3; Ls=dz/math.cos(a); y1=dz*math.tan(a); o=wall(E,0,u1,0,Ls,1,[(3.2,15.,Ls-7.0,Ls-2.8,1.4)],'kr_lst',.6,1.5)
    TL=E.mx(u1/2,zt+Z0,0)@Matrix.Rotation(a,4,'X')@Matrix.Translation((0,0,-Ls)); o.matrix_world=TL; g=K.glazing(11.8,8,[(0,2.0,'v'),(2.0,4.2,'v')],1,'k_glassd',yg=0.,vcap=(.05,.04,'k_frame'),blinds=0,opens=0); put(g,TL@Matrix.Translation((u1/2-9.1,-1.35,Ls-7.0)),1,'bay',lit=(.9,.45)); q=K.Kit()
    for u_,sg in((0,1),(u1,-1)): x=u1/2-u_; q.add([(x,0,zt),(x,0,zt-dz),(x,y1,zt-dz)],[(0,1,2)] if sg<0 else [(2,1,0)],'kr_dst')
    put(q.mesh('kr_tri',origin=''),E.mx(u1/2,Z0,0),1); solid(.2,u1-.2,66.,67.3,-1,zt-.4,1); solid(.3,u1-.3,49,66,8.8,9.5,1); slab(.2,u1-.2,49.4,67.5,9.0,9.6,'k_roof',None,2,'roof'); green(1.4,u1-1.4,53.5,66.4,9.6,2,.35,26,6); deck(1.,u1-1.,49.9,53.,9.75,2)
    for e_,L2 in((NE(u1,45,67.6),18.),(SE(67.6,0,u1),u1),(SW(0,49.6,67.6),18.)): cope(e_,0,min(L2,e_.L),zt,2)
    [put(K.railing(3.,1.1,4),at(1.6+3.*i+1.5,66.9,9.75),2,'rail') for i in range(7)]; [put(L.tree('fringe',0),at(u,v,9.8,u),2,'tree') for i,(u,v) in enumerate(((5.5,60),(12.,62.5)))]; put(K.furniture()[1],at(16,51.4,9.75),2,'rail')
# ---------------------------------------------------------------- 코어, 중정, 옥상
def cores():
    P_='kr_pen'; zc=ZR+.0
    # 남서 코어와 이음(중정의 남서쪽)
    wall(SW(5,21,31),0,10,9.6,zc,3,[(4,4.8,fl(k)+.9,fl(k)+2.9) for k in range(4)],P_); hole_win(SW(5,21,31),[(4,4.8,fl(k)+.9,fl(k)+2.9) for k in range(4)],3); wall(SE(31,5,14),0,9,9.6,ZR,3,mt=P_); wall(NE(17.5,21,25.4),0,4.4,Z3,ZR,3,mt=P_); wall(NE(17.5,30.2,31.2),0,1.,Z3,ZR,3,mt=P_)
    for k in range(4): R=[(0,9,(.7,.5) if k%2 else (0,.5))]; cwall(NE(17.5,31.2,36.6),0,5.4,fl(k),ROWC,3+k,R=R); cwall(SW(14,31,36.6),0,5.6,fl(k),ROWC,3+k,R=R)
    soff(14,17.5,31,36.6,ZB,3); [slab(14.1,17.4,31.1,36.5,fl(k)-.35,fl(k),'k_conc',None,3+k) for k in range(4)]; solid(15.7,15.9,31.1,36.5,ZF,ZR)
    # 유리 승강기 탑
    E=NE(18.8,25.4,30.2); rows=[(q*2.05,(q+1)*2.05,'v') for q in range(11)]+[(22.55,24.,'s')]; [cwall(e,0,e.L,Z3,rows,4,'k_clear','kr_gspan','kr_gmul',1.2,blinds=0,opens=0,R=[(0,9,(.8,.6))]) for e in(E,K._side(E,0,-1.4,0,True),K._side(E,4.8,-1.4,0,False))]; slab(17.4,18.9,25.35,30.25,ZR+2.1,ZR+2.3,'k_alu2',None,7,'roof'); slab(17.0,17.3,25.4,30.2,Z3,ZR+2,'kr_white',None,3)
    for v in(26.8,28.8): put(K.cached(('kr_lift',),lambda k:(k.cb(-.55,.55,-.8,.8,0,2.5,'k_sus',.02),k.b(-.56,.56,-.6,.6,.5,2.2,'k_lamp'),[k.b(x-.03,x+.03,-.9,-.84,-14,12,'k_galv') for x in(-.5,.5)]),origin=''),at(18.1,v,fl(1) if v<28 else fl(2)+1),5,'panel',lg='city')
    # 북동 코어와 이음
    wall(SW(57,28,36.6),0,8.6,Z3,ZR,3,mt=P_); wall(NE(73.5,28,36.6),0,8.6,14.05,ZR,4,[(3.,3.8,fl(k)+.9,fl(k)+2.9) for k in(1,2,3)],P_); wall(NW(28,57,73.5),0,10.,14.05,ZR,4,mt=P_); solid(57.6,73.,28.4,37.2,Z3,ZR); wall(SW(57,21,28),0,7,Z3,ZF-.5,3,mt=P_)
    for k in range(4): R=[(0,9,(.7,.5) if k!=1 else (0,.5))]; cwall(SW(57,21,28),0,7,fl(k),ROWC,3+k,R=R); (cwall(NE(63.5,21,28),0,7,fl(k),ROWC,3+k,R=R) if k else None)
    solid(60,60.3,21,28,Z3,ZR); slab(57.1,63.4,20.9,28.1,ZR-.4,ZR,'k_roof',None,7,'roof'); slab(14.1,17.4,30.9,36.7,ZR-.4,ZR,'k_roof',None,7,'roof'); wall(NE(63.5,21,28),0,7,14.05,fl(1),3,mt=P_)
    for E,a in((SW(57,21,28),7.),(NE(63.5,21,28),7.),(NE(17.5,31.2,36.6),5.4),(SW(14,31,36.6),5.6)): wall(E,0,a,ZR-.02,ZR+1.1,7,mt='kr_white',ch=.55,pw=1.65); cope(E,0,a,ZR+1.1,7)
    # 옥탑 셋
    for (a,b,c,d,z1),H in(((5,17.5,15,31,35.4),1),((57,62.2,28,43,34.4),2),((62,73.5,28,44,36.2),3)):
        z0=ZR-.05; EE=box(a,b,c,d)
        for i,E in enumerate(EE):
            ho=[(E.L*.3,E.L*.3+1.6,z0+1.6,z0+2.7)] if i in(0,1) else [(1.2,2.2,z0+.12,z0+2.25)]; wall(E,0,E.L,z0,z1,7,ho,P_,.6,1.4,dep=.2,seed=H); h=ho[0]
            q=K.Kit(); w_=h[1]-h[0]; [q.add([(-w_/2,-.02,z+.09),(w_/2,-.02,z+.09),(w_/2,.05,z),(-w_/2,.05,z)],[(0,3,2,1),(0,1,2,3)],'k_steel') for z in np.arange(0,h[3]-h[2]-.05,.1)] if i in(0,1) else q.cb(-w_/2,w_/2,-.05,0,0,h[3]-h[2],'kr_dmet',.01); q.b(-w_/2,w_/2,-.12,-.08,0,h[3]-h[2],'k_dark'); put(q.mesh('kr_lv',origin=''),E.mx((h[0]+h[1])/2,h[2]+Z0,-.14),7,'roof'); cope(E,0,E.L,z1,7)
        slab(a+.1,b-.1,c+.1,d-.1,z1-.35,z1-.12,'kr_roofl','kr_pen',7,'roof')
    lad=K.cached(('kr_lad',),lambda k:([k.cb(x-.03,x+.03,.18,.22,0,5.8,'k_galv',.003) for x in(-.25,.25)],[k.rod((-.25,.2,.3+i*.3),(.25,.2,.3+i*.3),.012,M['k_galv'],6) for i in range(18)],[[k.rod((.38*math.cos(a),.22+.38+.38*math.sin(a),z),(.38*math.cos(b_),.22+.38+.38*math.sin(b_),z),.012,M['k_galv'],5) for a,b_ in zip(np.linspace(-.9,4.04,9),np.linspace(-.9,4.04,9)[1:])] for z in np.arange(2.3,5.8,.8)],[k.rod((.38*math.cos(a),.6+.38*math.sin(a),2.3),(.38*math.cos(a),.6+.38*math.sin(a),5.5),.01,M['k_galv'],5) for a in(0,.8,1.57,2.34,3.14)]),True,''); eput(lad,SE(44,62,73.5),3.4,ZR,7,'roof'); eput(lad,SE(31,5,17.5),9.4,ZR,7,'roof')
def duct(P_,w=.7,mt='k_galv'):
    """사각 덕트: 꺾은선을 따라 이은 상자와 이음 테"""
    q=K.Kit()
    for a,b in zip(P_,P_[1:]):
        lo=[min(a[i],b[i])-w/2 for i in range(3)]; hi=[max(a[i],b[i])+w/2 for i in range(3)]; q.cb(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],mt,.015); ax=max(range(3),key=lambda i:abs(a[i]-b[i]))
        for t in np.arange(lo[ax]+1.1,hi[ax]-.3,1.2): l2,h2=list(lo),list(hi); l2=[v-.03 for v in l2]; h2=[v+.03 for v in h2]; l2[ax],h2[ax]=t-.025,t+.025; q.cb(l2[0],h2[0],l2[1],h2[1],l2[2],h2[2],mt,.004)
    return q.mesh('kr_duct',origin='')
def roofs():
    z=ZR; f=7
    # 북서동
    green(63.2,77.4,10.3,19.8,z,f,.25,0,11,'kr_sed'); deck(57.2,62.6,9.7,20.4,z+.12,f,'v'); deck(28.4,57,9.7,12.9,z+.12,f); green(28.4,56.8,13.2,20.0,z,f,.25,0,12,'kr_sed'); deck(18.2,62.8,21.2,24.,Z3+.35,3); green(.9,4.6,10.4,20.,z,f,.25,0,13,'kr_sed'); deck(57.4,63.2,21.2,27.8,z+.12,f,'v')
    # 남동동
    green(63.4,77.4,45.1,48.4,z,f,.25,0,14,'kr_sed'); deck(54.6,56.8,37.2,49.0,z+.12,f,'v'); deck(56.8,62.8,43.4,49.,z+.12,f); deck(16.8,54.6,45.0,47.8,z+.12,f); green(17,54.3,37.5,44.7,z,f,.25,0,15,'kr_sed'); deck(10.6,16.6,37.2,49.,z+.12,f,'v'); deck(14.3,17.2,31.3,37.2,z+.12,f,'v'); put(K.vent(),at(5.4,43.5,z),f,'roof'); put(K.vent(),at(3.2,40.3,z),f,'roof')
    [put(L.bollard(),at(u,v,z+.12),f,'light',lg='city') for u,v in [(17.6+i*7.4,45.35) for i in range(6)]+[(29.+i*7.,12.6) for i in range(4)]]
    slab(4.2,7.0,45.0,47.2,z,z+.5,'kr_lst','k_glassd',f,'roof')
    pv=K.cached(('kr_pv',),lambda k:[k.at(Matrix.Rotation(math.radians(9),4,'X')) and None]+[(k.cb(-2.08+i*1.04+.01,-1.04+i*1.04-.01,-.85,.85,.30,.335,'k_pvf',.003),k.quad([(-2.08+i*1.04+.035,-.825,.3365),(-1.04+i*1.04-.035,-.825,.3365),(-1.04+i*1.04-.035,.825,.3365),(-2.08+i*1.04+.035,.825,.3365)],'k_pv',[(0,0),(6,0),(6,10),(0,10)])) for i in range(4)]+[k.cb(-2.08,2.08,y-.02,y+.02,.24,.30,'k_galv',.003) for y in(-.5,.5)]+[k.at() and None]+[k.cb(x-.03,x+.03,y-.03,y+.03,0,.27+.15*y,'k_galv',.003) for x in(-1.5,1.5) for y in(-.5,.5)],origin='')
    for i in range(15): put(pv,at(17.4+i*4.2,48.55,z),f,'pv')
    # 냉각탑과 가림막, 간판
    for i in range(3): put(K.cooling(3.,2.8,2.7),at(17.4+i*3.6,15.4,z+.1),f,'roof')
    E=box(14.1,27.,10.2,20.6); [K.screen(e,z+Z0,3.2,f,3.2,False,'k_alu',.2) for e in(E[3],E[0],E[2])]; e=E[3]; sign(e,1.2,z+1.75,1.05,f,.16)
    e=NW(9,14.1,22.4); [put(K.cached(('kr_bl',),lambda k:k.cb(-4.1,4.1,-.05,.08,0,.14,'k_alu',.004),origin=''),e.mx(4.15,z+Z0+.05+i*.28,.12),f,'roof') for i in range(5)]
    put(duct([(0,0,1.1),(4.2,0,1.1),(4.2,0,.4)]),at(68.4,45.,z),f,'roof'); put(duct([(0,0,.4),(0,0,1.5),(3.,0,1.5)],.55),at(1.5,38.3,z),f,'roof')
    r=random.Random(3)
    for u,v in((25.6,19.2),(9.5,12.),(12.,11.6),(75.8,40.5),(76.,38.6)): put(K.vent() if r.random()<.5 else K.cached(('kr_rtu',),lambda k:(k.cb(-.9,.9,-.6,.6,.15,1.35,'k_galv',.02),[k.cb(-.8+i*.2,-.65+i*.2,.6,.62,.3,1.2,'k_steel',.003) for i in range(8)],k.lathe((0,0,1.35),[(.48,0),(.48,.12),(.42,.12),(.40,.02)],M['k_steel'],20),k.cyl((0,0,1.36),.38,.02,M['k_dark'],16),[k.cb(x-.05,x+.05,-.55,.55,0,.15,'k_steel',.004) for x in(-.7,.7)]),origin=''),at(u,v,z,r.random()),f,'roof')
    for u,v,q in((64,31,36.2),(72,42,36.2),(8,17,35.4),(16,29,35.4)): put(K.mast(3.6),at(u,v,q),f,'roof')
    put(K.cached(('kr_ant',),lambda k:([k.rod((.18*math.cos(a),.18*math.sin(a),0),(.05*math.cos(a),.05*math.sin(a),5.2),.018,M['k_galv'],6) for a in(0,2.09,4.19)],[k.rod((.16*math.cos(a)*(1-i/11),.16*math.sin(a)*(1-i/11),.3+i*.5),(.16*math.cos(a+2.09)*(1-i/11),.16*math.sin(a+2.09)*(1-i/11),.55+i*.5),.008,M['k_galv'],4) for i in range(10) for a in(0,2.09,4.19)],k.rod((0,0,5.2),(0,0,7.),.012,M['k_galv'],6)),True,''),at(68.,38.,36.1),f,'roof')
    # 난간: 띠 위에 얹은 낮은 금속 난간
    for e in(SE(49.6,0,78.4),NE(78.4,36.6,49.6),NW(9,22.3,78.4),NE(78.4,9,21),SW(0,36.6,49.6),SW(0,9,21),NW(36.6,17.5,57),SE(21,17.5,57)):
        n=round(e.L/6.6); w=e.L/n; [eput(K.cached(('kr_tr',),lambda k:([k.cb(x-.018,x+.018,-.012,.012,0,.62,'k_sus',.002) for x in(-2.75,-1.65,-.55,.55,1.65,2.75)],k.rod((-3.3,0,.62),(3.3,0,.62),.022,M['k_sus'],8),k.rod((-3.3,0,.32),(3.3,0,.32),.012,M['k_sus'],6)),True,''),e,w*(i+.5),ZT+1.6,7,'rail',-.14,w/6.6) for i in range(n)]
def court():
    z=Z3; slab(17.5,57,21,36.6,z-.4,z,'k_pave',None,2,'slab'); [put(K.furniture()[i%3],at(u,v,z+(.35 if v<24 else 0),u),2,'rail') for i,(u,v) in enumerate(((24,22.6),(30,22.6),(37,22.6),(44,22.6),(51,22.6),(27,31),(34,33),(48,32)))]
    green(39,46,29,34.4,z,2,.4,9,21); green(21.5,24.,31.,36.,z,2,.4,4,22); [put(L.tree('fringe',0),at(u,v,z+.3,u)@Matrix.Scale(.72,4),2,'tree') for i,(u,v) in enumerate(((41,31.6),(44.4,32.2),(22.8,33.4)))]; [put(L.plant('reed',0,.5,1.5),at(19.2,25.8+i*.8,z,i),2,'tree') for i in range(6)]
# ---------------------------------------------------------------- 땅과 바깥 공간
V0,V1=64.,121.                                                 # 광장이 오르기 시작하는 곳, 앞 도로 보도
PLZ=lambda v:ZP+.052*max(v-V0,0.)                              # 광장 높이(z)
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0.),1.))
ROADE=lambda u:float(np.interp(u,(-12,0,10,20,30,40,60,90,100),(6.55,7.5,8.3,9.1,9.55,9.95,10.3,10.25,10.))-Z0)      # 남동 도로 보도
ROADW=lambda v:float(np.interp(v,(-20,40,60,80,100,110,121),(2.3,2.45,2.75,3.4,4.65,5.4,6.55))-Z0)                    # 남서 도로 보도
def T_(u,v): return area.h(*W(u,v))-Z0
UE=lambda v:float(np.interp(v,(-38.7,-7.7,36.2,76.,119.7),(86.6,92.,99.3,106.1,113.5)))-.35      # 북동 경계(조세재정연구원 부지와 닿는 선)
_WK=[]
def WK(v):
    """북동 보행로 바닥 높이: 지형을 길게 고른 것"""
    if not _WK: q=np.arange(-40,141,4.); h=np.array([max(T_(UE(x)-d,x) for d in(.5,2.,4.))+.16 for x in q]); k=np.array([1,2,3,2,1])/9.; g=np.convolve(np.pad(h,2,'edge'),k,'valid'); _WK.extend([q,np.maximum(g,h-.05)])
    return float(np.interp(v,_WK[0],_WK[1]))
def S(u,v):
    """마당의 땅 높이(이 파일의 z)"""
    if(v>=49 and u>=23.9) or(v>=40 and 23.9<=u<=73.9):
        z=PLZ(v)
        if v>116.5: z+=(ROADE(u)-z)*sm(v,116.5,V1)
    elif v>=60:                                                # 남쪽 모서리의 잔디 비탈
        a=ROADW(v); t=min(max((u+11.5)/35.4,0),1); z=a+(PLZ(v)-a)*(t if v>75 else t*sm(v,58,75) if u<0 else t*(.35+.65*sm(v,60,75))); z+=(ROADE(u)-z)*sm(v,112,V1)
    elif u<0: z=ROADW(v)*(-u/11.5)
    elif u>73.8: z=ZP*sm(v,10,40.5)
    else: z=0.
    if u>84: a=86+8*sm(v,66,76); e=UE(v)-4.6; z+=(WK(v)-z)*sm(u,min(a,e-4),e)
    if v<-13.5 and not 20.4<u<33.6: z+=(T_(u,v)+.12-z)*sm(-v,13.5,20.)
    if 86<u<UE(v)-4.6 or(u<23.9 and v>66) or u<-.5: z=max(z,T_(u,v)+.10)
    return z
PAVED=[]
def tilt(u,v,e=1.):
    """그 자리 땅의 기울기만큼 눕히는 회전(물체 행렬은 전단을 담지 못한다)"""
    gx=(S(u+e,v)-S(u-e,v))/2/e; gy=(S(u,v-e)-S(u,v+e))/2/e; return Vector((0,0,1)).rotation_difference(Vector((-gx,-gy,1)).normalized()).to_matrix().to_4x4()@Matrix.Diagonal((math.hypot(1,gx),math.hypot(1,gy),1,1))
def P(me,s,t,z=0.,rot=0.,k='land',u=None,sc=1.,lg=None,mx=None):
    """land.py 의 배치 함수를 이 부지 좌표로 바꾼 것. 바닥은 땅의 기울기를 따라 눕힌다"""
    v=-t
    if FLAT is not None: m=FR@Matrix.Translation((s,t,z+FLAT+Z0))
    elif k=='land':                                            # 조각의 실제 가운데에서 높이와 기울기를 읽는다
        a=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',a); c=a.reshape(-1,3).mean(0); c=RZ(rot)@Vector((c[0],c[1],0)); m=FR@Matrix.Translation((s+c.x,t+c.y,z+S(s+c.x,v-c.y)+Z0))@tilt(s+c.x,v-c.y)@Matrix.Translation((-c.x,-c.y,0))
    else: m=FR@Matrix.Translation((s,t,z+S(s,v)+Z0))
    m=m@Matrix.Rotation(rot,4,'Z')
    if mx is not None: m=m@mx
    if lg is None and any(q and q.name.split('.')[0] in('l_lens','l_lampw','l_upl') for q in me.materials): lg='city'
    if sc!=1: m=m@(Matrix.Scale(sc,4) if not isinstance(sc,tuple) else Matrix.Diagonal((*sc,1)))
    return K.put(me,m,B,0,k,.5 if u is None else u,lg=lg)
FLAT=None; RZ=L.RZ
class Site:
    """land.py 의 함수들을 이 부지에서 쓰는 동안만 배치 함수를 바꿔 끼운다"""
    def __enter__(s): s.o=(L.P,L.footst,L.clear_of,list(L.TURF)); s.pl=L.plant; L.plant=lambda k,v=0,*a:s.pl(k,0 if k=='hedge' else v,*a); L.P=P; L.footst=lambda:{}; L.clear_of=lambda *a,**k:True
    def __exit__(s,*a): L.plant=s.pl; L.P,L.footst,L.clear_of=s.o[:3]; L.TURF[:]=s.o[3]
R_=lambda u0,u1,v0,v1:rect(u0,u1,v0,v1)
def base():
    """마당 전체의 흙과 잔디 바탕(1.5 m 격자). 포장 밑은 6 cm 낮다"""
    us=np.r_[np.arange(-11.5,84,1.5),84.+np.linspace(0,1,15)]; q0=len(us)-15; vs=np.r_[np.arange(-20.,121,1.5),121.]; V=[];F=[];mi=[]
    for v in vs:
        for i,u in enumerate(us):
            if i>=q0: u=84.+(u-84.)*(UE(v)-84.)
            V.append((u,-v,S(u,v)-(.07 if any(a<=u<=b and c<=v<=d for a,b,c,d in PAVED) or(u>UE(v)-4.4 and -15<v<117) else 0.)))
    n=len(us)
    for j in range(len(vs)-1):
        for i in range(n-1):
            u,v=(us[i]+us[i+1])/2,(vs[j]+vs[j+1])/2
            if i<q0 and((1<u<73 and 1<v<43) or(1<u<22.5 and 40<v<66)): continue
            F.append((j*n+i,(j+1)*n+i,(j+1)*n+i+1,j*n+i+1)); mi.append(0)
    ring=[j*n for j in range(len(vs))]+[(len(vs)-1)*n+i for i in range(1,n)]+[j*n+n-1 for j in range(len(vs)-2,-1,-1)]+[i for i in range(n-2,0,-1)]; q=len(V); V+=[(V[i][0],V[i][1],V[i][2]-5.) for i in ring]; m=len(ring)
    for a in range(m): b=(a+1)%m; F.append((ring[a],q+a,q+b,ring[b])); mi.append(1)
    me=bpy.data.meshes.new('kr_base'); me.from_pydata(V,[],F); me.materials.append(M['kr_lawn']); me.materials.append(M['l_soil']); me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',[x==0 for x in mi]); me.update(); put(me,FR@Matrix.Translation((0,0,Z0)),0,'land')
def cars(spots):
    """세워 둔 차(life.py 의 차 모형을 함께 쓴다)"""
    import life; V=life._veh(); r=random.Random(12)
    for i,(u,v,a) in enumerate(spots):
        kd,var=(('ksedan',0),('ksuv',0),('kev',0))[i%3]; d=V.make(kd,var); c,mt=life.PAINT[('white','gray','silver','black','white','dark','pearl','white','navy')[i%9]]; m=FR@Matrix.Translation((u,-v,S(u,v)+Z0+.01))@tilt(u,v)@Matrix.Rotation(a+r.uniform(-.02,.02),4,'Z')
        o=K.put(d.body,m,B,0,'car',.5,lg='city'); o.color=(*c,0.); o['metal']=mt; o['dirt']=.2
        for q in o.material_slots:                                                          # 세워 둔 차는 등을 끈다(메시는 그대로, 이 물체의 재질만 바꾼다)
            m0=q.material; p=next((x for x in m0.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None) if m0 and m0.node_tree else None
            if p and(p.inputs['Emission Strength'].default_value>0 or p.inputs['Emission Strength'].is_linked): q.link='OBJECT'; q.material=M['kr_vtail' if 'tail' in m0.name or 'stop' in m0.name else 'kr_vind' if 'ind' in m0.name else 'kr_dmet' if 'dash' in m0.name else 'kr_voff']
        if d.wheel:
            for q in((d.axF,d.track,0),(d.axF,-d.track,math.pi)): K.put(d.wheel,m@Matrix.Translation((q[0],q[1],d.r))@Matrix.Rotation(q[2],4,'Z'),B,0,'car',.5,lg='city')
            K.put(d.axle,m@Matrix.Translation((d.axR,0,d.r)),B,0,'car',.5,lg='city')
def site():
    global FLAT
    r=random.Random(8); rk=np.random.RandomState
    PAVED[:]=[(24.,47.5,49.7,117.),(47.5,86.,49.7,112.),(74.,86.,41.,52.),(59.,74.,41.,52.),(86.3,93.5,96.,121.),(20.5,33.5,-20,0),(0,73.8,-3.4,0),(-11.5,0.,-4.,0.),(24,59,44.7,50)]
    base()
    stripe=lambda S_,T_,I,J,rs:np.where(J%7==0,'M',np.where(rs.rand(len(S_))<.14,'W','L'))              # 밝은 화강석에 가는 짙은 줄
    warm=lambda S_,T_,I,J,rs:np.array(['kr0','kr1','kr2','kr3'])[(rs.rand(len(S_))**1.4*4).astype(int)]; L.PCOL.update({f'kr{i}':np.array(hexc(c)[:3]) for i,c in enumerate(('#918b80','#877f74','#9a9387','#7d786f'))})
    with Site():
        # 남동 광장
        for a,b in((49.6,64.),(64.,116.4)): L.pave(R_(24.,47.,a,b),stripe,.8,.4,0.,0.,.0)
        L.pave(R_(24.,59.,44.7,49.6),stripe,.8,.4,0.,0.,.0); L.pave(R_(47.,86.,49.6,61.),warm,.2,.4,.5,0.,.0,seed=1)
        L.pave(R_(59.,73.8,41.,49.6),warm,.2,.4,.5,0.,.0,seed=2); L.pave(R_(73.8,85.8,42.,49.6),warm,.2,.4,.5,0.,.0,seed=2)
        for q in([(23.9,-72.),(23.9,-116.45)],[(23.9,-116.45),(47.3,-116.45)]): L.curb(q,.16,.03,closed=False)
        # 주차장: 통로(블록)와 주차 칸(잔디 블록)
        ais=((54.,60.2),(72.2,78.4)); [L.pave(R_(a,b,61.,64.),warm,.2,.4,.5,0.,.0,seed=3) for a,b in ais]; [L.pave(R_(a,b,64.,106.),warm,.2,.4,.5,0.,.0,seed=3) for a,b in ais]; L.pave(R_(48.8,86.,106.,112.),warm,.2,.4,.5,0.,.0,seed=4); L.pave(R_(86.,93.2,99.,112.),warm,.2,.4,.5,0.,.0,seed=5); L.pave(R_(86.8,93.2,112.,121.),warm,.2,.4,.5,0.,.0,seed=5)
        rows=((48.8,54.,64.4,103.4,-1),(60.2,65.2,64.4,103.4,1),(67.2,72.2,64.4,103.4,-1),(78.4,83.6,64.4,103.4,1)); spots=[]
        for a,b,c,d,sg in rows:
            L.flat(R_(a,b,c-3.4,d+2.6),'kr_lawn',-.005,8.); n=round((d-c)/2.6)
            for i in range(n+1):
                v=c+(d-c)*i/n
                if i<n: P(gblock(sg),(a+b)/2,-(v+1.3),.004,0.,'land'); spots.append(((a+b)/2+.15*sg,v+1.3,0. if sg>0 else math.pi))
            for e0,e1 in((c-3.4,c),(d,d+2.6)):
                L.curb(R_(a+.1,b-.1,e0+.1,e1-.1),.15,.12); [L.hedge([(a+.45,-q),(b-.45,-q)],1.15,.42,seed=int(q)) for q in np.arange(e0+.85,e1-.6,1.)]; [P(cone(),a+q,-(e0+e1)/2,.0,q*3+e0,'tree',sc=r.uniform(.85,1.1)) for q in(1.4,3.6)]
        L.curb(R_(65.3,67.1,61.2,105.8),.15,.12); [P(L.plant('azalea',r.randrange(2),.55,.62),66.2+r.uniform(-.45,.45),-v,.02,r.random()*6,'tree',sc=r.uniform(.8,1.1)) for v in np.arange(62.,105.4,1.0)]
        L.hedge([(47.9,-62.),(47.9,-116.)],.8,.75); L.hedge([(48.6,-113.6),(85.6,-113.6)],.8,.7,seed=2); L.hedge([(84.9,-62.),(84.9,-105.)],.8,.8,seed=3); L.curb(R_(47.2,48.7,61.4,116.4),.15,.12)
        ar=K.cached(('kr_arr',),lambda k:k.add([(x,y,.0) for x,y in((-1.7,-.09),(.3,-.09),(.3,-.42),(1.7,0.),(.3,.42),(.3,.09),(-1.7,.09))],[tuple(range(7))],'kr_line'),origin='')
        for u,v,a in((55.9,72.,-1.57),(58.4,90.,1.57),(73.9,72.,-1.57),(76.8,90.,1.57),(66.,109.,0.),(90.,104.,1.57)): P(ar,u,-v,.012,a,'land')
        r.shuffle(spots); cars([q for q in spots if q[1]<100][:16]+[(63.6,46.4,math.pi/2),(67.4,46.4,-math.pi/2)])
        # 광장의 나무 화분, 꽃 화분, 볼라드, 가로등, 의자, 깃대
        for u,v in((27.6,57.),(27.6,66.),(27.6,75.),(43.6,66.),(43.6,75.),(43.6,84.),(27.6,93.),(43.6,102.),(27.6,102.)): P(planter(),u,-v,.0,0.,'rail'); P(L.tree('zelkova' if v%2 else 'fringe',0),u,-v,.52,v,'tree',sc=.72); P(L.prop(),u,-v,.5,v,'tree',sc=.72)
        for i in range(9): P(pot(i%3),35.5,-(58.+i*6.2),.0,i,'rail'); 
        for i in range(6): P(pot(3),25.6+i*9.4*.5 if i<3 else 50.4+(i-3)*3.4,-(51.6),.0,0,'rail')
        [P(L.bollard(),49.5+i*2.0,-50.2,.0,0.,'light') for i in range(5)]
        for u,v,g in((24.9,54.,0),(46.4,60.,math.pi),(46.4,78.,math.pi),(46.4,96.,math.pi),(24.9,84.,0),(66.2,63.6,0),(66.2,84.,0),(66.2,104.,0),(85.6,74.,math.pi),(85.6,94.,math.pi),(86.2,55.,math.pi)): P(plamp(),u,-v,.0,g,'light',lg='city')
        for i in range(3): P(flag(i),25.4+i*2.1,-112.4,.0,.4,'rail')
        for v in(70.5,88.,97.5): P(L.flatbench(),31.5,-v,.0,1.57,'rail'); P(L.flatbench(),39.5,-v-2,.0,1.57,'rail')
        P(L.bin_(),46.,-56.,.0,0.,'rail'); P(L.pylon(),36.4,-53.4,.0,.0,'rail'); L.drain(24.,-49.9,59.,-49.9)
        # 남쪽 모서리: 비스듬한 화단 띠
        for i in range(5):
            u0=-6+i*5.6; A=[(u0,-(77+i*1.2)),(u0+2.6,-(77+i*1.2)),(u0+7.6,-(108-i*.8)),(u0+5.6,-(109-i*.8))]
            if A[2][0]>23.4: A=[(min(p[0],23.2),p[1]) for p in A]
            for q in L.poisson(A,1.05,i,.3,90): P(L.plant('azaler' if i%2 else 'azalea',0 if i%2 else r.randrange(2),.55,.56 if i%2 else .62),q[0],q[1],-.02,r.random()*6,'tree',sc=r.uniform(1.,1.4))
            [P(K.cached(('kr_low',),lambda k:[k.cb(-1.55+i*1.55+.004,i*1.55-.004,-.11,.11,-.5,.40,'l_gl',.008) for i in(0,1)],origin=''),A[1][0]+.25+(A[2][0]-A[1][0])*t,A[1][1]+(A[2][1]-A[1][1])*t,.0,math.atan2(A[2][1]-A[1][1],A[2][0]-A[1][0]),'rail') for t in np.linspace(.05,.95,10)]
        # 북서 앞마당
        FLAT=0.; L.pave(R_(20.6,33.4,-20.,-3.),stripe,.8,.4,0.,0.,.0); L.pave(R_(.2,73.6,-3.2,.0),stripe,.8,.4,0.,0.,.0); L.pave(R_(38.2,73.6,.0,2.),stripe,.8,.4,0.,0.,.0); FLAT=None
        for a,b in((1.,20.2),(33.8,72.)): L.curb(R_(a,b,-13.2,-3.5),.15,.10); L.hedge([(max(a,15.)+.4,14.9),(b-.6,14.9)],.8,.7,seed=5)
        for u,v in((17.6,-15.),(17.6,-9.5),(36.4,-15.),(36.4,-9.5)): P(L.backbench(),u,-v,.02,1.57 if u<27 else -1.57,'rail')
        # 북서 도로에서 올라오는 계단
        FLAT=0.; P(K.cached(('kr_lip',),lambda k:[(k.cb(-6.4+i*1.6+.004,-4.8+i*1.6-.004,-.45,.02,-.045,.003,'l_gl',.006),k.cb(-6.4+i*1.6+.004,-4.8+i*1.6-.004,-.40,-.02,-.6,-.046,'l_gbr',.003)) for i in range(8)],origin=''),27.,20.,.0,0.,'rail'); FLAT=None
        [P(K.cached(('kr_step',),lambda k:[(k.cb(-4.+i*1.6+.004,-2.4+i*1.6-.004,-.05+j*.31,.38+j*.31,-.045-j*.155,-j*.155,'l_gl',.006),k.cb(-4.+i*1.6+.004,-2.4+i*1.6-.004,.02+j*.31,.30+j*.31,-.175-j*.155,-.046-j*.155,'l_gbr',.003)) for i in range(5) for j in range(5)],origin=''),27.,20.+.31*5*i,-.155*(5*i+1),0.,'rail') for i in range(10)]
        FLAT=0.; [P(K.cached(('kr_chk',),lambda k:k.ext([(0,.35),(-15.8,.35-7.9),(-15.8,-1.6-7.9),(0,-2.6)],-.18,.18,'l_gm'),origin=''),u,20.,.0,math.pi,'rail') for u in(22.82,31.18)]; [L.rail((u,20.),(u,35.6),None,.35,-7.45) for u in(22.82,31.18)]; L.rail((27.,20.2),(27.,35.6),None,0.,-7.65)
        for a,b in((20.4,22.65),(31.35,33.6)): e=K.Edge(W(b,-20.),W(a,-20.),B); wall(e,0,e.L,-2.6,.35,0,mt='kr_dst',ch=.55,pw=1.3); cope(e,0,e.L,.35,0); L.rail((a,19.85),(b,19.85),None,.35,.35)
        for u in(20.55,33.45): L.rail((u,14.),(u,19.85),None,.35,.35)
        FLAT=None
        # 문패석: 서쪽 모서리의 낮은 돌벽
        e=K.Edge(W(14.,-14.),W(1.,-14.),B); wall(e,0,e.L,-1.2,1.0,0,mt='kr_dst',ch=.55,pw=1.3); wall(K.Edge(W(1.,-13.5),W(14.,-13.5),B),0,13.,-1.2,1.,0,mt='kr_dst',ch=.55,pw=1.3); slab(1.,14.,-14.02,-13.48,.98,1.05,'l_gl'); sign(e,3.6,.28,.82,0,.02)
        for e in(K.Edge(W(33.6,-13.5),W(33.6,-20.),B),K.Edge(W(20.4,-20.),W(20.4,-13.5),B)): wall(e,0,e.L,-2.6,.35,0,mt='kr_dst',ch=.55,pw=1.3); cope(e,0,e.L,.35,0)
        # 나무
        TR=[('pine',a,b,s) for a,b,s in((4.,-13.,1.25),(8.5,-16.,1.4),(12.4,-11.5,1.2),(-4.5,-15.,1.35),(-6.,-8.,1.2),(-3.,2.,1.3),(-7.4,10.,1.2),(16.,-16.6,1.1),(80.,14.,1.3),(83.5,22.,1.2),(79.,30.,1.25),(87.,33.,1.35),(84.,42.,1.15),(88.5,48.,1.3),(80.5,4.,1.2),(88.,10.,1.3),(90.,24.,1.2),(89.5,58.,1.3),(91.,66.,1.15),(89.,76.,1.25),(88.6,86.,1.2))]
        TR+=[('fringe',a,b,s) for a,b,s in((16.4,-6.,.9),(16.4,-12.6,.9),(37.4,-6.4,.95),(37.4,-12.6,.95),(44.,-15.,1.),(52.,-15.6,1.),(60.,-15.,.95),(68.,-15.6,1.),(-6.5,20.,1.),(-6.5,29.,1.),(-6.5,38.,1.),(-6.5,47.,1.),(-6.5,56.,1.),(-6.8,66.,1.))]
        TR+=[('zelkova',a,b,s) for a,b,s in((66.2,72.,.50),(66.2,81.,.46),(66.2,90.,.52),(66.2,99.,.48),(51.4,-0.,0),(85.,67.,.9),(85.2,80.,.9),(51.,115.6,.9),(59.,115.6,.9),(67.,115.6,.95),(75.,115.6,.9),(83.,115.6,.9),(3.,115.,1.),(12.,116.,1.),(-7.,84.,.95),(-7.,96.,1.),(-6.6,107.,1.)) if s]
        TR+=[('maple',a,b,s) for a,b,s in((2.5,82.,1.),(9.5,95.,1.05),(16.,84.,1.),(19.,104.,1.),(7.,107.,1.))]+[('bansong',a,b,s) for a,b,s in((14.4,-7.6,1.),(39.8,-9.,1.05),(42.,-6.4,.9),(5.,-6.4,1.),(10.,-6.6,.9),(76.6,46.8,1.))]
        for i,(kd,u,v,sc) in enumerate(TR):
            P(L.plant('azalea',i%2,.55,.62) if kd=='bansong' else L.tree('fringe' if kd=='maple' else kd,0),u,-v,-.02,r.random()*6.28,'tree',sc=(2.3 if kd=='bansong' else 1.)*sc*r.uniform(.94,1.06))
            if kd=='pine' and v<12 and i%2 or kd=='fringe' and v<0: P(L.prop(),u,-v,0.,i,'tree',sc=1.)
        for i,(u,v,a,n) in enumerate(((78.5,14.,1.2,9),(89.5,20.,1.3,10),(92.,36.,1.35,10),(89.6,52.,1.5,9),(93.8,66.,1.4,10),(89.,82.,1.5,10),(95.6,86.,1.35,9),(99.,101.,1.4,8),(87.9,99.,1.57,22),(91.2,90.,1.2,12),(-6.2,14.,1.57,9),(-6.4,42.,1.57,9))):      # 한 줄로 늘어진 무리
            for j in range(n):
                t=(j//2-(n/2-1)/2)*1.05; w=(j%2-.5)*.95; P(L.plant('azaler' if i%4==3 else 'azalea',0 if i%4==3 else j%2,.55,.56 if i%4==3 else .62),u+t*math.cos(a)-w*math.sin(a)+r.uniform(-.15,.15),-(v+t*math.sin(a)+w*math.cos(a)),-.03,r.random()*6,'tree',sc=r.uniform(1.05,1.45))
        for a,b in((-15.,20.),(20.,60.),(60.,117.)): L.pave([(UE(b)-4.,-b),(UE(b)-.4,-b),(UE(a)-.4,-a),(UE(a)-4.,-a)],lambda S_,T_,I,J,rs:np.where((np.abs(J)//4)%3==0,'M',np.where(rs.rand(len(S_))<.3,'W','L')),.9,.45,.5,.165,.0,patch=4.,seed=9)
        L.hedge([(UE(v)-4.7,-v) for v in(96.,70.,40.,10.,-12.)],.7,.6,seed=7); [P(plamp(),UE(v)-4.5,-v,.0,0.,'light',lg='city') for v in(8.,34.,60.,86.)]
        for i,(u,v) in enumerate(((93.,40.),(95.,52.),(96.4,64.),(97.4,78.),(98.6,90.),(91.4,16.),(92.6,28.),(99.5,102.),(101.,112.),(78.,22.),(76.8,36.),(90.6,70.),(87.6,63.),(94.6,71.),(92.6,59.),(96.8,95.),(94.6,84.),(94.2,46.),(88.4,38.))): P(L.tree('pine' if i%3 else 'zelkova',0),u,-v,-.02,i*1.3,'tree',sc=(1.3 if i%3 else .95)*r.uniform(.9,1.1))
        tf=L.plant('turf',0,3.); [P(tf,u,-v,-.012,(i%2)*math.pi) for v in np.arange(83.,115.,2.95) for i,u in enumerate(np.arange(86.6,UE(v)-7.6,2.95)) if not(v>97 and u<95.2)]      # 대표 구도 앞쪽 잔디에만 풀잎
        ramp()
def gblock(sg):
    """잔디 블록 한 칸(2.6 x 5): 콘크리트 격자 사이로 풀이 보인다"""
    def fn(k):
        for i in range(12):
            for j in range(6): x,y=-2.4+i*.4+.2,-1.2+j*.4+.2; [k.b(x+a-.04,x+a+.04,y-.196,y+.196,-.05,0,'kr_gblock') for a in(-.155,.155)]; [k.b(x-.115,x+.115,y+b-.04,y+b+.04,-.05,-.001,'kr_gblock') for b in(-.155,.155)]
        k.cb(-2.45,2.45,-1.35,-1.25,-.05,.012,'l_line',.003); k.cb(-2.45,2.45,1.25,1.35,-.05,.012,'l_line',.003); [k.cb(sg*1.9-.07,sg*1.9+.07,y-.28,y+.28,0,.11,'l_dgr',.02) for y in(-.55,.55)]
    return K.cached(('kr_gblk',sg),fn,origin='')
def cone():
    """고깔 모양 상록수(높이 약 3 m)"""
    def fn(k):
        rs=random.Random(5); k.lathe((0,0,0),[(.05,0),(.05,.3),(.52,.32),(.36,1.3),(.0,2.7)],M['l_core'],9)
        for i in range(5200):
            h=rs.random()**1.25; rr=(.78*(1-h)**.85+.03)*(1+.10*math.sin(h*23+i%7))*rs.uniform(.82,1.04); a=rs.random()*6.283; c=Vector((rr*math.cos(a),rr*math.sin(a),.16+h*2.95)); d=Vector((math.cos(a)*.55,math.sin(a)*.55,rs.uniform(.5,1.3))).normalized()*rs.uniform(.05,.085); w=d.cross(Vector((rs.uniform(-1,1),rs.uniform(-1,1),rs.uniform(-1,1)))).normalized()*.018; k.quad([c-d*.3,c+w+d*.3,c+d,c-w+d*.3],'l_leaf')
    return K.cached(('kr_cone',),fn,False,'')
def planter(): return K.cached(('kr_plt',),lambda k:([k.cb(*q,0,.52,'l_gd',.01) for q in((-1.05,1.05,-1.05,-.93),(-1.05,1.05,.93,1.05),(-1.05,-.93,-.93,.93),(.93,1.05,-.93,.93))],k.b(-.94,.94,-.94,.94,.1,.46,'l_soil')),origin='')
def pot(v):
    """꽃 화분: 납작한 콘크리트 그릇(0~2), 키 큰 상록수 화분(3)"""
    def fn(k):
        rs=random.Random(v); big=v==3; R,H=(.55,.62) if big else (.62,.42)
        if big: k.cb(-R,R,-R,R,0,H,'k_copper',.012)
        else: k.lathe((0,0,0),[(.36,0),(.42,.03),(R,H-.05),(R,H),(R-.06,H),(R-.08,H-.06),(.0,H-.06)],M['l_gd'],24)
        cols=['l_leaf','l_azal'] if big else ['l_leaf',['kr_fl0','kr_fl1','kr_fl2'][v]]
        for i in range(520 if big else 260):
            if big: h=rs.random()**.8; rr=(.46*(1-h)+.03)*math.sqrt(rs.uniform(.4,1)); a=rs.random()*6.283; c=Vector((rr*math.cos(a),rr*math.sin(a),H+h*1.9)); s=.085
            else: a=rs.random()*6.283; rr=(R-.02)*math.sqrt(rs.random()); c=Vector((rr*math.cos(a),rr*math.sin(a),H+rs.uniform(.0,.16)+.16*(1-(rr/R)**2))); s=.055
            u=Vector((math.cos(a),math.sin(a),rs.uniform(-.2,1.))).normalized()*s; w=u.orthogonal().normalized()*s*.5; k.quad([c-u,c-w,c+u,c+w],cols[0 if big or rs.random()<.45 else 1])
    for n,c in(('kr_fl0','#d8a02c'),('kr_fl1','#c8562e'),('kr_fl2','#c94f7a')): mat(n,c,.6)
    return K.cached(('kr_pot',v),fn,False,'')
def plamp():
    """광장등: 가는 기둥 아래쪽을 감싼 빛나는 관, 위는 뒤집힌 고깔 갓"""
    return K.cached(('kr_plamp',),lambda k:(k.lathe((0,0,0),[(.16,0),(.16,.02),(.06,.05),(.04,1.9),(.035,3.9),(.04,4.0),(.10,4.1),(.12,4.35)],M['k_galv'],16),k.lathe((0,0,4.35),[(.0,0),(.10,0),(.12,.10),(.14,.20),(.0,.20)],M['l_lampw'],16),k.lathe((0,0,4.52),[(.14,.0),(.36,.22),(.38,.24),(.36,.26),(.0,.20)],M['k_galv'],20),[k.rod((.13*math.cos(a),.13*math.sin(a),1.9),(.13*math.cos(a),.13*math.sin(a),3.7),.011,M['k_sus'],6) for a in(.5,2.1,3.7,5.2)],k.lathe((0,0,2.),[(.045,0),(.048,.02),(.048,1.55),(.045,1.57)],M['kr_tube'],14)),True,'')
def flag(i):
    def fn(k):
        k.lathe((0,0,0),[(.2,0),(.2,.05),(.07,.08),(.065,3.),(.04,9.8),(.0,9.82)],M['k_sus'],16); k.sph((0,0,9.9),.09,M['k_sus'],8); n=10; w,h=1.8,1.2
        V=[(.05+w*a/n,.10*math.sin(a*.9+i)*a/n+.0,9.5-h*b/4-.22*(a/n)**1.6) for a in range(n+1) for b in range(5)]; k.add(V,[(a*5+b,a*5+b+1,(a+1)*5+b+1,(a+1)*5+b) for a in range(n) for b in range(4)],['kr_flagw','kr_flagb','kr_flagg'][i])
    for n,c in(('kr_flagw','#ecebe6'),('kr_flagb','#3b6ea8'),('kr_flagg','#6fae3a')): mat(n,c,.7)
    return K.cached(('kr_flag',i),fn,True,'')
def ramp():
    """주차장 북쪽 모퉁이의 부채꼴 금속 지붕(지하 주차장 경사로)"""
    def fn(k):
        n=16
        for i in range(n):
            a,b=[math.radians(8+70*t/n) for t in(i,i+1)]; r0,r1=9.6,15.2; P=lambda r,a,z:(r*math.cos(a),r*math.sin(a),z); g=.0025
            k.add([P(r0,a+g,3.0),P(r1,a+g,2.5),P(r1,b-g,2.5),P(r0,b-g,3.0),P(r0,a+g,2.94),P(r1,a+g,2.44),P(r1,b-g,2.44),P(r0,b-g,2.94)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(3,2,6,7),(1,5,6,2),(0,3,7,4)],'l_seamm')
            m=[P(r,a,z) for r,z in((r0,3.0),(r1,2.5))]; k.rod((m[0][0],m[0][1],m[0][2]+.03),(m[1][0],m[1][1],m[1][2]+.03),.025,M['l_seamm'],6)
            for r,h in((r0,2.94),(r1,2.44)): (k.rod(P(r-.1 if r==r1 else r+.1,a,-.3),P(r-.1 if r==r1 else r+.1,a,h),.045,M['kr_dmet'],8) if i%2==0 else 0); q=[P(r,a,-.6),P(r,b,-.6),P(r,b,.75),P(r,a,.75)]; k.add(q+[tuple(v*(1+.2/r) if j<2 else v for j,v in enumerate(p)) for p in q],[(0,1,2,3),(7,6,5,4),(3,2,6,7)],'l_gl')
    P(K.cached(('kr_ramp',),fn,False,''),76.4,-56.8,.0,0.,'rail')
# ================================================================ 조립
def cam(u,v,z): p=W(u,v); return (*p,z+Z0)
LOT=[W(u,v) for u,v in((-11.5,-20.),(-11.5,121.),(UE(121.),121.),(UE(76.),76.),(UE(36.),36.),(UE(-7.7),-7.7),(UE(-20.),-20.))]      # 이 파일이 땅을 덮는 범위(월드). 배경의 나무·풀·길은 이 안을 비운다
STOP=(cam(98.,117.,14.5),cam(45.,42.,14.2),27.)
def clear_lot():
    """먼저 놓인 배경 나무(sur_wood 의 점 인스턴스) 가운데 이 부지 안에 선 것을 땅 밑으로 치운다"""
    k=0
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.name.startswith('Wood_') or 'tm' not in o.data.attributes: continue
        n=len(o.data.vertices); c=np.empty(n*3,'f4'); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); near=np.nonzero(np.hypot(c[:,0]-LOT[0][0],c[:,1]-LOT[0][1])<220)[0]
        if not len(near): continue
        i=near[L.pip(c[near,0].astype(float),c[near,1].astype(float),[tuple(p) for p in LOT])]
        if not len(i): continue
        A=o.data.attributes['tm'].data; m=np.empty(n*16,'f4'); A.foreach_get('value',m); m=m.reshape(n,16); m[i]=0; m[i,0]=m[i,5]=m[i,10]=1e-3; m[i,12:15]=c[i]; m[i,14]=-60; m[i,15]=1; A.foreach_set('value',m.ravel()); o.data.update(); k+=len(i)
    if k: print('   krihs 부지 안 배경 나무 치움',k,flush=True)
def build(open_floors=()):
    if area.Hg is None: area.ground()
    os.makedirs(CACHE+'/rooms',exist_ok=True); mats(); clear_lot(); n=len(bpy.data.objects); part=(os.environ.get('KR') or 'sbar,nbar,podium,front,cores,roofs,court,site').split(',')
    import time
    for q in part: t=time.time(); globals()[q](); print('   krihs',q,round(time.time()-t,1),'초',len(bpy.data.objects)-n,flush=True)
