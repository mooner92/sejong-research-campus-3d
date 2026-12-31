"""국제거시금융(KIEP_0) → 무역통상안보(KIEP_1)
지도 위 빛의 호가 서울로 감겨 들어간다 → 세계지도 벽이 태평양 한가운데부터 경선마다 갈라져 돌아서고, 병풍처럼 양 끝으로 걷힌다. 그 너머로 교역품 진열벽과 창이 보인다
→ 큰 해도 두루마리가 오른쪽에서 굴러 들어와 탁자 높이로 풀린다. 두루마리의 축이 지나간 자리부터 방이 바뀐다 → 펴진 종이에 물이 배어 바다가 되고, 그 위로 부두와 배가 차례로 떠오른다. 부두에서 새 항로의 호가 뻗는다
거꾸로: 같은 장을 1.15배로 되돌린다(배와 부두가 물에 잠기고 해도가 올라와 오른쪽으로 감겨 나가고 지도가 닫힌다)
엔진은 morph2.py: python morph2.py morph_kiep_leg0 strip"""
from morph2 import *
import bmesh,inst_kiep as KP
from morph_kiep_edge import mend,clean
K='KIEP'; I0=0; SEC=2.6; OFF=(16.,0.); SOFT_EDGE=.05
BACK=Keys((0,0),(2.45,1,SOFT))
CHART='/srv/render/morph/tex/kiep_chart_wide.jpg'
# ---- 휜 벽(inst_kiep.room1 과 같은 식)
WALL,LG=KP.bowwall((16.74,11.16),(8.6,2.0),.95); S0=(LG-KP.MW)/2-.12; _c=math.dist((16.74,11.16),(8.6,2.0)); RW=(_c*_c/4+.95**2)/1.9; BE=math.asin(_c/2/RW)
_A,_B=np.array((16.74,11.16)),np.array((8.6,2.0)); _T=(_B-_A)/_c; _N=np.array((_T[1],-_T[0])); CW=(_A+_B)/2+_N*(RW-.95)
def sd(x,y):
    """벽을 따라 s, 앞으로 나온 거리 d"""
    q=np.stack([np.asarray(x)-CW[0],np.asarray(y)-CW[1]],-1); return (np.arctan2(q@_T,-(q@_N))+BE)*RW,RW-np.hypot(q[...,0],q[...,1])
CUTS=np.array([S0+math.radians(lo-KP.LON0_)*KP.SC for lo in range(-60,391,15)]); CUTS=CUTS[(CUTS>.12)&(CUTS<LG-.12)]; EDGE=np.r_[0.,CUTS,LG]; NP=len(EDGE)-1; MIDS=(EDGE[1:]+EDGE[:-1])/2
SM=float(CUTS[np.argmin(abs(CUTS-(S0+math.radians(165-KP.LON0_)*KP.SC)))])                     # 여기서 갈라진다: 태평양 한가운데
# ---- 두루마리: 축의 x. X0..X1 은 항만 탁자(앞 방 좌표)
X0,X1,Y0,Y1=5.53,14.57,5.175,9.925; LP=X1-X0; R0,RC=.42,.045; TH=(R0*R0-RC*RC)*math.pi/LP; ZP=.684
XR=Keys((.36,3.7),(1.66,X1,bez(.26,.46))); _t=np.linspace(0,3,3001); _x=np.array([XR(q) for q in _t])
def tp(x): return np.interp(x,_x[360:1661],_t[360:1661])                                       # 두루마리가 x 를 지나는 때
LEAD=lambda t:4.4*S(.84,1.46,t); FR=lambda t:float(XR(t))+float(LEAD(t))                                                   # 방이 바뀌는 면: 두루마리의 축. 끝에서는 앞서 나가 방 끝까지 간다
def beyond(p):
    """눈에서 p 까지의 선이 지도 벽의 자리를 뚫고 나가면 참: 열린 틈으로 보이는 것"""
    e=C_.eye; q=np.array([e[0],e[1]])-CW; d=p[...,:2]-e[:2]; a=(d*d).sum(-1)+1e-9; b=(d@q); c=q@q-(RW+.33)**2; k=(-b+np.sqrt(np.maximum(b*b-a*c,0)))/a; s,_=sd(e[0]+d[...,0]*k,e[1]+d[...,1]*k); z=e[2]+(p[...,2]-e[2])*k
    return (k<1)&(s>-.02)&(s<LG+.02)&(z>.1)&(z<3.52)
