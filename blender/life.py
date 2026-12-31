"""사람과 차.  build() 로 놓고 animate(t) 로 움직인다
===============================================================================
[쓰는 법]
  import life; life.build()              # land.build() 다음에 부른다(주차 칸 land.STALLS 와 잔디 높이 land.H 를 쓴다. 없으면 같은 값을 스스로 만든다)
  life.animate(t)                        # t 초의 모습. 8초마다 처음으로 돌아온다: animate(0)==animate(8). 프레임마다 W4.aim 앞뒤 아무 때나 부르면 된다
  life.animate(t,p)                      # p<1: 조립 모션 도중. 나타나는 순서와 방식은 assemble.py 의 person, car 와 같다(이때는 Assembly.pose 에 'life' 를 넣지 않는다)
  시험 화면만 뽑을 때는 build() 뒤에 animate 를 부르지 않아도 t=0 의 모습이다
[사람] 가상의 성인 16명(m1..m8, f1..f8). MakeHuman CC0 몸과 옷에 표정, 자세, 소지품을 입혀 미리 계산해 둔 정점을 읽는다
  자료: LD/bake/<이름>.npz (자세 묶음), LD/tex (옷 명암·법선, 피부, 머리). 다시 만들기: LD/src/all.sh ["m1 f3"]  · 출처와 이용 조건: LD/LICENSES.txt
  자세 묶음: walk(걷기 24단계), up·down(계단), talk·hear·look·phone·call·sit(제자리 동작 8초를 32단계로). 인물마다 가진 것은 LD/src/people.py 의 clips
  단계 사이는 정점을 이어 붙여 어떤 fps 에서도 부드럽고, 디딘 발은 땅에 고정된다(걸음 수를 길이에 맞춰 정한다)
  색은 물체 속성으로 준다: c_top 윗옷, c_bot 아래옷, c_in 셔츠, c_tie 넥타이, c_shoe 신발, c_hair 머리, c_skin 피부 곱. dress(o,c_top='#..')
[다니는 사람] Walkers: 한 길(Gait)을 8초 간격으로 걷는다. t=8 이면 앞사람 자리에 가므로 끊김이 없다. 옷 색이 길을 따라 천천히 달라져 서로 다른 사람으로 보인다. 길의 양 끝은 문 안이나 버스 문이다
[차] Car(종류, 변형, 색, 행렬): ksedan, ksuv, kev, kmini, ebus(전기버스). 번호판은 빈 판. Traffic: 차로 하나. 전조등(life_beam)과 등화는 조명 그룹 city 라 밤에 살아난다. 세워 둔 차의 등은 꺼져 있다
[물체] 모두 facade.put 규칙(b='life', k='person'|'car', u=대계단에서 바깥으로 번지는 순서)
[길을 바꿀 때] people() 의 (s,t,z) 꺾은선만 고친다. 계단은 stair(). 장애물 검사는 LD/src/check.py
==============================================================================="""
from lib import *
import os,facade as K
LD='/srv/render/ext2/life/'
PART={'top':'c_top','bot':'c_bot','shirt':'c_in','tie':'c_tie','shoe':'c_shoe'}
def _im(N,f,vec=None,data=False,ext='REPEAT'):
    t=N.n('ShaderNodeTexImage',{'extension':ext}); im=bpy.data.images.load(LD+'tex/'+f,check_existing=True)
    if data: im.colorspace_settings.name='Non-Color'
    t.image=im; vec and N.t.links.new(vec,t.inputs[0]); return t
def _oa(N,a): return N.n('ShaderNodeAttribute',{'attribute_type':'OBJECT','attribute_name':a})
def pmat(n):
    """사람 재질. 이름만으로 만든다(옷 색은 물체 속성 c_top, c_bot, c_in, c_tie, c_shoe, c_hair)"""
    if n in M: return M[n]
    m=mat(n,'#808080',.8); N,p=nt(m); L=N.t.links.new; I=p.inputs
    if n.startswith('pp_skin_'):
        t=_im(N,n[8:]+'.jpg'); L(N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=t.outputs[0],i7=_oa(N,'c_skin').outputs[0]).outputs[2],I['Base Color']); I['Roughness'].default_value=.46; I['Specular IOR Level'].default_value=.42; I['Subsurface Weight'].default_value=.0
    elif n.startswith('pp_c:'): _,c,r=n.split(':'); I['Base Color'].default_value=hexc(c); I['Roughness'].default_value=float(r)
    elif n=='pp_screen': I['Base Color'].default_value=(.02,.02,.025,1); I['Roughness'].default_value=.08; I['Emission Color'].default_value=(.75,.86,1,1); I['Emission Strength'].default_value=1.1
    elif n=='pp_eye': L(_im(N,'brown_eye.png').outputs[0],I['Base Color']); I['Roughness'].default_value=.08; I['Coat Weight'].default_value=1.
    elif n.startswith('pp_brow_') or n=='pp_lash':
        t=_im(N,('eyelashes01' if n=='pp_lash' else n[8:])+'.png'); I['Base Color'].default_value=(.012,.009,.008,1); L(N.math('MULTIPLY',t.outputs[1],.9),I['Alpha']); I['Roughness'].default_value=.6
    elif n.startswith('pp_hair_'):
        q=N.n('ShaderNodeSeparateColor',i0=_im(N,n[8:]+'_h.png',data=True).outputs[0]); c=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=_oa(N,'c_hair').outputs[1]); L(N.math('MULTIPLY',q.outputs[0],2.),c.inputs['Scale']); L(c.outputs[0],I['Base Color']); L(q.outputs[1],I['Alpha']); I['Roughness'].default_value=.52; I['Specular IOR Level'].default_value=.34
    else:
        g,k=n[3:].split(':'); t=_im(N,g+'_d.png',data=True); c=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=_oa(N,PART[k]).outputs[1]); L(N.math('MULTIPLY',t.outputs[0],2.),c.inputs['Scale']); L(c.outputs[0],I['Base Color']); I['Roughness'].default_value={'shoe':.38,'tie':.5}.get(k,.86); I['Specular IOR Level'].default_value=.5 if k=='shoe' else .25; I['Sheen Weight'].default_value=0. if k=='shoe' else .12; I['Sheen Roughness'].default_value=.5
        if os.path.exists(LD+f'tex/{g}_n.png'): L(N.n('ShaderNodeNormalMap',Strength=.9,Color=_im(N,g+'_n.png',data=True).outputs[0]).outputs[0],I['Normal'])
    return m
_Z={}
def data(k):
    if k not in _Z: _Z[k]={q:v for q,v in np.load(LD+f'bake/{k}.npz',allow_pickle=False).items()}; _Z[k]['TG']=dict(str(t).split('=') for t in _Z[k]['tags'])
    return _Z[k]
def topo(k,c,name):
    """묶음 c 에 쓰는 물건만 남긴 면으로 메시를 만든다"""
    d=data(k); me=bpy.data.meshes.new(name); L,S,MI=d['L'],d['S'],d['MI']; use=d['TG'].get(c,'').split(','); nm=[str(m).split('|') for m in d['MN']]; ok=np.array([len(m)<2 or m[1] in use for m in nm]); n=int(L.max())+1
    N_=np.diff(np.append(S,len(L))); kf=ok[MI]; kl=np.repeat(kf,N_); L,UV,MI,N_=L[kl],d['UV'][kl],MI[kf],N_[kf]; S=np.concatenate([[0],np.cumsum(N_)[:-1]]); u,MI=np.unique(MI,return_inverse=True)
    me.vertices.add(n); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L); me.polygons.add(len(S)); me.polygons.foreach_set('loop_start',S); me.polygons.foreach_set('material_index',MI.astype('i4')); me.polygons.foreach_set('use_smooth',np.ones(len(S),bool)); [me.materials.append(pmat(nm[i][0])) for i in u]; me.uv_layers.new(name='UVMap').data.foreach_set('uv',UV.ravel()); return me
