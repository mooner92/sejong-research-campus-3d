"""morph_rev_koti12.py 가 렌더한 겹(exr)을 섞어 네 시간대 그림으로 만든다. 여러 개 띄워도 된다
  rev_work.py <중간 폴더> <나올 폴더>      <중간 폴더>/stop 이 있고 남은 일이 없으면 끝난다. GPU=1 CUDA_VISIBLE_DEVICES=0 이면 노이즈 제거와 색을 GPU 로 한다(1.5 GB, 열 배 빠르다)"""
import os,sys,glob,time,pickle; os.environ['NOLOCK']='1'; os.environ.get('GPU') or os.environ.update(XP='numpy',CUDA_VISIBLE_DEVICES=''); sys.path.insert(0,'/srv/campus/blender')
import numpy as np, world4 as W4, morph_koti12_rev as m
Z,O=sys.argv[1:3]; S=m.S; os.makedirs(O,exist_ok=True)
def where(P,X,k,off,w,h):
    q=np.squeeze(P['dist']).astype('f4'); q=np.where((q<=0)|~np.isfinite(q),60.,np.minimum(q,60.)); x=((np.arange(w)+.5)/w-.5)/k; y=(.5-(np.arange(h)+.5)/h)*h/w/k
    D=np.stack([np.broadcast_to(x,(h,w)),np.broadcast_to(y[:,None],(h,w)),np.full((h,w),-1.)],-1); D/=np.linalg.norm(D,axis=-1,keepdims=True); return (D@X[:3,:3].T*q[...,None]+X[:3,3]-np.array(off)).astype('f4'),q
def one(X):
    t0=time.time()
    m.G['solid_r']=lambda t:X['solid']; u=X['u']; R={}
    for l,(f,M,k,off) in X['L'].items(): P=W4.readexr(f); R[l]=(P,*where(P,M,k,off,X['w'],X['h']))
    if len(R)==1: P=next(iter(R.values()))[0]
    else:
        mix=lambda Pa,Pb,k:{q:(Pa[q]*(1-g)+v*g if q in Pa else v) for q,v in Pb.items() for g in((k[...,None] if v.ndim==3 else k).astype('f4'),)}
        def weight(b): (Pa,pa,da),(Pb,pb,db)=R['A'],R[b]; sa,sb=np.clip(m.front(pa,u,'A'),0,1),np.clip(m.front(pb,u,'B',pa),0,1); return sb*(1-(1-sa)*S(.12,.5,db-da))
        P=mix(R['A'][0],R['B'][0],weight('B'))
        if 'N' in R: P=mix(mix(R['A'][0],R['N'][0],weight('N')),P,m.wipe(R['B'][1],u))
    print('섞음',round(time.time()-t0,1),flush=True)
    for l in W4.LOOKN: np.random.seed(7); f=f"{O}/{X['j']:04d}_{l}"; W4.develop(P,'in',l).save(f+'.part.jpg',quality=94,subsampling=0); os.rename(f+'.part.jpg',f+'.jpg')
while True:
    for f in sorted(glob.glob(Z+'/*.pkl')):
        g=f+f'.{os.getpid()}'
        try: os.rename(f,g)
        except OSError: continue
        t=time.time(); X=pickle.load(open(g,'rb'))
        for n in range(30):
            try: one(X); break
            except Exception as e: print('다시',X['j'],type(e).__name__,str(e)[:80],flush=True); W4.DN=None; time.sleep(4)
        [os.remove(v[0]) for v in X['L'].values()]; os.remove(g); print(X['j'],''.join(X['L']),round(time.time()-t,1),flush=True); break
    else:
        if os.path.exists(Z+'/stop'): break
        time.sleep(.5)