def dist(p,u,l,pa):
    t=u*SEC; e=C_.eye; pa,da,oa=mend(pa,e); f=float(FR(t))
    def side(p,b): d=np.where(b,1.,f-C_.hull(p)[...,0]); m=d>0; c=clean(m); return np.where(c==m,d,np.where(c,9.,-9.))
    ba=beyond(pa); ka=np.where(oa,9.,side(pa,ba))
    if l=='A': return ka
    p,db,ob=mend(p,e); x,y,z=p[...,0],p[...,1],p[...,2]; air=(x>4.)&(x<16.1)&(z<2.6)&(y>3.2)&(y<13.2)&((z>1.15)&(t<1.35)|(z>.5)&((y>10.2)|(x>14.8)))
    d=side(p,beyond(p)|ba); d=np.where(air,ka,d); return np.where(ob&(db>da),np.minimum(d,ka),d)      # 진열장 유리 너머의 물건은 거리가 짧게 적힌다. 빈 허공에 찍힌 점은 앞 방 겹의 그 화소를 따른다
def clock(C,u): return 0.,-3.2*(1-float(SOFT(np.clip((C.t-1.25)/1.27,0,1))))                    # 항만의 원래 동작이 이어져 정지 화면에 멎는다: 배가 접안하고 붐이 내려온다
def cutmesh(o,planes):
    """벽을 세로로 가르는 면들(s)에서 메시를 자른다"""
    me=o.data; v=get(me.vertices,'co',len(me.vertices),3,'f4'); s=sd(v[:,0],v[:,1])[0]; lv=get(me.loops,'vertex_index',len(me.loops),1,'i4'); st=get(me.polygons,'loop_start',len(me.polygons),1,'i4'); a,b=np.minimum.reduceat(s[lv],st),np.maximum.reduceat(s[lv],st); B=bmesh.new(); B.from_mesh(me); B.faces.ensure_lookup_table(); J=[[B.faces[i] for i in np.nonzero((a<q-1e-4)&(b>q+1e-4))[0]] for q in planes]
    for q,F in zip(planes,J):
        F=[f for f in F if f.is_valid]
        if F: f=q/RW-BE; bmesh.ops.bisect_plane(B,geom=[*F,*{e for f_ in F for e in f_.edges},*{w for f_ in F for w in f_.verts}],dist=1e-5,plane_co=WALL(q,0,0),plane_no=(*(_N*math.sin(f)+_T*math.cos(f)),0))
    B.to_mesh(me); B.free(); me.update()
