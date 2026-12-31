"""혁신성장(STEPI_1, 양자컴퓨터) → 글로벌전략(STEPI_2, 지구본 회의장): 우리가 키운 기술이 세계를 그린다
칩의 불이 꺼지고, 위쪽 단은 배선을 감아 천장으로 접혀 오르고 맨 아랫단은 받침 속으로 내려간다. 넷째 금판 한 장이 남아 가슴 높이로 떠오르며 곧게 일어선다(지구본의 대가 올라와 받친다)
→ 천장의 빛살이 고리로 감겨 들고, 접힌 회의 탁자가 오른쪽에서 미끄러져 와 판 곁에 선다 → 금판이 기운 축으로 반 바퀴 돈다. 동전이 돌면 공이 되듯, 판이 지나간 자리에 지구의 겉면이 남는다. 도는 판이 컴퍼스처럼 둥근 것들을 그린다: 앞으로 도는 끝은 단과 탁자를 부채처럼 펴며 의자를 한 자리씩 놓고, 그 위로 천장의 빛호를 긋는다. 뒤로 도는 끝은 막을 밀어 걷으며 나무 아치를 한 발에서 다른 발까지 세운다. 왼쪽에서는 물결 벽이 미끄러져 와 덮인다 → 걷힌 막은 창가 커튼이 되고, 겹친 아치가 뒤로 깊어진다
거꾸로: 같은 장을 1.2배로 되돌린다(판이 되돌며 지구의 겉면을 거두고, 커튼이 막으로 돌아오고, 판이 누워 양자컴퓨터에 다시 끼워진다)
  python morph2.py morph_stepi_leg1 strip"""
from morph2 import *
from morph_stepi_kit import *
pi=math.pi; K='STEPI'; I0=1; SEC=2.35; OFF=(17.42,.70); SOFT_EDGE=.05; FPS=int(os.environ.get('FPS','48'))                            # 의자가 한 자리씩 남는 대목은 빨라서 사이 장을 채우면 비쳐 보인다. 48 장을 모두 그린다(FPS=24 는 미리 볼 때만)
GC=np.array(ST.GC); GR=ST.GR; CC=np.array([44.5,6.3]); AX_=np.array(ST.AX)[:2]; G0=CC+AX_*1.75                # 다음 방 좌표
_vd=GC[:2]-np.array(ST.LABS[2][1][:2]); _vd/=np.linalg.norm(_vd); RT=Vector((_vd[1],-_vd[0],0)); POLE=(Vector((0,0,1))*math.cos(math.radians(23.4))-RT*math.sin(math.radians(23.4))).normalized(); AL=math.degrees(math.atan2(-RT.y,-RT.x))      # 화면 오른쪽, 지구의 축, 판의 왼쪽 끝이 가리키는 방위(43 도 남짓)
# ---- 시간표
TIN=Keys((.62,(-4.5,-.5,0)),(1.10,(0,0,0),bez(.34,.34))); WAV=Keys((.78,8.1),(1.56,0,bez(.34,.42))); WAX=Keys((1.56,-.72),(2.14,0,SOFT))      # 접힌 탁자가 들어오는 길, 물결 벽이 미끄러지는 길(왼쪽에서), 벽에 붙는 길
UP=Keys((.10,HZ[3]),(.98,4.0,bez(.42,.5))); GAP=.05
FI=Keys((.80,0),(2.18,180,bez(.22,.60))); FR=FI; FB=FI; FL=Keys((.86,0),(1.74,64,SOFT)); FC=Keys((.86,0),(1.66,125,SOFT))                                                          # 금판이 돈 각. 방이 바뀐 각: 앞쪽 면, 뒤쪽 면(막을 민다), 왼쪽 끝에서 번지는 면, 통로(문 쪽에서 앞으로)
G={}; DBG=os.environ.get('DBG','')                                                            # DBG=A|B 면 한 겹만 본다
def sp(q,w): return q if q/w>30 else w*math.log1p(math.exp(max(q/w,-60)))
D_=lambda n:bpy.data.objects[n]
def fold(t):
    """단과 탁자가 펴진 끝의 방위: 금판의 앞쪽 끝과 함께 돈다"""
    return 206.-sp(float(FI(t))-19.,2.5)