def clip(k,c): d=data(k); return d['c_'+c].astype('f4')/65535*(d['hi']-d['lo'])+d['lo']
def person(k,c,i,name=None):
    me=topo(k,c,name or f'pp_{k}_{c}_{i}'); me.vertices.foreach_set('co',clip(k,c)[i].astype('f4').ravel()); me.update(calc_edges=True); return me
DEF=dict(c_skin=(1,1,1),c_top=(.6,.6,.62),c_bot=(.05,.055,.07),c_in=(.75,.76,.78),c_tie=(.12,.03,.05),c_shoe=(.05,.04,.035),c_hair=(.022,.017,.015))
def dress(o,**k):
    for a,v in {**DEF,**k}.items(): o[a]=[float(q) for q in (hexc(v)[:3] if isinstance(v,str) else v)]
    return o
LOOK={'m1':dict(c_top='#1b2438',c_bot='#1b2438',c_in='#eef0f2',c_tie='#5a1f2c'),'m2':dict(c_top='#eceef0',c_bot='#2c2f36',c_hair=(.016,.013,.012)),'m3':dict(c_top='#4a4d52',c_bot='#4a4d52',c_in='#dfe6ee',c_tie='#23304f',c_hair=(.05,.047,.045)),
 'm4':dict(c_top='#a9bdd6',c_bot='#23262e'),'m5':dict(c_top='#1e2b4a',c_bot='#b3a48a',c_shoe='#5a3b26'),'m6':dict(c_top='#59604f',c_bot='#3a5074',c_in='#e6e6e2',c_shoe='#d9d9d6'),'m7':dict(c_top='#23252a',c_bot='#23252a',c_in='#f0f0ee',c_tie='#6b7a90',c_hair=(.30,.29,.28)),'m8':dict(c_top='#6f7f8c',c_bot='#8d8068',c_shoe='#cfcfcc'),
 'f1':dict(c_top='#f0ebe1',c_bot='#22242a',c_shoe='#1c1a1a'),'f2':dict(c_top='#35383f',c_bot='#35383f',c_in='#f2f2f0',c_tie='#35383f',c_hair=(.030,.020,.016)),'f3':dict(c_top='#f1f1ee',c_bot='#5f7ea6',c_shoe='#e4e2dd',c_hair=(.034,.022,.016)),'f4':dict(c_top='#6d3038',c_bot='#6d3038',c_in='#f0ece4',c_tie='#6d3038',c_hair=(.028,.020,.017)),
 'f5':dict(c_top='#d9cbb2',c_bot='#7a5a42',c_shoe='#4a3224',c_hair=(.045,.028,.020)),'f6':dict(c_top='#c9d6e2',c_bot='#33363d'),'f7':dict(c_top='#b9a78c',c_bot='#b9a78c',c_in='#f4f2ee',c_tie='#7c4a3a',c_hair=(.036,.022,.016)),'f8':dict(c_top='#2d3a36',c_bot='#c9c0ae',c_shoe='#efeeea')}