def setup(C):
    global C_; C_=C; D=bpy.data.objects
    # 지도 벽: 경선에서 갈라 판 한 장씩
    wall=C.split('kiep_r1','mo_wall',where=lambda c:(lambda s,d:(s>-.03)&(s<LG+.03)&(d>-.2)&(d<.32)&(c[:,2]>.31)&(c[:,2]<3.499))(*sd(c[:,0],c[:,1]))); pins=C.split('kiep_r1g','mo_pins',where=lambda c:(lambda s,d:(s>.1)&(s<LG-.1)&(d>.12)&(d<.32)&(c[:,2]>.35)&(c[:,2]<3.47))(*sd(c[:,0],c[:,1])))
    by=lambda c:np.clip(np.digitize(sd(c[:,0],c[:,1])[0],CUTS),0,NP-1); C.pan=[[] for _ in range(NP)]
    for o in(wall,D['kiep_map'],D['kiep_maphalo'],pins):
        if o is not pins: cutmesh(o,CUTS)
        for q in C.pieces(o,by=by): C.pan[int(q.name.rsplit('_',1)[1])].append(q)
    for i in range(NP):                                                                          # 잘린 옆면
        b=MB()
        for q in(EDGE[i]+.0004,EDGE[i+1]-.0004): b.add([WALL(q,d,z) for d,z in((-.16,.02),(0,.02),(0,3.56),(-.16,3.56))],[(0,1,2,3)],M['kiep_wal'])
        C.pan[i].append(C.put(b,f'mo_cap{i}',layer='A'))
    [C.only(q[:-1],'A') for q in C.pan]; [C.keep(q) for q in C.pan]; print('지도 판',NP,[len(q) for q in C.pan][:8],flush=True)
    C.cut(C.find('kiep_arcs','kiep_voyage',room=0),'arc','u')
    # 천장의 황동 막대: 면이 오기 전에 차례로 천장으로 걷힌다
    wv=C.find('kiep_wave',room=0); C.act(wv,pos=[(0,0),(.42,1.02,bez(.5,.5))],each=True,lag=lambda c:.10+.075*max(c[0]-3.1,0))
    # 다음 방: 천장 늑골
    ribs=[]; xs=np.arange(17+.75,33-.3,.8)
    ribs=C.pieces('kiep_r2','mo_rib',where=lambda c:(np.abs(c[:,0:1]-xs[None]).min(1)<.036)&(c[:,2]>.44)&~((c[:,1]>1.40)&(c[:,1]<2.40)&(c[:,2]<2.36))&~((c[:,0]>21.4)&(c[:,0]<30.7)&(c[:,1]>5.1)&(c[:,1]<10.)&(c[:,2]<1.5)),by=lambda c:np.abs(c[:,0:1]-xs[None]).argmin(1)); print('늑골',len(ribs))
    C.act(ribs,pos=[(0,1.2),(.46,0,HEAVE)],each=True,lag=lambda c:float(np.interp(c[0]-16,_x[360:1661]+LEAD(_t[360:1661]),_t[360:1661]))-.06)
    # 항만 탁자: 두루마리의 축까지만 있다
    Z=KP.ZT; tab=lambda c:(c[:,0]>21.45)&(c[:,0]<30.65)&(c[:,1]>5.1)&(c[:,1]<10.02); ins=lambda c:(c[:,0]>21.52)&(c[:,0]<30.58)&(c[:,1]>5.17)&(c[:,1]<9.93); blk=lambda c:np.clip((c[:,0]-21.86)//1.2,0,6).astype(int)
    up=C.pieces('kiep_r2','mo_yard',where=lambda c:ins(c)&(c[:,2]>Z+.0025)&(c[:,2]<1.45),by=blk)+C.pieces('kiep_r2s','mo_yards',where=ins,by=blk)+C.pieces('kiep_r2g','mo_yardg',where=lambda c:ins(c)&(c[:,2]>Z-.06)&(c[:,2]<1.45),by=blk)
    table=[C.split('kiep_r2','mo_table',where=lambda c:tab(c)&(c[:,2]<Z+.05)),C.split('kiep_r2g','mo_tableg',where=lambda c:tab(c)&(c[:,2]<.2))]; C.cut(table,'tab','x')
    # 떠오르는 것: 같은 배와 크레인은 한 묶음으로
    G={}
    for o in up: G.setdefault('y'+o.name.rsplit('_',1)[1],[]).append(o)
    for o in C.find('kiep_ship','kiep_tug','kiep_sts','kiep_dc','kiep_trk','kiep_trn','kiep_box','kiep_bon'):
        b=C.bounds(o)
        if 21<C.center(o)[0]<31 and b[:,2].min()>-1: n=o.name.split('.')[0]; k=n[:10] if n.startswith('kiep_ship') else 'c%d'%round(C.center(o)[0]/.45) if n.startswith(('kiep_dc','kiep_sts')) else 't' if n[:8] in('kiep_trk','kiep_trn','kiep_box','kiep_bon') else o.name; G.setdefault(k,[]).append(o)
    G.pop('kiep_shipD',None); C.rise=[]
    G['kiep_shipD']=[o for o in D if o.name.startswith('kiep_shipD')]; print({k:len(v) for k,v in G.items()},flush=True)
    for k,O in G.items():
        b=np.concatenate([C.bounds(o) for o in O]); x=22.9 if k in('t','kiep_shipC','kiep_shipD') else b[:,0].max(); h=max(b[:,2].max()-Z,.1)+.06 if k!='kiep_shipD' else .6; t0=float(tp(min(x-16,X1)))+(.28 if k[:9]=='kiep_ship' else .22); C.act(O,pos=[(t0,-h),(min(t0+.72,2.48),0,HEAVE)],show=(t0,None)); C.rise.append((k,round(t0,2),round(h,2)))
    print('떠오름',C.rise,flush=True)
    C.cut(C.find('kiep_tarc',room=1),'tarc','u'); C.cut(C.find('kiep_lane',room=1),'lane','u')
    pr=[D['kiep_prop']]; C.act(pr,rot=[(.7,150),(2.35,0,GLIDE)],axis=(math.sin(-.35),-math.cos(-.35),0),pivot=(23.4,2.5,1.42))
    # 해도: 앞면은 해도, 뒷면은 민종이
    m=newmat('mo_chart','#d9c9a4',.8); N,p=nt(m); im=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); im.image=bpy.data.images.load(CHART,check_existing=True); o_=N.n('ShaderNodeTexCoord').outputs['Object']; back=N.ramp(N.noise(N.n('ShaderNodeUVMap').outputs[0],14,5),[(.3,'#b9a57c'),(.7,'#d8c79f')]); N.t.links.new(N.mix(N.n('ShaderNodeNewGeometry').outputs['Backfacing'],back,im.outputs[0]),p.inputs['Base Color'])
    C.pap=C.grid('mo_paper',420,25,m); d=C.pap.o.data.uv_layers[0].data; a=get(d,'uv',len(d),2,'f4'); d.foreach_set('uv',np.stack([1-a[:,1],1-a[:,0]],-1).astype('f4').ravel())      # 격자의 u=옆(y), v=길이(x) → 해도의 가로·세로
    s=MB(); [s.lathe((0,0,0),[(.001,-.0),(RC,0)],M['kiep_brass'],24)]; L=(Y1-Y0)/2+.02; s.cyl((0,-L,0),RC*.92,2*L,M['kiep_brass'],28,axis=Vector((0,1,0)))
    for e in(-1,1):
        q=[(.001,0),(.062,0),(.066,.012),(.066,.03),(.050,.042),(.040,.06),(.056,.085),(.060,.105),(.050,.128),(.026,.142),(.001,.146)]; n=28
        for (r0,z0),(r1,z1) in zip(q,q[1:]): v=[(r*math.cos(a),e*(L+z),r*math.sin(a)) for r,z in((r0,z0),(r1,z1)) for a in np.arange(n)*2*math.pi/n]; s.add(v,[((i,(i+1)%n,(i+1)%n+n,i+n) if e<0 else (i+n,(i+1)%n+n,(i+1)%n,i)) for i in range(n)],M['kiep_brass'])
    C.rod=C.put(s,'mo_core',smooth=True)
    y=np.linspace(Y0,Y1,25); C.ny=(np.random.RandomState(3).rand(30,8)); C.yy=y
