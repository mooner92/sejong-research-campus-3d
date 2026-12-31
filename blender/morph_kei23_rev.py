"""순환경제연구실 → 물관리연구실: 되돌아갈 때. 안무(morph_kei23.py)의 자세는 그대로 두고 물의 흐름만 바꾼다. 장 번호는 앞으로 갈 때와 같고(0 = 물관리), 거꾸로 틀었을 때 자연스럽게 보인다
  - 비, 뒤쪽 물벽, 하구 물줄기: 무늬가 흐르는 때를 뒤집어, 거꾸로 틀면 아래로 떨어진다. 하구 물줄기는 위에서부터 쏟아지기 시작한다
  - 팔과 고리에서 흘러내리는 물막과 물줄기: 가라앉을 때는 생길 까닭이 없어 뺀다
  - 못의 물결: 가라앉고 떠오르는 순서를 거꾸로 놓고 파동을 다시 푼다. 고리 물결이 물체에서 바깥으로 퍼진다"""
import morph_kei23 as Z
from morph_kei23 import *
_s=open(Z.__file__).read(); _s=_s[_s.index('def waves(C,N):'):_s.index('\npour=lambda')]
def _sub(a,b):
    global _s
    assert _s.count(a)==1,(a,_s.count(a)); _s=_s.replace(a,b)
_sub('u=(f+(q+1)/sub)/N','u=max(1-(f+(q+1)/sub)/N,0.)'); _sub('cov(0.)','cov(1.)'); _sub('if -.75<t<0: h=np.maximum(h,.13*float(S(-.75,-.05,t))*np.exp(-(rr/.28)**2))','if -.14<t<0: h+=.006*np.exp(-(rr/.17)**2)'); _sub('if .36<ta<.36+4*dt','if 0<ta<0'); _sub('*.050*s1(2.6,1.2,t)','*.028*s1(2.6,1.2,t)'); _sub('p=pour(u)*','p=0*'); _sub('np.where(r1>r0_,.32,.05)','np.where(r1>r0_,.32,.14)'); _sub('np.arctan2(Y-cy,X-cx),H','np.arctan2(Y-cy,X-cx),[q*s1(0.,.20,i/N) for i,q in enumerate(H[::-1])]')
exec(compile(_s,'waves_rev','exec'),Z.__dict__)
def setup(C): Z.setup(C)
def pose(C,u):
    Z.pose(C,u); t=u*SEC; far=C.F@TR((0,0,-60))
    KI.turn(rain=-2.4*t,fallw=-.32*t,mflow=-.9*t,mtail=-.2,mhead=-.1+1.3*(1-s1(.01,.15,u))); Z.turn(ft=0.)
    for o in C.wat: o.matrix_world=far