# ---------------------------------------------------------------- 차
def _veh():
    """ccb 의 차 모형에서 글자를 없애고 번호판을 빈 한국식 판으로 바꾼다. 전기버스는 여기서 만든다"""
    from ccb.assets import vehicles as V
    if getattr(V,'_life',0): return V
    V.text=lambda *a,**k:None
    def plate(b,x,z,d,s): m=V.face(x,0,z,d); b.box((-.262,-.056,-.004),(.262,.056,.004),'veh_trim',0,m); b.box((-.256,-.050,.003),(.256,.050,.007),'veh_white',0,m)
    V.plate=plate
    def k_ebus(b,v):
        """10.9 m 저상 전기버스: 흰 차체, 푸른 띠, 지붕 위 배터리 덮개, 오른쪽 문 두 개"""
        T,box=V.T,b.box; x0,x1,W,zt=-5.45,5.45,1.245,2.93; ax=(2.75,-2.70); dr=((3.62,4.86),(-.62,.72)); w0=x0+.50; n=6; st_=(3.50-w0)/n; bays=[(w0+i*st_,w0+(i+1)*st_-.07) for i in range(n)]+[(3.52,5.16)]
        P=V.coach(b,x0,x1,W,zt,.22,bays,(1.02,2.52),('veh_paint','veh_roofwhite','veh_black'),dr,ax,fw=(.92,2.80),rw=(1.62,2.62),zsill=.30)
        V.patch(b,P,x0+.05,x1-.30,.015,.17,.006,'veh_blue',60,1); V.patch(b,P,x0+.05,x1-.30,.185,.215,.006,'veh_green',60,1); [V.line(b,P,[(x,.02),(x,.245)],.010,'veh_gap',.007) for x in np.arange(x0+.9,x1-.5,1.05) if min(abs(x-a) for a in ax)>.65]
        z=zt+.03
        for a,c,h,w in((-.55,5.9,.33,1.00),(-4.35,1.35,.24,.92),(3.55,1.5,.20,.88)):
            box((a-c/2-.03,-w-.03,zt-.03),(a+c/2+.03,w+.03,z+.02),'veh_trim',.01); box((a-c/2,-w,z),(a+c/2,w,z+h),'veh_roofwhite',.09); [box((q-.006,-w-.002,z+.04),(q+.006,w+.002,z+h+.003),'veh_gap') for q in np.arange(a-c/2+.98,a+c/2-.3,.98)]
            for y in(-1,1): [box((q,y*(w+.004)-.004,z+.10),(q+.46,y*(w+.004)+.004,z+.10+.018),'veh_gap') for q in np.arange(a-c/2+.25,a+c/2-.5,.98) for _ in(0,)]
        for x in(-4.7,-4.05): b.cyl((x,0,z+.24),(x,0,z+.262),.24,'veh_trim',22); b.ring((x,0,z+.247),.27,.235,.03,'veh_alu',22)
        # 앞: 큰 유리, 번호 표시(글자 없이 점선), 가는 전조등
        def led(m,w,h):
            for i,(a,c) in enumerate(((-.5,-.30),(-.24,-.06),(-.02,.12),(.16,.24),(.28,.44))): [box((a*w,q*h-.012,0),(c*w,q*h+.012,.003),'veh_screen',0,m) for q in((-.28,.0,.28) if i%2 else (-.28,.28))]
        box((x1+.02,-.84,2.55),(x1+.150,.84,2.82),'veh_black',.02); led(V.face(x1+.153,0,2.685,'F'),1.35,.20); box((x0-.052,-.55,2.42),(x0-.03,.55,2.62),'veh_black',.01); led(V.face(x0-.054,0,2.52,'B'),.9,.15); led(V.face(3.05,-W-.012,2.40,'R'),.7,.13)
        for s in(1,-1):
            box((x1-.12,s*.66,.70),(x1+.105,s*1.10,.80),'veh_lens',.03); box((x1,s*.72,.725),(x1+.122,s*1.04,.775),'veh_head',.008); box((x1-.05,s*.74,.62),(x1+.112,s*1.06,.650),'veh_ind_l' if s>0 else 'veh_ind_r',.005); box((x0-.045,s*1.04,.86),(x0+.05,s*1.20,1.52),'veh_tail',.02); box((x0-.05,s*1.06,1.58),(x0+.04,s*1.18,1.74),'veh_ind_l' if s>0 else 'veh_ind_r',.02)
            b.tube([(x1-.12,s*1.10,2.78),(x1+.20,s*1.28,2.76),(x1+.24,s*1.40,2.50)],.020,'veh_trim',7); box((x1+.18,s*1.31,2.06),(x1+.27,s*1.49,2.52),'veh_trim',.03); box((x0-.052,s*.62,.80),(x0-.03,s*.98,.92),'veh_lens',.01)
        box((x1-.04,-1.00,.34),(x1+.155,1.00,.58),'veh_trim',.05); box((x0-.10,-1.12,.36),(x0,1.12,.60),'veh_trim',.04); plate(b,x0-.107,.50,'B',''); plate(b,x1+.160,.46,'F',''); box((x0-.045,-.92,.92),(x0-.02,.92,1.55),'veh_trim',.01); [box((x0-.052,-.88,q),(x0-.04,.88,q+.03),'veh_black') for q in np.arange(.97,1.5,.07)]
        [b.beam((x1+.17,a,1.02),(x1+.17,c,1.42),.02,.02,'veh_gap') for a,c in((-.08,-.62),(.12,.66))]; r=V.rng(('ebus',v))
        for x in np.arange(-4.7,2.9,.86):
            for y in(-.96,-.52,.52,.96):
                if (y<0 and -.95<x<.95) or r.random()>.92: continue
                V.seat(b,x,y,.80+.30*(x<-2.2),'veh_blue',.42,False); r.random()<.45 and V.person(b,x,y,.84+.30*(x<-2.2),r.choice(['veh_cloth_a','veh_cloth_b','veh_denim']),False)
        V.person(b,4.55,.62,.92,'veh_navy'); [b.cyl((x,y,.8),(x,y,2.6),.016,'veh_yellow',7) for x in(-1.0,.95,3.3) for y in(-.42,.42)]
    # 승용차: ccb 의 차체 곡면을 쓰되 앞뒤 끝을 요즘 차처럼(가는 LED 띠, 한 몸 범퍼, 검은 아래 흡입구) 새로 만든다
    import inspect; src=inspect.getsource(V.car); q0=src.index('    # ------------------------------------------------ lamps, grille'); q1=src.index("    if g.mirrors:"); src=src[:q0]+'    _ends(b,P,g)\n'+src[q1:]
    c0=src.index('    cap(b, P, xF, 1, .10'); c1=src.index('\n',c0); src=src[:c0]+'    pass'+src[c1:]; src=src.replace('def car(b, s)','def kcar(b, s)'); V._ends=ends; exec(src,V.__dict__)
    S=lambda b_,**k:(lambda b,v:V.kcar(b,{**b_,**k}))
    KS=dict(V.SEDAN,xF=2.40,xR=-2.42,axF=1.44,axR=-1.40,H=1.44,W=.93,tyre=.345,arch=.385,deck=((2.40,.665),(2.34,.735),(2.12,.815),(1.7,.885),(1.05,.955),(0,.965),(-1.0,.995),(-1.7,1.045),(-2.15,1.065),(-2.36,1.05),(-2.42,.99)),plan=((2.40,.70),(2.32,.80),(2.05,.885),(1.4,.92),(0,.93),(-1.4,.925),(-2.0,.90),(-2.30,.845),(-2.42,.76)),
        roof=((1.16,.945),(.86,1.075),(.38,1.31),(.12,1.40),(-.25,1.44),(-.75,1.425),(-1.15,1.345),(-1.60,1.19),(-2.02,1.05)),cab=(-2.02,1.16),wx=(.30,1.06),bx=(-1.86,-1.10),sides=((-.24,.90),(-1.04,-.34),(-1.42,-1.10)),doors=((-.29,.84),(-1.08,-.29)),trunk=(-2.34,-1.96),inset=.075,nose='sedan')
    KU=dict(V.SUV,xF=2.34,xR=-2.32,H=1.68,tyre=.365,arch=.41,deck=((2.34,.80),(2.28,.90),(2.08,.985),(1.6,1.035),(1.0,1.075),(0,1.065),(-1.2,1.09),(-2.0,1.11),(-2.24,1.10),(-2.32,1.04)),plan=((2.34,.76),(2.25,.86),(2.0,.92),(1.4,.94),(0,.94),(-1.5,.94),(-2.05,.915),(-2.24,.87),(-2.32,.80)),nose='suv',grille=None)
    KE=dict(V.HATCH,xF=2.16,xR=-2.14,axF=1.42,axR=-1.40,H=1.58,W=.94,tyre=.36,arch=.40,deck=((2.16,.78),(2.10,.87),(1.90,.935),(1.4,.99),(1.0,1.02),(0,1.01),(-1.0,1.03),(-1.85,1.05),(-2.06,1.04),(-2.14,.98)),plan=((2.16,.76),(2.07,.85),(1.85,.915),(1.3,.935),(0,.94),(-1.3,.94),(-1.85,.91),(-2.05,.86),(-2.14,.79)),
        roof=((1.20,1.01),(.86,1.20),(.42,1.43),(.10,1.54),(-.35,1.58),(-1.1,1.55),(-1.5,1.49),(-1.78,1.32),(-2.04,1.06)),cab=(-2.04,1.20),wx=(.30,1.10),bx=(-1.95,-1.56),sides=((-.26,.92),(-1.10,-.36),(-1.50,-1.18)),doors=((-.31,.88),(-1.12,-.31)),nose='ev')
    KM=dict(V.MINIVAN,nose='suv',grille=None)
    D=V._d; V.KINDS.update(ksedan=(lambda b,v:V.kcar(b,{**KS,**[{},dict(pano=(-.66,.04)),dict(smat='veh_int_tan',nose='ev')][v%3]}),D(4.9,1.9,1.44,-1.40,.80,.345,.225,'5',3)),ksuv=(lambda b,v:V.kcar(b,{**KU,**[{},dict(pano=(-1.0,.02),clad=False),dict(nose='ev',rails=False,clad=False)][v%3]}),D(4.7,1.92,1.45,-1.36,.815,.365,.245,'5D',3)),
        kev=(lambda b,v:V.kcar(b,{**KE,**[{},dict(pano=(-.9,.0))][v%2]}),D(4.35,1.92,1.42,-1.40,.815,.36,.245,'7',2)),kmini=(S(KM),D(5.05,1.98,1.55,-1.50,.845,.345,.225,'7',1)))
    V.KINDS['ebus']=(k_ebus,V._d(10.9,2.49,2.75,-2.70,1.03,.48,.28,'T',2,True,3.3))
    V._life=1; return V
