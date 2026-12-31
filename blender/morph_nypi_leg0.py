"""패널조사(NYPI_0) → 활동(NYPI_1): 해마다 자란 아이의 모습이 저마다의 색 그대로 블록이 되어 아지트 문까지 줄을 선다
빛으로 걷던 아이가 여섯째 판으로 멎고, 여섯 장의 옆모습이 네모난 카드로 차오르며 발끝부터 색이 찬다 → 긴 단이 바닥에 내려앉으며 파란 트랙으로 휘고, 카드 묶음이 그 위에서 도미노로 촤르륵 펼쳐진다
그동안 키 재던 참나무 문틀은 둥글게 넓어져 아지트의 문이 되고, 그 자리에서 밝은 바닥이 번진다 → 문 뒤로 색 갈비 열 개가 차례로 뽑혀 문이 닫힌 아지트가 되고, 가장 작은 노란 블록이 트랙 끝에 마지막으로 선다(이어서 공이 굴러온다)
  python morph2.py morph_nypi_leg0 strip"""
from morph2 import *
import inst_nypi as Z
K='NYPI'; I0=0; SEC=2.25; OFF=(17.5,0.); SOFT_EDGE=.07; pi=math.pi; O3=np.array([*OFF,0.])
v3=lambda v:np.array(tuple(v),'f8'); PA,PU,PN=v3(Z.PA),v3(Z.PU),v3(Z.PN); DF,DX,DH_=v3(Z.DF)-O3,v3(Z.DX),v3(Z.DH_); LEN=4.25; ang=lambda v:math.atan2(v[1],v[0])
Rz=lambda a:Matrix.Rotation(a,4,'Z')
# ================= 긴 단 → 트랙 (앞 방 좌표). q=0 문 쪽 끝, 1 오른쪽 끝
_at,_L=Z.way(); LT=_L+6.22; _sB=np.linspace(-.02,-.02+LT,400); _qs=(_sB+.02)/LT; _B=np.array([v3(_at(s)[0]) for s in _sB])-O3; _B[:,0]=np.clip(_B[:,0],18.3-OFF[0],35.6-OFF[0]); _B[:,1]=np.maximum(_B[:,1],.62)
A_=lambda q:PA+PU*(np.asarray(q)[...,None]*7.92-1.17)+PN*.05
B_=lambda q:np.stack([np.interp(q,_qs,_B[:,i]) for i in(0,1,2)],-1)
qA=lambda s:(s+1.17)/7.92; qB=lambda s:(s+.02)/LT
WR=Keys((.28,0),(1.34,1,bez(.42,.42))); ZR=Keys((.28,.16),(.86,.0302,SINK)); rb=lambda w,q:A_(q)+(B_(q)-A_(q))*w
# ================= 여섯 장의 옆모습 → 카드 → 도미노
GR=[(19,23),(14,18),(9,13),(5,8),(2,4),(0,1)]; grp={i:k for k,(a,b) in enumerate(GR) for i in range(a,b+1)}; PPM=150
T0=lambda k:.03+.035*k; W_=lambda k:Keys((T0(k),0),(T0(k)+.36,1,bez(.30,.40))); F_=lambda k:Keys((T0(k)+.13,0),(T0(k)+.43,1,SOFT)); T_F=.20
TI=lambda i:.54+.030*(23-i); DI=.78; TS=[TI(b)-.005 for _,b in GR]; TH=.045
E_=lambda i,t:float(bez(.38,.34)(np.clip((t-TI(i))/DI,0,1)))
def sdf(m):
    """참거짓 그림 → 부호 있는 거리(화소). 안쪽이 양수"""
    e=np.zeros_like(m); e[1:]|=m[1:]!=m[:-1]; e[:,1:]|=m[:,1:]!=m[:,:-1]; y,x=np.nonzero(e); Y,X=np.mgrid[:m.shape[0],:m.shape[1]]; d=np.full(m.shape,1e9)
    for a in range(0,len(x),200): d=np.minimum(d,((Y[...,None]-y[a:a+200]+.5)**2+(X[...,None]-x[a:a+200]+.5)**2).min(-1))
    return np.where(m,1,-1)*np.sqrt(d)
