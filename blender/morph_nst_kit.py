"""국가과학기술연구회(NST) 세 방의 전환이 함께 쓰는 것: 원자 23개와 결합을 낱낱으로 나누기, 벌집 천장의 칸, 점을 매 장 다시 놓는 물체, 축 둘레로 접는 단면"""
from morph2 import *
import inst_nst as Z
P2=np.array([[Z.CO[0]+x,Z.CO[1]+y,z] for x,y,z in Z.FCC+Z.BCC]); KIND=Z.KIND; RAD=np.array([Z.RAD[k] for k in KIND]); CHR=[i for i,k in enumerate(KIND) if k=='C']      # 원자(둘째 방의 층 좌표)
HC=np.array([Z.CO[0]-.55,Z.CO[1]-.95])                                                             # 바닥 거울 육각의 가운데
def bonds():
    """방을 만들 때와 같은 셈 → [(i,j,종류)] 종류: tube 유리·금속 관, rod 가는 봉, core 가운데 원자로, fus 붉은 이음봉"""
    d=lambda i,j:np.linalg.norm(P2[i]-P2[j]); cube=[(a,a^(1<<i)) for a in range(8) for i in range(3) if a<a^(1<<i)]; near=[(c,f) for f in range(8,14) for c in sorted(range(8),key=lambda c:d(c,f))[:4]]; X=sorted(((d(i,j)-RAD[i]-RAD[j],i,j) for i in range(14) for j in range(14,23)))[:14]; fus=[]; used=[]
    for _,i,j in X:
        if used.count(i)<2 and used.count(j)<2 and len(fus)<6: fus.append((i,j)); used+=[i,j]
    return [(i,j,'tube') for i,j in cube]+[(i,j,'rod') for i,j in near]+[(14+a,14+c,'tube') for a,c in cube]+[(14+c,22,'core') for c in range(8)]+[(j,i,'fus') for i,j in fus]
BD=bonds()
def lattice(C,room=1):
    """둘째 방의 묶인 메시를 나눈다 → dict(atom={i:[물체]}, wire={i:[..]}, bond={k:[..]}, rail=[난간], rest=[바닥에 붙은 것])"""
    G=dict(atom={i:[] for i in range(23)},wire={i:[] for i in range(23)},bond={k:[] for k in range(len(BD))},rail=[]); A=np.array([P2[i] for i,j,_ in BD]); D=np.array([P2[j]-P2[i] for i,j,_ in BD]); L2=(D*D).sum(1)
    for o in C.find('nst_r2','nst_bond',room=room):
        g=islands(o.data); n=g.max()+1
        def by(c,g=g,n=n):
            m=np.linalg.norm(c[:,None]-P2[None],axis=-1)-RAD; mx=np.full((n,23),-9.); np.maximum.at(mx,g,m); cnt=np.bincount(g,minlength=n); ce=np.stack([np.bincount(g,c[:,k],n)/cnt for k in range(3)],-1); lo=np.full((n,3),9e9); hi=-lo; np.minimum.at(lo,g,c); np.maximum.at(hi,g,c); r=np.zeros(n,int)
            for q in range(n):
                i=int(mx[q].argmin()); xy=np.hypot(*(P2[:,:2]-ce[q,:2]).T); w=int(xy.argmin()); rc=np.hypot(*(ce[q,:2]-HC))
                if mx[q,i]<.024: r[q]=i
                elif xy[w]<.02 and hi[q,2]>2.98: r[q]=100+w
                elif .028<hi[q,2]<.04 and rc>3.1 and np.ptp([lo[q,:2],hi[q,:2]],0).max()<.13: r[q]=401                  # 난간 기둥의 밑판
                elif hi[q,2]<.06 or rc>5.2 and ce[q,2]<.6 or ce[q,2]<.5 and rc>2.9: r[q]=400+(lo[q,2]>.0225 and hi[q,2]<.6 and rc<5. and ce[q,2]>.04)
                else: h=np.clip(((ce[q]-A)*D).sum(1)/L2,0,1); r[q]=200+int(np.linalg.norm(A+D*h[:,None]-ce[q],axis=1).argmin())
            return r[g]
        for q in C.pieces(o,by=by):
            i=int(q.name.rsplit('_',1)[1]) if '.' not in q.name.rsplit('_',1)[1] else int(q.name.rsplit('_',1)[1].split('.')[0])
            (G['atom'][i] if i<100 else G['wire'][i-100] if i<200 else G['bond'][i-200] if i<400 else G['rail'] if i==401 else G.setdefault('rest',[])).append(q)
    x0,x1=C.X[room]
    for o in bpy.data.objects:                                                                     # 유리 원자 속의 전시물과 등
        if o in C.clones or o.type not in('MESH','LIGHT','EMPTY') or o.name.startswith(('mo_nst_r2','mo_nst_bond')): continue
        c=C.center(o)
        if not x0<c[0]<x1: continue
        d=np.linalg.norm(P2-c,axis=1); i=int((d-RAD).argmin())
        if KIND[i] in 'GH' and d[i]<RAD[i] and (o.type!='MESH' or np.ptp(C.bounds(o),0).max()<1.15): G['atom'][i].append(o)
    for k,O in G['bond'].items():                                                                  # 결합은 제 축을 물체 좌표의 z 로 삼는다(비스듬한 늘이기는 물체 행렬에 담기지 않는다)
        i,j,_=BD[k]; d=Vector((P2[j]-P2[i]).tolist()).normalized(); B=TR(tuple(P2[i]+np.array(d)*(RAD[i]-.03)))@d.to_track_quat('Z','Y').to_matrix().to_4x4(); W=C.F@B
        for o in O: I.ANIM.pop(o.name,None); o.data.transform(W.inverted()@o.matrix_world); o.matrix_world=W
    bpy.context.view_layer.update(); print('원자',[len(v) for v in G['atom'].values()],'줄',[i for i,v in G['wire'].items() if v],'결합',[len(v) for v in G['bond'].values()],'난간',len(G['rail']),flush=True); return G