def ends(b,P,g):
    """앞뒤 끝: 촘촘한 마감면에 등화와 흡입구를 색으로 새기고 옆으로 감아 돌린다"""
    from ccb.assets import vehicles as V
    xF,xR=g.xF,g.xR; ns=g.nose; vs=np.unique(np.r_[np.linspace(0,1,34),1+np.linspace(0,1,14),2+np.linspace(0,1,5)])
    def fm(v,s):
        a=np.abs(s); m=np.full(len(v),'veh_paint',object); low=(v>.03)&(v<.27)&(a<.68); m[low]='veh_trim'; m[(v>.12)&(v<.40)&(a>.80)&(a<.93)]='veh_black'
        if ns=='sedan': gr=(v>.44)&(v<.98)&(a<.64); m[gr]='veh_black'; m[gr&(((v*19)%1)<.30)]='veh_trim'; m[(v>.955)&(v<1.01)&(a<.64)]='veh_chrome'; m[(v>.76)&(v<1.12)&(a>.72)]='veh_black'; m[(v>1.02)&(v<1.10)&(a>.72)]='veh_head'; m[(v>.82)&(v<.92)&(a>.76)&(a<.92)]='veh_lens'
        if ns=='suv': gr=(v>.36)&(v<1.02)&(a<.60); m[gr]='veh_black'; m[gr&(((v*16)%1)<.34)]='veh_steel'; m[(v>.52)&(v<.80)&(a>.70)&(a<.97)]='veh_black'; m[(v>.60)&(v<.72)&(a>.74)&(a<.94)]='veh_head'; m[(v>1.02)&(v<1.14)&(a>.60)]='veh_head'
        if ns=='ev': m[(v>.98)&(v<1.16)]='veh_black'; m[(v>1.02)&(v<1.10)]='veh_head'; m[(v>.62)&(v<.88)&(a>.72)&(a<.97)]='veh_lens'; m[(v>.68)&(v<.80)&(a>.76)&(a<.93)]='veh_head'
        return m.astype(str)
    V.cap(b,P,xF,1,.15,fm,vs,56,rnd=.5)
    def rm(v,s):
        a=np.abs(s); m=np.full(len(v),'veh_paint',object); m[(v<.20)&(a<.92)]='veh_trim'; m[(v<.10)&(a<.55)]='veh_under'; lo,hi=((.86,1.03) if ns!='suv' else (.66,1.0)); m[(v>lo)&(v<hi)&(a>(.50 if ns!='suv' else .78))]='veh_tail'
        if ns!='suv': m[(v>.93)&(v<.99)]='veh_tail'
        m[(v>.22)&(v<.26)&(a>.70)]='veh_red'; return m.astype(str)
    V.cap(b,P,xR+.001,-1,.075,rm,vs,44,rnd=.5)
    if ns!='ev': V.patch(b,P,xF-.26,xF+.002,.80,1.11,.004,'veh_black',6,6,slant=-.04); V.patch(b,P,xF-.24,xF,1.02,1.09,.007,'veh_head',5,1)
    else: V.patch(b,P,xF-.30,xF+.002,.98,1.15,.004,'veh_black',6,3); V.patch(b,P,xF-.26,xF,1.02,1.09,.007,'veh_head',5,1)
    V.patch(b,P,xF-.17,xF-.05,.86,.92,.006,'veh_ind_l',2,1,1); V.patch(b,P,xF-.17,xF-.05,.86,.92,.006,'veh_ind_r',2,1,-1)
    lo,hi=((.86,1.03) if ns!='suv' else (.66,1.0)); V.patch(b,P,xR-.002,xR+.26,lo,hi,.004,'veh_tail',5,5,slant=.03); V.patch(b,P,xR+.02,xR+.18,lo+.02,lo+.07,.007,'veh_ind_l',3,1,1); V.patch(b,P,xR+.02,xR+.18,lo+.02,lo+.07,.007,'veh_ind_r',3,1,-1)
    if g.clad: V.line(b,P,[(xR+.05,.13),(xF-.05,.13)],.02,'veh_steel',.006)
    e=V.at(P,xF,.36); V.plate(b,xF+.158,V.at(P,xF,.33)[2]+.02,'F',''); V.plate(b,xR-.090,V.at(P,xR,.52 if ns!='suv' else .40)[2],'B',''); [b.cyl((xR-.02,y,.27),(xR+.2,y,.27),.030,'veh_chrome',10) for y in((-.55,.55) if ns=='sedan' else ())]
PAINT=dict(white=((.72,.73,.73),.0),pearl=((.62,.62,.60),.2),silver=((.42,.43,.45),.8),gray=((.13,.135,.145),.7),dark=((.045,.047,.052),.6),black=((.010,.010,.012),.2),navy=((.016,.028,.070),.5),blue=((.035,.10,.24),.4),red=((.24,.016,.018),.3),mint=((.46,.55,.54),.1),bus=((.74,.76,.76),.0))
def _lamp():
    """전조등 불빛(밤에만 보인다: 조명 그룹 city)"""
    l=bpy.data.lights.get('life_beam')
    if l is None: l=bpy.data.lights.new('life_beam','SPOT'); l.energy=900; l.spot_size=math.radians(78); l.spot_blend=.9; l.shadow_soft_size=.12; l.color=(1.,.93,.82)
    return l
class Car:
    """차 한 대(차체와 바퀴 물체). go(행렬, 굴러간 거리) 로 옮긴다"""
    def __init__(s,kind,v,paint,mx,u=.5,dirt=.25,brake=0.,steer=0.,lg='city',beam=False):
        V=_veh(); s.d=d=V.make(kind,v); c,m=PAINT[paint]; s.steer=steer; W=lambda me:K.put(me,Matrix(),'life',0,'car',u,lg=lg); s.o=[W(d.body)]+([W(d.wheel),W(d.wheel),W(d.axle)] if d.wheel else []); s.o[0].color=(*c,brake); s.beam=K.put(_lamp(),Matrix(),'life',0,'car',u,lg='city') if beam else None; s.o[0]['metal']=m; s.o[0]['dirt']=dirt; s.go(mx,0.)
    def go(s,mx,dist=0.,steer=None):
        d=s.d; r=Matrix.Rotation(dist/d.r%(2*math.pi),4,'Y') if d.wheel else None; a=s.steer if steer is None else steer; s.o[0].matrix_world=mx
        if s.beam: s.beam.matrix_world=mx@Matrix.Translation((d.L/2+.12,0,.68))@Matrix.Rotation(math.radians(-84.5),4,'Y')          # 앞 바닥을 비춘다
        if d.wheel: q=Matrix.Rotation(a,4,'Z'); s.o[1].matrix_world=mx@Matrix.Translation((d.axF,d.track,d.r))@q@r; s.o[2].matrix_world=mx@Matrix.Translation((d.axF,-d.track,d.r))@q@Matrix.Rotation(math.pi,4,'Z')@r.inverted(); s.o[3].matrix_world=mx@Matrix.Translation((d.axR,0,d.r))@r
