"""KIEP 안무 둘이 함께 쓰는 경계 손질. 창틀·유리·전구의 가장자리 화소에는 앞뒤 거리가 섞여 적혀, 두 겹을 섞을 때 가는 흰 테두리가 남는다"""
import numpy as np
from morph2 import solid
def _roll(a,n,op):
    for x in(0,1):
        q=np.pad(a,[(n,n) if i==x else (0,0) for i in(0,1)],'edge'); a=op.reduce([np.take(q,range(i,i+a.shape[x]),x) for i in range(2*n+1)])
    return a
def mend(p,e):
    """p 화소마다의 자리, e 눈 → (고친 자리, 고친 거리, 고친 화소). 가늘게 혼자 가까운 줄은 둘레의 거리로 민다"""
    e=np.asarray(e,'f4'); d=np.linalg.norm(p-e,axis=-1).astype('f4')
    if p.ndim<3 or min(p.shape[:2])<100: return p,d,np.zeros(d.shape,bool)
    n=max(1,round(p.shape[1]/400)); f=_roll(_roll(d,n,np.maximum),n,np.minimum); o=f-d>np.maximum(.3,.04*d); f=np.where(o,f,d); return np.where(o[...,None],e+(p-e)*(f/np.maximum(d,1e-3))[...,None],p),f,o
def clean(m):
    """참거짓 영역에서 가는 줄은 둘레를 따르게 한다"""
    if m.ndim<2 or min(m.shape)<100: return m                            # 엔진이 겹을 가릴 때 넣는 점 묶음은 그림이 아니다
    a=solid(m); return ~solid(~a)