def contour(a):
    """값 0 의 등고선 고리들(화소 좌표 x,y)"""
    a=a.copy(); a[0]=a[-1]=a[:,0]=a[:,-1]=-.5; S_=a>0; nx={}; pt={}
    def pe(i,j,k):
        if (i,j,k) not in pt: u,v=a[i,j],a[i,j+1] if k==0 else a[i+1,j]; t=u/(u-v); pt[(i,j,k)]=(j+(t if k==0 else 0),i+(0 if k==0 else t))
        return (i,j,k)
    c=S_[:-1,:-1].astype(int)+S_[1:,:-1]+S_[:-1,1:]+S_[1:,1:]
    for i,j in zip(*(q.tolist() for q in np.nonzero((c>0)&(c<4)))):
        s=[S_[i,j],S_[i,j+1],S_[i+1,j+1],S_[i+1,j]]; E=[(i,j,0),(i,j+1,1),(i+1,j,0),(i,j,1)]; x=[q for q in range(4) if s[q]!=s[(q+1)%4]]
        for q in x:
            if s[q]: o=[w for w in x if not s[w]]; w=min(o,key=lambda w:(q-w)%4); nx[pe(*E[w])]=pe(*E[q])
    L=[]
    while nx:
        a_,b_=nx.popitem(); l=[a_]
        while b_ in nx and b_!=a_: l.append(b_); b_=nx.pop(b_)
        if len(l)>30: L.append(np.array([pt[q] for q in l][::2]))
    return L
class Plate:
    """옆모습 한 장. 자리: s=줄 방향, z=높이"""
    def __init__(s,C,k,pl,mats,n):
        X=np.concatenate([p[:,0] for p,_ in pl]); Zz=np.concatenate([p[:,1] for p,_ in pl]); s.k=k; s.n=n; s.s0,s.z0=X.min()-.14,Z.PZ-.10; W,H_=int((X.max()+.14-s.s0)*PPM),int((Zz.max()+.10-s.z0)*PPM); im=Image.new('L',(W*2,H_*2)); d=ImageDraw.Draw(im)
        for p,f in pl:
            q=((p-[s.s0,s.z0])*PPM*2); [d.polygon([tuple(q[i]) for i in t],fill=255) for t in f]
        m=np.asarray(im.filter(ImageFilter.GaussianBlur(2)).resize((W,H_),Image.BOX))>127; s.a=sdf(m); s.c=(X.min()+X.max())/2; s.H=Zz.max()-Z.PZ; s.W=min((X.max()-X.min())*.86,.62*s.H); s.top=Zz.max()
        Y,X_=np.mgrid[:H_,:W]; x=(X_-(s.c-s.s0)*PPM)/PPM; y=(Y-(Z.PZ-s.z0)*PPM)/PPM; qx=np.abs(x)-s.W/2+.02; qy=np.abs(y-s.H/2)-s.H/2+.02; s.b=-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-.02)*PPM
        me=bpy.data.meshes.new('mo_pl'); me.from_pydata([(0,0,0),(1,0,0),(0,1,0)],[],[(0,1,2)]); s.mats=mats; s.o=o=bpy.data.objects.new(f'mo_plate{k}',me); bpy.context.scene.collection.objects.link(o); C.clones.add(o); o.lightgroup='glow'; o.hide_render=True; o.matrix_world=C.F; h=Put(); h.o,h.l,h.on=o,'AB',True; C.helpers.append(h)
    def shape(s,w,th):
        w=float(w); a=s.a*(1-w)+s.b*w; cu=bpy.data.curves.new('mo_c','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=max(th/2-.0022,.002); cu.bevel_depth=.0022; cu.bevel_resolution=1
        for l in contour(a):
            p=np.zeros((len(l),4)); p[:,0]=l[:,0]/PPM+s.s0-s.c; p[:,1]=l[:,1]/PPM+s.z0-Z.PZ; p[:,3]=1; sp=cu.splines.new('POLY'); sp.points.add(len(l)-1); sp.points.foreach_set('co',p.ravel()); sp.use_cyclic_u=True
        oc=bpy.data.objects.new('mo_tmp',cu); bpy.context.scene.collection.objects.link(oc); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(oc.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(oc); bpy.data.curves.remove(cu); me.materials.clear(); [me.materials.append(m) for m in s.mats]
        nz=np.empty(len(me.polygons)*3); me.polygons.foreach_get('normal',nz); me.polygons.foreach_set('material_index',(np.abs(nz.reshape(-1,3)[:,2])<.9).astype('i4')); old=s.o.data; s.o.data=me; bpy.data.meshes.remove(old)
def paintfill(C,m,col,k,shift):
    """아크릴에 색이 발끝부터 차오른다: 물체 좌표 y(높이)가 값 k 보다 낮은 데는 불투명한 도장"""
    T=m.node_tree; N=NT(T); i,src=surf_in(T); y=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[1]; p=N.n('ShaderNodeBsdfPrincipled',Base_Color=(*hexc(col)[:3],1),Roughness=.28,Coat_Weight=.35); f=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.math('SUBTRACT',C.knob(N,k,-9.),y),i1=-.012,i2=.012,i3=0.,i4=1.).outputs[0]; T.links.new(N.n('ShaderNodeMixShader',i0=f,i1=src,i2=p.outputs[0]).outputs[0],i); return m
def shiftcoord(m,c):
    """줄 좌표로 쓰인 재질의 물체 좌표를 판 좌표(가운데 아래가 0)에 맞춘다"""
    T=m.node_tree; N=NT(T)
    for n in [n for n in T.nodes if n.type=='TEX_COORD']:
        L=[l.to_socket for l in n.outputs['Object'].links]; q=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=n.outputs['Object'],i1=(c,Z.PZ,0)).outputs[0]; [T.links.new(q,s) for s in L]