# ---------------------------------------------------------------- 배치
T8=8.                                                                       # 반복 주기(초)
sR=lambda t:float(np.interp(t,(-48,-38,77,109,132),(-38.1,-38.2,-41.2,-45.1,-45.2)))   # 앞 도로 가장자리(land.py 와 같은 값)
uu=lambda s,t:min(math.hypot(s-52,t-60)/150.,1.)
FLD=Matrix.Scale(1e-4,4)                                                     # 접어 둔 물체(숨기면 장면 전체를 다시 읽는다)
def rotz(s0,s1): return math.atan2(*(lambda d:(d[1],d[0]))((U*s0+V*s1)))      # (s,t) 방향 → 월드 방위각
class Gait:
    """발자국 단위로 짠 보행 일정. knots: (s,t,z) 꺾은선과 ('stair', s0,t0, 방향(ds,dt), 단 목록[(x,z)..], 오르면 1). 반 주기(한 걸음)마다 몸의 위치를 정하고 그 사이를 잇는다"""
    def __init__(g,knots,stride,cad=8,k=None,lane=0.,wob=.35):
        if k is None:                                                       # 보폭이 가장 자연스러운 사람 수와 걸음 빠르기를 고른다
            b=None
            for c in(8,7):
                g.__init__(knots,stride,c,0,lane,wob); K0=g.k
                for q in(K0,K0-1,K0+1):
                    if q<1: continue
                    g.__init__(knots,stride,c,q,lane,wob); e=abs(math.log(g.Sf/stride))+(.012 if c==7 else 0)
                    if b is None or e<b[0]: b=(e,c,q)
            g.__init__(knots,stride,b[1],b[2],lane,wob); return
        P=[];Z=[];ST=[]                                                     # 다듬은 선
        for q in knots:
            if q[0]=='stair':
                _,s0,t0,d,tr,up=q; L=tr if up>0 else tr[::-1]; a,b=L[0],L[-1]; P+=[(s0+d[0]*a[0],t0+d[1]*a[0]),(s0+d[0]*b[0],t0+d[1]*b[0])]; Z+=[a[1],b[1]]; ST.append((len(P)-2,L,up))
            else: P.append(q[:2]); Z.append(q[2] if len(q)>2 else (Z[-1] if Z else 0.))
        P=np.array(P,float); seg=np.linalg.norm(np.diff(P,axis=0),axis=1); cum=np.r_[0,np.cumsum(seg)]; n=int(cum[-1]/.1); u=np.linspace(0,cum[-1],n+1); X=np.stack([np.interp(u,cum,P[:,i]) for i in(0,1)],1); sg=8; kr=np.exp(-np.arange(-24,25)**2/(2*sg*sg)); kr/=kr.sum()
        Q=np.stack([np.convolve(np.pad(X[:,i],24,'reflect',reflect_type='odd'),kr,'valid') for i in(0,1)],1); d=np.gradient(Q,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; R=np.stack([d[:,1],-d[:,0]],1); w=np.sin(u*.23+len(knots))*.6+np.sin(u*.11+1.7)*.4; fz=np.clip(np.minimum(u,cum[-1]-u)/3,0,1)
        for i,L,up in ST: m=(u>cum[i]-2.5)&(u<cum[i+1]+2.5); fz=np.minimum(fz,np.where(m,0,1)); 
        fz=np.convolve(np.pad(fz,15,'edge'),np.ones(31)/31,'valid'); Q=Q+R*(lane+wob*w*np.clip(fz,0,1))[:,None]; arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; g.Q,g.arc=Q,arc; tot=arc[-1]
        # 발자국: (선 위 거리, 높이, 종류, 몸이 발보다 뒤에 있는 거리)
        A=[]; at=0.; zc=Z[0]; F=[]; flats=[]
        for i,L,up in ST:
            a0=float(np.interp(cum[i],u,arc)); x0=L[0][0]; T=[(a0+abs(x-x0),z) for x,z in L]; flats.append([at,T[0][0],zc]); A.append(T); at=T[-1][0]; zc=T[-1][1]-(0 if up>0 else T[-2][1]-T[-1][1])
        flats.append([at,tot,zc]); hs=stride/2; ns=[max(1,round((b-a)/hs)) for a,b,_ in flats]; nst=[]
        for T in A:                                                         # 계단 안의 참도 고른 걸음으로 나눈다
            o=[T[0]]
            for p,q in zip(T,T[1:]):
                if q[0]-p[0]>1.: m=max(2,round((q[0]-p[0])/(hs*.95))); zl=min(p[1],q[1]) if up>0 else q[1]; o+=[(p[0]+(q[0]-p[0])*j/m,zl,0) for j in range(1,m)]
                o.append(q)
            nst.append(o)
        N0=sum(ns)+sum(len(o)-1 for o in nst); K_=k or max(1,round(N0/(2*cad))); dlt=K_*2*cad-N0; j=int(np.argmax(ns)); W=np.array(ns,float)/sum(ns); add=np.floor(W*dlt).astype(int); add[j]+=dlt-add.sum(); ns=[max(1,a+b) for a,b in zip(ns,add)]; g.k,g.cad=K_,cad
        for i,(a,b,z) in enumerate(flats):
            e=a+(b-a)*np.arange(ns[i]+(1 if i==len(flats)-1 else 0))/ns[i]; F+=[(x,z,0,.30*stride+.02) for x in(e if i==0 else e[1:])]
            if i<len(A): up=ST[i][2]; F+=[(q[0],q[1],0,.27*stride) if len(q)>2 else (q[0],q[1],up,.22) for q in nst[i]]
        F=np.array(F[:K_*2*cad+1]); fl=np.diff(F[:,0])[(F[1:,2]==0)&(F[:-1,2]==0)]; g.S=float(fl.max()*2); g.Sf=float(np.median(fl)*2); g.F=F; B=np.maximum.accumulate(np.maximum(F[:,0]-F[:,3],0.))
        sl=np.zeros(len(F)); q=F[:,2]!=0; sl[q]=np.sign(F[q,2])*.149/.36*np.where(True,1,0); g.B=B; g.Zb=F[:,1]-sl*F[:,3]; g.w=F[:,2]
        g.w=g.w.copy()
    def cub(g,Y,T):
        n=len(Y)-1; i=min(max(int(T),0),n-1); x=T-i; p=[Y[min(max(j,0),n)] for j in(i-1,i,i+1,i+2)]; return .5*((2*p[1])+(-p[0]+p[2])*x+(2*p[0]-5*p[1]+4*p[2]-p[3])*x*x+(-p[0]+3*p[1]-3*p[2]+p[3])*x**3)
    def at(g,T):
        """T 걸음 → (s,t,z,방위각, 계단 비중, 길 끝까지 남은 걸음 수)"""
        b=g.cub(g.B,T); z=g.cub(g.Zb,T); q=lambda v:np.array([np.interp(v,g.arc,g.Q[:,i]) for i in(0,1)]); p=q(b); d=q(b+.25)-q(b-.25); n=len(g.w)-1; i=min(int(T),n-1); x=T-i; x=x*x*(3-2*x); return p[0],p[1],z,rotz(*d),g.w[i]*(1-x)+g.w[i+1]*x,min(T,n-T)
def lerpc(a,b,t): f=lambda c:np.array(hexc(c)[:3] if isinstance(c,str) else c); return [float(v) for v in f(a)*(1-t)+f(b)*t]
class Walkers:
    """한 길을 8초 간격으로 걷는 사람들. t=8 에 앞사람 자리로 옮겨 가므로 t=0 과 똑같아진다. 옷과 머리 색은 8초 동안 다음 사람의 색으로 천천히 옮겨 가서 한 화면의 사람들이 서로 달라 보인다"""
    def __init__(s,key,gait,cols,ph=0.):
        s.key,s.g,s.ph=key,gait,ph; k=gait.k; s.fs=min(max(gait.Sf/float(data(key)['stride']),.955),1.045); s.base={**DEF,**LOOK.get(key,{})}; s.cols=cols; s.C={'walk':clip(key,'walk')}; s.O=[]; s.sh=None; s.own=[]
        N=2*gait.cad
        for i in range(k):
            st_=bool(np.any(gait.w[i*N:(i+1)*N+1]!=0))
            if st_: me=topo(key,'walk',f'pp_{key}_st{i}'); s.own.append((i,me)); [s.C.setdefault(q,clip(key,q)) for q in('up','down')]
            else:
                if s.sh is None: s.sh=topo(key,'walk',f'pp_{key}_w')
                me=s.sh
            a=gait.at(i*N); o=K.put(me,Matrix(),'life',0,'person',uu(a[0],a[1])); s.O.append(o)
        s.pose(0.)
    def look(s,i,x):
        o=s.O[i]
        for a,v in s.base.items():
            c=s.cols.get(a)
            if c: n=len(c); v=lerpc(c[i%n],c[(i+1)%n],x*x*(3-2*x))
            else: v=lerpc(v,v,0)
            if o.get(a) is None or max(abs(p-q) for p,q in zip(o[a],v))>1e-4: o[a]=v; o.update_tag()
    def vert(s,ph,w):
        def f(c): n=len(c); u=(ph%1.)*n; i=int(u)%n; x=np.float32(u-int(u)); return c[i]*(1-x)+c[(i+1)%n]*x
        v=f(s.C['walk'])
        if abs(w)>1e-3: v=v*(1-abs(w))+f(s.C['up' if w>0 else 'down'])*abs(w)
        return v
    def pose(s,t):
        x=(t/T8)%1.; g=s.g; N=2*g.cad; T=x*N; done=False
        for i,o in enumerate(s.O):
            q=g.at(i*N+T); own=dict(s.own).get(i)
            if own is not None or not done:
                me=own or s.sh; me.vertices.foreach_set('co',s.vert(T/2,q[4] if own else 0.).astype('f4').ravel()); me.update(); done=done or own is None
            fd=min(max(q[5]/.8,0),1); m=Matrix.Translation((*st(q[0],q[1]),q[2]))@Matrix.Rotation(q[3],4,'Z'); o.matrix_world=m@Matrix.Scale(max(fd*s.fs,1e-4),4); s.look(i,x)
class Stander:
    """제자리에서 몸짓하는 사람. 자세 묶음(8초 분량 32단계)을 이어 재생한다"""
    def __init__(s,key,c,p,face,off=0.,z=0.,**look):
        s.key,s.c,s.off=key,clip(key,c),off; x,y=st(*p); s.me=topo(key,c,f'pp_{key}_{c}'); s.o=K.put(s.me,Matrix.Translation((x,y,z))@Matrix.Rotation(rotz(math.cos(math.radians(face)),math.sin(math.radians(face))),4,'Z'),'life',0,'person',uu(*p)); dress(s.o,**{**LOOK.get(key,{}),**look}); s.p=np.array([x,y,z+1.]); s.pose(0.)
    def pose(s,t):
        c=s.c; n=len(c); u=((t/T8+s.off)%1.)*n; i=int(u)%n; x=np.float32(u-int(u)); a,b,d,e=c[(i-1)%n],c[i],c[(i+1)%n],c[(i+2)%n]; v=.5*(2*b+(d-a)*x+(2*a-5*b+4*d-e)*x*x+(3*b-a-3*d+e)*x**3); s.me.vertices.foreach_set('co',v.astype('f4').ravel()); s.me.update()
class Pacer:
    """전화하며 왔다 갔다 하는 사람: 길쭉한 고리 한 바퀴가 꼭 8초"""
    def __init__(s,key,c,p,face,z=0.,**look):
        s.C=clip(key,'walk'); s.S=float(data(key)['stride']); s.cad=6; L=s.S*s.cad; r=.62; a=(L-2*math.pi*r)/2; s.r,s.a,s.L=r,a,L; s.me=topo(key,'walk',f'pp_{key}_pace'); x,y=st(*p); s.F=Matrix.Translation((x,y,z))@Matrix.Rotation(rotz(math.cos(math.radians(face)),math.sin(math.radians(face))),4,'Z'); s.o=K.put(s.me,Matrix(),'life',0,'person',uu(*p)); dress(s.o,**{**LOOK.get(key,{}),**look}); s.pose(0.)
    def pose(s,t):
        x=(t/T8)%1.; d=x*s.L; r,a=s.r,s.a
        if d<a: q=(d-a/2,-r,0)
        elif d<a+math.pi*r: w=(d-a)/r; q=(a/2+r*math.sin(w),-r*math.cos(w),w)
        elif d<2*a+math.pi*r: q=(a/2-(d-a-math.pi*r),r,math.pi)
        else: w=(d-2*a-math.pi*r)/r+math.pi; q=(-a/2+r*math.sin(w),-r*math.cos(w),w)
        n=len(s.C); u=(x*s.cad%1.)*n; i=int(u)%n; f=np.float32(u-int(u)); s.me.vertices.foreach_set('co',(s.C[i]*(1-f)+s.C[(i+1)%n]*f).astype('f4').ravel()); s.me.update(); s.o.matrix_world=s.F@Matrix.Translation((q[0],q[1],0))@Matrix.Rotation(q[2],4,'Z')
class Traffic:
    """차로 하나를 달리는 차들. 간격 D(=8초에 가는 거리)마다 같은 차가 있고 t=8 에 앞차 자리로 간다"""
    def __init__(s,pts,off,k,cars,beam=False):
        P=np.array(pts,float); P=np.array([st(*q) for q in P]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(L[-1]/2); u=np.linspace(0,L[-1],n+1); X=np.stack([np.interp(u,L,P[:,i]) for i in(0,1)],1); kr=np.exp(-np.arange(-15,16)**2/60.); kr/=kr.sum(); X=np.stack([np.convolve(np.pad(X[:,i],15,'reflect',reflect_type='odd'),kr,'valid') for i in(0,1)],1)
        d=np.gradient(X,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); of=np.interp(np.linspace(0,1,n+1),np.linspace(0,1,len(off)),off) if hasattr(off,'__len__') else off; X=X+np.stack([d[:,1],-d[:,0]],1)*np.reshape(of,(-1,1)); s.u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; s.X=X; s.Z=np.array([roadz(*q) for q in X]); s.Z=np.convolve(np.pad(s.Z,4,'edge'),np.ones(9)/9,'valid'); s.k=k; s.D=s.u[-1]/k
        s.C=[(i,fr,Car(kd,v,c,Matrix(),uu(*to_st(*X[0])),lg='city',brake=.10,beam=beam)) for kd,v,c,fr in cars for i in range(k)]; s.pose(0.)
    def snap(s):
        """길의 높이를 실제 차도 면에 맞춘다(길 자료는 고르게 다듬은 높이라 기울기가 꺾이는 교차로에서 차가 바닥에 잠겼다). .9 m 넘게 다르면 다리 아래 같은 곳이라 그대로 둔다"""
        s.on=True; roadz(0,0)
        if _RT[1]: h=[_RT[1].ray_cast(Vector((float(x),float(y),200)),Vector((0,0,-1)))[0] for x,y in s.X]; s.Z=np.array([q.z if q is not None and abs(q.z-z)<.9 else z for q,z in zip(h,s.Z)])
    def p(s,a): return np.array([np.interp(a,s.u,s.X[:,0]),np.interp(a,s.u,s.X[:,1]),np.interp(a,s.u,s.Z)])
    def pose(s,t):
        x=(t/T8)%1.; getattr(s,'on',False) or s.snap()
        for i,fr,c in s.C:
            a=(i+x+fr)*s.D; a=a%s.u[-1]; d=c.d; f,r=s.p(a+d.axF),s.p(a+d.axR); v=f-r; g=math.atan2(v[1],v[0]); pt=-math.atan2(v[2],math.hypot(v[0],v[1])); w=s.p(a+6)-s.p(a); q=(f+r)/2-np.array([math.cos(g),math.sin(g),0])*(d.axF+d.axR)/2; e=min(a,s.u[-1]-a); sc=max(min(e/12,1),1e-4)
            c.go(Matrix.Translation(q)@Matrix.Rotation(g,4,'Z')@Matrix.Rotation(pt,4,'Y')@Matrix.Scale(sc,4),x*s.D+0.)
_RT=[None,None]
def roadz(x,y):
    """차도 높이. area.py 의 도로가 있으면 그 위, 없으면 -.05"""
    from mathutils.bvhtree import BVHTree
    o=bpy.data.objects.get('Roads')
    if o is None: return -.05
    if _RT[0]!=o.name: _RT[:]=[o.name,BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons if o.data.materials[p.material_index].name.startswith('asphalt')])]
    h=_RT[1].ray_cast(Vector((x,y,200)),Vector((0,0,-1))); return h[0].z if h[0] else -.05