def seen(C,O,on):
    """보이고 감추기. 화분처럼 묶음을 불러오는 빈 물체는 감춰지지 않아 멀리 치운다"""
    C.show(O,on); e=[o for o in O if o.type=='EMPTY']; e and not on and C.move(e,TR((0,0,80)))
def grow(k,s,off=(0,0,0)):
    """결합 k 를 첫 원자에서 뻗어 나온 만큼(s 0..1)으로"""
    i,j,_=BD[k]; d=Vector((P2[j]-P2[i]).tolist()).normalized(); B=TR(tuple(P2[i]+np.array(d)*(RAD[i]-.03)))@d.to_track_quat('Z','Y').to_matrix().to_4x4(); return TR(tuple(float(v) for v in off))@B@Matrix.Diagonal((1,1,max(s,1e-3),1))@B.inverted()
# ================= 벌집 천장: 칸마다 가운데에서 열리는 조리개
RH=.60
def cells(x,y,x0,y0=.55):
    """점이 든 칸의 가운데와 그 칸 안에서의 육각 거리(가운데 0, 변 .52)"""
    dy=RH*math.sqrt(3); best=np.full(np.shape(x),1e9); X=np.zeros(np.shape(x)); Y=X.copy(); i0=np.round((x-x0-RH*.5)/(RH*1.5))
    for e in(-1,0,1):
        i=i0+e; cx=x0+RH*.5+i*RH*1.5; o=y0+dy*.5*(i%2); cy=o+np.round((y-o)/dy)*dy; d=(x-cx)**2+(y-cy)**2; m=d<best; best=np.where(m,d,best); X=np.where(m,cx,X); Y=np.where(m,cy,Y)
    return X,Y,hexd(x-X,y-Y,0.)*math.cos(math.pi/6)
def hexd(x,y,a0):
    """꼭짓점이 a0(라디안)에 있는 육각의 거리(꼭짓점까지의 길이로 잰다)"""
    return np.maximum.reduce([np.abs(x*math.cos(a0+math.pi/6+k*math.pi/3)+y*math.sin(a0+math.pi/6+k*math.pi/3)) for k in range(3)])/math.cos(math.pi/6)
def plane(p,eye,z=3.27):
    """천장에 붙은 것들의 자리를 벌집 밑면의 높이로 옮긴다(깊이가 달라도 두 겹의 경계가 같은 화소에 선다)"""
    d=p-eye; k=(z-eye[2])/np.maximum(d[...,2],.05); return eye[0]+d[...,0]*k,eye[1]+d[...,1]*k
class Rig:
    """원래 물체의 점을 매 장 다시 놓는다(재질과 무늬는 그대로). P0 는 층 좌표, L0 는 물체 좌표. 점은 앞 방 좌표로 준다"""
    def __init__(s,C,o,layer='A',light=None):
        s.src=o; s.o=q=o.copy(); q.data=o.data.copy(); q.name='mo_rig_'+o.name; bpy.context.scene.collection.objects.link(q); q.hide_render=True; s.l=layer; s.on=False; C.clones.add(q); C.helpers.append(s); n=len(q.data.vertices); s.L0=get(q.data.vertices,'co',n,3,'f4').astype('f8'); X=np.array(C.inv@o.matrix_world); s.P0=s.L0@X[:3,:3].T+X[:3,3]
    def set(s,P): s.on=True; s.o.data.vertices.foreach_set('co',P.astype('f4').ravel()); s.o.data.update()
def foldcut(C,O,name,c,a0,mode):
    """축 c 둘레의 방위각으로 자른다(지금 자리 기준이라 도는 물체에도 맞는다). mode 0: a0 에서 잰 각이 값보다 작은 데만, ±1: a0 의 그쪽만"""
    e1,e2=((C.F.to_3x3()@Vector(v))[:] for v in((1,0,0),(0,1,0))); wc=(C.F@Vector((c[0],c[1],0)))[:]
    for m in C.own(O).values():
        T=m.node_tree; N=NT(T); X=N.math; i,src=surf_in(T); had=any(n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('Haze') for n in T.nodes); q=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=N.n('ShaderNodeNewGeometry').outputs['Position'],i1=wc).outputs[0]; dt=lambda e:N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=q,i1=e).outputs['Value']
        a=X('SUBTRACT',X('FLOORED_MODULO',X('ADD',X('DEGREES',X('ARCTAN2',dt(e2),dt(e1))),540.-a0),360.),180.); k=C.knob(N,name,999. if mode==0 else 0.); f=X('LESS_THAN',X('ABSOLUTE',a),k) if mode==0 else X('MAXIMUM',X('LESS_THAN',k,.5),X('GREATER_THAN' if mode>0 else 'LESS_THAN',a,0.)); T.links.new(N.n('ShaderNodeMixShader',i0=f,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); had and aov(T,f)