G={}
def setup(C):
    global C_; C_=C; G.clear(); Fi=C.inv; w2r=lambda o:np.array(Fi@o.matrix_world)
    # ---- 옆모습 다섯과 빛의 아이
    P=[]
    for i in range(5):
        o=bpy.data.objects[f'nypi_sheet{i}']; me=o.data; co=get(me.vertices,'co',len(me.vertices),3,'f4'); F=[list(p.vertices) for p in me.polygons if p.normal.z>.9]; mm=[q.copy() for q in me.materials]; P.append((o,[(co[:,:2].astype('f8'),F)],mm))
    KO=C.find('nypi_kid_',room=0); G['kid']=KO; pl=[]; pw=[]
    for o in KO:
        X=w2r(o); co=get(o.data.vertices,'co',len(o.data.vertices),3,'f4')@X[:3,:3].T+X[:3,3]; q=co-PA; r=np.stack([q@PU,q[:,2]],-1); F=[list(p.vertices) for p in o.data.polygons]; pw.append((r,F)); pl.append(([(a,0,b) for a,b in r],F))
    kb=MB()
    for o in KO:
        X=w2r(o); co=get(o.data.vertices,'co',len(o.data.vertices),3,'f4')@X[:3,:3].T+X[:3,3]-PA; kb.add([tuple(v) for v in np.stack([co@PU,co@PN,co[:,2]],-1)],[tuple(p.vertices) for p in o.data.polygons],o.data.materials[0])
    G['k3']=C.put(kb,'mo_kid',light='glow',smooth=True)
    _,GI=Z.sheetcurve(pl); mf=Z.etched('mo_sh5','#ffcf92',GI,max(r[:,1].max() for r,_ in pw),.98); [setattr(n.outputs[0],'default_value',.6) for n in mf.node_tree.nodes if n.name=='lit']; me_=newmat('mo_she5','#ffd9a0',.25,emit=.8); P.append((None,pw,[mf,me_])); G['pl']=[]
    for k,(o,g,mm) in enumerate(P):
        i=GR[k][1]; p=Plate(C,k,g,mm,-.16 if o else .34); p.src=o; p.src_s=[1.22,1.97,2.81,3.77,4.84,0][k]; [shiftcoord(m,p.c) for m in mm]; [paintfill(C,m,Z.ghex(1-i/23,.8),f'fill{k}',0) for m in mm]; G['pl'].append(p); print('판',k,'가운데',round(p.c,2),'너비',round(p.W,2),'키',round(p.H,2))
    C.only([p.src for p in G['pl'] if p.src]+KO,'A'); G['ln']=[bpy.data.objects[f'nypi_line{i}'] for i in range(5)]; G['lt']=[]
    for i,o in enumerate(G['ln']): z=float(C.center(o)[2]); h=PA+PU*G['pl'][i].src_s-PN*.16+[0,0,z]; e=PA+PU*.63-PN*.391+[0,0,z]; G['lt'].append((C.tubes(f'mo_ln{i}',2,12,M[f'nypi_ln{i}'],seg=8,light='glow'),np.linspace(e,h,12)))
    C.act(C.find('nypi_shb',room=0),pos=[(.05,0),(.32,-1.9,DROP)],show=(None,.32))
    # ---- 도미노
    D=sorted([o for o in bpy.data.objects if o.name.startswith('nypi_dom')],key=lambda o:int(o.name[8:])); G['D']=D; G['DB']=[]
    for o in D: b=np.array(o.bound_box); X=C.inv@o.matrix_world; G['DB'].append(dict(d=-b[:,0].min(),w=np.ptp(b[:,1]),h=b[:,2].max(),p=v3(X.translation)-O3,a=math.atan2(X[1][0],X[0][0]),X=X))
    s=[];  G['qB']=[]
    for b in G['DB']: j=np.linalg.norm(_B[:,:2]-b['p'][:2],axis=1).argmin(); G['qB'].append(float(_qs[j]))
    C.dup(D,stay=False)
    # ---- 긴 단과 트랙
    st=[C.split('nypi_r1s','mo_stage',where=lambda c:c[:,2]<.175),C.split('nypi_r1','mo_ruler',where=lambda c:(c[:,2]>.15)&(c[:,2]<.175)&(np.abs((c-PA)@PN-.65)<.12))]; gl=C.split('nypi_r1g','mo_stgl',where=lambda c:(c[:,2]<.09)&(np.abs((c-PA)@PN)<1.)&((c-PA)@PU>-1.3)&((c-PA)@PU<7)); G['st']=[o for o in st if o]; G['gl']=gl; C.only(G['st']+[gl],'A'); C.dim([gl],'nypi_warm','edge')
    m=newmat('mo_rib','#0a1030',.07,coat=1.); N,p=nt(m); at=lambda k:N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':k}).outputs['Fac']; q,l,e=at('q'),at('l'),at('e'); r=C.knob(N,'rb'); v=N.n('ShaderNodeTexCoord').outputs['Object']; w=N.n('ShaderNodeTexVoronoi',Vector=v,Scale=210.); a=N.noise(v,3.,4); tr=N.mix(N.math('ADD',N.math('MULTIPLY',N.n('ShaderNodeSeparateColor',i0=w.outputs[1]).outputs[0],.45),N.math('MULTIPLY',a,.35)),hexc('#2f3a68'),hexc('#5d6a9c'))
    r_=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.math('SUBTRACT',N.math('MULTIPLY',r,1.3),l),i1=0.,i2=.3,i3=0.,i4=1.).outputs[0]; ln=N.math('MULTIPLY',N.math('LESS_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('ABSOLUTE',q),.46)),.018),r_); c=N.mix(ln,N.mix(r_,hexc('#0a1030'),tr),hexc('#f3f0ea')); c=N.mix(e,c,hexc('#101216')); T=m.node_tree; T.links.new(c,p.inputs['Base Color']); T.links.new(N.math('ADD',.07,N.math('MULTIPLY',r_,.85)),p.inputs['Roughness']); T.links.new(N.math('SUBTRACT',1.,r_),p.inputs['Coat Weight'])
    G['rib']=C.grid('mo_rib',11,320,m,attrs=('q','l','e')); G['edge']=C.tubes('mo_edge',2,320,M['nypi_brass'],seg=6); G['tr']=C.find('nypi_track',room=1); C.only(G['tr'],'B'); G['tr2']=C.dup(G['tr'],stay=False)
    # ---- 문틀, 문짝, 아지트
    dr=[bpy.data.objects[n] for n in('nypi_door','nypi_leaf')]; G['door0']=dr; C.only(dr,'A'); wl=[bpy.data.objects[n] for n in('nypi_doorw','nypi_doorl','nypi_doork')]+[bpy.data.objects[f'nypi_tick{i}'] for i in range(5)]; L0=[o for o in bpy.data.objects if o.type=='LIGHT' and np.linalg.norm(C.center(o)[:2]-(PA-PN*(Z.CASEN*-1-.35))[:2])<.8 and C.center(o)[2]<1.9]; print('문 조명',[(o.name,C.center(o).round(2).tolist()) for o in L0]); C.act(wl+L0,pos=[(.08,0),(.60,-2.8,bez(.5,.6))])
    G['fr']=C.grid('mo_fr',13,121,M['nypi_ash']); G['lf']=C.grid('mo_lf',10,120,M['nypi_ash'],wrap=True)
    den=C.find('nypi_den','nypi_ribl','nypi_back','nypi_drug','nypi_bean',room=1); loc=lambda c:np.stack([(c-DF-O3)@DX,(c-DF-O3)@DH_,c[:,2]],-1); G['rib_']={i:[] for i in range(10)}; G['long']=[]; G['in']=[]; G['ring']=[]; G['back']=[bpy.data.objects['nypi_back']]
    for o in bpy.data.objects:
        if o.name.startswith('nypi_ribl'): G['rib_'][int(o.name[9:])].append(o)
    for nm in('nypi_den','nypi_dens','nypi_denv'):
        o=bpy.data.objects[nm]; g=islands(o.data); n=g.max()+1
        def by(c,g=g,n=n):
            q=loc(c); lo=np.full(n,9e9); hi=-lo; rr=np.zeros(n); np.minimum.at(lo,g,q[:,1]); np.maximum.at(hi,g,q[:,1]); np.maximum.at(rr,g,np.hypot(q[:,0],q[:,2]-Z.DZ)); m=(lo+hi)/2; i=np.clip(np.round((m-.42)/(3.7/9)),0,9).astype(int); return np.where(hi-lo>2.5,20,np.where(rr<1.55,21,np.where(hi<.2,22,np.where((np.abs(m-.42-i*3.7/9)<.09)&(rr>1.7)&(hi-lo<.2),i,21))))[g]
        for q in C.pieces(o,by=by): j=int(q.name.split('_')[-1].split('.')[0]); (G['rib_'][j] if j<10 else G['long'] if j==20 else G['ring'] if j==22 else G['in']).append(q)
    G['in']+=[o for o in bpy.data.objects if o.type=='MESH' and o not in C.clones and o.name.startswith(('nypi_drug','nypi_bean'))]
    hinge=[o for o in G['in']]; G['door']=C.find('nypi_door',room=1); G['dg']={}
    o=bpy.data.objects['nypi_doorb']; g=islands(o.data); n=g.max()+1
    def byd(c,g=g,n=n): q=c-DF-O3; r=np.hypot(np.hypot(q[:,0],q[:,1]),c[:,2]-1.52); m=np.bincount(g,r)/np.bincount(g); return np.digitize(m,[.42,.53,.63,.73,.82])[g]
    G['door'].remove(o)
    for q in C.pieces(o,by=byd): G['dg'].setdefault(int(q.name.split('_')[-1].split('.')[0]),[]).append(q)
    G['door']+=G['dg'].pop(5,[]); G['dg'][0]=G['dg'].get(0,[])+[q for q in G['door'] if q.name=='nypi_doorg']; G['door']=[q for q in G['door'] if q.name!='nypi_doorg']; print('갈비',{k:len(v) for k,v in G['rib_'].items()},'길게',len(G['long']),'속',len(G['in']),'고리',len(G['ring']),'문',len(G['door']),{k:len(v) for k,v in G['dg'].items()})
    C.only([*G['long'],*G['in'],*G['ring'],*G['back'],*G['door'],*(o for v in G['rib_'].values() for o in v),*(o for v in G['dg'].values() for o in v)],'B')
    # ---- 배경: 커튼을 걷고 겹문을 벽 속으로 접는다. 다음 방의 탁구대는 펴진다
    cu=C.split('nypi_cur','mo_cur',where=(4,None,None,None,None,None)); C.act([cu],size=[(.22,(1,1,1)),(1.12,(.085,1,1),bez(.40,.45))],pivot=(17.2,.62,0)); C.act(C.find('nypi_cur',room=0)[:1],size=[(.22,(1,1,1)),(.9,(.3,1,1))],pivot=(.5,.62,0))
    for k in range(6): C.act([bpy.data.objects[f'nypi_por{k}']],pos=[(.16+.05*k,(0,0,0)),(.80+.05*k,(2.85-.45*k,0,0),bez(.42,.45))])
    ng=C.split('nypi_r1g','mo_neon',where=(14,None,None,None,.2,3.3)); ng and C.act([ng],pos=[(.41,(0,0,0)),(1.05,(.62,0,0),bez(.42,.45))])
    tt=C.find('nypi_tt',room=1); T_=float(np.interp(3.9,[RAD(t) for t in np.linspace(.8,2.,60)],np.linspace(.8,2.,60))); C.act(tt,size=[(0,(1,1,.03)),(T_,(1,1,.03)),(T_+.55,(1,1,1),LAND)])
RAD=Keys((.74,-.1),(1.98,13.6,bez(.50,.78)))
# ================= 문
FW=Keys((.28,0),(1.10,1,bez(.42,.38))); T_D=1.10; FF=Keys((T_D-.02,.13),(1.74,4.175,bez(.32,.42))); A0,A1=ang(PU)%(2*pi),ang(DX)%(2*pi); B0,B1=A0-math.radians(128),A1
_u=np.linspace(0,1,121)
def arcs(C0,H0,z0,r1):
    """문틀 한 겹: 왼쪽 아래 → 위 → 오른쪽 아래. 네모와 원"""
    k=[0,.40,.60,1]; rect=np.stack([np.interp(_u,k,[-C0,-C0,C0,C0]),np.interp(_u,k,[z0,H0,H0,z0])],-1); a1=math.asin((.02-Z.DZ)/r1); a=pi-a1-(pi-2*a1)*_u; return rect,np.stack([r1*np.cos(a),Z.DZ+r1*np.sin(a)],-1)
def frame(w):
    ri,ci=arcs(Z.CASE,.16+2.06,.16,Z.DR); ro,co=arcs(Z.CASE+Z.CW,.16+2.26,.16,Z.DR+.22); i,o=ri+(ci-ri)*w,ro+(co-ro)*w; y0,y1=.395+(-.10-.395)*w,.426+(.12-.426)*w; p=lambda q,y:np.stack([q[:,0],np.full(121,y),q[:,1]],-1); b=.004; m=lambda a:i+(o-i)*a; fr=[(.02,y0),(.08,y0),(.92,y0),(.98,y0),(1,y0+b),(1,y1-b),(.98,y1),(.92,y1),(.08,y1),(.02,y1),(0,y1-b),(0,y0+b),(.02,y0)]; L=np.stack([p(m(a_),y) for a_,y in fr]); return place_(L[::-1],PA+(DF-PA)*w,A0+(A1-A0)*w)
def place_(L,o,a): c,s=math.cos(a),math.sin(a); return np.stack([o[0]+L[...,0]*c-L[...,1]*s,o[1]+L[...,0]*s+L[...,1]*c,L[...,2]],-1)
_hg=PA+PU*(-Z.CASE+.005)-PN*(.391); _lc=_hg+.425*np.array([math.cos(B0),math.sin(B0),0])
def leaf(w):
    h,zt,zb=.425,2.195,.18; k=[0,.40,.60,1]; u=np.linspace(0,1,100); v=np.linspace(0,1,21)[1:]
    r=np.stack([np.interp(u,k,[h,h,-h,-h]),np.interp(u,k,[zb,zt,zt,zb])],-1); r=np.r_[r,np.stack([-h+2*h*v,np.full(20,zb)],-1)]; d=np.array(Z.disc(Z.DR-.022,.052,100)); d=np.r_[d,np.stack([d[-1,0]+(d[0,0]-d[-1,0])*v,np.full(20,.052)],-1)]
    q=r+(d-r)*w; c=np.broadcast_to(q.mean(0),q.shape); y0,y1=-.012*w,.040-.010*w+0*w; p=lambda q,y:np.stack([q[:,0],np.full(120,y),q[:,1]],-1); b=.004; m=lambda a:c+(q-c)*a; L=np.stack([p(m(a_),y) for a_,y in((0,y0),(.5,y0),(.96,y0),(.994,y0),(1,y0+b),(1,y1-b),(.994,y1),(.96,y1),(.5,y1),(0,y1))]); return place_(L,_lc+(DF-_lc)*w,B0+(B1-B0)*w)
def pose(C,u):
    t=C.t; w=float(WR(t)); z=float(ZR(t))
    # 빛의 아이가 납작해진다
    f=1-(1-.02)*float(SOFT(np.clip(t/T_F,0,1))); a=Matrix(((*PU,0),(*PN,0),(0,0,1,0),(0,0,0,1))).inverted(); G['k3'].matrix_world=C.F@TR(tuple(PA))@a@TR((0,.34,0))@Matrix.Diagonal((1,f,1,1))@TR((0,-.34,0)); C.show(G['kid'],False); C.show([G['k3']],t<T_F)
    for i,o in enumerate(G['ln']):
        k=1-float(bez(.45,.6)(np.clip((t-.02-.03*(4-i))/.30,0,1))); C.show([o],k>=1); g,P=G['lt'][i]; g.set(np.stack([P,P]),.0042,(0.,np.array([k,0.]))) if .004<k<1 else g.set(None)
    # 옆모습 → 카드
    for k,p in enumerate(G['pl']):
        on=t<TS[k] and (k<5 and t>T0(k) or k==5 and t>=T_F); p.src and C.show([p.src],t<=T0(k)); C.show([p.o],on)
        if on:
            e=float(W_(k)(t)); p.shape(e,.0164+(TH-.0164)*e); c=rb(w,np.array(qA(p.c)))+PN*(p.n-.05); c[2]=z; R_=Matrix(((PU[0],-PN[0],0,0),(PU[1],-PN[1],0,0),(0,0,1,0),(0,0,0,1)))@RX(90,'X'); p.o.matrix_world=C.F@TR(tuple(c))@R_; C.turn(**{f'fill{k}':-.02+(p.H+.06)*float(F_(k)(t))})
    # 카드 묶음 → 도미노
    for i,(o,b) in enumerate(zip(G['D'],G['DB'])):
        k=grp[i]; p=G['pl'][k]; on=t>=TS[k]; C.show([o],on)
        if not on: continue
        e=E_(i,t); n=GR[k][1]-GR[k][0]+1; j=i-GR[k][0]-(n-1)/2; q=qA(p.c)+(G['qB'][i]-qA(p.c))*e; a0=ang(-PN) if k<3 else ang(PN); a1=a0+(b['a']-a0+pi)%(2*pi)-pi; an=a0+(a1-a0)*e; c=rb(w,np.array(q))+(PN*(p.n-.05)+j*TH/n*np.array([math.cos(a0),math.sin(a0),0]))*(1-e); c[2]=z
        end=b['p']+b['d']/2*-np.array([math.cos(b['a']),math.sin(b['a']),0]); fix=b['p']-rb(1.,np.array(G['qB'][i])); c=c+(fix+(end-b['p']))*e; c[2]=z
        d,wd,h=(x0+(x1-x0)*e for x0,x1 in((TH/n,b['d']),(p.W,b['w']),(p.H,b['h']))); v=t-TI(i)-DI*.80; tilt=math.radians(9)*math.exp(-v/.13)*math.sin(v*26) if v>0 else 0.
        X=TR(tuple(c+O3))@Rz(an)@RX(math.degrees(tilt),'Y')@Matrix.Diagonal((d/b['d'],wd/b['w'],h/b['h'],1))@TR((b['d']/2,0,0)); C.move([o],X@b['X'].inverted())
    # 단 → 트랙
    on=t>.28 and t<1.36; C.show(G['st']+[G['gl']],t<=.28); C.turn(edge=1-float(S(.05,.27,t))); C.show(G['tr'],t>=1.36)
    if on:
        q=np.linspace(0,1,320); m=q*7.92; cap=np.minimum(m,7.92-m); hs=.75*np.sqrt(np.clip(1-np.clip(1-cap/.75,0,1)**2,0,1)); hw=hs+(.52-hs)*w; c=rb(w,q); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.stack([T[:,1],-T[:,0],0*T[:,0]],-1); uu=np.array([-1,-1,-.994,-.97,-.5,0,.5,.97,.994,1,1.]); P=c+N*(uu[:,None]*hw)[...,None]; P[...,2]=np.array([.021,z-.003,z,z,z,z,z,z,z,z-.003,.021])[:,None]; G['rib'].set(P,q=uu[:,None]*hw,l=np.broadcast_to(q,(11,320)),e=np.broadcast_to(np.array([1,1,0,0,0,0,0,0,0,1,1.])[:,None],(11,320))); C.turn(rb=w)
        k=1-float(S(.1,.8,w)); G['edge'].set(np.stack([c+N*(hw*s)[:,None]+[0,0,z-.022*k] for s in(-1,1)]),.008*k+1e-5) if k>.01 else G['edge'].set(None)
    # 문틀 → 고리, 문짝 → 둥근 문
    on=.28<t<T_D; C.show(G['door0'],t<=.28); fw=float(FW(t)); G['fr'].set(frame(fw) if on else None); G['lf'].set(leaf(fw) if on else None); dn=t>=T_D; C.show([*G['ring'],*G['door'],*G['long'],*G['back']],dn); C.show(G['in'],t>1.70)
    if dn:
        F=float(FF(t)); pk=float(np.clip((F-.13)/1.2,.02,1)); ax=Vector(tuple(DH_)); D4=Matrix(((DX[0],DH_[0],0,DF[0]+OFF[0]),(DX[1],DH_[1],0,DF[1]),(0,0,1,0),(0,0,0,1))); Di=D4.inverted()
        for i,O in G['rib_'].items(): y=.42+i*3.7/9; q=min(y,F-.055-.115*pk*(9-i)); C.move(O,D4@TR((0,q,0))@Matrix.Diagonal((1,min(1,pk+max(0,float(F>q+.2))),1,1))@TR((0,-y,0))@Di); C.show(O,True)
        C.move(G['long'],D4@Matrix.Diagonal((1,F/4.175,1,1))@Di); C.move(G['back'],D4@TR((0,F-4.175,0))@Di); c=DF+O3
        for j,O in G['dg'].items(): k=float(bez(.2,.3)(np.clip((t-T_D-.02-.07*j)/.34,0,1))); C.move(O,TR((c[0],c[1],1.52))@Matrix.Scale(k+1e-3,4)@TR((-c[0],-c[1],-1.52))); C.show(O,k>.01)
    else: [C.show(O,False) for O in(*G['rib_'].values(),*G['dg'].values())]
def dist(p,u,l):
    t=u*SEC; q=C_.hull(p); x,y=np.minimum(q[...,0],15.55),q[...,1]; z=p[...,2]; r=np.hypot(x-DF[0],y-DF[1]); rr=float(RAD(t)); d=np.where(z>2.87,float(RAD(t-.07)),np.where(z>.17,float(RAD(t-.03)),rr))-r
    if t>=T_D: v=p-DF; ly=v[...,0]*DH_[0]+v[...,1]*DH_[1]; lx=v[...,0]*DX[0]+v[...,1]*DX[1]; d=np.where((np.hypot(lx,z-Z.DZ)<2.03)&(ly>-.2)&(ly<4.5)&(z>.024),np.maximum(d,1.),d)
    if l=='A' and T_D<=t<1.9:                                   # 아지트에 가린 자리: 앞 방 창틀의 가장자리가 가는 점선으로 끼어들지 않게 눈길이 아지트를 지나면 모두 다음 방으로
        e=C_.eye; w=p-e; a=(w*DH_).sum(-1); a=np.where(np.abs(a)<1e-6,1e-6,a); F=float(FF(t))
        for y in np.linspace(-.1,F,7): q=e+w*(((DF-e)@DH_+y)/a)[...,None]-DF; d=np.where((np.hypot(q@DX,q[...,2]-Z.DZ)<1.97)&(q[...,2]>.03),np.maximum(d,1.),d)
    return d