ACT=[]
def stair(s0,t0,d,n=27,rise=4.02/27,tread=.36,land={8:2.4,17:2.4},up=1):
    """land.py 의 계단 → 발목이 놓일 자리들. land: {단 번호(0부터): 참 길이}"""
    x=0.; T=[(-.42,0.)]
    for a in range(n): T.append((x+(.10 if up>0 else .15),(a+1)*rise)); x+=land.get(a,tread)
    return('stair',s0,t0,d,T[1:],up)
def people():
    import sys; Lm=sys.modules.get('land'); H=lambda s_,t_:float(Lm.H(s_,t_)) if Lm is not None and getattr(Lm,'TURF',None) else .36
    Zd=4.02; W=lambda k,G,ph=0.,**c:ACT.append(Walkers(k,G,{'c_'+a:v for a,v in c.items()},ph)); sd=lambda k:float(data(k)['stride'])
    gu,gd_=stair(30.56,46.7,(1,0)),stair(30.56,41.35,(1,0),up=-1); side=stair(100+27*.34+1.6*2-.02,55.0,(-1,0),tread=.34,land={8:1.94,17:1.94},up=-1)
    # 1) A동 로비 → 대계단 → 인공 지반 → 상점
    W('m2',Gait([(41.8,19.6,0.),(36.5,20.4,0.),(29.5,23.5,0.),(26.2,32,0.),(26.4,41,0.),(28.4,45.9,0.),gu,(46.6,47.6,Zd),(47.3,55,Zd),(47.6,62.4,Zd),(52,64.0,Zd),(72.4,63.6,Zd),(75.4,59.2,Zd),(83.2,58.9,Zd),(87.4,62.2,Zd),(95.6,64.6,Zd)],sd('m2')),top=['#eceef0','#6f88ad','#cdbf9f','#e4e8ec','#3a465f','#a9b8c6','#8f9f8b'],bot=['#2c2f36','#8a7c66','#262f45','#4a4e57','#a0937b'],hair=[(.016,.013,.012),(.05,.034,.026),(.012,.011,.011)])
    # 2) 상점 → 인공 지반 → 대계단 내려와 → 앞 보도의 버스
    W('m1',Gait([(95.6,48.5,Zd),(90.5,48.4,Zd),(87.2,45,Zd),(86.8,34.2,Zd),(84.6,31.7,Zd),(73,31.9,Zd),(52.4,32.6,Zd),(49.6,36.4,Zd),(48.9,40.2,Zd),(46.4,41.35,Zd),gd_,(28.4,41.5,0.),(24,42.2,0.),(8,42.7,0.),(-20,42.8,0.),(-33.4,42.4,0.),(-36.2,39.6,0.),(-37.6,36.6,0.),(-40.6,36.05,0.)],sd('m1')),top=['#1b2438','#6a6c70','#2b2723','#40557a','#8d8578','#23262c'],bot=['#1b2438','#55575c','#2b2723','#2f3c56','#4b463f','#23262c'],tie=['#5a1f2c','#23304f','#7d6a3a','#6b2f22','#244038'],hair=[(.016,.013,.012),(.04,.028,.022),(.012,.011,.011),(.09,.085,.08)])
    # 3) 상점 → 정원 계단 → 정원 → C동
    W('f3',Gait([(95.6,64.2,Zd),(93.0,62.6,Zd),(92.6,57,Zd),(95.4,55.1,Zd),side,(114.4,55.0,0.),(119.4,53.6,0.),(122.8,50.4,0.),(123.6,48.8,.05),(124.8,47.4,.07),(128.2,47.2,.07),(130.1,45,0.),(130,32.4,0.),(127,28.4,0.),(104,28.4,0.),(98.9,26,0.),(98.7,19.4,0.),(99.1,16.8,0.),(101.6,16.1,0.)],sd('f3')),top=['#f1f1ee','#b98f86','#6f8a9e','#e2d9c8','#46554a','#c9ccd6'],bot=['#5f7ea6','#2f3a54','#b9ad98','#33363d','#7d93ae'],hair=[(.034,.022,.016),(.012,.010,.010),(.075,.045,.028),(.02,.015,.013)])
    # 4) B동 ↔ D동 (둘이 나란히)
    g4=[(71.0,96.3,0.),(74.8,95.0,0.),(78.8,92.2,0.),(93,92.1,0.),(96.6,95.6,0.),(98.0,101.0,0.),(100.4,103.0,0.),(105.6,103.24,0.)]; W('f2',Gait(g4,sd('f2'),lane=.42,wob=.15),top=['#35383f','#7a4f49','#a39781','#2f4a5c'],bot=['#35383f','#7a4f49','#a39781','#2f4a5c'],hair=[(.030,.020,.016),(.012,.010,.010),(.07,.042,.028)]); W('m3',Gait(g4,sd('m3'),lane=-.42,wob=.15),top=['#4a4d52','#1f2a42','#7b7264','#2a2c30'],bot=['#4a4d52','#1f2a42','#7b7264','#2a2c30'],hair=[(.05,.047,.045),(.02,.017,.015),(.16,.155,.15)])
    # 5) A동 뒤쪽 문 → 주차장
    W('m6',Gait([(27.2,-.3,0.),(24.9,-2.4,0.),(25.2,-12,0.),(25.1,-19.6,0.),(20.6,-24.8,0.),(12,-26.4,0.),(4.6,-26.4,0.),(3.3,-29.4,0.)],sd('m6'),wob=.15),top=['#59604f','#2f3a4a','#8a7556','#2b2e33'],bot=['#3a5074','#2f3238','#6d6353'],hair=[(.016,.013,.012),(.045,.03,.022)])
    # ---- 서 있는 사람들
    S=lambda *a,**k:ACT.append(Stander(*a,**k))
    S('m4','phone',(20.4,63.0),200,.1); S('f1','talk',(21.6,72.2),150); S('m7','hear',(20.4,72.9),-28,.3); S('m8','talk',(20.55,71.6),62,.6)                          # 광장
    S('f8','sit',(13.64,63.3),0,.2,z=-.005); S('m4','sit',(13.64,64.7),0,.55,z=-.005,c_top='#d9dcdf',c_bot='#30333a')                                                  # 돌 무대에 걸터앉음
    S('m6','phone',(-10.65,51.4),165,.4,z=H(-10.65,51.4)+.045); S('f3','look',(-10.6,52.75),190,.7,z=H(-10.6,52.75)+.10)                                              # 표석을 보는 사람
    S('f7','hear',(-36.0,31.4),175,.1); S('m6','look',(-36.4,29.6),185,.5,c_top='#2f3640',c_bot='#2b2d33'); S('f3','phone',(-35.9,27.6),170,.8,c_top='#6f7a68',c_bot='#2f3138'); S('m2','hear',(-36.3,25.4),200,.2,c_top='#8fa0b5')   # 버스 정류장
    S('f4','hear',(33.2,26.6),35,.15); S('m3','talk',(34.4,27.6),215,.5); S('f6','talk',(35.0,26.2),160,.75)                                                          # A동 앞
    ACT.append(Pacer('m5','call',(19.6,29.6),80))
    S('f6','call',(86.6,71.4),-110,.3,z=Zd); S('m1','talk',(86.2,54.4),20,.1,z=Zd); S('f1','hear',(87.5,54.0),165,.4,z=Zd); S('m2','talk',(87.2,55.6),-120,.7,z=Zd,c_top='#c8d3df')     # 인공 지반
    S('m8','sit',(73.22,51.35),180,.25,z=Zd,c_top='#8a5a4a'); S('f8','sit',(73.22,45.4),180,.6,z=Zd,c_top='#e4ddd0',c_bot='#3a3f4a')                                     # 긴 의자
    S('f5','sit',(78.58,52.9-.76),90,.1,z=Zd); S('m4','sit',(79.42,52.9+.76),-90,.35,z=Zd,c_top='#c9b79c',c_bot='#2f3540')                                             # 휴게 틀의 탁자
    S('f5','talk',(146.0,62.6),200,.2,z=.02); S('m5','look',(144.7,62.0),25,.6,z=.02); S('f2','talk',(121.4,29.9),100,.5); S('f4','talk',(121.0,31.1),-70,.1,c_top='#3c4a3f',c_bot='#3c4a3f')                               # 정원