def panels(C,t):
    pitch=.042; e1=float(Keys((.20,SM),(1.02,LG-.14-pitch*(MIDS>SM).sum(),bez(.42,.42)))(t)); e0=float(Keys((.20,SM),(1.22,.14+pitch*(MIDS<SM).sum(),bez(.42,.42)))(t)); R_=np.nonzero(MIDS>SM)[0]; L_=np.nonzero(MIDS<SM)[0][::-1]
    for g,I_ in((1,R_),(-1,L_)):
        for k,i in enumerate(I_):
            s=MIDS[i]; a=84*float(SOFT(np.clip((t-.10-.030*k)/.42,0,1)))+(32 if g>0 else 38)*s1(.72,1.12,t); tgt=(e1 if g>0 else e0)+g*pitch*(k+.5); d=g*(tgt-s); w=.10; push=w*math.log1p(math.exp(min(d/w,40))) if d<40*w else d; push=max(push-w*math.log1p(math.exp(min(g*((SM+g*pitch*(k+.5))-s)/w,40))),0.); s2=s+g*push
            C.move(C.pan[i],TR(WALL(s2,-.08,0))@Matrix.Rotation((s2-s)/RW*TURN_-math.radians(g*a),4,'Z')@TR(-Vector(WALL(s,-.08,0))))
TURN_=1.                                                                                          # 벽을 따라 갈 때 접선이 도는 방향(아래에서 잰다)
_f=lambda s:math.atan2(*(np.array(WALL(s+.01,0,0))-np.array(WALL(s-.01,0,0)))[[1,0]]); TURN_=math.copysign(1.,math.atan2(math.sin(_f(7)-_f(5)),math.cos(_f(7)-_f(5))))
def pose(C,u):
    t=C.t; panels(C,t); xr=float(XR(t)); done=max(xr-X0,0.); C.turn(arc=float(Keys((.02,1.001),(.50,-.01,bez(.35,.6)))(t)),tab=xr+16 if t<1.655 else 99,tarc=float(Keys((1.62,-.01),(2.42,1.001,SOFT))(t)) if t<2.42 else 9,lane=float(Keys((1.45,-.01),(2.2,1.001,SOFT))(t)) if t<2.2 else 9)
    if .40<t<2.5:
        s=np.linspace(0,LP,420); x,z=roll(s,done,RC,TH); x=x+X0+min(xr-X0,0.); age=np.where(s<=done,t-tp(X0+s),0.)[:,None]; q=(s[:,None]*1.7+C.yy*2.3)
        n=.5*np.sin(1.9*s[:,None]+.8*np.sin(1.3*C.yy)+.6)+.3*np.sin(3.1*C.yy+1.1*s[:,None])+.2*np.sin(5.3*s[:,None]-2.7*C.yy); g=np.clip(age/.10,0,1)*np.exp(-np.maximum(age,0)/.35)
        zz=ZP+z[:,None]+.016*n*g-.112*S(.10,.62,age+.10*n)*(age>0); C.pap.set(np.stack([np.broadcast_to(x[:,None],zz.shape),np.broadcast_to(C.yy,zz.shape),zz],-1))
    else: C.pap.set(None)
    R_=math.sqrt(RC*RC+max(LP-done,0)*TH/math.pi); k=s1(1.70,2.05,t); C.show(C.rod,.40<t<2.06); C.move([C.rod],TR((min(xr,X1),(Y0+Y1)/2,ZP+R_-.115*k))@Matrix.Diagonal((1,1-.06*k,1,1)))
