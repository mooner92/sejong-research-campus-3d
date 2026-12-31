"""KIET 안무 둘이 함께 쓰는 도우미"""
from morph2 import *
pi=math.pi
def near(c,P): 
    """점에서 꺾은선까지"""
    d=np.full(len(c),1e9)
    for a,b in zip(P,P[1:]): v=b-a; h=np.clip(((c[:,:2]-a)@v)/max(v@v,1e-9),0,1); d=np.minimum(d,np.linalg.norm(c[:,:2]-a-h[:,None]*v,axis=1))
    return d
def ledmix(name,c0,c1,e0,e1):
    """점 속성 q 0→1 로 c0 빛이 c1 빛이 되는 재질"""
    m=newmat(name,'#000000',.5); N,p=nt(m); q=N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'q'}).outputs['Fac']; m.node_tree.links.new(N.mix(q,hexc(c0),hexc(c1)),p.inputs['Emission Color']); m.node_tree.links.new(N.math('ADD',e0,N.math('MULTIPLY',q,e1-e0)),p.inputs['Emission Strength']); return m
def flat(g): g.o.data.polygons.foreach_set('use_smooth',np.zeros(len(g.o.data.polygons),bool)); return g
def metal2(n,c): m=newmat(n,c,.27); nt(m)[1].inputs['Metallic'].default_value=1.; return m
def loops(P,sec):
    """평면 곡선 P (n,2) 를 따라 단면 [(바깥으로, z),..] 을 민 격자 (n,단면,3)"""
    T=np.gradient(P,axis=0); T/=np.maximum(np.linalg.norm(T,axis=1),1e-9)[:,None]; N_=np.stack([T[:,1],-T[:,0]],-1); return np.stack([np.c_[P+N_*o,np.full(len(P),z)] for o,z in sec],1)
box8=lambda a,b,z0,z1:[(a,z0),(b,z0),(b,z0),(b,z1),(b,z1),(a,z1),(a,z1),(a,z0)]
def lathe(prof,c,n):
    a=np.arange(n)*2*pi/n; r,z=np.asarray(prof,'f8').T; return np.stack([c[0]+r[:,None]*np.cos(a),c[1]+r[:,None]*np.sin(a),np.broadcast_to(z[:,None],(len(z),n))],-1)
def rrect(w,d,r,n=80):
    """모서리를 둥글린 네모 (n,2)"""
    k=n//4; o=[]
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))): a=np.radians(np.linspace(0,90,k)+90*i); o.append(np.stack([sx*(w/2-r)+r*np.cos(a),sy*(d/2-r)+r*np.sin(a)],-1))
    return np.concatenate(o)
def unshare(C):
    """빛나는 물건의 사본은 메시를 따로 갖게 한다. Cycles 는 메시를 나눠 쓰는 것 가운데 하나라도 보이면 감춰 둔 것의 빛까지 셈해, 정지 자세로 돌아간 사본 자리(천장 반송차의 푸른 띠)에 빛 얼룩이 남는다. setup 끝에서 부른다"""
    K={}
    for q in sorted(C.clones,key=lambda o:o.name):
        if q.type!='MESH' or q.data.users<2 or not(q.lightgroup=='glow' or any(m and 'led' in m.name for m in q.data.materials)): continue
        k=(q.data.name,q.name.split('kiet')[0]); K[k]=K.get(k) or q.data.copy(); q.data=K[k]
    print('메시를 따로 가진 빛나는 사본',len(K),flush=True)