# 달리는 차의 차로: (단지 좌표 꺾은선, 오른쪽으로 비킨 거리, 8초에 나눠 가는 칸 수, [(차, 변형, 색, 시각)], 전조등 불빛). sur_road.lifelanes 도 이것을 읽어 같은 차로에 차를 겹쳐 놓지 않는다. 시각은 교차로에서 서로 겹치지 않도록(가장 가까울 때 3.7 m) 골랐다(차로나 칸 수를 바꾸면 다시 고른다)
# 시청대로(NB SB1 SB2)는 구운 길(sur_road geo 의 flows)의 차로 가운데를 옮긴 값이다. 길을 다시 구워 차로가 바뀌면 이 줄도 맞춘다. 버스는 지하차도(sur_road.traffic)로 다닌다
NB=[(-38.4, -281.2), (-41.6, -140.2), (-43.2, -101.3), (-44.0, -38.1), (-46.0, 76.2), (-47.2, 163.3), (-49.8, 256.2), (-49.7, 264.3), (-49.2, 269.2)]
SB1=[(-56.2, 268.6), (-53.5, 177.3), (-52.6, 126.3), (-52.5, 105.3), (-53.2, 72.3), (-52.2, 42.3), (-50.7, -47.8), (-50.1, -101.8), (-50.5, -128.7), (-50.4, -137.7), (-46.6, -281.7)]
SB2=[(-58.5, 269.8), (-58.8, 254.0), (-58.8, 245.1), (-56.7, 173.0), (-55.8, 119.2), (-55.9, 72.6), (-53.9, -50.5), (-53.3, -101.6), (-53.3, -134.6), (-48.9, -281.7)]
NN=[(-104,162),(-77,165),(-52,173),(-30,177),(173,210),(194,214),(211,217)]; EE=[(194,214),(205,152),(221,72),(255,-112),(269,-190)]
# 국책연구원4로 두 차로(RR RQ)도 구운 길의 flows 그대로다
RR=[(-52.4,-118.0),(-13.2,-117.3),(26.0,-116.6),(62.2,-116.0),(101.4,-115.1),(140.6,-114.9),(176.8,-115.3),(216.0,-114.9),(255.2,-114.1)]; RQ=[(255.1,-110.4),(215.9,-111.1),(176.6,-111.6),(140.5,-111.1),(101.3,-111.3),(62.1,-112.2),(25.9,-112.9),(-13.3,-113.5),(-52.5,-114.2)]
LANES=[(NB,0.,5,[('ksedan',1,'white',.08),('ksuv',2,'dark',.36),('kev',0,'silver',.71)],True),(SB1,0.,5,[('ksuv',0,'white',.22),('ksedan',2,'black',.63)],True),(SB2,0.,5,[('kmini',0,'gray',.45),('ksedan',0,'pearl',.93)],True),
 (NN,2.7,3,[('ksedan',0,'gray',.34),('kev',1,'white',.68)],False),(NN[::-1],2.7,3,[('ksuv',1,'black',.76),('ksedan',1,'white',.50)],False),(EE,-1.8,4,[('ksedan',2,'white',.2),('ksuv',0,'silver',.98)],False),(EE,1.8,4,[('kmini',0,'white',.44)],False),(RR,0.,4,[('kev',0,'navy',.84)],False),(RQ,0.,4,[('ksedan',0,'white',.6)],False)]