def hs(t): H=float(UP(t)); return [HZ[i]+sp(H+(3-i)*GAP-HZ[i],.05)-(sp(HZ[3]+(3-i)*GAP-HZ[i],.05) if t<.12 else 0) for i in range(3)]+[H]
def setup(C):
    global C_; C_=C; G.clear(); D=bpy.data.objects; rr=lambda c:np.hypot(c[:,0]-QC[0],c[:,1]-QC[1])
    G['p']=[D[f'q_p{i}'] for i in range(6)]; G['s']=[D[f'q_s{i}'] for i in range(5)]; G['w']=[D[f'q_w{i}'] for i in range(5)]; L=[o for o in D if o.type=='LIGHT' and o.light_linking.receiver_collection and o.light_linking.receiver_collection.name.startswith('stepi_quantum')]
    G['low']=[G['p'][5],G['s'][4],G['w'][4],D['q_bw']]; can=[C.split(o,'mo_can',where=lambda c:(rr(c)<1.93)&(c[:,2]>3.0)) for o in('q_base','q_g')]; base=[C.split(o,'mo_base',where=lambda c:(rr(c)<1.75)&(c[:,2]<.3)) for o in('q_base','q_g')]+[D['q_ring']]; rail=[C.split('q_base','mo_rail',where=lambda c:(rr(c)<2.0)&(c[:,2]<.8))]; C.dim([can[1]],('stepi_lsoft','stepi_lw'),'canlit'); C.dim([base[1]],('stepi_lv',),'baselit')
    C.act(can,pos=[(.78,0),(1.16,.46,HEAVE)]); C.act(G['low'],pos=[(.10,0),(.74,-1.34,bez(.45,.7))],show=(None,.76)); C.act(rail,pos=[(.12,0),(.62,-.80,SINK)]); C.act(base,pos=[(.58,0),(.86,-.24,SOFT)]); C.only(can+base+rail+G['low']+G['p'][:4]+G['s'][:4]+G['w'][:4],'A'); C.keep(G['p']+G['s']+G['w'])
    # 막: 도는 면에 밀려 오른쪽으로 모였다가 창가로 가서 커튼이 된다
    bn=lambda c:np.floor((wrap(np.degrees(np.arctan2(c[:,1]-QC[1],c[:,0]-QC[0]))+45)+64)/3.9); cur=[q for o in('q_base','q_g') for q in C.pieces(o,'mo_cur_'+o,where=lambda c:(rr(c)>2.46)&(rr(c)<2.74),by=bn)]; b=[int(o.name.rsplit('_',1)[1]) for o in cur]; bs=sorted(set(b)); G['cur']=[(o,(i+.5)*3.9-109,bs.index(i),len(bs)) for o,i in zip(cur,b)]; C.only(cur,'A'); C.keep(cur); print('막',len(cur),len(bs))
    # 전시대: 창가 셋은 오른쪽으로 나가고, 안쪽 둘은 막 뒤로 들어간다
    for (x,y),d,t0,t1 in(((22.9,5.5),(-2.9,.2),.04,.62),((24.5,4.0),(-4.4,.2),.07,.74),((26.0,2.55),(-5.4,0.),.12,.84),((32.3,8.9),(0,-5.4),.06,.80),((33.3,5.9),(0,-3.2),.02,.70)): O=near(C,x,y,.55,2.3); underglow(C,O,(x,y),x==22.9); C.only(O,'A'); C.act(O,pos=[(t0,(0,0,0)),(t1,(*d,0),bez(.45,.6))],show=(None,t1))
    O=near(C,29.9,1.6,.55,2.4); C.only(O,'A'); C.act(O,show=(None,.90)); print('막 뒤의 전시대',[o.name for o in O])                                # 막에 가려 있는 동안 치운다
    l=near(C,31.3,10.75,.6,1.6,('lec','scr')); C.only(l,'A'); C.act(l,pos=[(.06,(0,0,0)),(.80,(-1.2,2.7,0),bez(.45,.6))],show=(None,.80))
    # ---- 다음 방: 대, 자오환, 지구본
    ped=[C.split(o,'mo_ped',where=lambda c:(np.hypot(c[:,0]-GC[0],c[:,1]-GC[1])<.55)&(c[:,2]<1.06)) for o in('cou','cou_s')]; mer=[D['stepi_meridian']]; gl=[D['stepi_globe']]; G['gl']=gl; G['mer']=mer; C.cut(mer,'mer','z')
    for m in C.own(gl).values():                                                                  # 판이 지나간 경도만 보인다: 판의 양 끝에서 한 쪽씩
        T=m.node_tree; N=NT(T); X=N.math; i,src=surf_in(T); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[0]; f=X('MULTIPLY',X('FRACT',X('DIVIDE',X('ADD',X('MULTIPLY',X('SUBTRACT',u,.5),360.),28.+360.),180.)),180.); a=X('LESS_THAN',f,C.knob(N,'gl',999.)); T.links.new(N.n('ShaderNodeMixShader',i0=a,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); had=any(n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('Haze') for n in T.nodes); had and aov(T,a); print('지구본 재질',m.name,had)
    C.act(ped,pos=[(.50,-1.08),(.95,0,HEAVE)],show=(.50,None)); C.dup(ped+mer+gl+[G['p'][4]]+L); C.keep([G['p'][4]])
    # 아치: 왼발에서 자라 오른발까지 선다. 겹친 채 드러나 뒤로 깊어진다
    O=[D['gate'],D['gate_s'],D['gate_g']]; C.only(O,'B'); G['gate']=O; G['ar']=[]
    for o in O:
        g=Rig(C,o); P=g.P0; m,n=P[:,0]-G0[0],P[:,1]-G0[1]; g.v=m*AX_[0]+n*AX_[1]; h=-m*AX_[1]+n*AX_[0]; z=P[:,2]-.14; g.i=np.clip(np.round(g.v/.56),0,11); g.r=np.hypot(h,np.maximum(z,0)); g.f=np.degrees(np.arctan2(np.maximum(z,0),h)); g.d=np.minimum(z,0); G['ar'].append(g)      # g.f: 왼발 0 도, 꼭대기 90 도, 오른발 180 도
    def bow(N,w): u=N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',w(0),G0[0]),-AX_[1]),N.math('MULTIPLY',N.math('SUBTRACT',w(1),G0[1]),AX_[0])); return N.math('DEGREES',N.math('ARCTAN2',N.math('MAXIMUM',N.math('SUBTRACT',w(2),.14),0.),u))
    cutf(C,[D['dawn']],'dawn',bow); C.dup([D['dawn']]); C.keep([D['dawn']])
    # 회의 단과 탁자: 부채처럼 접힌 채 들어와 판과 함께 펴진다. 긴 것(단, 상판, 앞판)은 끝점을 당겨 접고, 작은 것(마이크, 종이, 살)은 끝에 타고 와 제자리에 남는다
    rc=lambda c:np.hypot(c[:,0]-CC[0],c[:,1]-CC[1]); O=[C.split(o,'mo_tb_'+o,where=lambda c:(rc(c)<4.6)&(rc(c)>1.6)&(c[:,2]<1.6)) for o in('cou','cou_s','cou_g')]+[D['stepi_checklamps']]; C.only(O,'B'); G['tb']=O; G['fan']=[]
    for o in O:
        g=Rig(C,o); P=g.P0; g.r=np.hypot(P[:,0]-CC[0],P[:,1]-CC[1]); g.a=np.degrees(np.arctan2(P[:,1]-CC[1],P[:,0]-CC[0]))%360; me=o.data; q=islands(me); st=np.zeros(len(me.polygons),'i4'); me.polygons.foreach_get('loop_total',st); vi=np.zeros(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',vi); iv=np.zeros(len(P),int); iv[vi]=np.repeat(q,st); n=iv.max()+1; lo=np.full(n,1e9); hi=-lo; np.minimum.at(lo,iv,g.a); np.maximum.at(hi,iv,g.a); g.c=((lo+hi)/2)[iv]; g.k=(hi-lo)[iv]<14; G['fan'].append(g)
    O=[o for o in D if o.name.lstrip('0').startswith('scr') and o.type=='MESH' and o not in C.clones and math.hypot(*(C.center(o)[:2]-CC))<4.4]; C.cut(O,'scr','z'); C.dup(O); C.keep(O); G['scr']=[(o,math.degrees(math.atan2(C.center(o)[1]-CC[1],C.center(o)[0]-CC[0]))%360) for o in O]; print('탁자',[len(g.P0) for g in G['fan']],'화면',len(O))
    # 천장의 빛살은 고리로 감겨 들고, 빛호가 판을 따라 그어진다
    ray=[C.split(o,'mo_ray_'+o,where=lambda c:(rr(c)>1.86)&(rr(c)<6.6)&(c[:,2]>3.19)&(c[:,2]<3.28),mat=('stepi_brass','stepi_lw','stepi_lv')) for o in('s2','s2g')]; ray=[o for o in ray if o]; C.only(ray,'A'); C.cut(ray,'ray','r',c=tuple(QC)); print('빛살',[len(o.data.polygons) for o in ray])
    ring=lambda c:np.clip(np.round((rc(c)-1.575)/.8),0,3); O=[q for o in('cou','cou_g') for q in C.pieces(o,'mo_hoop_'+o,where=lambda c:(rc(c)<4.3)&(c[:,2]>3.1),by=ring)]
    for i in range(4): C.cut([q for q in O if q.name.endswith(f'_{i}')],f'rg{i}','a',c=tuple(CC),over=True)
    C.dup(O); G['hoop']=O; print('빛호',[q.name for q in O])
    # 물결 벽, 통로의 선과 나무 천장(두 방의 통로가 0.7 m 어긋나 있어 앞 방의 것을 미리 옮겨 둔다)
    O=[D['wav'],D['wavg']]; C.dup(O); G['wav']=C.keep(O)
    O=[C.split(o,'mo_lane_'+o,where=lambda c:c[:,1]>10.9) for o in('lane','laneg')]; only(C,O,'A'); C.act(O,pos=[(.10,(0,0,0)),(.92,(0,-OFF[1],0),SOFT)])
    # 의자: 도는 면의 앞자락을 타고 와 한 자리씩 선다
    G['ch']=[]
    for o in D:
        if o.name.startswith('i_stepi_chair') and o.type=='EMPTY' and o not in C.clones:
            c=C.center(o); r=math.hypot(c[0]-CC[0],c[1]-CC[1])
            if r<4.6: a=math.degrees(math.atan2(c[1]-CC[1],c[0]-CC[0]))%360; X=C.inv@o.matrix_world; G['ch'].append((o,a,tuple(c),float(wrap(math.degrees(math.atan2(X[1][0],X[0][0]))-a-90.))))
    O=[q[0] for q in G['ch']]; C.dup(O); C.keep(O); print('의자',len(O),sorted((round(q[1]),round(q[3])) for q in G['ch']),flush=True)
    C.only([D['stepi_checkglass']],'B')
def pose(C,u):
    t=C.t; h=hs(t); c=(*QC,)
    for i in range(4): C.move([G['p'][i]],TR((0,0,h[i]-HZ[i])))
    for i in range(4):
        k=(h[i]-h[i+1])/(HZ[i]-HZ[i+1]) if i<3 else 1.; C.move([G['s'][i],G['w'][i]],TR((*c,h[i]))@Matrix.Diagonal((1,1,max(k,.02),1))@TR((-c[0],-c[1],-HZ[i])))
    # 금판
    f=float(FI(t)); H=float(UP(t)); z=GC[2]-sp(GC[2]-(HZ[4]+H-HZ[3]),.04) if t>.1 else HZ[4]; tl=float(Keys((.40,0),(.94,90,HEAVE))(t)); s=1-(1-.768/QR[4])*s1(.92,1.12,t)-.03*s1(2.18,2.27,t); C.move([G['p'][4]],TR((*c,z))@Matrix.Rotation(math.radians(-f),4,POLE)@Matrix.Rotation(math.radians(tl),4,RT)@Matrix.Diagonal((s,s,1,1))@TR((-c[0],-c[1],-HZ[4]))); C.show([G['p'][4]],t<2.32)
    C.show([bpy.data.objects['stepi_checkglass']],t>1.74)                                     # 등 아래 유리판은 거리가 섞여 적혀 앞 방이 비친다. 면이 다 지난 뒤에 끼운다
    C.show(G['gl'],t>.80); C.turn(gl=f if f<179.9 else 999.,mer=float(Keys((.92,.90),(1.18,2.75,SOFT))(t)),canlit=glim(1-s1(.55,1.0,t)),baselit=glim(1-s1(.4,.8,t))); C.show(G['mer'],t>.91)
    v=1-s1(.02,.30,t); M['stepi_chip'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=17*glim(v); M['stepi_lring'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5.5*glim(v)
    # 막
    e=AL-float(FB(t)); g=s1(1.27,1.67,t)
    for o,a,j,n in G['cur']:
        q=e-1.2-.42*j-a; b=a-6.*math.log1p(math.exp(min(-q/6.,40))) if t>.82 else a; bx=QC+2.6*np.array([math.cos(math.radians(b)),math.sin(math.radians(b))]); tx=np.array([27.0-2.75*(j+.5)/n,.93]); p=bx+(tx-bx)*g; rot=(b-a)*(1-g)+(-90-a)*g; r0=QC+2.6*np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]); C.move([o],TR((*p,0))@Matrix.Rotation(math.radians(rot),4,'Z')@TR((-r0[0],-r0[1],0)))
    # 아치
    for g in G['ar']:
        if t<.80 or t>=2.06: g.set(None); continue
        V=184.*(f-20.-.8*g.i)/112.-2.; q=np.radians(np.clip(np.minimum(g.f,V),0,180)); h=g.r*np.cos(q); z=.14+g.r*np.sin(q)+g.d*np.where(g.f<90,1.,np.clip((V-177.)/4.,0,1))-.22*np.clip(-V/12.,0,1); v=g.v-.52*g.i*(1-GLIDE(np.clip((t-1.04-.01*g.i)/.90,0,1))); g.set(np.stack([G0[0]+AX_[0]*v-AX_[1]*h-OFF[0],G0[1]+AX_[1]*v+AX_[0]*h-OFF[1],z],-1))
    C.show(G['gate'],t>=2.06); C.show([D_('dawn')],t>.80); C.turn(dawn=184.*(f-28.8)/112.-2.); k=1-float(GLIDE(np.clip((t-1.15)/.90,0,1))); C.move([D_('dawn')],TR((-AX_[0]*5.72*k,-AX_[1]*5.72*k,0)))
    # 단과 탁자, 의자: 맨 앞 의자는 펴지는 끝에 타고 와 제자리마다 하나씩 남는다(타고 있는 동안 의자들은 한 자리에 똑같이 겹쳐 하나로 보인다)
    F=fold(t); T=TR(tuple(TIN(t))); on=t>.62; end=F<69.; dx=TIN(t); rot=lambda d:T@TR((*CC,0))@Matrix.Rotation(math.radians(d),4,'Z')@TR((-CC[0],-CC[1],0)); C.show([q[0] for q in G['ch']+G['scr']],on); C.show(G['tb'],end)
    for g in G['fan']:
        if not on or end: g.set(None); continue
        x=(F+3.-g.c)/1.2; a=np.radians(np.where(g.k,g.a+1.2*np.logaddexp(0,x),np.maximum(g.a,F))); g.set(np.stack([CC[0]-OFF[0]+dx[0]+g.r*np.cos(a),CC[1]-OFF[1]+dx[1]+g.r*np.sin(a),g.P0[:,2]],-1))
    for o,a in G['scr']: C.move([o],rot(sp(F+3.-a,1.2)))
    for o,a,p,y in G['ch']: d=sp(F+6.6-a,1.2); C.move([o],rot(d)@TR(p)@Matrix.Rotation(math.radians(-y*s1(0.,9.,d)),4,'Z')@TR((-p[0],-p[1],-p[2])))
    # 천장, 물결 벽
    C.turn(ray=float(Keys((.44,6.9),(1.0,1.80,bez(.40,.55)))(t)),**{f'rg{i}':228.-f+3.*i if f>2 else 999. for i in range(4)},scr=99. if on else -9.)
    C.show(G['hoop'],t>.80); C.show(G['wav'],t>.78); t>.78 and C.move(G['wav'],TR((float(WAX(t)),float(WAV(t)),0)))
def turned(p,u):
    """금판을 이은 면이 지나간 쪽이 양수(m)"""
    t=u*SEC; f,k,g=float(FR(t)),float(FB(t)),float(FL(t)); q=C_.hull(p); r=np.maximum(np.hypot(q[...,0]-QC[0],q[...,1]-QC[1]),.05); a=np.degrees(np.arctan2(q[...,1]-QC[1],q[...,0]-QC[0])); b=(AL-a)%360.; o=f<=.01      # b: 왼쪽 끝에서 뒤로 돌아간 각. 180 부터는 오른쪽 끝에서 앞으로 돌아온 쪽
    back=np.where(b<270,k-b,0.*b-90.); fore=np.where(b>180,f-(b-180.),b-180.-(0. if f<30 else -4.)); left=g-(360.-b); d=np.maximum(np.maximum(back,fore),left); e=C_.eye; y=np.where(q[...,2]>2.7,e[1]+(q[...,1]-e[1])*(2.93-e[2])/np.maximum(q[...,2]-e[2],.5),q[...,1]); d=np.where((y>10.75)&(b>180),float(FC(t))-(360.-b),d);      # 통로는 다음 방의 나무 천장 끝선에서 나뉜다
    d=np.full(r.shape,9.) if f>=179.9 else np.radians(np.full(r.shape,-90.) if o else d)*r; w=float(WAV(t)); yw=e[1]+(q[...,1]-e[1])/np.maximum(q[...,0]-e[0],.5)*(35.9-e[0]); d=np.where((q[...,2]<.1)&(yw>4.3)&(f<179.9),np.minimum(d,yw-4.25-w if t>.78 else -9.),d)      # 바닥에 비친 벽도 물결 벽이 지나간 뒤에 바뀐다
    return np.where((q[...,0]>35.2)&(q[...,1]>4.3)&(q[...,2]>.03)&(q[...,2]<3.3),q[...,1]-4.25-w if t>.78 else -9.,d)      # 물결 벽이 덮은 데까지는 다음 방
def front(p,u,l,pa):
    if DBG: return np.full(p.shape[:-1],float(DBG=='B'))
    t=u*SEC; q=snap(p,C_.eye,lambda p:(np.hypot(p[...,0]+OFF[0]-CC[0],p[...,1]+OFF[1]-CC[1])<4.7)&(p[...,2]<1.37)|(np.hypot(p[...,0]-QC[0],p[...,1]-QC[1])<1.)); k=soft(turned(q,u),SOFT_EDGE); r=np.hypot(q[...,0]-QC[0],q[...,1]-QC[1]); own=(r<.95)&(q[...,2]>.034)&(q[...,2]<3.0); k=np.where(own,s1(1.0,2.0,t),k)
    # 두 겹에 똑같이 있는 것(탁자와 의자, 빛호, 아치)은 자르지 않고 빛만 천천히 바꾼다
    x,y,z=q[...,0]+OFF[0]-CC[0],q[...,1]+OFF[1]-CC[1],q[...,2]; r=np.hypot(x,y); k=np.where((r<4.6)&(r>1.6)&(z>.035)&(z<1.4)|(r<4.2)&(z>3.18)&(z<3.262),s1(.95,1.55,t),k); m,n=q[...,0]+OFF[0]-G0[0],q[...,1]+OFF[1]-G0[1]; v=m*AX_[0]+n*AX_[1]; h=-m*AX_[1]+n*AX_[0]; k=np.where((v>-.3)&(v<7.2)&(np.abs(h)<3.2)&(z>.03)&(z<3.2)&(q[...,1]>1.35),s1(1.02,1.6,t),k)
    if l=='B' and t>1.18 and np.ndim(pa)==3: a=snap(pa,C_.eye); c=(a[...,1]>.80)&(a[...,1]<1.08)&(a[...,2]>.035)&(a[...,0]>23.8)&(a[...,0]<27.6)&(q[...,1]<1.3); k=np.where(c,soft(turned(a,u),SOFT_EDGE),k)      # 창가로 간 막은 막의 자리로만 가른다: 두 겹의 커튼이 어긋난 틈으로 창틀이 비치지 않는다
    return k
def ease(u):
    """첫 장에는 다음 방에서 베껴 온 것이 감춰져 있지만 빛나는 면의 빛은 새어 나온다. 그때만 꺼 둔다"""
    o=u<=0; C_.G0.update(scr=-9. if o else 1e4,dawn=-9. if o else 1e4,**{f'rg{i}':999. if o else -1e4 for i in range(4)}); return smooth(u)
def layers(u):
    t=u*SEC
    if DBG: return DBG
    return 'A' if t<=.80 else 'B' if t>=2.18 else 'AB'