def cars():
    import sys; r=random.Random(11); L=sys.modules.get('land'); ST=list(getattr(L,'STALLS',[])) if L else []
    if not ST: ST=[(-24+2.55*(i+.5),t,a) for t,a in((-20.3,math.pi/2),(-31.3,-math.pi/2),(-37.7,math.pi/2)) for i in range(15)]
    kinds=['ksedan']*6+['ksuv']*5+['kev']*3+['kmini']*1; cols=['white']*6+['pearl']*2+['black']*4+['dark']*3+['gray']*3+['silver']*2+['navy']*2+['mint','blue','red']
    for s,t,a in ST:
        if r.random()<.14: continue
        k=r.choice(kinds); b=a+(math.pi if r.random()<.38 else 0)+r.uniform(-.018,.018); x,y=st(s+r.uniform(-.10,.10),t+r.uniform(-.18,.18)); Car(k,r.randrange(3),r.choice(cols),Matrix.Translation((x,y,.0))@Matrix.Rotation(ANG+b,4,'Z'),uu(s,t),dirt=r.uniform(0,.22),lg='parked')
    t0=36.; s0=sR(t0)-.45-1.25; Car('ebus',0,'bus',Matrix.Translation((*st(s0,t0),roadz(*st(s0,t0))))@Matrix.Rotation(ANG+math.pi/2+.026,4,'Z'),uu(s0,t0),brake=.7)               # 정류장에 선 전기버스
    for p,off,k,c,b in LANES: ACT.append(Traffic(p,off,k,c,b))
def lampup():
    """전조등을 밤에 눈부시게(낮에는 city 가중치가 작아 은은한 주간등으로 보인다)"""
    m=bpy.data.materials.get('veh_head')
    if m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=30.
def build(open_floors=()):
    import time; t=time.time(); K.mats(); ACT.clear(); _BASE.clear(); _RT[:]=[None,None]; cars(); lampup(); t1=time.time(); people(); O_=[o for o in bpy.data.objects if o.get('b')=='life' and o.type=='MESH']; print('life 차',round(t1-t,1),'사람',round(time.time()-t1,1),'물체',len(O_),'메시',len({o.data.name for o in O_}),'면',sum({o.data.name:len(o.data.polygons) for o in O_}.values()),flush=True)
_BASE={}
def animate(t,p=1.):
    """t 초의 모습으로 옮긴다. animate(0) 과 animate(8) 은 같다. p<1 이면 조립 모션(assemble.py 와 같은 순서와 튀어나오는 방식)으로 아직 나타나지 않은 사람과 차를 접어 둔다"""
    if not _BASE.get('ok') or _BASE.get('n')!=len(ACT):
        _BASE.clear(); mv={o.name for a in ACT for o in (a.O if isinstance(a,Walkers) else [a.o] if isinstance(a,(Stander,Pacer)) else [q for _,_,c in a.C for q in c.o+([c.beam] if c.beam else [])])}; st_={a.o.name for a in ACT if isinstance(a,Stander)}
        _BASE.update(ok=1,n=len(ACT),fix=[(o,o.matrix_world.copy()) for o in bpy.data.objects if o.get('b')=='life' and (o.name not in mv or o.name in st_)],mv=[bpy.data.objects[n] for n in mv-st_],p=1.)
    for a in ACT: a.pose(t)
    if p>=1 and _BASE['p']>=1: return
    def pop(o):
        k0,ku,d=(.60,.35,.05) if o['k']=='person' else (.55,.40,.06); v=min(max((p-(k0+ku*o['u'])/1.01)/d,0),1); return Matrix.Scale(max(1+2.2*(v-1)**3+1.2*(v-1)**2,1e-4),4)
    for o,m in _BASE['fix']: o.matrix_world=m@pop(o)
    for o in _BASE['mv']: o.matrix_world=o.matrix_world@pop(o)
    _BASE['p']=p
